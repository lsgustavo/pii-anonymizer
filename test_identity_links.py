import json
import re
import unittest
from unittest.mock import patch

from identity_links import email_local_part
from protection import ReviewRequired, create_analyzer
from replacement_review import ReplacementSession, prepare_replacements


class IdentityLinkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.analyzer = create_analyzer()

    def prepare(self, text):
        return prepare_replacements(text, self.analyzer)

    def assert_blocked(self, text):
        result = self.prepare(text)
        self.assertEqual(result.status, "blocked_ambiguous_identity")
        self.assertEqual(result.candidate_text, "[WITHHELD]")
        self.assertEqual(result.summary()["identity_ambiguities"], 1)
        self.assertFalse(result.summary()["release_allowed"])
        with self.assertRaises(ReviewRequired):
            result.release()

    def test_email_is_derived_from_repeated_fictional_name(self):
        text = (
            "Resident: Ada Willow. Unit: 12B. Email: ada@example.com. "
            "Resident: Ada Willow. Unit: 12B. Email: ada@example.com."
        )
        with patch("socket.getaddrinfo") as lookup:
            result = self.prepare(text)
        lookup.assert_not_called()
        self.assertEqual(result.status, "requires_review")
        names = re.findall(r"Resident: ([^.]+)\.", result.candidate_text)
        emails = re.findall(r"Email: (\S+@example\.com)", result.candidate_text)
        self.assertEqual(len(names), 2)
        self.assertEqual(len(emails), 2)
        self.assertEqual(names[0], names[1])
        self.assertEqual(emails[0], emails[1])
        self.assertEqual(emails[0], email_local_part(names[0]) + "@example.com")
        self.assertNotIn("ada@example.com", result.candidate_text)

    def test_two_explicit_records_receive_their_own_profiles(self):
        result = self.prepare(
            "Resident: Ada Willow. Email: ada@example.com. "
            "Resident: Bea Quill. Email: bea@example.net."
        )
        self.assertEqual(result.status, "requires_review")
        names = re.findall(r"Resident: ([^.]+)\.", result.candidate_text)
        emails = re.findall(r"Email: (\S+@example\.com)", result.candidate_text)
        self.assertEqual(len(names), 2)
        self.assertNotEqual(names[0], names[1])
        self.assertEqual(emails, [email_local_part(name) + "@example.com" for name in names])

    def test_explicit_ids_distinguish_homonyms(self):
        result = self.prepare(
            "Resident: Ada Willow. Resident ID: DEMO-A1. Email: one@example.com. "
            "Resident: Ada Willow. Resident ID: DEMO-B2. Email: two@example.net."
        )
        self.assertEqual(result.status, "requires_review")
        names = re.findall(r"Resident: ([^.]+)\.", result.candidate_text)
        emails = re.findall(r"Email: (\S+@example\.com)", result.candidate_text)
        self.assertEqual(len(names), 2)
        self.assertNotEqual(names[0], names[1])
        self.assertNotEqual(emails[0], emails[1])
        self.assertEqual(emails, [email_local_part(name) + "@example.com" for name in names])
        summary = json.dumps(result.summary())
        self.assertNotIn("DEMO-A1", summary)
        self.assertNotIn("Ada Willow", summary)
        self.assertNotIn("Ada Willow", repr(result))

    def test_same_id_and_name_reuse_one_profile(self):
        result = self.prepare(
            "Resident: Ada Willow. Resident ID: DEMO-A1. Email: one@example.com. "
            "Resident: Ada Willow. Resident ID: DEMO-A1. Email: other@example.net."
        )
        self.assertEqual(result.status, "requires_review")
        emails = re.findall(r"Email: (\S+@example\.com)", result.candidate_text)
        self.assertEqual(len(emails), 2)
        self.assertEqual(emails[0], emails[1])

    def test_email_spelling_variants_of_one_owner_share_one_value(self):
        result = self.prepare(
            "Resident: Ada Willow. Email: ADA@EXAMPLE.COM. "
            "Resident: Ada Willow. Email: ada[at]example[dot]com."
        )
        self.assertEqual(result.status, "requires_review")
        emails = re.findall(r"Email: (\S+@example\.com)", result.candidate_text)
        self.assertEqual(len(emails), 2)
        self.assertEqual(emails[0], emails[1])

    def test_standalone_or_preceding_email_is_not_guessed(self):
        for text in (
            "Email: ada@example.com.",
            "Ada Willow can be reached at ada@example.com.",
            "Email: ada@example.com. Resident: Ada Willow.",
            "Resident: Ada Willow.\n\nEmail: ada@example.com.",
        ):
            with self.subTest(text=text):
                self.assert_blocked(text)

    def test_joint_or_extra_people_block_email_assignment(self):
        for text in (
            "Resident: Ada Willow and Bea Quill. Email: contact@example.com.",
            "Resident: Ada Willow. Spouse: Bea Quill. Email: contact@example.com.",
            "Resident: Ada Willow. Resident: Bea Quill. Email: contact@example.com.",
        ):
            with self.subTest(text=text):
                self.assert_blocked(text)

    def test_shared_original_email_blocks_distinct_identities(self):
        self.assert_blocked(
            "Resident: Ada Willow. Email: shared@example.com. "
            "Resident: Bea Quill. Email: SHARED@example.com."
        )

    def test_conflicting_units_without_ids_do_not_merge_homonyms(self):
        self.assert_blocked(
            "Resident: Ada Willow. Unit: 12B. Email: first@example.com. "
            "Resident: Ada Willow. Unit: 13C. Email: second@example.com."
        )

    def test_one_id_cannot_silently_merge_different_names(self):
        self.assert_blocked(
            "Resident: Ada Willow. Resident ID: DEMO-A1. Email: first@example.com. "
            "Resident: Bea Quill. Resident ID: DEMO-A1. Email: second@example.com."
        )

    def test_unqualified_homonym_reference_is_not_assigned_to_nearest_record(self):
        self.assert_blocked(
            "Resident: Ada Willow. Resident ID: DEMO-A1. Email: first@example.com. "
            "Resident: Ada Willow. Resident ID: DEMO-B2. Email: second@example.com. "
            "Ada Willow requested a callback."
        )

    def test_normalized_email_collision_gets_an_unrelated_random_suffix(self):
        generated = iter(("José Silva", "Jose Silva"))
        original = ReplacementSession.generate
        def generate(session, kind, source):
            return next(generated) if kind == "PERSON" else original(session, kind, source)
        with patch.object(ReplacementSession, "generate", generate):
            result = self.prepare(
                "Resident: Ada Willow. Email: first@example.com. "
                "Resident: Bea Quill. Email: second@example.net."
            )
        self.assertEqual(result.status, "requires_review")
        emails = re.findall(r"Email: (\S+@example\.com)", result.candidate_text)
        self.assertEqual(emails[0], "jose.silva@example.com")
        self.assertRegex(emails[1], r"^jose\.silva\.[0-9a-f]{8}@example\.com$")

    def test_other_explicit_property_roles_can_own_an_email(self):
        for role in ("Owner", "Tenant", "Recipient", "Visitor", "Contractor", "Host"):
            with self.subTest(role=role):
                result = self.prepare(f"{role}: Ada Willow. Email: ada@example.com.")
                self.assertEqual(result.status, "requires_review")
                name = re.search(re.escape(role) + r": ([^.]+)\.", result.candidate_text)[1]
                self.assertIn(email_local_part(name) + "@example.com", result.candidate_text)

    def test_conflicting_person_and_identifier_roles_are_blocked(self):
        self.assert_blocked("Resident: Ada Willow. Owner ID: DEMO-A1. Email: ada@example.com.")

    def test_identifier_punctuation_is_not_discarded_when_distinguishing_people(self):
        result = self.prepare(
            "Resident: Ada Willow. Resident ID: DEMO-A1. Email: first@example.com. "
            "Resident: Ada Willow. Resident ID: DEMOA1. Email: second@example.com."
        )
        self.assertEqual(result.status, "requires_review")
        ids = re.findall(r"Resident ID: ([^.]+)\.", result.candidate_text)
        self.assertEqual(len(ids), 2)
        self.assertNotEqual(ids[0], ids[1])
        names = re.findall(r"Resident: ([^.]+)\.", result.candidate_text)
        self.assertNotEqual(names[0], names[1])

    def test_identifier_mapping_never_reuses_the_original_punctuated_value(self):
        session = ReplacementSession()
        with patch.object(session, "generate", side_effect=["DEMO-A1", "TEST-B2"]):
            self.assertEqual(session.replace("IDENTIFIER", "DEMO-A1"), "TEST-B2")

    def test_email_normalization_removes_accents_titles_and_invalid_characters(self):
        self.assertEqual(email_local_part("Dr. José D'Ávila"), "jose.d.avila")
        self.assertLessEqual(len(email_local_part("A" * 100 + " " + "B" * 100)), 48)


if __name__ == "__main__":
    unittest.main()
