import os

from flask import Flask, jsonify
from flask_cors import CORS

from config import get_config
from database.mongo import init_mongo
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.files import files_bp
from routes.notes import notes_bp
from routes.profile import profile_bp
from routes.tasks import tasks_bp


def create_app():
    """Create and configure the Flask application."""

    app = Flask(__name__)
    app.config.from_object(get_config())

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["FRONTEND_URL"]}},
        supports_credentials=True,
    )

    init_mongo(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(notes_bp)
    app.register_blueprint(files_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(dashboard_bp)

    @app.get("/")
    def health_check():
        return jsonify(
            {
                "message": "Cloud Workspace Manager API is running",
                "status": "healthy",
            }
        ), 200

    @app.get("/api/health")
    def api_health_check():
        return jsonify(
            {
                "message": "API health check passed",
                "database": "connected",
            }
        ), 200

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"message": "Route not found"}), 404

    @app.errorhandler(413)
    def file_too_large(error):
        return jsonify({"message": "Uploaded file is too large"}), 413

    @app.errorhandler(500)
    def server_error(error):
        return jsonify({"message": "Internal server error"}), 500

    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
