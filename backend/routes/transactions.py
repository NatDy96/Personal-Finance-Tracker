from flask import Blueprint, jsonify

from models import get_all_transactions

transactions_bp = Blueprint("transactions", __name__)


@transactions_bp.route("/api/transactions", methods=["GET"])
def list_transactions():
    return jsonify({"transactions": get_all_transactions()})
