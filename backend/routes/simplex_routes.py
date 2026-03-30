"""
routes/simplex_routes.py
────────────────────────
Blueprint Flask pour le module Programmation Linéaire.

Endpoints
---------
POST /api/simplex/solve   → résout le PL et retourne résultat + données viz
GET  /api/simplex/example → exemple préchargé pour tester rapidement
"""

from flask import Blueprint, request, jsonify
from modules.simplex import solve_lp
from utils.geometry import build_axis, build_lines, build_feasible_region

simplex_bp = Blueprint("simplex", __name__)


# ── Exemples prédéfinis ───────────────────────────────────────────────────────

EXAMPLES = {
    "production": {
        "name": "Problème de production",
        "description": "Maximiser le profit : 5x₁ + 4x₂ sous contraintes de ressources",
        "sense": "max",
        "objective": [5, 4],
        "constraints_ub": [[6, 4], [1, 2], [1, 0], [0, 1]],
        "bounds_ub": [24, 6, 3, 4],
    },
    "diet": {
        "name": "Problème de régime",
        "description": "Minimiser le coût : 2x₁ + 3x₂ en satisfaisant des besoins nutritionnels",
        "sense": "min",
        "objective": [2, 3],
        "constraints_ub": [[-1, -2], [-2, -1]],
        "bounds_ub": [-4, -6],
    },
}


# ── Routes ────────────────────────────────────────────────────────────────────

@simplex_bp.route("/solve", methods=["POST"])
def solve():
    """
    Body JSON attendu :
    {
      "sense": "max" | "min",
      "objective": [c1, c2, ...],
      "constraints_ub": [[a11, a12, ...], ...],
      "bounds_ub": [b1, b2, ...],
      "constraints_eq": [...],   // optionnel
      "bounds_eq": [...]         // optionnel
    }
    """
    data = request.get_json(force=True)

    # ── Validation basique ────────────────────────────────────────────────────
    errors = _validate(data)
    if errors:
        return jsonify({"status": "error", "errors": errors}), 400

    # ── Résolution ────────────────────────────────────────────────────────────
    result = solve_lp(
        objective=data["objective"],
        constraints_ub=data.get("constraints_ub", []),
        bounds_ub=data.get("bounds_ub", []),
        constraints_eq=data.get("constraints_eq"),
        bounds_eq=data.get("bounds_eq"),
        sense=data.get("sense", "min"),
    )

    # ── Données de visualisation ──────────────────────────────────────────────
    n = len(data["objective"])
    viz = None
    if n == 2 and result.status == "optimal":
        x_max = max(v["x"] for v in result.vertices) * 1.3 + 2 if result.vertices else 10
        y_max = max(v["y"] for v in result.vertices) * 1.3 + 2 if result.vertices else 10

        viz = {
            "axis": build_axis(x_max, y_max),
            "lines": build_lines(result.lines, x_max),
            "feasible_region": build_feasible_region(result.vertices),
            "optimal_point": {
                "x": result.variables[0],
                "y": result.variables[1],
                "label": f"Z* = {result.objective_value}",
            } if result.variables else None,
        }

    return jsonify({
        "status": result.status,
        "message": result.message,
        "objective_value": result.objective_value,
        "variables": result.variables,
        "iterations": result.iterations,
        "visualization": viz,
    })


@simplex_bp.route("/example/<name>", methods=["GET"])
def get_example(name):
    ex = EXAMPLES.get(name)
    if not ex:
        return jsonify({"error": f"Exemple '{name}' inconnu. Disponibles: {list(EXAMPLES.keys())}"}), 404
    return jsonify(ex)


@simplex_bp.route("/examples", methods=["GET"])
def list_examples():
    return jsonify([{"key": k, "name": v["name"], "description": v["description"]} for k, v in EXAMPLES.items()])


# ── Validation ────────────────────────────────────────────────────────────────

def _validate(data: dict) -> list[str]:
    errors = []
    if "objective" not in data or not isinstance(data["objective"], list):
        errors.append("'objective' manquant ou invalide (doit être une liste de nombres)")
    if "constraints_ub" in data and "bounds_ub" not in data:
        errors.append("'bounds_ub' requis quand 'constraints_ub' est fourni")
    if data.get("sense") not in ("min", "max", None):
        errors.append("'sense' doit être 'min' ou 'max'")
    return errors
