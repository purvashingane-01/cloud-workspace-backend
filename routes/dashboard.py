from flask import Blueprint, g, jsonify

from database.mongo import get_db
from middleware.jwt_auth import token_required
from models.file_model import serialize_file
from models.note_model import serialize_note
from models.task_model import serialize_task


dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


@dashboard_bp.get("")
@token_required
def get_dashboard():
    user_id = g.current_user["_id"]
    db = get_db()

    total_tasks = db.tasks.count_documents({"userId": user_id})
    completed_tasks = db.tasks.count_documents({"userId": user_id, "status": "Completed"})
    pending_tasks = db.tasks.count_documents({"userId": user_id, "status": "Pending"})
    notes_count = db.notes.count_documents({"userId": user_id})
    files_count = db.files.count_documents({"userId": user_id})

    recent_tasks = db.tasks.find({"userId": user_id}).sort("createdAt", -1).limit(3)
    recent_notes = db.notes.find({"userId": user_id}).sort("createdAt", -1).limit(3)
    recent_files = db.files.find({"userId": user_id}).sort("uploadDate", -1).limit(3)

    return jsonify(
        {
            "totalTasks": total_tasks,
            "completedTasks": completed_tasks,
            "pendingTasks": pending_tasks,
            "notes": notes_count,
            "files": files_count,
            "recentTasks": [serialize_task(task) for task in recent_tasks],
            "recentNotes": [serialize_note(note) for note in recent_notes],
            "recentFiles": [serialize_file(file_doc) for file_doc in recent_files],
        }
    ), 200
