"""Check the lesson's allow/deny examples with fictional data only."""

import unittest

from offline_demo import read_note, unsafe_read_note


class LessonAuthorizationTests(unittest.TestCase):
    def assert_rejected_without_content(self, user, note_id, expected_status):
        status, payload = read_note(user, note_id)
        self.assertEqual(expected_status, status)
        self.assertNotIn("text", payload)
        self.assertNotIn("owner", payload)
        self.assertNotIn("専用メモ", str(payload))

    def test_each_learner_can_read_only_their_own_note(self):
        for user, note_id, expected in [
            ("learner-a", "note-a", "架空のAさん専用メモ"),
            ("learner-b", "note-b", "架空のBさん専用メモ"),
        ]:
            with self.subTest(user=user):
                self.assertEqual((200, {"text": expected}), read_note(user, note_id))

    def test_other_owners_note_is_rejected_in_both_directions(self):
        for user, note_id in [("learner-a", "note-b"), ("learner-b", "note-a")]:
            with self.subTest(user=user):
                self.assert_rejected_without_content(user, note_id, 403)

    def test_missing_identity_is_rejected(self):
        self.assert_rejected_without_content(None, "note-a", 401)

    def test_unknown_identity_is_rejected(self):
        self.assert_rejected_without_content("unknown", "note-a", 401)

    def test_invalid_identity_type_is_rejected(self):
        self.assert_rejected_without_content({"user": "learner-a"}, "note-a", 401)

    def test_invalid_ids_are_rejected_without_crashing_or_content(self):
        for note_id in [None, [], 1, "../note-a", "note-a\n", "note-" + "a" * 100]:
            with self.subTest(note_id=note_id):
                self.assert_rejected_without_content("learner-a", note_id, 400)

    def test_missing_note_has_no_content(self):
        self.assert_rejected_without_content("learner-a", "note-missing", 404)

    def test_comparison_really_demonstrates_missing_authorization(self):
        self.assertEqual(
            (200, {"text": "架空のBさん専用メモ"}),
            unsafe_read_note("learner-a", "note-b"),
        )
        self.assert_rejected_without_content("learner-a", "note-b", 403)


if __name__ == "__main__":
    unittest.main(verbosity=2)
