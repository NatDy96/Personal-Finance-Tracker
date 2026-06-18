from flask import Flask
from flask_cors import CORS

from models import init_db
from routes.transactions import transactions_bp
from routes.upload import upload_bp


MAX_UPLOAD_BYTES = 20 * 1024 * 1024  # 20MB is generous for a CSV of bank transactions


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_BYTES
    CORS(app, resources={r"/api/*": {"origins": "http://localhost:5173"}})

    init_db()

    app.register_blueprint(upload_bp)
    app.register_blueprint(transactions_bp)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
