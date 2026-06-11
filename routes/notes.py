from datetime import datetime, timezone

from bson import ObjectId
from flask import Blueprint, g, jsonify, request

from database.mongo import get_db
from middleware.jwt_auth import token_required
from models.note_model import build_note, serialize_note, validate_note_payload


notes_bp = Blueprint("notes", __name__, url_prefix="/api/notes")


@notes_bp.get("")
@token_required
def get_notes():
    search = (request.args.get("search") or "").strip()
    query = {"userId": g.current_user["_id"]}
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"content": {"$regex": search, "$options": "i"}},
        ]

    notes = get_db().notes.find(query).sort("createdAt", -1)
    return jsonify({"notes": [serialize_note(note) for note in notes]}), 200


@notes_bp.post("")
@token_required
def create_note():
    data = request.get_json(silent=True) or {}
    errors = validate_note_payload(data)
    if errors:
        return jsonify({"message": "Validation failed", "errors": errors}), 400

    note = build_note(data, g.current_user["_id"])
    result = get_db().notes.insert_one(note)
    note["_id"] = result.inserted_id
    return jsonify({"message": "Note created", "note": serialize_note(note)}), 201


@notes_bp.put("/<note_id>")
@token_required
def update_note(note_id):
    data = request.get_json(silent=True) or {}
    errors = validate_note_payload(data, partial=True)
    if errors:
        return jsonify({"message": "Validation failed", "errors": errors}), 400

    try:
        object_id = ObjectId(note_id)
    except Exception:
        return jsonify({"message": "Invalid note id"}), 400

    allowed = {"title", "content"}
    update_data = {key: value.strip() for key, value in data.items() if key in allowed}
    update_data["updatedAt"] = datetime.now(timezone.utc).isoformat()

    result = get_db().notes.update_one(
        {"_id": object_id, "userId": g.current_user["_id"]},
        {"$set": update_data},
    )
    if result.matched_count == 0:
        return jsonify({"message": "Note not found"}), 404

    note = get_db().notes.find_one({"_id": object_id})
    return jsonify({"message": "Note updated", "note": serialize_note(note)}), 200


@notes_bp.delete("/<note_id>")
@token_required
def delete_note(note_id):
    try:
        object_id = ObjectId(note_id)
    except Exception:
        return jsonify({"message": "Invalid note id"}), 400

    result = get_db().notes.delete_one({"_id": object_id, "userId": g.current_user["_id"]})
    if result.deleted_count == 0:
        return jsonify({"message": "Note not found"}), 404

    return jsonify({"message": "Note deleted"}), 200
