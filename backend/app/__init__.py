"""Fabrica aplicației Flask: config, CORS, blueprints."""
from flask import Flask, jsonify
from flask_cors import CORS

from .config import Config
from .db import get_db
from .jwt_setup import init_jwt
from .routes import BLUEPRINTS


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    app.json.ensure_ascii = False  # JSON-ul păstrează diacriticele (ă, î, ș)

    # Doar frontend-ul Angular (CORS_ORIGINS din .env) poate apela /api/*
    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})
    init_jwt(app)

    for bp in BLUEPRINTS:
        app.register_blueprint(bp)

    @app.get("/api/health")
    def health():
        """Verifică dacă serverul merge și dacă se conectează la Supabase."""
        try:
            badges = get_db().table("badges").select("id", count="exact").execute()
            return jsonify(status="ok", database="ok", badges=badges.count)
        except Exception as exc:  # noqa: BLE001 – vrem mesajul erorii în răspuns
            return jsonify(status="ok", database="eroare", detalii=str(exc)), 503

    @app.errorhandler(404)
    def not_found(_):
        return jsonify(error="Ruta nu există"), 404

    @app.errorhandler(405)
    def method_not_allowed(_):
        return jsonify(error="Metoda HTTP nu e permisă pe această rută"), 405

    return app
