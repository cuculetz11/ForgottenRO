"""/api/outings – ieșiri în grup și chatul lor. Logica vine la B12–B13."""
from flask import Blueprint, jsonify

bp = Blueprint("outings", __name__, url_prefix="/api/outings")


@bp.get("/ping")
def ping():
    return jsonify(blueprint="outings", status="ok")

# B12: GET /?status=deschisa, POST /, GET /<id>,
#      POST /<id>/join (verificare locuri libere), POST /<id>/leave
#      GET/POST /<id>/messages (chat de grup)
# B13: notificare pentru organizator la fiecare înscriere
