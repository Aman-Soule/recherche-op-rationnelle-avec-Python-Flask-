"""
utils/geometry.py
─────────────────
Utilitaires géométriques pour la génération du repère orthonormé,
les droites de contrainte, et les zones hachurées / non hachurées.

Toutes les fonctions retournent des structures JSON-sérialisables
(dict, list, float) — pas de numpy dans les retours.
"""

import math


# ── Repère orthonormé ─────────────────────────────────────────────────────────

def build_axis(x_max: float, y_max: float, step: float = 1.0) -> dict:
    """
    Génère les données du repère orthonormé.

    Retourne
    --------
    dict avec :
      - x_ticks  : graduations axe X
      - y_ticks  : graduations axe Y
      - x_max, y_max : bornes du repère
      - origin   : {"x": 0, "y": 0}
    """
    x_ticks = _nice_ticks(0, x_max, step)
    y_ticks = _nice_ticks(0, y_max, step)
    return {
        "x_max": float(x_max),
        "y_max": float(y_max),
        "x_ticks": x_ticks,
        "y_ticks": y_ticks,
        "origin": {"x": 0.0, "y": 0.0},
    }


# ── Droites ───────────────────────────────────────────────────────────────────

def line_points(a1: float, a2: float, b: float, x_max: float) -> list[dict]:
    """
    Calcule 2 points sur la droite  a1·x + a2·y = b  dans [0, x_max].

    Cas particuliers :
      - a2 = 0  →  droite verticale x = b/a1
      - a1 = 0  →  droite horizontale y = b/a2

    Retourne une liste de 2 points [{"x":…,"y":…}, {"x":…,"y":…}].
    """
    pts = []

    if abs(a2) < 1e-10:
        # Droite verticale
        x0 = b / a1 if abs(a1) > 1e-10 else 0
        pts = [{"x": x0, "y": 0}, {"x": x0, "y": x_max}]
    elif abs(a1) < 1e-10:
        # Droite horizontale
        y0 = b / a2
        pts = [{"x": 0, "y": y0}, {"x": x_max, "y": y0}]
    else:
        # Deux points canoniques : x=0 et x=x_max
        y_at_0    = b / a2
        y_at_xmax = (b - a1 * x_max) / a2
        pts = [{"x": 0, "y": y_at_0}, {"x": x_max, "y": y_at_xmax}]

    return [{"x": round(p["x"], 4), "y": round(p["y"], 4)} for p in pts]


def build_lines(constraints: list[dict], x_max: float) -> list[dict]:
    """
    Construit la liste des droites à tracer.

    Chaque contrainte est un dict :
      {"a1": float, "a2": float, "b": float, "label": str}

    Retourne une liste enrichie avec les points de tracé.
    """
    result = []
    colors = ["#00d4ff", "#ff6b35", "#7fff6e", "#ff4da6", "#ffcc00", "#a78bfa"]
    for i, c in enumerate(constraints):
        pts = line_points(c["a1"], c["a2"], c["b"], x_max)
        result.append({
            "label": c.get("label", f"C{i+1}"),
            "a1": c["a1"], "a2": c["a2"], "b": c["b"],
            "points": pts,
            "color": colors[i % len(colors)],
            "dash": False,
        })
    return result


# ── Zone hachurée (domaine réalisable) ───────────────────────────────────────

def build_feasible_region(vertices: list[dict]) -> dict:
    """
    Retourne le polygone convexe du domaine réalisable (pour hachures SVG).
    Les sommets sont triés dans l'ordre anti-horaire (convention SVG).

    Retourne
    --------
    dict : {"polygon": [{"x":…,"y":…}, …], "area": float}
    """
    if len(vertices) < 3:
        return {"polygon": vertices, "area": 0.0}

    sorted_verts = _convex_hull_sort(vertices)
    area = _polygon_area(sorted_verts)

    return {
        "polygon": sorted_verts,
        "area": round(area, 4),
    }


# ── Helpers internes ──────────────────────────────────────────────────────────

def _nice_ticks(start: float, end: float, step: float) -> list[float]:
    ticks = []
    v = start
    while v <= end + 1e-9:
        ticks.append(round(v, 6))
        v += step
    return ticks


def _convex_hull_sort(points: list[dict]) -> list[dict]:
    """Trie les points dans l'ordre anti-horaire autour de leur centroïde."""
    cx = sum(p["x"] for p in points) / len(points)
    cy = sum(p["y"] for p in points) / len(points)
    return sorted(points, key=lambda p: math.atan2(p["y"] - cy, p["x"] - cx))


def _polygon_area(pts: list[dict]) -> float:
    """Formule du lacet (Shoelace formula)."""
    n = len(pts)
    area = 0.0
    for i in range(n):
        j = (i + 1) % n
        area += pts[i]["x"] * pts[j]["y"]
        area -= pts[j]["x"] * pts[i]["y"]
    return abs(area) / 2.0
