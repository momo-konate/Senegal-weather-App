"""Fonctions de formatage et de texte."""
import re
import unicodedata
from datetime import datetime


def normalize_text(value):
    value = unicodedata.normalize("NFKD", str(value))
    value = "".join(c for c in value if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", value.lower())


def format_time(value):
    if not value:
        return "--:--"
    return datetime.fromisoformat(value).strftime("%H:%M")


def format_duration(seconds):
    if seconds is None:
        return "Indisponible"
    return f"{seconds // 3600}h {(seconds % 3600) // 60}min"
