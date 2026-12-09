"""Clientul Supabase folosit de toate rutele.

Folosește cheia secretă (sb_secret_...), care ocolește RLS: doar backendul
are voie să o știe. Clientul se creează la prima folosire, ca serverul să
pornească și fără .env completat.
"""
from flask import current_app
from supabase import Client, create_client

_client: Client | None = None


def get_db() -> Client:
    global _client
    if _client is None:
        url = current_app.config["SUPABASE_URL"]
        key = current_app.config["SUPABASE_SECRET_KEY"]
        if not url or not key:
            raise RuntimeError("Lipsesc SUPABASE_URL sau SUPABASE_SECRET_KEY din backend/.env")
        _client = create_client(url, key)
    return _client
