import io
import json
import logging
import unittest
from unittest.mock import patch

from presidio_analyzer import RecognizerResult

from protection import (
    BUILTIN_RECOGNIZERS, MAX_TEXT_LENGTH, OfflineSpacyNlpEngine, ProtectionError,
    ReviewRequired, collect_results, create_analyzer, normalize_text,
    prepare_review, redact_results,
)


class StubAnalyzer:
    log_decision_process = False

    def __init__(self, results=()):
        self.results = results
        self.calls = 0

    def analyze(self, **kwargs):
        self.calls += 1
        return self.results if self.calls == 1 else []

    def get_supported_entities(self, **kwargs):
        return ["PERSON", "PHONE_NUMBER"]


class PolicyTests(unittest.TestCase):
    def test_overlapping_detections_are_removed_in_full(self):
        text = "ABCDEFGHIJ"
        spans = [RecognizerResult("PERSON", 0, 6, 0.9), RecognizerResult("OTHER", 4, 10, 0.1)]
        self.assertEqual(redact_results(text, spans), "[REDACTED]")

    def test_safe_harbor_review_never_releases_automatically(self):
        result = prepare_review("Routine follow-up.", StubAnalyzer())
        self.assertEqual(result.status, "requires_review")
        self.assertFalse(result.summary()["release_allowed"])
        with self.assertRaises(ReviewRequired):
            result.release()

    def test_expert_method_requires_documented_human_analysis(self):
        result = prepare_review("Routine follow-up.", StubAnalyzer(), method="expert_determination")
        self.assertIn("qualified expert", " ".join(result.summary()["requirements"]))
        self.assertEqual(result.status, "requires_review")
        with self.assertRaises(ReviewRequired):
            result.release()

    def test_summary_and_repr_do_not_expose_candidate_text(self):
        result = prepare_review("SYNTHETIC_PRIVATE_NARRATIVE", StubAnalyzer())
        self.assertNotIn("SYNTHETIC_PRIVATE_NARRATIVE", json.dumps(result.summary()))
        self.assertNotIn("SYNTHETIC_PRIVATE_NARRATIVE", repr(result))

    def test_detector_failures_do_not_return_text_or_sensitive_errors(self):
        analyzer = StubAnalyzer()
        analyzer.analyze = lambda **kwargs: (_ for _ in ()).throw(ValueError("SYNTHETIC_PRIVATE_VALUE"))
        with self.assertRaises(ProtectionError) as caught:
            prepare_review("SYNTHETIC_PRIVATE_VALUE", analyzer)
        self.assertNotIn("SYNTHETIC_PRIVATE_VALUE", str(caught.exception))
        self.assertIsNone(caught.exception.__context__)

    def test_detector_warnings_block_processing_without_logging_payloads(self):
        analyzer = StubAnalyzer()
        logger = logging.getLogger("presidio-analyzer")
        output = io.StringIO()
        handler = logging.StreamHandler(output)
        logger.addHandler(handler)
        def warn(**kwargs):
            logger.warning("SYNTHETIC_PRIVATE_WARNING")
            return []
        analyzer.analyze = warn
        try:
            with self.assertRaises(ProtectionError):
                prepare_review("Routine follow-up.", analyzer)
        finally:
            logger.removeHandler(handler)
        self.assertEqual(output.getvalue(), "")

    def test_residual_identifiers_withhold_the_candidate(self):
        analyzer = StubAnalyzer()
        analyzer.analyze = lambda **kwargs: [RecognizerResult("PERSON", 0, 4, 0.8)]
        result = prepare_review("John visits.", analyzer)
        self.assertEqual(result.status, "blocked_residual_identifiers")
        self.assertEqual(result.candidate_text, "[WITHHELD]")

    def test_invalid_detector_offsets_fail_closed(self):
        analyzer = StubAnalyzer([RecognizerResult("PERSON", -1, 10, 0.8)])
        with self.assertRaises(ProtectionError):
            prepare_review("John", analyzer)

    def test_decision_tracing_is_rejected(self):
        analyzer = StubAnalyzer()
        analyzer.log_decision_process = True
        with self.assertRaises(ProtectionError):
            prepare_review("John", analyzer)

    def test_invalid_inputs_are_rejected(self):
        for value in (None, b"text", {}, "", " ", "A" * (MAX_TEXT_LENGTH + 1)):
            with self.subTest(kind=type(value).__name__), self.assertRaises(ProtectionError):
                prepare_review(value, StubAnalyzer())

    def test_unsupported_methods_are_rejected(self):
        with self.assertRaises(ProtectionError):
            prepare_review("Routine follow-up.", StubAnalyzer(), method="certified")

    def test_invisible_and_bidi_characters_are_rejected(self):
        for value in ("Jo\u200bnes", "Jo\u202enes", "Jo\x00nes", "Jo\ud800nes"):
            with self.assertRaises(ProtectionError):
                normalize_text(value)

    def test_fullwidth_digits_are_normalized_before_redaction(self):
        result = prepare_review("SSN: ０００-００-００００", StubAnalyzer())
        self.assertNotIn("000", result.candidate_text)
        self.assertIn("[REDACTED]", result.candidate_text)

    def test_age_over_89_is_generalized(self):
        for text in ("Age: 95", "95-year-old", "aged 100", "ninety-two years old"):
            with self.subTest(text=text):
                result = prepare_review(text, StubAnalyzer())
                self.assertEqual(result.candidate_text, "[AGE_90_PLUS]")
        result = prepare_review("Age: 89", StubAnalyzer())
        self.assertEqual(result.candidate_text, "Age: 89")

    def test_dates_years_and_zip_codes_are_removed_conservatively(self):
        result = prepare_review("DOB: 03/14/1930. ZIP: 02139-1234.", StubAnalyzer())
        for value in ("03/14/1930", "1930", "02139", "1234"):
            self.assertNotIn(value, result.candidate_text)

    def test_street_addresses_and_labeled_internal_ids_are_removed(self):
        text = "Address: 123 Example Street Apt 4. MRN: DEMO-123. VIN: DEMO0000000000001."
        result = prepare_review(text, StubAnalyzer())
        for value in ("123 Example Street", "DEMO-123", "DEMO0000000000001"):
            self.assertNotIn(value, result.candidate_text)

    def test_missing_model_never_triggers_a_download(self):
        with patch("protection.spacy.util.is_package", return_value=False), patch("spacy.cli.download") as download:
            with self.assertRaises(ProtectionError):
                create_analyzer()
            with self.assertRaises(ProtectionError):
                OfflineSpacyNlpEngine._download_spacy_model_if_needed("en_core_web_lg")
        download.assert_not_called()


class DetectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.analyzer = create_analyzer()

    def test_us_recognizers_disabled_by_default_are_explicitly_enabled(self):
        loaded = {type(item).__name__ for item in self.analyzer.registry.recognizers}
        self.assertTrue(set(BUILTIN_RECOGNIZERS).issubset(loaded))
        entities = set(self.analyzer.get_supported_entities(language="en"))
        self.assertTrue({
            "PERSON", "LOCATION", "DATE_TIME", "PHONE_NUMBER", "EMAIL_ADDRESS",
            "US_SSN", "US_DRIVER_LICENSE", "US_PASSPORT", "US_ITIN",
            "US_BANK_NUMBER", "US_MBI", "US_NPI", "ABA_ROUTING_NUMBER",
            "US_HEALTH_INSURANCE_MEMBER_ID", "US_CLAIM_NUMBER",
            "US_PRESCRIPTION_NUMBER", "US_PRIOR_AUTHORIZATION_NUMBER",
            "US_PROVIDER_TAX_ID", "US_REFERRAL_NUMBER",
        }.issubset(entities))

    def test_builtin_detection_on_synthetic_examples(self):
        examples = (
            ("Contact Mr. Jones.", "PERSON"),
            ("Email: jones@example.com", "EMAIL_ADDRESS"),
            ("Phone: 202-555-0147", "PHONE_NUMBER"),
            ("Test credit card: 4111111111111111", "CREDIT_CARD"),
            ("IP: 192.0.2.10", "IP_ADDRESS"),
            ("URL: https://example.com/demo", "URL"),
            ("Date of birth: March 14, 1930", "DATE_TIME"),
            ("Medicare beneficiary identifier: 1EG4-TE5-MK73", "US_MBI"),
            ("Insurance member: DEMO123456789", "US_HEALTH_INSURANCE_MEMBER_ID"),
            ("Claim number: CLM123456789", "US_CLAIM_NUMBER"),
            ("UUID: 123e4567-e89b-42d3-a456-426614174000", "UUID"),
        )
        with patch("socket.getaddrinfo") as lookup:
            for text, entity in examples:
                with self.subTest(entity=entity):
                    results = collect_results(text, self.analyzer)
                    self.assertIn(entity, {item.entity_type for item in results})
                    candidate = prepare_review(text, self.analyzer)
                    self.assertNotEqual(candidate.candidate_text, text)
                    self.assertFalse(candidate.summary()["release_allowed"])
        lookup.assert_not_called()

    def test_combined_clinical_fixture_retains_no_listed_identifier(self):
        text = (
            "Patient Mr. Jones, age 95, DOB 03/14/1930, lives at 123 Example Street, "
            "Boston MA 02139. SSN: 000-00-0000. MRN: DEMO-123. "
            "Phone: 202-555-0147; email: jones@example.com. "
            "Medicare: 1EG4-TE5-MK73. Follow-up in March 2026."
        )
        result = prepare_review(text, self.analyzer)
        self.assertEqual(result.status, "requires_review")
        for value in ("Jones", "1930", "123 Example Street", "Boston", "02139", "000-00-0000", "DEMO-123", "202-555-0147", "jones@example.com", "1EG4-TE5-MK73", "March 2026"):
            self.assertNotIn(value, result.candidate_text)
        self.assertFalse(result.summary()["release_allowed"])


if __name__ == "__main__":
    unittest.main()
