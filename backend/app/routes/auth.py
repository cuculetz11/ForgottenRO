"""/api/auth – înregistrare, login și utilizatorul curent (B3, bcrypt + JWT)."""
import re

import bcrypt
from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from postgrest.exceptions import APIError

from ..db import get_db

bp = Blueprint("auth", __name__, url_prefix="/api/auth")

# Câmpurile trimise la frontend (niciodată password_hash)
USER_FIELDS = "id, username, email, role, oras, descriere_profil, mod_descoperire"

USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{3,50}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# Hash folosit când emailul nu există, ca răspunsul să dureze la fel de mult
_DUMMY_HASH = bcrypt.hashpw(b"parola-inexistenta", bcrypt.gensalt())


def _error(message: str, status: int):
    return jsonify(error=message), status


def _public(user: dict) -> dict:
    return {k: user.get(k) for k in USER_FIELDS.split(", ")}


@bp.get("/ping")
def ping():
    return jsonify(blueprint="auth", status="ok")


@bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    username = str(data.get("username") or "").strip()
    email = str(data.get("email") or "").strip().lower()
    password = str(data.get("password") or "")

    if not USERNAME_RE.match(username):
        return _error("Username-ul trebuie să aibă 3–50 caractere: litere, cifre, _ . -", 400)
    if len(email) > 255 or not EMAIL_RE.match(email):
        return _error("Email invalid", 400)
    # bcrypt folosește doar primii 72 de bytes
    if len(password) < 8 or len(password.encode()) > 72:
        return _error("Parola trebuie să aibă între 8 și 72 de caractere", 400)

    db = get_db()
    if db.table("users").select("id").eq("email", email).limit(1).execute().data:
        return _error("Email-ul e deja folosit", 409)
    if db.table("users").select("id").eq("username", username).limit(1).execute().data:
        return _error("Username-ul e deja folosit", 409)

    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    try:
        created = db.table("users").insert(
            {"username": username, "email": email, "password_hash": password_hash}
        ).execute().data[0]
    except APIError as exc:
        if exc.code == "23505":  # unique violation (cerere simultană)
            return _error("Email-ul sau username-ul e deja folosit", 409)
        raise

    return jsonify(user=_public(created)), 201


@bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email") or "").strip().lower()
    password = str(data.get("password") or "")
    if not email or not password:
        return _error("Email-ul și parola sunt obligatorii", 400)
    if len(password.encode()) > 72:  # nu poate fi o parolă înregistrată
        return _error("Email sau parolă greșită", 401)

    rows = get_db().table("users").select(f"{USER_FIELDS}, password_hash").eq(
        "email", email
    ).limit(1).execute().data
    user = rows[0] if rows else None

    stored = user["password_hash"].encode() if user else _DUMMY_HASH
    if not bcrypt.checkpw(password.encode(), stored) or not user:
        return _error("Email sau parolă greșită", 401)

    # sub + role = 'authenticated' sunt citite de Supabase (RLS);
    # rolul din aplicație stă în app_role
    token = create_access_token(
        identity=str(user["id"]),
        additional_claims={"role": "authenticated", "app_role": user["role"]},
    )
    return jsonify(access_token=token, user=_public(user)), 200


@bp.get("/me")
@jwt_required()
def me():
    rows = get_db().table("users").select(USER_FIELDS).eq(
        "id", int(get_jwt_identity())
    ).limit(1).execute().data
    if not rows:
        return _error("Contul nu mai există", 401)
    return jsonify(user=_public(rows[0])), 200
