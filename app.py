"""Fenêtre principale et logique de l'application."""
import csv
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

import requests
from tkcalendar import DateEntry

import api
import localites
import widgets
from config import *
from utils import format_duration, format_time, normalize_text

WEATHER_CARDS = [
    ("temperature", "Température", "🌡️"), ("feels", "Ressentie", "🌤️"),
    ("humidity", "Humidité", "💧"), ("wind", "Vent", "💨"),
    ("pressure", "Pression", "🌍"), ("clouds", "Nuages", "☁️"),
]
SOLAR_CARDS = [
    ("sunrise", "Lever du soleil", "🌅"), ("sunset", "Coucher du soleil", "🌇"),
    ("daylength", "Durée du jour", "☀️"), ("noon", "Midi solaire", "🌞"),
    ("moonrise", "Lever de la lune", "🌙"),
    ("moonset", "Coucher de la lune", "🌘"),
    ("phase", "Phase lunaire", "🌕"), ("illumination", "Illumination", "✨"),
]


class WeatherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sénégal Sky Dashboard")
        self.geometry("1150x800")
        self.configure(bg=BG)
        ttk.Style().theme_use("clam")

        self.lat, self.lng = DEFAULT_LAT, DEFAULT_LNG
        self.localities = {}
        self.next_refresh = 0
        self._build()

    # ----- Interface -----
    def _build(self):
        page = widgets.scrollable_page(self)

        header = widgets.row_frame(page, 15)
        widgets.label(header, "🌤️ Sénégal Sky Dashboard", 24, True).pack(
            side="left")
        widgets.label(header, "Sénégal | Africa/Dakar", 11, fg=MUTED).pack(
            side="right")

        city = widgets.row_frame(page)
        widgets.label(city, "📍 Localité :", 11, True).pack(side="left", padx=5)
        self.city_var = tk.StringVar()
        self.combo = ttk.Combobox(city, textvariable=self.city_var,
                                  width=45, font=("Arial", 11))
        self.combo.pack(side="left", padx=10)
        self.combo.bind("<KeyRelease>", self.search)
        self.combo.bind("<<ComboboxSelected>>", self.select_locality)
        self.result_count = widgets.label(city, fg=MUTED)
        self.result_count.pack(side="left", padx=5)

        self.location_label = widgets.label(
            page, "Aucune localité sélectionnée", fg=ACCENT)
        self.location_label.pack(pady=5)

        controls = widgets.row_frame(page)
        widgets.label(controls, "Date astronomique :", 11, True).pack(
            side="left", padx=5)
        self.calendar = DateEntry(controls, width=15, date_pattern="yyyy-mm-dd",
                                  background=BLUE, foreground="white")
        self.calendar.pack(side="left", padx=10)
        for text, color in (("🔍 Rechercher", BLUE),
                            ("🔄 Actualiser maintenant", GREY)):
            tk.Button(controls, text=text, command=self.refresh, bg=color,
                      fg=WHITE, relief="flat", padx=15, pady=8,
                      cursor="hand2").pack(side="left", padx=5)

        self.cards = widgets.card_section(
            page, "MÉTÉO ACTUELLE", ACCENT, WEATHER_CARDS, 3)
        self.cards.update(widgets.card_section(
            page, "SOLEIL ET LUNE", GREEN, SOLAR_CARDS, 4))
        self.chart = widgets.TemperatureChart(page)

        status = widgets.row_frame(page)
        self.status = widgets.label(status, "Chargement...", fg=ACCENT)
        self.status.pack(side="left")
        self.timer = widgets.label(status, fg=MUTED)
        self.timer.pack(side="right")
        widgets.label(
            page, "Sun data by Sunrise-Sunset.org | Weather data by Open-Meteo",
            8, fg=MUTED).pack(pady=8)

    # ----- Localités -----
    def start(self):
        try:
            self.localities = localites.load_localities(CSV_PATH)
        except (OSError, csv.Error, ValueError) as error:
            messagebox.showerror(
                "Erreur de chargement",
                f"Impossible de charger localites.csv :\n{error}")
        print("Localités chargées :", len(self.localities))
        self.search()

        for name, item in self.localities.items():
            if normalize_text(item["name"]) == "thies":
                self.city_var.set(name)
                self.select_locality()
                break
        else:
            self.refresh()
        self.tick()

    def search(self, event=None):
        results = localites.search(self.localities, self.city_var.get())
        self.combo["values"] = results
        self.result_count.config(text=f"{len(results)} résultat(s) affiché(s)")

    def select_locality(self, event=None):
        item = self.localities.get(self.city_var.get())
        if not item:
            return
        lat, lng = item["latitude"], item["longitude"]
        if not (-90 <= lat <= 90 and -180 <= lng <= 180):
            messagebox.showwarning("Coordonnées invalides",
                                   "Les coordonnées GPS sont incorrectes.")
            return
        self.lat, self.lng = lat, lng
        self.location_label.config(text=(
            f"📍 {item['name']}\n"
            f"Commune : {item['commune'] or 'Inconnue'} | "
            f"Département : {item['department'] or 'Inconnu'} | "
            f"Région : {item['region'] or 'Inconnue'}\n"
            f"GPS : {lat}, {lng}"))
        self.refresh()

    # ----- Données -----
    def refresh(self):
        self.next_refresh = datetime.now().timestamp() + REFRESH_SECONDS
        try:
            date = self.calendar.get_date().strftime("%Y-%m-%d")
            self.status.config(text="Récupération des données...", fg=ACCENT)
            self.update_idletasks()
            solar = api.get_solar_data(self.lat, self.lng, date)
            weather = api.get_weather_data(self.lat, self.lng)
            self.show(weather["current"], solar)
            self.chart.update(weather["hourly"])
            self.status.config(
                text=f"✓ Actualisé à {datetime.now():%H:%M:%S}", fg=GREEN)
        except (requests.RequestException, ValueError,
                KeyError, TypeError) as error:
            self.status.config(text="Erreur de récupération des données",
                               fg=RED)
            messagebox.showerror("Erreur", str(error))

    def show(self, current, solar):
        values = {
            "temperature": f"{current['temperature_2m']} °C",
            "feels": f"{current['apparent_temperature']} °C",
            "humidity": f"{current['relative_humidity_2m']} %",
            "wind": f"{current['wind_speed_10m']} km/h",
            "pressure": f"{current['pressure_msl']} hPa",
            "clouds": f"{current['cloud_cover']} %",
            "sunrise": format_time(solar.get("sunrise")),
            "sunset": format_time(solar.get("sunset")),
            "daylength": format_duration(solar.get("day_length")),
            "noon": format_time(solar.get("solar_noon")),
            "moonrise": format_time(solar.get("moonrise")),
            "moonset": format_time(solar.get("moonset")),
            "phase": solar.get("moon_phase", "Indisponible"),
            "illumination": f"{solar.get('moon_illumination', 'N/A')} %",
        }
        for key, value in values.items():
            self.cards[key].config(text=str(value))

    def tick(self):
        remaining = max(0, int(self.next_refresh - datetime.now().timestamp()))
        minutes, seconds = divmod(remaining, 60)
        self.timer.config(text=f"Prochaine actualisation dans "
                               f"{minutes:02d}:{seconds:02d}")
        if remaining <= 0:
            self.refresh()
        self.after(1000, self.tick)
