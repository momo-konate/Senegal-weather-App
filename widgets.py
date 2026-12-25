"""Composants graphiques réutilisables."""
import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from config import ACCENT, BG, CARD, MUTED, WHITE


def label(parent, text="", size=10, bold=False, bg=BG, fg=WHITE):
    font = ("Arial", size, "bold") if bold else ("Arial", size)
    return tk.Label(parent, text=text, font=font, bg=bg, fg=fg)


def row_frame(parent, pady=10):
    frame = tk.Frame(parent, bg=BG)
    frame.pack(fill="x", padx=25, pady=pady)
    return frame


def scrollable_page(window):
    """Crée une zone défilante et retourne son contenu."""
    canvas = tk.Canvas(window, bg=BG, highlightthickness=0)
    scrollbar = ttk.Scrollbar(window, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    page = tk.Frame(canvas, bg=BG)
    page_id = canvas.create_window((0, 0), window=page, anchor="nw")
    page.bind("<Configure>", lambda e: canvas.configure(
        scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>", lambda e: canvas.itemconfigure(
        page_id, width=e.width))

    canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(
        -1 if e.delta > 0 else 1, "units"))
    canvas.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
    canvas.bind_all("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))
    return page


def card_section(parent, title, color, items, columns):
    """Crée une grille de cartes et retourne {clé: étiquette de valeur}."""
    section = row_frame(parent)
    label(section, title, 13, True, fg=color).pack(anchor="w", pady=8)
    grid = tk.Frame(section, bg=BG)
    grid.pack(fill="x")
    values = {}

    for i, (key, name, icon) in enumerate(items):
        card = tk.Frame(grid, bg=CARD, padx=18, pady=15,
                        highlightbackground="#334155", highlightthickness=1)
        card.grid(row=i // columns, column=i % columns,
                  sticky="nsew", padx=5, pady=5)
        tk.Label(card, text=icon, font=("Segoe UI Emoji", 22),
                 bg=CARD, fg=WHITE).pack(anchor="w")
        label(card, name, bg=CARD, fg=MUTED).pack(anchor="w", pady=(8, 3))
        values[key] = label(card, "--", 19, True, bg=CARD)
        values[key].pack(anchor="w")

    for i in range(columns):
        grid.columnconfigure(i, weight=1)
    return values


class TemperatureChart:
    def __init__(self, parent):
        frame = tk.Frame(parent, bg=CARD, padx=15, pady=15)
        frame.pack(fill="both", expand=True, padx=25, pady=15)
        label(frame, "ÉVOLUTION DE LA TEMPÉRATURE - 24H", 13, True,
              bg=CARD).pack(anchor="w", pady=8)
        self.figure = Figure(figsize=(9, 3), dpi=100, facecolor=CARD)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self._style()

    def _style(self):
        self.ax.set_facecolor(CARD)
        self.ax.set_ylabel("Température (°C)", color=WHITE)
        self.ax.tick_params(colors=WHITE)
        for side in ("bottom", "left"):
            self.ax.spines[side].set_color(MUTED)
        for side in ("top", "right"):
            self.ax.spines[side].set_visible(False)
        self.ax.grid(alpha=0.15)

    def update(self, hourly):
        now = datetime.now()
        data = [(datetime.fromisoformat(t), v) for t, v
                in zip(hourly["time"], hourly["temperature_2m"])
                if v is not None]
        points = [p for p in data
                  if now <= p[0] <= now + timedelta(hours=24)] or data
        x, y = zip(*points)

        self.ax.clear()
        self.ax.plot(x, y, color=ACCENT, linewidth=2.5,
                     marker="o", markersize=4)
        self.ax.fill_between(x, y, min(y) - 2, color=ACCENT, alpha=0.12)
        self._style()
        self.figure.autofmt_xdate()
        self.figure.tight_layout()
        self.canvas.draw()
