"""Reference answer for the offline lesson; not production authentication."""

import re


NOTES = {
    "note-a": {"owner": "learner-a", "text": "架空のAさん専用メモ"},
    "note-b": {"owner": "learner-b", "text": "架空のBさん専用メモ"},
}
KNOWN_LEARNERS = frozenset({"learner-a", "learner-b"})


def get_note(verified_user, note_id):
    # Real applications derive this identity from a verified server-side session.
    if not isinstance(verified_user, str) or verified_user not in KNOWN_LEARNERS:
        return 401, {"error": "login_required"}
    if not isinstance(note_id, str) or len(note_id) > 32:
        return 400, {"error": "invalid_note_id"}
    if re.fullmatch(r"note-[a-z]+", note_id) is None:
        return 400, {"error": "invalid_note_id"}
    note = NOTES.get(note_id)
    if note is None:
        return 404, {"error": "not_found"}
    if note["owner"] != verified_user:
        return 403, {"error": "forbidden"}
    return 200, {"text": note["text"]}
