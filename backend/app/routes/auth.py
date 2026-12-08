"""/api/auth – înregistrare și login (bcrypt + JWT). Logica vine la B3."""
from flask import Blueprint, jsonify

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@bp.get("/ping")
def ping():
    return jsonify(blueprint="auth", status="ok")

# B3: POST /register, POST /login, GET /me
