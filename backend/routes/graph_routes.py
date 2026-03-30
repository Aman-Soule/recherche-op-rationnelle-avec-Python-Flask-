"""
routes/graph_routes.py
──────────────────────
Blueprint Flask pour les algorithmes de graphes (Dijkstra, flots…).
Module prêt à être complété selon les besoins futurs.
"""

from flask import Blueprint, jsonify

graph_bp = Blueprint("graph", __name__)


@graph_bp.route("/info", methods=["GET"])
def info():
    return jsonify({
        "module": "Graphes & Chemins",
        "status": "en développement",
        "planned_algorithms": ["Dijkstra", "Bellman-Ford", "Ford-Fulkerson", "Kruskal"],
    })
