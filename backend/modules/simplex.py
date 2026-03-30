"""
modules/simplex.py
──────────────────
Moteur de Programmation Linéaire — basé sur PuLP (100% Python, zéro compilation).
Compatible Python 3.13 / Windows sans gcc.

Résout :  min/max  c·x   sous   A_ub·x <= b_ub,  x >= 0
"""

import pulp
from dataclasses import dataclass, field
from typing import Optional
from itertools import combinations


# ── Types de résultats ────────────────────────────────────────────────────────

@dataclass
class SimplexResult:
    status: str                        # "optimal" | "infeasible" | "unbounded" | "error"
    message: str
    objective_value: Optional[float] = None
    variables: Optional[list] = None
    iterations: Optional[int] = None
    vertices: list = field(default_factory=list)
    lines: list = field(default_factory=list)


# ── Solveur principal ─────────────────────────────────────────────────────────

def solve_lp(
    objective: list,
    constraints_ub: list,
    bounds_ub: list,
    constraints_eq: list | None = None,
    bounds_eq: list | None = None,
    sense: str = "min",
    var_bounds: list | None = None,
) -> SimplexResult:
    """
    Résout un programme linéaire avec PuLP.

    Paramètres
    ----------
    objective       : coefficients [c1, c2, …]
    constraints_ub  : matrice A (liste de lignes) pour Ax ≤ b
    bounds_ub       : vecteur b
    sense           : "min" ou "max"
    var_bounds      : bornes sur xi, ex. [(0, None), (0, None)]
    """
    n = len(objective)

    if var_bounds is None:
        var_bounds = [(0, None)] * n

    # ── Créer le problème PuLP ────────────────────────────────────────────────
    sense_pulp = pulp.LpMaximize if sense == "max" else pulp.LpMinimize
    prob = pulp.LpProblem("OR_Problem", sense_pulp)

    vars_ = []
    for i in range(n):
        lo, hi = var_bounds[i]
        v = pulp.LpVariable(f"x{i+1}", lowBound=lo, upBound=hi)
        vars_.append(v)

    prob += pulp.lpSum(objective[i] * vars_[i] for i in range(n)), "Objectif"

    for j, (row, b) in enumerate(zip(constraints_ub, bounds_ub)):
        prob += pulp.lpSum(row[i] * vars_[i] for i in range(n)) <= b, f"C{j+1}"

    if constraints_eq and bounds_eq:
        for j, (row, b) in enumerate(zip(constraints_eq, bounds_eq)):
            prob += pulp.lpSum(row[i] * vars_[i] for i in range(n)) == b, f"Ceq{j+1}"

    # ── Résoudre (solver CBC intégré dans PuLP) ───────────────────────────────
    solver = pulp.PULP_CBC_CMD(msg=0)
    prob.solve(solver)

    # ── Interpréter le statut ─────────────────────────────────────────────────
    pulp_status = pulp.LpStatus[prob.status]
    status_map = {
        "Optimal":    "optimal",
        "Infeasible": "infeasible",
        "Unbounded":  "unbounded",
        "Not Solved": "error",
        "Undefined":  "error",
    }
    status = status_map.get(pulp_status, "error")

    obj_val  = None
    solution = None
    if status == "optimal":
        obj_val  = round(pulp.value(prob.objective), 6)
        solution = [round(pulp.value(v), 6) for v in vars_]

    # ── Données de visualisation 2D ───────────────────────────────────────────
    vis_lines    = []
    vis_vertices = []

    if n == 2 and constraints_ub:
        vis_lines    = _build_constraint_lines(constraints_ub, bounds_ub)
        vis_vertices = _compute_vertices_2d(constraints_ub, bounds_ub, var_bounds)

    return SimplexResult(
        status=status,
        message=f"PuLP — {pulp_status}",
        objective_value=obj_val,
        variables=solution,
        iterations=None,
        lines=vis_lines,
        vertices=vis_vertices,
    )


# ── Helpers visualisation 2D ──────────────────────────────────────────────────

def _build_constraint_lines(A, b) -> list:
    lines = []
    for i, (row, bi) in enumerate(zip(A, b)):
        a1, a2 = float(row[0]), float(row[1])
        lines.append({
            "label": f"C{i+1}: {_fmt(a1)}x\u2081 + {_fmt(a2)}x\u2082 \u2264 {_fmt(bi)}",
            "a1": a1, "a2": a2, "b": float(bi),
        })
    return lines


def _compute_vertices_2d(A_ub, b_ub, var_bounds) -> list:
    """Calcule les sommets du domaine réalisable (intersections de demi-plans)."""
    rows = [list(r) for r in A_ub]
    rhs  = list(b_ub)

    rows.append([1, 0]);  rhs.append(var_bounds[0][1] if var_bounds[0][1] is not None else 1e9)
    rows.append([-1, 0]); rhs.append(-(var_bounds[0][0] or 0))
    rows.append([0, 1]);  rhs.append(var_bounds[1][1] if var_bounds[1][1] is not None else 1e9)
    rows.append([0, -1]); rhs.append(-(var_bounds[1][0] or 0))

    vertices = []
    n = len(rows)

    for i, j in combinations(range(n), 2):
        a, b_i = rows[i], rhs[i]
        c, b_j = rows[j], rhs[j]
        det = a[0]*c[1] - a[1]*c[0]
        if abs(det) < 1e-10:
            continue
        x = (b_i*c[1] - a[1]*b_j) / det
        y = (a[0]*b_j - b_i*c[0]) / det

        feasible = all(rows[k][0]*x + rows[k][1]*y <= rhs[k] + 1e-8 for k in range(n))
        if feasible and x >= -1e-6 and y >= -1e-6:
            vertices.append({"x": round(x, 4), "y": round(y, 4)})

    unique = []
    for v in vertices:
        if not any(abs(v["x"]-u["x"]) < 1e-4 and abs(v["y"]-u["y"]) < 1e-4 for u in unique):
            unique.append(v)

    return unique


def _fmt(v: float) -> str:
    iv = int(v)
    return str(iv) if v == iv else str(round(v, 3))
