import bcrypt


def hash_password(password):
    """Hash a plain-text password with bcrypt."""

    password_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password_bytes, salt).decode("utf-8")


def verify_password(password, hashed_password):
    """Check whether a plain-text password matches a bcrypt hash."""

    return bcrypt.checkpw(password.encode("utf-8"), hashed_password.encode("utf-8"))
