"""
OR App — Application de Recherche Opérationnelle
Point d'entrée Flask. Lancer avec : python app.py
"""

from flask import Flask, render_template
from flask_cors import CORS
from routes.simplex_routes import simplex_bp
from routes.graph_routes import graph_bp

app = Flask(
    __name__,
    template_folder="../frontend/templates",
    static_folder="../frontend/static"
)
CORS(app)

# ── Enregistrement des blueprints (un par module OR) ──────────────────────────
app.register_blueprint(simplex_bp, url_prefix="/api/simplex")
app.register_blueprint(graph_bp,   url_prefix="/api/graph")

# ── Page principale ───────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True, port=5000)
