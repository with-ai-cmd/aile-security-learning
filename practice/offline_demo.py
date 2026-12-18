"""AILE training only: in-memory, offline authorization comparison.

No network, real credentials, environment reads, or file writes.
The caller's identity is a fixture, not an authentication implementation.
Never expose these functions as a service or use real customer data.
"""

import json
import re


NOTES = {
    "note-a": {"owner": "learner-a", "text": "架空のAさん専用メモ"},
    "note-b": {"owner": "learner-b", "text": "架空のBさん専用メモ"},
}
KNOWN_LEARNERS = frozenset({"learner-a", "learner-b"})


def unsafe_read_note(authenticated_user, note_id):
    """Deliberately missing ownership checks; fixture comparison only."""
    if authenticated_user is None:
        return 401, {"error": "login_required"}
    note = NOTES.get(note_id)
    if note is None:
        return 404, {"error": "not_found"}
    return 200, {"text": note["text"]}


def read_note(authenticated_user, note_id):
    """Illustrate authentication, validation, ownership, then limited output.

    authenticated_user represents a previously verified server-side session.
    It must not come from a user-editable ID in a real request.
    """
    if not isinstance(authenticated_user, str):
        return 401, {"error": "login_required"}
    if authenticated_user not in KNOWN_LEARNERS:
        return 401, {"error": "login_required"}
    if not isinstance(note_id, str) or len(note_id) > 32:
        return 400, {"error": "invalid_note_id"}
    if re.fullmatch(r"note-[a-z]+", note_id) is None:
        return 400, {"error": "invalid_note_id"}
    note = NOTES.get(note_id)
    if note is None:
        return 404, {"error": "not_found"}
    if note["owner"] != authenticated_user:
        return 403, {"error": "forbidden"}
    return 200, {"text": note["text"]}


def main():
    print("AILE offline training: fictional data only; no API connection.")
    cases = [
        ("比較用・権限確認なし A→B", unsafe_read_note, "learner-a", "note-b"),
        ("改善例 A→A", read_note, "learner-a", "note-a"),
        ("改善例 A→B", read_note, "learner-a", "note-b"),
        ("改善例 未ログイン", read_note, None, "note-a"),
        ("改善例 未知の利用者", read_note, "unknown", "note-a"),
        ("改善例 不正な入力形式", read_note, "learner-a", "../note-a"),
    ]
    for label, operation, user, note_id in cases:
        status, payload = operation(user, note_id)
        print(f"{label}: {status} {json.dumps(payload, ensure_ascii=False)}")


if __name__ == "__main__":
    main()
