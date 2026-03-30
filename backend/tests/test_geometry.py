"""
tests/test_geometry.py
──────────────────────
Tests unitaires des utilitaires géométriques.
"""

import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.geometry import build_axis, line_points, build_feasible_region


def test_axis_ticks():
    axis = build_axis(10, 8, 2)
    assert axis["x_ticks"] == [0, 2, 4, 6, 8, 10]
    assert axis["y_ticks"] == [0, 2, 4, 6, 8]


def test_line_horizontal():
    pts = line_points(0, 1, 5, 10)   # y = 5
    assert all(abs(p["y"] - 5) < 1e-6 for p in pts)


def test_line_vertical():
    pts = line_points(1, 0, 3, 10)   # x = 3
    assert all(abs(p["x"] - 3) < 1e-6 for p in pts)


def test_line_general():
    # 2x + y = 4  →  à x=0: y=4,  à x=2: y=0
    pts = line_points(2, 1, 4, 2)
    assert abs(pts[0]["y"] - 4) < 1e-4
    assert abs(pts[1]["y"] - 0) < 1e-4


def test_feasible_region_area():
    square = [{"x": 0, "y": 0}, {"x": 2, "y": 0}, {"x": 2, "y": 2}, {"x": 0, "y": 2}]
    reg = build_feasible_region(square)
    assert abs(reg["area"] - 4.0) < 1e-4
    assert len(reg["polygon"]) == 4


if __name__ == "__main__":
    for t in [test_axis_ticks, test_line_horizontal, test_line_vertical, test_line_general, test_feasible_region_area]:
        try:
            t()
            print(f"  ✓  {t.__name__}")
        except Exception as e:
            print(f"  ✗  {t.__name__} → {e}")
