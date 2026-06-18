from flask import Blueprint, jsonify, request

from categorisation.categoriser import categorise_transactions
from models import insert_transactions
from parsing.csv_parser import ParseFailure, parse_csv

upload_bp = Blueprint("upload", __name__)


@upload_bp.route("/api/upload", methods=["POST"])
def upload_csv():
    if "file" not in request.files:
        return jsonify({"error": "no_file_provided"}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "no_file_provided"}), 400
    if not file.filename.lower().endswith(".csv"):
        return jsonify({"error": "not_a_csv_file"}), 400

    parsed = parse_csv(file.stream)
    if isinstance(parsed, ParseFailure):
        return jsonify({"error": parsed.error}), 422

    if not parsed:
        return jsonify({"error": "empty_csv"}), 422

    categorised = categorise_transactions(parsed)
    stored = insert_transactions(categorised)
    return jsonify({"transactions": stored}), 201
