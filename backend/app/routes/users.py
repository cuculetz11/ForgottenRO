"""/api/users – profil și setări (mod_descoperire). Logica vine la B4."""
from flask import Blueprint, jsonify

bp = Blueprint("users", __name__, url_prefix="/api/users")


@bp.get("/ping")
def ping():
    return jsonify(blueprint="users", status="ok")

# B4: GET /<id> (profil public), GET /me, PATCH /me (oras, descriere_profil, mod_descoperire)
