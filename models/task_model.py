from datetime import datetime, timezone

from bson import ObjectId


VALID_PRIORITIES = {"High", "Medium", "Low"}
VALID_STATUSES = {"Pending", "In progress", "Completed"}


def serialize_task(task):
    return {
        "_id": str(task["_id"]),
        "title": task.get("title", ""),
        "description": task.get("description", ""),
        "priority": task.get("priority", "Medium"),
        "status": task.get("status", "Pending"),
        "dueDate": task.get("dueDate", ""),
        "userId": str(task.get("userId", "")),
        "createdAt": task.get("createdAt"),
        "updatedAt": task.get("updatedAt"),
    }


def validate_task_payload(data, partial=False):
    errors = {}

    if not partial or "title" in data:
        if not (data.get("title") or "").strip():
            errors["title"] = "Title is required."
    if not partial or "description" in data:
        if not (data.get("description") or "").strip():
            errors["description"] = "Description is required."

    priority = data.get("priority", "Medium")
    status = data.get("status", "Pending")
    if priority not in VALID_PRIORITIES:
        errors["priority"] = "Priority must be High, Medium, or Low."
    if status not in VALID_STATUSES:
        errors["status"] = "Status must be Pending, In progress, or Completed."

    return errors


def build_task(data, user_id):
    now = datetime.now(timezone.utc).isoformat()
    return {
        "title": data["title"].strip(),
        "description": data["description"].strip(),
        "priority": data.get("priority", "Medium"),
        "status": data.get("status", "Pending"),
        "dueDate": data.get("dueDate", ""),
        "userId": ObjectId(user_id),
        "createdAt": now,
        "updatedAt": now,
    }
