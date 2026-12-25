"""Chargement et recherche des localités depuis le CSV."""
import csv

from utils import normalize_text

DEPARTMENTS = ("departement", "department")
KEPT_LEVELS = ("localite", "locality", "region") + DEPARTMENTS


def _text(row, column):
    return (row.get(column) or "").strip()


def _name(row):
    return _text(row, "name") or _text(row, "name_source")


def _level(row):
    return normalize_text(_text(row, "level"))


def _coordinate(row, column):
    try:
        return float(_text(row, column).replace(",", "."))
    except ValueError:
        return None


def _hierarchy(row, entities):
    """Remonte les parents : commune, département, région."""
    result = {"commune": "", "department": "", "region": ""}
    parent_id = _text(row, "parent_id")
    visited = set()

    while parent_id in entities and parent_id not in visited:
        visited.add(parent_id)
        parent = entities[parent_id]
        level = _level(parent)
        if level in ("commune", "communeurbaine"):
            result["commune"] = _name(parent)
        elif level in DEPARTMENTS:
            result["department"] = _name(parent)
        elif level == "region":
            result["region"] = _name(parent)
        parent_id = _text(parent, "parent_id")

    return result


def _label(name, level, hierarchy):
    if level == "region":
        return f"{name} — Région"
    if level in DEPARTMENTS and hierarchy["region"]:
        return f"{name} — Département ({hierarchy['region']})"
    details = " · ".join(v for v in hierarchy.values() if v)
    return f"{name} — {details}" if details else name


def load_localities(path):
    """Retourne un dictionnaire {libellé: localité}."""
    with open(path, encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))

    entities = {_text(r, "id"): r for r in rows if _text(r, "id")}
    localities = {}

    for row in rows:
        level, name = _level(row), _name(row)
        lat, lng = _coordinate(row, "lat"), _coordinate(row, "lon")
        if level not in KEPT_LEVELS or not name or lat is None or lng is None:
            continue

        hierarchy = _hierarchy(row, entities)
        label = _label(name, level, hierarchy)
        if label in localities:
            label += f" ({len(localities) + 1})"

        if level in DEPARTMENTS:
            hierarchy["department"] = hierarchy["department"] or name
        if level == "region":
            hierarchy["region"] = hierarchy["region"] or name

        localities[label] = {"name": name, "latitude": lat,
                             "longitude": lng, **hierarchy}

    return localities


def search(localities, query, limit=200):
    query = normalize_text(query)
    if not query:
        return list(localities)[:100]
    return [
        label for label, item in localities.items()
        if query in normalize_text(" ".join(
            (item["name"], item["commune"],
             item["department"], item["region"])))
    ][:limit]
