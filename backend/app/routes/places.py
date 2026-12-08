"""/api/places – recenzii, rapoarte de stare, poze, comentarii pe un loc. Logica vine la B9–B10."""
from flask import Blueprint, jsonify

bp = Blueprint("places", __name__, url_prefix="/api/places")


@bp.get("/ping")
def ping():
    return jsonify(blueprint="places", status="ok")

# B9:  GET/POST /<place_oid>/reviews (+ recalculare rating_mediu în Feature Layer)
# B10: GET/POST /<place_oid>/reports (+ actualizare câmp stare)
#      GET/POST /<place_oid>/comments, GET /<place_oid>/photos
