from functools import wraps

import jwt
from bson import ObjectId
from flask import current_app, g, jsonify, request

from database.mongo import get_db


def create_token(user_id):
    """Create a signed JWT containing the user's database id."""

    import datetime as dt

    now = dt.datetime.now(dt.timezone.utc)
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + current_app.config["JWT_EXPIRES_DELTA"],
    }
    return jwt.encode(payload, current_app.config["JWT_SECRET_KEY"], algorithm="HS256")


def token_required(route_function):
    """Protect a route by requiring a valid Bearer token."""

    @wraps(route_function)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            return jsonify({"message": "Authorization token is required"}), 401

        token = auth_header.split(" ", 1)[1].strip()

        try:
            payload = jwt.decode(
                token,
                current_app.config["JWT_SECRET_KEY"],
                algorithms=["HS256"],
            )
            user_id = payload.get("sub")
            user = get_db().users.find_one({"_id": ObjectId(user_id)})
        except jwt.ExpiredSignatureError:
            return jsonify({"message": "Token has expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"message": "Invalid token"}), 401
        except Exception:
            return jsonify({"message": "Could not verify token"}), 401

        if not user:
            return jsonify({"message": "User no longer exists"}), 401

        g.current_user = user
        return route_function(*args, **kwargs)

    return wrapper
