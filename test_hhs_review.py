import unittest
from unittest.mock import patch

from evaluate_corpus import evaluate
from hhs_cases import CASES
from protection import ReviewRequired, collect_results, create_analyzer, prepare_review
from test_protection import StubAnalyzer


class MethodReviewTests(unittest.TestCase):
    def test_expert_route_does_not_require_safe_harbor_as_a_second_method(self):
        result = prepare_review("Routine follow-up.", StubAnalyzer(), method="expert_determination")
        requirements = " ".join(result.summary()["requirements"])
        self.assertIn("qualified expert", requirements)
        self.assertIn("very small", requirements)
        self.assertNotIn("Safe Harbor", requirements)
        self.assertFalse(result.summary()["compliance_determined"])
        with self.assertRaises(ReviewRequired):
            result.release()

    def test_safe_harbor_route_requires_actual_knowledge_assessment(self):
        result = prepare_review("Routine follow-up.", StubAnalyzer())
        requirements = " ".join(result.summary()["requirements"])
        self.assertIn("eighteen Safe Harbor categories", requirements)
        self.assertIn("actual knowledge", requirements)
        self.assertNotIn("qualified expert", requirements)

    def test_summary_exposes_incomplete_coverage_and_unsupported_media(self):
        summary = prepare_review("Routine follow-up.", StubAnalyzer()).summary()
        coverage = {item["category"]: item for item in summary["coverage_review"]}
        self.assertEqual(len(coverage), 18)
        self.assertEqual(coverage["biometrics"]["automation"], "unsupported")
        self.assertEqual(coverage["facial_images"]["automation"], "unsupported")
        self.assertEqual(coverage["other_unique_identifiers"]["automation"], "partial")
        self.assertTrue(all(item["human_review_required"] for item in coverage.values()))
        self.assertFalse(summary["automated_coverage_complete"])
        self.assertFalse(summary["release_allowed"])
        self.assertEqual(summary["input_scope"], "english_plain_text_only")


class HhsRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.analyzer = create_analyzer()

    def test_all_directed_hhs_annotations_are_covered_offline(self):
        with patch("socket.getaddrinfo") as lookup:
            result = evaluate(CASES, self.analyzer, corpus_name="hhs-guidance-regressions-v1")
        lookup.assert_not_called()
        self.assertEqual(result["totals"]["annotations"], 17)
        self.assertEqual(result["totals"]["covered"], 17)
        self.assertEqual(result["totals"]["exposed_annotations"], 0)
        self.assertEqual(result["totals"]["clinical_controls_preserved"], 8)
        self.assertEqual(result["totals"]["rejected_inputs"], 0)
        self.assertEqual(result["misses"], [])

    def test_clean_hhs_regressions_still_require_review_and_cannot_release(self):
        for item in CASES:
            with self.subTest(case_id=item.case_id):
                result = prepare_review(item.text, self.analyzer)
                self.assertEqual(result.status, "requires_review")
                self.assertFalse(result.summary()["compliance_determined"])
                with self.assertRaises(ReviewRequired):
                    result.release()

    def test_date_and_initial_heuristics_preserve_nonidentifying_clinical_forms(self):
        for text in ("Clinical ratio: 5/7.", "H. pylori testing discussed."):
            with self.subTest(text=text):
                results = collect_results(text, self.analyzer)
                self.assertFalse(any(item.entity_type in {
                    "LABELED_SHORT_DATE", "INITIAL_AND_SURNAME", "PATIENT_INITIALS"
                } for item in results))

    def test_temperature_is_not_treated_as_age_sex_shorthand(self):
        results = collect_results("Temperature: 94F.", self.analyzer)
        self.assertFalse(any(item.entity_type == "AGE_OVER_89" for item in results))


if __name__ == "__main__":
    unittest.main()
