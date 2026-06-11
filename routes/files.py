from bson import ObjectId
from flask import Blueprint, current_app, g, jsonify, request

from database.mongo import get_db
from middleware.jwt_auth import token_required
from models.file_model import serialize_file
from utils.upload import delete_uploaded_file, save_uploaded_file


files_bp = Blueprint("files", __name__, url_prefix="/api/files")


@files_bp.get("")
@token_required
def get_files():
    files = get_db().files.find({"userId": g.current_user["_id"]}).sort("uploadDate", -1)
    return jsonify({"files": [serialize_file(file_doc) for file_doc in files]}), 200


@files_bp.post("/upload")
@token_required
def upload_files():
    uploaded_files = request.files.getlist("files")
    if not uploaded_files:
        single_file = request.files.get("file")
        uploaded_files = [single_file] if single_file else []

    if not uploaded_files:
        return jsonify({"message": "No files were uploaded"}), 400

    saved_documents = []
    for file_storage in uploaded_files:
        if not file_storage.filename:
            continue

        metadata = save_uploaded_file(file_storage, current_app.config["UPLOAD_FOLDER"])
        metadata["userId"] = g.current_user["_id"]
        result = get_db().files.insert_one(metadata)
        metadata["_id"] = result.inserted_id
        saved_documents.append(serialize_file(metadata))

    if not saved_documents:
        return jsonify({"message": "No valid files were uploaded"}), 400

    return jsonify({"message": "Files uploaded", "files": saved_documents}), 201


@files_bp.delete("/<file_id>")
@token_required
def delete_file(file_id):
    try:
        object_id = ObjectId(file_id)
    except Exception:
        return jsonify({"message": "Invalid file id"}), 400

    file_doc = get_db().files.find_one({"_id": object_id, "userId": g.current_user["_id"]})
    if not file_doc:
        return jsonify({"message": "File not found"}), 404

    delete_uploaded_file(file_doc.get("filepath"))
    get_db().files.delete_one({"_id": object_id})
    return jsonify({"message": "File deleted"}), 200
