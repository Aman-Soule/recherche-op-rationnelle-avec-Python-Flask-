/**
 * graph.js
 * ─────────
 * Moteur de rendu SVG pour le repère orthonormé.
 * Fonctions exportées vers app.js via l'objet global `Graph`.
 *
 * Responsabilités :
 *  - Repère orthonormé (axes, graduations, grille)
 *  - Tracé des droites de contrainte
 *  - Zone hachurée (domaine réalisable)
 *  - Point optimal et sommets
 */

const Graph = (() => {
  // ── Configuration du repère SVG ────────────────────────────────────────────
  const MARGIN = { top: 30, right: 30, bottom: 50, left: 55 };
  let SVG_W = 600, SVG_H = 500;  // mis à jour au rendu
  let DATA_X_MAX = 10, DATA_Y_MAX = 10;

  // ── Conversion coordonnées données → SVG ──────────────────────────────────
  function toSvgX(x) {
    const w = SVG_W - MARGIN.left - MARGIN.right;
    return MARGIN.left + (x / DATA_X_MAX) * w;
  }
  function toSvgY(y) {
    const h = SVG_H - MARGIN.top - MARGIN.bottom;
    return MARGIN.top + h - (y / DATA_Y_MAX) * h;
  }

  // ── Mise à jour des dimensions ────────────────────────────────────────────
  function updateSize() {
    const svg = document.getElementById("graph-svg");
    const rect = svg.parentElement.getBoundingClientRect();
    SVG_W = rect.width;
    SVG_H = rect.height;
    svg.setAttribute("viewBox", `0 0 ${SVG_W} ${SVG_H}`);
  }

  // ── Helpers SVG ───────────────────────────────────────────────────────────
  function el(tag, attrs = {}, text = null) {
    const e = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
    if (text !== null) e.textContent = text;
    return e;
  }
  function clear(id) {
    const g = document.getElementById(id);
    while (g.firstChild) g.removeChild(g.firstChild);
  }

  // ─────────────────────────────────────────────────────────────────────────
  // PUBLIC : Rendu principal
  // ─────────────────────────────────────────────────────────────────────────
  function render(vizData, options = {}) {
    updateSize();

    const axis = vizData.axis;
    DATA_X_MAX = axis.x_max;
    DATA_Y_MAX = axis.y_max;

    _drawGrid(axis);
    _drawAxes(axis);
    _drawHatch(vizData.feasible_region, options.showHatch !== false);
    _drawLines(vizData.lines);
    _drawVertices(vizData.feasible_region?.polygon, options.showVertices !== false);
    _drawOptimal(vizData.optimal_point, options.showOptimal !== false);

    // Cacher l'empty state
    document.getElementById("empty-state").classList.add("hidden");
  }

  // ── Grille ────────────────────────────────────────────────────────────────
  function _drawGrid(axis) {
    clear("g-grid");
    const g = document.getElementById("g-grid");

    for (const x of axis.x_ticks) {
      g.appendChild(el("line", {
        x1: toSvgX(x), y1: MARGIN.top,
        x2: toSvgX(x), y2: SVG_H - MARGIN.bottom,
        stroke: x === 0 ? "transparent" : "#141c28",
        "stroke-width": 1,
      }));
    }
    for (const y of axis.y_ticks) {
      g.appendChild(el("line", {
        x1: MARGIN.left, y1: toSvgY(y),
        x2: SVG_W - MARGIN.right, y2: toSvgY(y),
        stroke: y === 0 ? "transparent" : "#141c28",
        "stroke-width": 1,
      }));
    }
  }

  // ── Axes ──────────────────────────────────────────────────────────────────
  function _drawAxes(axis) {
    clear("g-axes"); clear("g-labels");
    const ga = document.getElementById("g-axes");
    const gl = document.getElementById("g-labels");

    const ox = toSvgX(0), oy = toSvgY(0);
    const xEnd = SVG_W - MARGIN.right + 10;
    const yEnd = MARGIN.top - 10;

    // Axe X
    ga.appendChild(el("line", {
      x1: ox, y1: oy, x2: xEnd, y2: oy,
      stroke: "#3a4a5a", "stroke-width": 1.5,
      "marker-end": "url(#arrow)",
    }));
    // Axe Y
    ga.appendChild(el("line", {
      x1: ox, y1: oy, x2: ox, y2: yEnd,
      stroke: "#3a4a5a", "stroke-width": 1.5,
      "marker-end": "url(#arrow)",
    }));

    // Libellés axes
    gl.appendChild(el("text", {
      x: xEnd + 4, y: oy + 4,
      fill: "#5a7080", "font-size": 12, "font-family": "JetBrains Mono",
    }, "x₁"));
    gl.appendChild(el("text", {
      x: ox - 18, y: yEnd - 4,
      fill: "#5a7080", "font-size": 12, "font-family": "JetBrains Mono",
    }, "x₂"));
    gl.appendChild(el("text", {
      x: ox - 10, y: oy + 4,
      fill: "#3a4a5a", "font-size": 10, "font-family": "JetBrains Mono",
    }, "O"));

    // Graduations X
    for (const x of axis.x_ticks) {
      if (x === 0) continue;
      const sx = toSvgX(x);
      ga.appendChild(el("line", { x1: sx, y1: oy - 3, x2: sx, y2: oy + 3, stroke: "#3a4a5a", "stroke-width": 1 }));
      gl.appendChild(el("text", {
        x: sx, y: oy + 16,
        "text-anchor": "middle", fill: "#4a6070",
        "font-size": 11, "font-family": "JetBrains Mono",
      }, String(x % 1 === 0 ? x : x.toFixed(1))));
    }
    // Graduations Y
    for (const y of axis.y_ticks) {
      if (y === 0) continue;
      const sy = toSvgY(y);
      ga.appendChild(el("line", { x1: ox - 3, y1: sy, x2: ox + 3, y2: sy, stroke: "#3a4a5a", "stroke-width": 1 }));
      gl.appendChild(el("text", {
        x: ox - 8, y: sy + 4,
        "text-anchor": "end", fill: "#4a6070",
        "font-size": 11, "font-family": "JetBrains Mono",
      }, String(y % 1 === 0 ? y : y.toFixed(1))));
    }
  }

  // ── Zone hachurée (domaine réalisable) ───────────────────────────────────
  function _drawHatch(region, show) {
    clear("g-hatch");
    if (!show || !region?.polygon?.length) return;
    const g = document.getElementById("g-hatch");

    const pts = region.polygon
      .map(p => `${toSvgX(p.x)},${toSvgY(p.y)}`)
      .join(" ");

    // Fond clair
    g.appendChild(el("polygon", {
      points: pts,
      fill: "rgba(0,212,255,0.06)",
      stroke: "none",
    }));
    // Hachures
    g.appendChild(el("polygon", {
      points: pts,
      fill: "url(#hatch)",
      stroke: "none",
      opacity: 0.7,
    }));
    // Contour
    g.appendChild(el("polygon", {
      points: pts,
      fill: "none",
      stroke: "rgba(0,212,255,0.4)",
      "stroke-width": 1.5,
      "stroke-dasharray": "5,3",
    }));
  }

  // ── Droites de contrainte ─────────────────────────────────────────────────
  function _drawLines(lines) {
    clear("g-lines");
    if (!lines?.length) return;
    const g = document.getElementById("g-lines");

    for (const line of lines) {
      const [p1, p2] = line.points;
      // Clipper aux bornes du repère
      const pts = _clipLine(p1, p2);
      if (!pts) continue;

      g.appendChild(el("line", {
        x1: toSvgX(pts[0].x), y1: toSvgY(pts[0].y),
        x2: toSvgX(pts[1].x), y2: toSvgY(pts[1].y),
        stroke: line.color,
        "stroke-width": 1.8,
        opacity: 0.85,
        "data-label": line.label,
        class: "constraint-line",
      }));
    }

    // Légende
    const LPAD = MARGIN.left + 6;
    lines.forEach((line, i) => {
      const lg = document.getElementById("g-labels");
      // Trait de légende
      lg.appendChild(el("line", {
        x1: LPAD, y1: MARGIN.top + 14 * i + 6,
        x2: LPAD + 16, y2: MARGIN.top + 14 * i + 6,
        stroke: line.color, "stroke-width": 2,
      }));
      lg.appendChild(el("text", {
        x: LPAD + 22, y: MARGIN.top + 14 * i + 10,
        fill: line.color, "font-size": 10, "font-family": "JetBrains Mono",
        opacity: 0.9,
      }, line.label));
    });
  }

  // ── Sommets du domaine réalisable ─────────────────────────────────────────
  function _drawVertices(polygon, show) {
    clear("g-vertices");
    if (!show || !polygon?.length) return;
    const g = document.getElementById("g-vertices");

    for (const v of polygon) {
      g.appendChild(el("circle", {
        cx: toSvgX(v.x), cy: toSvgY(v.y),
        r: 3.5,
        fill: "var(--bg-card)",
        stroke: "#00d4ff",
        "stroke-width": 1.5,
        class: "vertex-pt",
        "data-coords": `(${v.x}, ${v.y})`,
      }));
    }
  }

  // ── Point optimal ─────────────────────────────────────────────────────────
  function _drawOptimal(pt, show) {
    clear("g-optimal");
    if (!show || !pt) return;
    const g = document.getElementById("g-optimal");

    const sx = toSvgX(pt.x), sy = toSvgY(pt.y);

    // Croix
    g.appendChild(el("line", { x1: sx - 12, y1: sy, x2: sx + 12, y2: sy, stroke: "#7fff6e", "stroke-width": 1, opacity: 0.5 }));
    g.appendChild(el("line", { x1: sx, y1: sy - 12, x2: sx, y2: sy + 12, stroke: "#7fff6e", "stroke-width": 1, opacity: 0.5 }));

    // Point principal
    g.appendChild(el("circle", {
      cx: sx, cy: sy, r: 6,
      fill: "#7fff6e",
      filter: "url(#glow)",
      class: "optimal-pt",
    }));

    // Étiquette
    g.appendChild(el("text", {
      x: sx + 10, y: sy - 10,
      fill: "#7fff6e",
      "font-size": 11, "font-family": "JetBrains Mono",
      "font-weight": 600,
    }, pt.label));

    // Coordonnées
    g.appendChild(el("text", {
      x: sx + 10, y: sy + 4,
      fill: "#7fff6e",
      "font-size": 10, "font-family": "JetBrains Mono",
      opacity: 0.7,
    }, `x₁=${pt.x}, x₂=${pt.y}`));
  }

  // ── Clipping ligne aux bornes [0, xmax] × [0, ymax] ──────────────────────
  function _clipLine(p1, p2) {
    // Simplifié : on utilise les points donnés par le backend
    const clamp = p => ({
      x: Math.max(-0.5, Math.min(DATA_X_MAX + 0.5, p.x)),
      y: Math.max(-0.5, Math.min(DATA_Y_MAX + 0.5, p.y)),
    });
    return [clamp(p1), clamp(p2)];
  }

  // ── Clear all ─────────────────────────────────────────────────────────────
  function clearAll() {
    ["g-grid","g-hatch","g-lines","g-vertices","g-optimal","g-axes","g-labels"].forEach(clear);
  }

  return { render, clearAll, updateSize };
})();
