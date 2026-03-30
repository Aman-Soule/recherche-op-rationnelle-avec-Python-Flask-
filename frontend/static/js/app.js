/**
 * app.js
 * ──────
 * Logique principale de l'application OR Studio.
 * Gère : formulaire, appels API, affichage des résultats, exemples.
 */

// ── État global ──────────────────────────────────────────────────────────────
const state = {
  sense: "max",
  lastVizData: null,
  constraintCount: 0,
};

// Données exemples (miroir du backend, pour chargement offline)
const EXAMPLES = {
  production: {
    sense: "max",
    c1: 5, c2: 4,
    constraints: [
      { a1: 6, a2: 4, b: 24 },
      { a1: 1, a2: 2, b: 6 },
      { a1: 1, a2: 0, b: 3 },
      { a1: 0, a2: 1, b: 4 },
    ],
  },
  diet: {
    sense: "min",
    c1: 2, c2: 3,
    constraints: [
      { a1: -1, a2: -2, b: -4 },
      { a1: -2, a2: -1, b: -6 },
    ],
  },
};

// ── Init ─────────────────────────────────────────────────────────────────────
window.addEventListener("DOMContentLoaded", () => {
  checkApi();
  loadExample("production");   // Précharger exemple par défaut
  window.addEventListener("resize", () => {
    if (state.lastVizData) redraw();
  });
  _initTooltips();
});

// ── API Health check ─────────────────────────────────────────────────────────
async function checkApi() {
  const dot = document.getElementById("api-dot");
  const txt = document.getElementById("api-status");
  try {
    const r = await fetch("/api/simplex/examples");
    if (r.ok) {
      dot.classList.add("ok");
      txt.textContent = "API connectée";
    } else throw new Error();
  } catch {
    dot.classList.add("err");
    txt.textContent = "API hors ligne";
  }
}

// ── Sens (min / max) ──────────────────────────────────────────────────────────
function setSense(s) {
  state.sense = s;
  document.getElementById("btn-max").classList.toggle("active", s === "max");
  document.getElementById("btn-min").classList.toggle("active", s === "min");
}

// ── Gestion des contraintes ───────────────────────────────────────────────────
function addConstraint(a1 = 1, a2 = 1, b = 10) {
  state.constraintCount++;
  const id = `c-${Date.now()}`;
  const div = document.createElement("div");
  div.className = "constraint-row";
  div.id = id;
  div.innerHTML = `
    <input type="number" class="c-input" value="${a1}" step="any" title="a₁" placeholder="a₁"/>
    <span class="c-label">x₁ +</span>
    <input type="number" class="c-input" value="${a2}" step="any" title="a₂" placeholder="a₂"/>
    <span class="c-label">x₂ ≤</span>
    <input type="number" class="c-input" value="${b}" step="any" title="b" placeholder="b"/>
    <button class="btn-rm" onclick="removeConstraint('${id}')" title="Supprimer">×</button>
  `;
  document.getElementById("constraints-list").appendChild(div);
}

