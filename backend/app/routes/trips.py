"""/api/trips – excursii și plimbări salvate (trips, trip_stops). Logica vine la B11."""
from flask import Blueprint, jsonify

bp = Blueprint("trips", __name__, url_prefix="/api/trips")


@bp.get("/ping")
def ping():
    return jsonify(blueprint="trips", status="ok")

# B11: POST / (cu lista de opriri), GET /mine, GET /<id>, DELETE /<id>
