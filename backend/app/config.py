"""Configurarea aplicației, citită din fișierul .env."""
import os
from datetime import timedelta

from dotenv import load_dotenv

load_dotenv()


class Config:
    SUPABASE_URL = os.getenv("SUPABASE_URL", "")
    SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY", "")

    # = Legacy JWT Secret din Supabase, ca tokenul să fie acceptat și de RLS
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-doar-local-schimba-ma")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_ENCODE_AUDIENCE = "authenticated"  # Supabase cere aud = authenticated
    JWT_DECODE_AUDIENCE = "authenticated"

    CORS_ORIGINS = [
        o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:4200").split(",") if o.strip()
    ]

    PORT = int(os.getenv("PORT", "5000"))
    DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"