function removeConstraint(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

function getConstraints() {
  const rows = document.querySelectorAll(".constraint-row");
  const A = [], b = [];
  for (const row of rows) {
    const inputs = row.querySelectorAll("input");
    const a1 = parseFloat(inputs[0].value);
    const a2 = parseFloat(inputs[1].value);
    const bi = parseFloat(inputs[2].value);
    if ([a1, a2, bi].some(isNaN)) continue;
    A.push([a1, a2]);
    b.push(bi);
  }
  return { A, b };
}

// ── Chargement d'un exemple ───────────────────────────────────────────────────
function loadExample(name) {
  const ex = EXAMPLES[name];
  if (!ex) return;

  setSense(ex.sense);
  document.getElementById("c1").value = ex.c1;
  document.getElementById("c2").value = ex.c2;

  document.getElementById("constraints-list").innerHTML = "";
  state.constraintCount = 0;
  for (const c of ex.constraints) addConstraint(c.a1, c.a2, c.b);
}

// ── Résolution ────────────────────────────────────────────────────────────────
async function solve() {
  const btn = document.querySelector(".solve-btn");
  btn.disabled = true;
  btn.innerHTML = `<span class="solve-icon">⟳</span> Calcul…`;

  const c1 = parseFloat(document.getElementById("c1").value);
  const c2 = parseFloat(document.getElementById("c2").value);

  if (isNaN(c1) || isNaN(c2)) {
    showError("Coefficients de la fonction objectif invalides.");
    btn.disabled = false;
    btn.innerHTML = `<span class="solve-icon">▶</span> Résoudre`;
    return;
  }

  const { A, b } = getConstraints();

  const payload = {
    sense: state.sense,
    objective: [c1, c2],
    constraints_ub: A,
    bounds_ub: b,
  };

  try {
    const res = await fetch("/api/simplex/solve", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    _displayResult(data);

    if (data.visualization) {
      state.lastVizData = data.visualization;
      redraw();
    }
  } catch (err) {
    showError("Impossible de contacter le serveur Flask.\nVérifiez que app.py est lancé sur le port 5000.");
  } finally {
    btn.disabled = false;
    btn.innerHTML = `<span class="solve-icon">▶</span> Résoudre`;
  }
}

// ── Affichage résultat ────────────────────────────────────────────────────────
function _displayResult(data) {
  const panel = document.getElementById("result-panel");
  const icon  = document.getElementById("result-status-icon");
  const txt   = document.getElementById("result-status-text");
  const body  = document.getElementById("result-body");

  panel.classList.remove("hidden");

  const icons = { optimal: "●", infeasible: "✕", unbounded: "∞", error: "⚠" };
  const colors = { optimal: "#7fff6e", infeasible: "#ff4444", unbounded: "#ffcc00", error: "#ff6b35" };

  const status = data.status || "error";
  icon.textContent = icons[status] || "?";
  icon.style.color = colors[status] || "#fff";
  txt.textContent = status.toUpperCase();
  txt.style.color = colors[status] || "#fff";

  if (status === "optimal") {
    const vars = data.variables?.map((v, i) => `  x${i+1} = ${v}`).join("\n") ?? "";
    body.textContent =
      `Valeur optimale : ${data.objective_value}\n${vars}\nIterations : ${data.iterations ?? "N/A"}`;
    body.style.color = "#b8ccd8";
  } else {
    body.textContent = data.message || "Aucun résultat disponible.";
    body.style.color = colors[status];
  }
}

function showError(msg) {
  const panel = document.getElementById("result-panel");
  panel.classList.remove("hidden");
  document.getElementById("result-status-icon").textContent = "⚠";
  document.getElementById("result-status-icon").style.color = "#ff6b35";
  document.getElementById("result-status-text").textContent = "ERREUR";
  document.getElementById("result-status-text").style.color = "#ff6b35";
  document.getElementById("result-body").textContent = msg;
  document.getElementById("result-body").style.color = "#ff6b35";
}

// ── Redessiner ────────────────────────────────────────────────────────────────
function redraw() {
  if (!state.lastVizData) return;
  Graph.clearAll();
  Graph.render(state.lastVizData, {
    showHatch:    document.getElementById("show-hatch").checked,
    showVertices: document.getElementById("show-vertices").checked,
    showOptimal:  document.getElementById("show-optimal").checked,
  });
}

// ── Tooltips ──────────────────────────────────────────────────────────────────
function _initTooltips() {
  const tooltip = document.getElementById("tooltip");
  document.addEventListener("mousemove", (e) => {
    const target = e.target;
    const label = target.dataset?.label || target.dataset?.coords;
    if (label) {
      tooltip.textContent = label;
      tooltip.classList.remove("hidden");
      tooltip.style.left = (e.clientX + 14) + "px";
      tooltip.style.top  = (e.clientY - 8)  + "px";
    } else {
      tooltip.classList.add("hidden");
    }
  });
}
