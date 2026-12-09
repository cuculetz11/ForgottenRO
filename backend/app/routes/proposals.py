"""/api/proposals – propuneri de locuri noi și moderare. Logica vine la B6–B8."""
from flask import Blueprint, jsonify

bp = Blueprint("proposals", __name__, url_prefix="/api/proposals")


@bp.get("/ping")
def ping():
    return jsonify(blueprint="proposals", status="ok")

# B6: POST / (validare + verificare duplicat pe 100 m), GET /mine
# B7: upload poză în Supabase Storage (bucket place-photos)
# B8: GET /?status=pending, POST /<id>/approve (applyEdits), POST /<id>/reject
