"""JWT (B3): tokenul e semnat cu Legacy JWT Secret din Supabase, ca să fie
acceptat și de Supabase (RLS, vezi db/rls.sql)."""
from flask import Flask, jsonify
from flask_jwt_extended import JWTManager


def init_jwt(app: Flask) -> None:
    jwt = JWTManager(app)

    # Erorile de token în același format ca restul API-ului: { error }, 401
    @jwt.unauthorized_loader
    def missing_token(_reason):
        return jsonify(error="Lipsește tokenul de autentificare"), 401

    @jwt.invalid_token_loader
    def invalid_token(_reason):
        return jsonify(error="Token invalid"), 401

    @jwt.expired_token_loader
    def expired_token(_header, _payload):
        return jsonify(error="Tokenul a expirat, autentifică-te din nou"), 401
