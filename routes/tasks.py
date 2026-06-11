from datetime import datetime, timezone

from bson import ObjectId
from flask import Blueprint, g, jsonify, request

from database.mongo import get_db
from middleware.jwt_auth import token_required
from models.task_model import build_task, serialize_task, validate_task_payload


tasks_bp = Blueprint("tasks", __name__, url_prefix="/api/tasks")


@tasks_bp.get("")
@token_required
def get_tasks():
    user_id = g.current_user["_id"]
    search = (request.args.get("search") or "").strip()
    status = request.args.get("status")
    priority = request.args.get("priority")

    query = {"userId": user_id}
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}},
        ]
    if status:
        query["status"] = status
    if priority:
        query["priority"] = priority

    tasks = get_db().tasks.find(query).sort("createdAt", -1)
    return jsonify({"tasks": [serialize_task(task) for task in tasks]}), 200


@tasks_bp.post("")
@token_required
def create_task():
    data = request.get_json(silent=True) or {}
    errors = validate_task_payload(data)
    if errors:
        return jsonify({"message": "Validation failed", "errors": errors}), 400

    task = build_task(data, g.current_user["_id"])
    result = get_db().tasks.insert_one(task)
    task["_id"] = result.inserted_id
    return jsonify({"message": "Task created", "task": serialize_task(task)}), 201


@tasks_bp.put("/<task_id>")
@token_required
def update_task(task_id):
    data = request.get_json(silent=True) or {}
    errors = validate_task_payload(data, partial=True)
    if errors:
        return jsonify({"message": "Validation failed", "errors": errors}), 400

    try:
        object_id = ObjectId(task_id)
    except Exception:
        return jsonify({"message": "Invalid task id"}), 400

    allowed = {"title", "description", "priority", "status", "dueDate"}
    update_data = {key: value for key, value in data.items() if key in allowed}
    if "title" in update_data:
        update_data["title"] = update_data["title"].strip()
    if "description" in update_data:
        update_data["description"] = update_data["description"].strip()
    update_data["updatedAt"] = datetime.now(timezone.utc).isoformat()

    result = get_db().tasks.update_one(
        {"_id": object_id, "userId": g.current_user["_id"]},
        {"$set": update_data},
    )
    if result.matched_count == 0:
        return jsonify({"message": "Task not found"}), 404

    task = get_db().tasks.find_one({"_id": object_id})
    return jsonify({"message": "Task updated", "task": serialize_task(task)}), 200


@tasks_bp.delete("/<task_id>")
@token_required
def delete_task(task_id):
    try:
        object_id = ObjectId(task_id)
    except Exception:
        return jsonify({"message": "Invalid task id"}), 400

    result = get_db().tasks.delete_one({"_id": object_id, "userId": g.current_user["_id"]})
    if result.deleted_count == 0:
        return jsonify({"message": "Task not found"}), 404

    return jsonify({"message": "Task deleted"}), 200
