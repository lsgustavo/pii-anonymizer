import re
import unittest

from presidio_analyzer import RecognizerResult
from unittest.mock import patch

from main import Substitutions, synthetic_preview


class SubstitutionTests(unittest.TestCase):
    def setUp(self):
        self.substitutions = Substitutions()
        self.substitutions.generator.seed_instance(42)

    def test_repeated_names_keep_case_and_punctuation(self):
        first = self.substitutions.replace("PERSON", "Mr. Jones")
        second = self.substitutions.replace("PERSON", "MR. JONES")
        self.assertTrue(first.startswith("Mr. "))
        self.assertNotIn("Jones", first)
        self.assertEqual(first.upper(), second)

    def test_phone_formats_share_the_same_digits(self):
        first = self.substitutions.replace("PHONE_NUMBER", "212-555-5555")
        second = self.substitutions.replace("PHONE_NUMBER", "(212) 555-5555")
        self.assertRegex(first, r"^[2-9]\d{2}-[2-9]\d{2}-\d{4}$")
        self.assertRegex(second, r"^\([2-9]\d{2}\) [2-9]\d{2}-\d{4}$")
        self.assertEqual(re.sub(r"\D", "", first), re.sub(r"\D", "", second))
        self.assertNotEqual(first, "212-555-5555")

    def test_country_code_and_extension_keep_their_layout(self):
        result = self.substitutions.replace("PHONE_NUMBER", "+1 (212) 555-5555")
        self.assertRegex(result, r"^\+1 \([2-9]\d{2}\) [2-9]\d{2}-\d{4}$")
        result = self.substitutions.replace("PHONE_NUMBER", "212-555-5555 ext. 123")
        self.assertRegex(result, r"^\d{3}-\d{3}-\d{4} ext\. \d{3}$")

    def test_email_is_consistent_and_uses_an_example_domain(self):
        first = self.substitutions.replace("EMAIL_ADDRESS", "jones@example.com")
        self.assertEqual(first, self.substitutions.replace("EMAIL_ADDRESS", "jones@example.com"))
        self.assertRegex(first, r"^[^@\s]+@example\.(com|net|org)$")
        self.assertNotEqual(first, "jones@example.com")

    def test_email_keeps_local_part_layout(self):
        result = self.substitutions.replace("EMAIL_ADDRESS", "John.Smith12@example.com")
        self.assertRegex(result, r"^[A-Z][a-z]{3}\.[A-Z][a-z]{4}\d{2}@example\.(com|net|org)$")

    def test_name_keeps_word_boundaries_and_separators(self):
        source = "Dr. José O'Connor-Smith"
        result = self.substitutions.replace("PERSON", source)
        self.assertTrue(result.startswith("Dr. "))
        self.assertEqual(re.sub(r"[^\W\d_]+", "X", source), re.sub(r"[^\W\d_]+", "X", result))
        self.assertNotIn("José", result)
        self.assertNotIn("Connor", result)

    def test_original_value_is_never_reused(self):
        with patch.object(
            self.substitutions,
            "generate",
            side_effect=["John@example.com", "Jane@example.org"],
        ):
            self.assertEqual(
                self.substitutions.replace("EMAIL_ADDRESS", "John@example.com"),
                "Jane@example.org",
            )

    def test_distinct_inputs_receive_distinct_values(self):
        first = self.substitutions.replace("PERSON", "Jones")
        second = self.substitutions.replace("PERSON", "Smith")
        self.assertNotEqual(first, second)

    def test_mapping_is_scoped_to_one_instance(self):
        self.substitutions.replace("PERSON", "Jones")
        self.assertEqual(Substitutions().values, {})

    def test_unknown_entities_are_redacted(self):
        class Analyzer:
            def analyze(self, **kwargs):
                return [RecognizerResult("US_SSN", 5, 16, 1.0)]

        self.assertEqual(synthetic_preview("SSN: 000-00-0000", Analyzer()), "SSN: <REDACTED>")


class IntegrationTests(unittest.TestCase):
    def test_detection_and_substitution(self):
        text = (
            "His name is Mr. Jones and his phone number is 212-555-5555. "
            "Mr. Jones can also be reached at (212) 555-5555. "
            "His email is jones@example.com; write to jones@example.com."
        )
        with patch("socket.getaddrinfo") as lookup:
            result = synthetic_preview(text)
        lookup.assert_not_called()
        self.assertNotIn("Jones", result)
        self.assertNotIn("212-555-5555", result)
        self.assertNotIn("(212) 555-5555", result)
        self.assertNotIn("jones@example.com", result)
        names = re.findall(r"Mr\. ([A-Za-z]+)", result)
        self.assertEqual(len(names), 2)
        self.assertEqual(names[0], names[1])
        phones = re.findall(r"\d{3}-\d{3}-\d{4}|\(\d{3}\) \d{3}-\d{4}", result)
        self.assertEqual(len(phones), 2)
        self.assertEqual(re.sub(r"\D", "", phones[0]), re.sub(r"\D", "", phones[1]))
        emails = re.findall(r"[\w.+-]+@example\.(?:com|net|org)", result)
        self.assertEqual(len(emails), 2)
        self.assertEqual(emails[0], emails[1])


if __name__ == "__main__":
    unittest.main()
