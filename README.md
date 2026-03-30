# OR Studio — Application de Recherche Opérationnelle

Interface web pour la résolution de problèmes de **Programmation Linéaire**
avec visualisation géométrique interactive (repère orthonormé, droites, zone hachurée).

---

## Structure du projet

```
or-app/
├── backend/
│   ├── app.py                  ← Point d'entrée Flask
│   ├── requirements.txt        ← Dépendances Python
│   ├── modules/
│   │   └── simplex.py          ← Moteur PL (scipy HiGHS)
│   ├── routes/
│   │   ├── simplex_routes.py   ← Blueprint /api/simplex
│   │   └── graph_routes.py     ← Blueprint /api/graph (stub)
│   ├── utils/
│   │   └── geometry.py         ← Repère, droites, polygone
│   └── tests/
│       ├── test_simplex.py     ← Tests unitaires solveur
│       └── test_geometry.py    ← Tests unitaires géométrie
└── frontend/
    ├── templates/
    │   └── index.html          ← Page principale (Jinja2)
    └── static/
        ├── css/style.css       ← Styles
        └── js/
            ├── graph.js        ← Rendu SVG (repère, hachures…)
            └── app.js          ← Logique UI + appels API
```

---

## Installation & Lancement

### 1. Cloner / ouvrir dans votre IDE

```bash
cd or-app/backend
```

### 2. Créer un environnement virtuel (recommandé)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Lancer le serveur

```bash
python app.py
```

Ouvrir dans le navigateur : **http://localhost:5000**

---

## Lancer les tests

```bash
# Depuis backend/
pytest tests/ -v

# Ou sans pytest :
python tests/test_simplex.py
python tests/test_geometry.py
```

---

## API REST

### `POST /api/simplex/solve`

**Body JSON :**
```json
{
  "sense": "max",
  "objective": [5, 4],
  "constraints_ub": [[6, 4], [1, 2], [1, 0], [0, 1]],
  "bounds_ub": [24, 6, 3, 4]
}
```

**Réponse :**
```json
{
  "status": "optimal",
  "objective_value": 21.0,
  "variables": [3.0, 1.5],
  "iterations": 4,
  "visualization": {
    "axis": { "x_max": 6.0, "y_max": 6.0, "x_ticks": [...], "y_ticks": [...] },
    "lines": [{ "label": "C1: 6x₁ + 4x₂ ≤ 24", "points": [...], "color": "#00d4ff" }, ...],
    "feasible_region": { "polygon": [{"x": 0, "y": 0}, ...], "area": 7.5 },
    "optimal_point": { "x": 3.0, "y": 1.5, "label": "Z* = 21.0" }
  }
}
```

### `GET /api/simplex/examples`
Retourne la liste des exemples disponibles.

### `GET /api/simplex/example/<name>`
Retourne un exemple précis (`production`, `diet`).

---

## Ajouter un nouveau module OR

1. Créer `backend/modules/mon_module.py` avec la logique pure
2. Créer `backend/routes/mon_module_routes.py` avec le Blueprint Flask
3. Enregistrer le blueprint dans `app.py` :
   ```python
   from routes.mon_module_routes import mon_bp
   app.register_blueprint(mon_bp, url_prefix="/api/mon_module")
   ```
4. Ajouter un bouton dans la nav HTML et le JS correspondant
5. Écrire les tests dans `backend/tests/test_mon_module.py`

---

## Dépendances

| Package      | Usage                              |
|--------------|------------------------------------|
| flask        | Serveur web + routing              |
| flask-cors   | Autoriser appels cross-origin      |
| scipy        | Solveur linprog (méthode HiGHS)    |
| numpy        | Calculs matriciels                 |
