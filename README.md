# Sénégal Sky Dashboard

Application de bureau Python (Tkinter) affichant la météo et les données solaires et lunaires des localités du Sénégal.

## Fonctionnalités

- Recherche d'une localité, d'un département ou d'une région
- Météo actuelle : température, ressenti, humidité, vent, pression, nuages
- Lever et coucher du soleil et de la lune, phase lunaire, pour la date choisie
- Graphique des températures sur 24 h
- Actualisation automatique toutes les 30 minutes

## Installation

Python 3 avec Tkinter, puis :

```bash
pip install requests tkcalendar matplotlib
```

## Lancement

Place `localites.csv` dans le dossier du projet, puis :

```bash
python main.py
```

## Format de `localites.csv`

Fichier UTF-8, séparé par des virgules, avec les colonnes :
`id`, `parent_id`, `level`, `name`, `name_source`, `lat`, `lon`.

## Structure

| Fichier | Rôle |
|---|---|
| `main.py` | point d'entrée |
| `app.py` | fenêtre principale et actualisation |
| `widgets.py` | cartes, défilement, graphique |
| `localites.py` | lecture du CSV et recherche |
| `api.py` | appels aux API |
| `utils.py` | formatage |
| `config.py` | constantes et couleurs |

## Sources des données

- Soleil et lune : [Sunrise-Sunset.org](https://sunrise-sunset.org)
- Météo : [Open-Meteo](https://open-meteo.com)
