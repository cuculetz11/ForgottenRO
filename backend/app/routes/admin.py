"""/api/admin – gestionarea utilizatorilor și a rolurilor (doar admin)."""
from flask import Blueprint, jsonify

bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@bp.get("/ping")
def ping():
    return jsonify(blueprint="admin", status="ok")

# GET /users, PATCH /users/<id>/role (explorator / moderator / admin)
# Protejat cu decoratorul de rol de la B5.
