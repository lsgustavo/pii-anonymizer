import json
import unittest
from unittest.mock import patch

from presidio_analyzer import RecognizerResult

from clinical_corpus import CASES, EXPECTED_REJECTIONS, case
from evaluate_corpus import evaluate
from protection import collect_results, create_analyzer
from test_protection import StubAnalyzer


class CorpusIntegrityTests(unittest.TestCase):
    def test_unique_cases_and_fixed_development_holdout_split(self):
        self.assertEqual(len(CASES), 24)
        self.assertEqual(len({item.case_id for item in CASES}), 24)
        self.assertEqual(sum(item.split == "development" for item in CASES), 16)
        self.assertEqual(sum(item.split == "holdout" for item in CASES), 8)
        self.assertTrue(EXPECTED_REJECTIONS <= {item.case_id for item in CASES})

    def test_gold_annotations_have_valid_nonoverlapping_offsets(self):
        for item in CASES:
            with self.subTest(case_id=item.case_id):
                self.assertTrue(item.text.startswith("FICTIONAL TRAINING RECORD"))
                self.assertNotIn("[[", item.text)
                self.assertTrue(item.annotations)
                self.assertTrue(item.controls)
                previous_end = 0
                for annotation in sorted(item.annotations + item.controls, key=lambda span: span.start):
                    self.assertTrue(previous_end <= annotation.start < annotation.end <= len(item.text))
                    self.assertTrue(any(char.isalnum() for char in item.text[annotation.start:annotation.end]))
                    previous_end = annotation.end

    def test_markup_offsets_are_independent_of_the_detector(self):
        item = case("parser-check", "development", "Name [[NAME|Ada Example]]; [[KEEP|stable]].")
        self.assertEqual(item.text, "Name Ada Example; stable.")
        annotation = item.annotations[0]
        self.assertEqual(item.text[annotation.start:annotation.end], "Ada Example")

    def test_partial_detection_does_not_count_as_full_recall(self):
        item = case("metric-check", "development", "Name [[NAME|ABCD]]; [[KEEP|stable]].")
        analyzer = StubAnalyzer([RecognizerResult("PERSON", 5, 7, 0.8)])
        result = evaluate([item], analyzer)
        self.assertEqual(result["full_span_recall"], 0)
        self.assertEqual(result["totals"]["partial"], 1)
        self.assertEqual(result["totals"]["covered"], 0)
        self.assertEqual(result["totals"]["exposed_annotations"], 1)

    def test_rejected_inputs_are_excluded_not_counted_as_detected(self):
        item = case("rejected-check", "development", "Patient [[NAME|Ada\u200b Example]].")
        result = evaluate([item], StubAnalyzer())
        self.assertIsNone(result["full_span_recall"])
        self.assertEqual(result["totals"]["annotations"], 0)
        self.assertEqual(result["totals"]["excluded_annotations"], 1)
        self.assertEqual(result["totals"]["unexpected_rejections"], 1)

    def test_blocked_candidates_do_not_hide_detector_misses(self):
        item = case("blocked-check", "development", "Name [[NAME|ABCD]]; stable.")
        analyzer = StubAnalyzer()
        with patch("evaluate_corpus.prepare_review") as prepare:
            prepare.return_value.status = "blocked_residual_identifiers"
            result = evaluate([item], analyzer)
        self.assertEqual(result["totals"]["missed"], 1)
        self.assertEqual(result["totals"]["exposed_annotations"], 0)
        self.assertEqual(result["full_span_recall"], 0)


class ClinicalDetectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.analyzer = create_analyzer()

    def test_entire_annotated_corpus_is_covered_or_expectedly_rejected(self):
        with patch("socket.getaddrinfo") as lookup:
            result = evaluate(CASES, self.analyzer)
        lookup.assert_not_called()
        self.assertEqual(result["totals"]["annotations"], 133)
        self.assertEqual(result["totals"]["covered"], 133)
        self.assertEqual(result["totals"]["exposed_annotations"], 0)
        self.assertEqual(result["totals"]["rejected_inputs"], 1)
        self.assertEqual(result["totals"]["excluded_annotations"], 4)
        self.assertEqual(result["totals"]["unexpected_rejections"], 0)
        self.assertEqual(result["totals"]["unexpected_acceptances"], 0)
        self.assertEqual(result["totals"]["clinical_controls_preserved"], 23)
        self.assertEqual(result["misses"], [])
        output = json.dumps(result)
        self.assertNotIn("Elena Marlowe", output)
        self.assertNotIn("jones@example.com", output)

    def test_plain_clinical_statements_are_not_mistaken_for_identifiers(self):
        statements = (
            "The only symptom in the morning is mild nausea.",
            "Insurance reviewed and medication list reconciled.",
            "Patient education provided; lungs clear at rest.",
        )
        for text in statements:
            with self.subTest(text=text):
                self.assertEqual(collect_results(text, self.analyzer), [])


if __name__ == "__main__":
    unittest.main()
