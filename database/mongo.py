from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError


client = None
db = None


def init_mongo(app):
    """Create one MongoDB client and attach the selected database to the app."""

    global client, db

    mongo_uri = app.config.get("MONGO_URI")
    db_name = app.config.get("MONGO_DB_NAME")

    if not mongo_uri:
        raise RuntimeError("MONGO_URI is missing. Add it to your .env file.")

    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)

    try:
        client.admin.command("ping")
    except ServerSelectionTimeoutError as exc:
        raise RuntimeError("Could not connect to MongoDB Atlas. Check MONGO_URI.") from exc

    db = client[db_name]
    app.config["MONGO_CLIENT"] = client
    app.config["MONGO_DB"] = db

    # Helpful indexes for duplicate checks, ownership queries, and dashboard counts.
    db.users.create_index("email", unique=True)
    db.tasks.create_index([("userId", 1), ("createdAt", -1)])
    db.tasks.create_index([("userId", 1), ("status", 1)])
    db.notes.create_index([("userId", 1), ("createdAt", -1)])
    db.files.create_index([("userId", 1), ("uploadDate", -1)])

    return db


def get_db():
    """Return the active MongoDB database instance."""

    if db is None:
        raise RuntimeError("MongoDB has not been initialized yet.")
    return db
