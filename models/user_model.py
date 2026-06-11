from datetime import datetime, timezone

from bson import ObjectId

from database.mongo import get_db


def serialize_user(user):
    """Return a public-safe user dictionary."""

    if not user:
        return None

    return {
        "_id": str(user["_id"]),
        "name": user.get("name", ""),
        "email": user.get("email", ""),
        "createdAt": user.get("createdAt"),
    }


def validate_user_payload(data, require_password=True):
    errors = {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not name:
        errors["name"] = "Name is required."
    if not email or "@" not in email or "." not in email:
        errors["email"] = "A valid email is required."
    if require_password and len(password) < 8:
        errors["password"] = "Password must be at least 8 characters."

    return errors


def find_user_by_email(email):
    return get_db().users.find_one({"email": email.strip().lower()})


def find_user_by_id(user_id):
    return get_db().users.find_one({"_id": ObjectId(user_id)})


def create_user(name, email, hashed_password):
    user = {
        "name": name.strip(),
        "email": email.strip().lower(),
        "password": hashed_password,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    result = get_db().users.insert_one(user)
    user["_id"] = result.inserted_id
    return user
