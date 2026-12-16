import json
import unittest
from unittest.mock import patch

from condominium_corpus import CASES
from evaluate_corpus import evaluate
from protection import ReviewRequired, collect_results, create_analyzer, prepare_review
from test_protection import StubAnalyzer


class CondominiumCorpusTests(unittest.TestCase):
    def test_cases_are_fictional_with_an_explicit_split(self):
        self.assertEqual(len(CASES), 12)
        self.assertEqual(len({item.case_id for item in CASES}), 12)
        self.assertEqual(sum(item.split == "development" for item in CASES), 8)
        self.assertEqual(sum(item.split == "holdout" for item in CASES), 4)
        for item in CASES:
            with self.subTest(case_id=item.case_id):
                self.assertTrue(item.text.startswith("FICTIONAL CONDOMINIUM RECORD"))
                self.assertNotIn("[[", item.text)
                self.assertTrue(item.annotations)
                self.assertTrue(item.controls)
                previous_end = 0
                for annotation in sorted(item.annotations + item.controls, key=lambda span: span.start):
                    self.assertTrue(previous_end <= annotation.start < annotation.end <= len(item.text))
                    previous_end = annotation.end

    def test_generic_privacy_review_does_not_assume_hipaa(self):
        result = prepare_review("Routine maintenance completed.", StubAnalyzer(), method="privacy_review")
        summary = result.summary()
        self.assertEqual(summary["requested_method"], "privacy_review")
        requirements = " ".join(summary["requirements"])
        self.assertNotIn("Safe Harbor", requirements)
        self.assertNotIn("qualified expert", requirements)
        self.assertFalse(summary["compliance_determined"])
        self.assertFalse(summary["release_allowed"])
        with self.assertRaises(ReviewRequired):
            result.release()


class CondominiumDetectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.analyzer = create_analyzer()

    def test_all_annotated_property_identifiers_are_covered_offline(self):
        with patch("socket.getaddrinfo") as lookup:
            result = evaluate(
                CASES, self.analyzer, corpus_name="handwritten-synthetic-condominium-v1",
                method="privacy_review",
            )
        lookup.assert_not_called()
        self.assertEqual(result["totals"]["annotations"], 69)
        self.assertEqual(result["totals"]["covered"], 69)
        self.assertEqual(result["totals"]["exposed_annotations"], 0)
        self.assertEqual(result["totals"]["content_controls_preserved"], 12)
        self.assertEqual(result["totals"]["rejected_inputs"], 0)
        self.assertEqual(result["misses"], [])
        output = json.dumps(result)
        self.assertNotIn("Arden Willow", output)
        self.assertNotIn("DEMO-ACCESS-22", output)

    def test_operational_phrases_are_not_property_identifiers(self):
        for text in (
            "Resident registration completed.", "Tower inspection scheduled.",
            "Gate PIN not provided.", "Storage locker checked.",
            "Invoice review completed.",
        ):
            with self.subTest(text=text):
                results = collect_results(text, self.analyzer)
                self.assertFalse(any(item.entity_type in {
                    "PROPERTY_IDENTIFIER", "RESIDENTIAL_UNIT", "PROPERTY_BUILDING", "PROPERTY_PERSON"
                } for item in results))

    def test_short_access_pin_and_recipient_surname_are_fully_removed(self):
        text = "Recipient: Sylvie Quill. Gate PIN: 0000."
        result = prepare_review(text, self.analyzer, method="privacy_review")
        self.assertNotIn("Sylvie", result.candidate_text)
        self.assertNotIn("Quill", result.candidate_text)
        self.assertNotIn("0000", result.candidate_text)
        with self.assertRaises(ReviewRequired):
            result.release()


if __name__ == "__main__":
    unittest.main()
