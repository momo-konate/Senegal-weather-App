"""Constantes de l'application."""
from pathlib import Path

DEFAULT_LAT, DEFAULT_LNG = 14.7910, -16.9250
TIMEZONE = "Africa/Dakar"
REFRESH_SECONDS = 30 * 60
CSV_PATH = Path(__file__).with_name("localites.csv")

BG, CARD, ACCENT = "#101827", "#1D293B", "#38BDF8"
WHITE, MUTED, GREEN = "#F8FAFC", "#94A3B8", "#34D399"
RED, BLUE, GREY = "#F87171", "#2563EB", "#334155"
