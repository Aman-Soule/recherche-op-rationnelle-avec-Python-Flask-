"""
tests/test_simplex.py
─────────────────────
Tests unitaires du module simplex (moteur PuLP).
Lancer avec :  pytest tests/ -v
Ou directement : python tests/test_simplex.py
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from modules.simplex import solve_lp


# ── Tests de base ─────────────────────────────────────────────────────────────

def test_maximisation_simple():
    """max 5x + 4y  s.c.  6x+4y≤24, x+2y≤6, x≤3, y≤4"""
    r = solve_lp(
        objective=[5, 4],
        constraints_ub=[[6, 4], [1, 2], [1, 0], [0, 1]],
        bounds_ub=[24, 6, 3, 4],
        sense="max",
    )
    assert r.status == "optimal"
    assert abs(r.objective_value - 21) < 0.01


def test_minimisation_simple():
    """min 2x + 3y  s.c.  x+2y≥4, 2x+y≥6"""
    r = solve_lp(
        objective=[2, 3],
        constraints_ub=[[-1, -2], [-2, -1]],
        bounds_ub=[-4, -6],
        sense="min",
    )
    assert r.status == "optimal"
    assert r.objective_value is not None


def test_solution_unique():
    """max x+y  s.c.  x≤2, y≤2, x+y≤3"""
    r = solve_lp(
        objective=[1, 1],
        constraints_ub=[[1, 0], [0, 1], [1, 1]],
        bounds_ub=[2, 2, 3],
        sense="max",
    )
    assert r.status == "optimal"
    assert abs(r.objective_value - 3.0) < 0.01


def test_vertices_calculees():
    """Vérifie que les sommets 2D sont calculés en cas optimal 2 variables."""
    r = solve_lp(
        objective=[5, 4],
        constraints_ub=[[6, 4], [1, 2], [1, 0], [0, 1]],
        bounds_ub=[24, 6, 3, 4],
        sense="max",
    )
    assert r.status == "optimal"
    assert len(r.vertices) >= 3


def test_infaisable():
    """Problème infaisable : x≥5 et x≤3."""
    r = solve_lp(
        objective=[1],
        constraints_ub=[[-1], [1]],
        bounds_ub=[-5, 3],
        sense="min",
    )
    assert r.status in ("infeasible", "error")


def test_objectif_une_variable():
    """min 3x  s.c.  x≥2."""
    r = solve_lp(
        objective=[3],
        constraints_ub=[[-1]],
        bounds_ub=[-2],
        sense="min",
    )
    assert r.status == "optimal"
    assert abs(r.objective_value - 6.0) < 0.01


if __name__ == "__main__":
    # Lancer directement sans pytest
    tests = [
        test_maximisation_simple,
        test_minimisation_simple,
        test_solution_unique,
        test_vertices_calculees,
        test_infaisable,
        test_objectif_une_variable,
    ]
    passed = failed = 0
    for t in tests:
        try:
            t()
            print(f"  ✓  {t.__name__}")
            passed += 1
        except Exception as e:
            print(f"  ✗  {t.__name__} → {e}")
            failed += 1
    print(f"\n{passed} passed / {failed} failed")
