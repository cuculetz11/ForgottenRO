"""/api/visits – check-in GPS și badge-uri (extra). Logica vine la B14."""
from flask import Blueprint, jsonify

bp = Blueprint("visits", __name__, url_prefix="/api/visits")


@bp.get("/ping")
def ping():
    return jsonify(blueprint="visits", status="ok")

# B14: POST / (verificare distanță <= 200 m + acordare badge-uri), GET /mine, GET /badges
