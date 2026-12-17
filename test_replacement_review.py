import json
import re
import unittest
from unittest.mock import patch

from presidio_analyzer import RecognizerResult

from protection import ProtectionError, ReviewRequired, create_analyzer
from replacement_review import ReplacementSession, prepare_replacements
from test_protection import StubAnalyzer


class ReplacementReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.analyzer = create_analyzer()

    def test_condominium_replacements_keep_repetitions_and_operational_context(self):
        text = (
            "Resident: Ada Willow. Unit: 12B. Phone: 202-555-0147. "
            "Email: ada.willow@example.com. Gate PIN: 0000. "
            "Resident: Ada Willow. Unit: 12B. Hallway lighting restored."
        )
        with patch("socket.getaddrinfo") as lookup:
            result = prepare_replacements(text, self.analyzer)
        lookup.assert_not_called()
        self.assertEqual(result.status, "requires_review")
        for value in ("Ada Willow", "12B", "202-555-0147", "ada.willow@example.com", "0000"):
            self.assertNotIn(value, result.candidate_text)
        names = re.findall(r"Resident: ([^.]+)\.", result.candidate_text)
        units = re.findall(r"Unit: ([^.]+)\.", result.candidate_text)
        self.assertEqual(len(names), 2)
        self.assertEqual(names[0], names[1])
        self.assertEqual(len(units), 2)
        self.assertEqual(units[0], units[1])
        self.assertIn("Hallway lighting restored.", result.candidate_text)
        self.assertRegex(result.candidate_text, r"Phone: 202-555-01\d{2}\.")
        self.assertRegex(result.candidate_text, r"Gate PIN: \d{4}\.")
        self.assertNotIn("[REDACTED]", result.candidate_text)
        self.assertNotIn("ada.willow", json.dumps(result.summary()))
        self.assertFalse(result.summary()["release_allowed"])
        self.assertFalse(result.summary()["full_residual_scan_performed"])
        self.assertFalse(result.summary()["independent_privacy_validation_completed"])
        with self.assertRaises(ReviewRequired):
            result.release()

    def test_phone_punctuation_and_country_code_share_one_substitute(self):
        session = ReplacementSession()
        values = [session.replace("PHONE_NUMBER", value) for value in (
            "202-555-0147", "(202) 555-0147", "+1 (202) 555-0147",
        )]
        digits = [re.sub(r"\D", "", value) for value in values]
        self.assertEqual(digits[0], digits[1])
        self.assertEqual("1" + digits[0], digits[2])
        self.assertRegex(values[2], r"^\+1 \(202\) 555-01\d{2}$")

    def test_unsupported_entity_is_removed_instead_of_copied(self):
        text = "Code: ABCDEFGH."
        analyzer = StubAnalyzer([RecognizerResult("UNKNOWN", 6, 14, 1.0)])
        result = prepare_replacements(text, analyzer)
        self.assertEqual(result.candidate_text, "Code: [REDACTED].")
        self.assertEqual(result.summary()["replacement_counts"]["FALLBACK_REDACTION"], 1)

    def test_overlapping_unsupported_span_cannot_leave_a_fragment(self):
        analyzer = StubAnalyzer([
            RecognizerResult("PERSON", 0, 6, 1.0), RecognizerResult("UNKNOWN", 4, 10, 0.8),
        ])
        result = prepare_replacements("ABCDEFGHIJ", analyzer)
        self.assertEqual(result.candidate_text, "[REDACTED]")

    def test_known_value_repeated_outside_detected_span_withholds_candidate(self):
        text = "Ada Willow; Ada Willow"
        analyzer = StubAnalyzer([RecognizerResult("PERSON", 0, 10, 1.0)])
        result = prepare_replacements(text, analyzer)
        self.assertEqual(result.status, "blocked_known_source_values")
        self.assertEqual(result.candidate_text, "[WITHHELD]")
        self.assertEqual(result.known_source_matches, 1)

    def test_unsupported_phone_layout_fails_without_returning_source(self):
        source = "000123"
        analyzer = StubAnalyzer([RecognizerResult("PHONE_NUMBER", 0, len(source), 1.0)])
        with self.assertRaises(ProtectionError) as caught:
            prepare_replacements(source, analyzer)
        self.assertNotIn(source, str(caught.exception))
        self.assertIsNone(caught.exception.__context__)

    def test_mapping_is_not_shared_between_documents(self):
        session = ReplacementSession()
        session.replace("PERSON", "Ada Willow")
        other = ReplacementSession()
        self.assertEqual(other.values, {})
        self.assertEqual(other.originals, set())

    def test_summaries_and_repr_do_not_contain_candidate_or_source_values(self):
        result = prepare_replacements("UNRECOGNIZED_SYNTHETIC_PRIVATE_NOTE", StubAnalyzer())
        self.assertNotIn("UNRECOGNIZED_SYNTHETIC_PRIVATE_NOTE", repr(result))
        self.assertNotIn("UNRECOGNIZED_SYNTHETIC_PRIVATE_NOTE", json.dumps(result.summary()))
        self.assertEqual(result.status, "requires_review")


if __name__ == "__main__":
    unittest.main()
