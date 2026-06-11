from flask import Blueprint, g, jsonify, request

from database.mongo import get_db
from middleware.jwt_auth import token_required
from models.user_model import find_user_by_email, serialize_user
from utils.password import hash_password, verify_password


profile_bp = Blueprint("profile", __name__, url_prefix="/api/profile")


@profile_bp.get("")
@token_required
def get_profile():
    return jsonify({"user": serialize_user(g.current_user)}), 200


@profile_bp.put("")
@token_required
def update_profile():
    data = request.get_json(silent=True) or {}
    update_data = {}

    if "name" in data:
        name = data.get("name", "").strip()
        if not name:
            return jsonify({"message": "Name cannot be empty"}), 400
        update_data["name"] = name

    if "email" in data:
        email = data.get("email", "").strip().lower()
        if not email or "@" not in email or "." not in email:
            return jsonify({"message": "A valid email is required"}), 400
        existing = find_user_by_email(email)
        if existing and existing["_id"] != g.current_user["_id"]:
            return jsonify({"message": "Email already in use"}), 409
        update_data["email"] = email

    if "newPassword" in data:
        current_password = data.get("currentPassword") or ""
        new_password = data.get("newPassword") or ""
        if not verify_password(current_password, g.current_user["password"]):
            return jsonify({"message": "Current password is incorrect"}), 401
        if len(new_password) < 8:
            return jsonify({"message": "New password must be at least 8 characters"}), 400
        update_data["password"] = hash_password(new_password)

    if not update_data:
        return jsonify({"message": "No profile changes provided"}), 400

    get_db().users.update_one({"_id": g.current_user["_id"]}, {"$set": update_data})
    user = get_db().users.find_one({"_id": g.current_user["_id"]})
    return jsonify({"message": "Profile updated", "user": serialize_user(user)}), 200
