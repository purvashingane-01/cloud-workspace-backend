from flask import Blueprint, jsonify, request

from middleware.jwt_auth import create_token
from models.user_model import create_user, find_user_by_email, serialize_user, validate_user_payload
from utils.password import hash_password, verify_password


auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    errors = validate_user_payload(data)

    if errors:
        return jsonify({"message": "Validation failed", "errors": errors}), 400

    email = data["email"].strip().lower()
    if find_user_by_email(email):
        return jsonify({"message": "Email already registered"}), 409

    user = create_user(data["name"], email, hash_password(data["password"]))
    token = create_token(user["_id"])

    return jsonify(
        {
            "message": "User registered successfully",
            "token": token,
            "user": serialize_user(user),
        }
    ), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"message": "Email and password are required"}), 400

    user = find_user_by_email(email)
    if not user or not verify_password(password, user["password"]):
        return jsonify({"message": "Invalid email or password"}), 401

    token = create_token(user["_id"])
    return jsonify(
        {
            "message": "Login successful",
            "token": token,
            "user": serialize_user(user),
        }
    ), 200
