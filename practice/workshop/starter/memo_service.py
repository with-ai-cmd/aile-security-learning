"""Intentionally incomplete offline training example. Never serve real data."""

NOTES = {
    "note-a": {"owner": "learner-a", "text": "架空のAさん専用メモ"},
    "note-b": {"owner": "learner-b", "text": "架空のBさん専用メモ"},
}
INTERNAL_SETTING = "TRAINING_ONLY_NOT_A_REAL_KEY"


def get_note(verified_user, note_id):
    if verified_user is None:
        return 401, {"error": "login_required"}
    note = NOTES.get(note_id)
    if note is None:
        return 404, {"error": "not_found"}
    return 200, {"text": note["text"], "internal_setting": INTERNAL_SETTING}
