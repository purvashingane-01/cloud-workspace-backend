import os
from datetime import timedelta

from dotenv import load_dotenv


load_dotenv()


class Config:
    """Central application configuration loaded from environment variables."""

    SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-this-secret-key")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-this-secret-key")
    JWT_EXPIRES_DELTA = timedelta(hours=int(os.getenv("JWT_EXPIRES_IN_HOURS", "24")))

    MONGO_URI = os.getenv("MONGO_URI", "")
    MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "cloud_workspace_manager")

    FRONTEND_URL = os.getenv("FRONTEND_URL", "*")

    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024


class DevelopmentConfig(Config):
    DEBUG = os.getenv("FLASK_DEBUG", "True").lower() == "true"


class ProductionConfig(Config):
    DEBUG = False


def get_config():
    """Return the right config class for the current environment."""

    env = os.getenv("FLASK_ENV", "development").lower()
    if env == "production":
        return ProductionConfig
    return DevelopmentConfig
