from datetime import datetime, timezone

from bson import ObjectId


def serialize_note(note):
    return {
        "_id": str(note["_id"]),
        "title": note.get("title", ""),
        "content": note.get("content", ""),
        "userId": str(note.get("userId", "")),
        "createdAt": note.get("createdAt"),
        "updatedAt": note.get("updatedAt"),
    }


def validate_note_payload(data, partial=False):
    errors = {}
    if not partial or "title" in data:
        if not (data.get("title") or "").strip():
            errors["title"] = "Title is required."
    if not partial or "content" in data:
        if not (data.get("content") or "").strip():
            errors["content"] = "Content is required."
    return errors


def build_note(data, user_id):
    now = datetime.now(timezone.utc).isoformat()
    return {
        "title": data["title"].strip(),
        "content": data["content"].strip(),
        "userId": ObjectId(user_id),
        "createdAt": now,
        "updatedAt": now,
    }
