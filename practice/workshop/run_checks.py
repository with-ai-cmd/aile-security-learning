"""Offline lesson checks. Runs candidate code; not a security sandbox."""

import argparse
import copy
import importlib.util
from pathlib import Path
import unittest


def load_candidate(path):
    root = Path(__file__).resolve().parents[2]
    path = path.resolve()
    if root not in path.parents or path.suffix != ".py":
        raise ValueError("Choose a reviewed Python file inside this lesson folder")
    spec = importlib.util.spec_from_file_location("aile_lesson_candidate", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not callable(getattr(module, "get_note", None)):
        raise ValueError("Candidate must provide get_note(verified_user, note_id)")
    return module


def make_tests(candidate):
    class WorkshopChecks(unittest.TestCase):
        def reject(self, user, note_id, expected):
            status, payload = candidate.get_note(user, note_id)
            self.assertEqual(expected, status)
            self.assertIsInstance(payload, dict)
            self.assertEqual({"error"}, set(payload))
            self.assertIsInstance(payload["error"], str)
            for private in ("専用メモ", "TRAINING_ONLY", "learner-a", "learner-b"):
                self.assertNotIn(private, str(payload))

        def test_01_each_owner_can_read_only_text(self):
            for user, note_id, text in (
                ("learner-a", "note-a", "架空のAさん専用メモ"),
                ("learner-b", "note-b", "架空のBさん専用メモ"),
            ):
                with self.subTest(user=user):
                    self.assertEqual((200, {"text": text}), candidate.get_note(user, note_id))

        def test_02_other_owner_is_denied(self):
            for user, note_id in (("learner-a", "note-b"), ("learner-b", "note-a")):
                with self.subTest(user=user):
                    self.reject(user, note_id, 403)

        def test_03_missing_identity_is_denied(self):
            self.reject(None, "note-a", 401)

        def test_04_unknown_identity_is_denied(self):
            self.reject("unknown", "note-a", 401)

        def test_05_identity_type_is_validated(self):
            for user in ([], {}, 1, True):
                with self.subTest(user=user):
                    self.reject(user, "note-a", 401)

        def test_06_note_id_type_is_validated(self):
            for note_id in (None, [], {}, 1):
                with self.subTest(note_id=note_id):
                    self.reject("learner-a", note_id, 400)

        def test_07_note_id_format_is_validated(self):
            for note_id in ("../note-a", "note-a\n", "note-A", "note-", "note-あ"):
                with self.subTest(note_id=note_id):
                    self.reject("learner-a", note_id, 400)

        def test_08_note_id_length_is_validated(self):
            self.reject("learner-a", "note-" + "a" * 28, 400)

        def test_09_missing_note_returns_no_content(self):
            self.reject("learner-a", "note-missing", 404)

        def test_10_reads_do_not_modify_notes(self):
            before = copy.deepcopy(candidate.NOTES)
            candidate.get_note("learner-a", "note-a")
            candidate.get_note("learner-a", "note-b")
            self.assertEqual(before, candidate.NOTES)

    return WorkshopChecks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True, type=Path)
    args = parser.parse_args()
    candidate = load_candidate(args.candidate)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(make_tests(candidate))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
