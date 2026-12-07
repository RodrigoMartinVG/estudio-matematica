// La práctica con problemas de examen: spreadProbs («¿Ya la tenés?», en la página de una materia).
"use strict";
const assert = require("assert/strict");
const fs = require("fs");
const path = require("path");
const {prueba, indiceReal, SITE} = require("./cargar.js");

const P = (t, sol) => sol ? {t, url: "https://x/" + t, x: "tema " + t, sol: "https://s/" + t} : {t, url: "https://x/" + t, x: "tema " + t};
const ts = xs => xs.map(p => p.t);

prueba("spreadProbs: uno por tercio del camino, aunque la primera pieza tenga muchos", () => {
  const g = [[P("a1"), P("a2"), P("a3"), P("a4")], [P("b1")], [P("c1")], [], [P("e1")], [P("f1")]];
  assert.deepEqual(ts(spreadProbs(g, 3)), ["a1", "c1", "e1"]);  // thirds: pieces 0–1, 2–3, 4–5
});

prueba("spreadProbs: en cada tercio, primero el que tiene solución", () => {
  const g = [[P("a1"), P("a2", true)], [P("b1")], [P("c1"), P("c2", true)], [P("d1", true)], [P("e1")], [P("f1"), P("f2", true)]];
  assert.deepEqual(ts(spreadProbs(g, 3)), ["a2", "c2", "f2"]);
});

prueba("spreadProbs: un tercio sin problemas cede su lugar a los que sobran, con solución primero", () => {
  const g = [[P("a1"), P("a2"), P("a3", true)], [], [], [], [P("e1")], []];
  assert.deepEqual(ts(spreadProbs(g, 3)), ["a1", "a3", "e1"]);  // a3 (it has a solution) from the first third, e1 from the last; a1 fills the empty middle
});

prueba("spreadProbs: con tres problemas o menos, todos, en orden; sin camino, nada", () => {
  assert.deepEqual(ts(spreadProbs([[P("a")], [], [P("b"), P("c")]], 3)), ["a", "b", "c"]);
  assert.deepEqual(ts(spreadProbs([[P("a")]], 3)), ["a"]);
  assert.deepEqual(spreadProbs([], 3), []);
  assert.deepEqual(spreadProbs([[], undefined, ["texto suelto"]], 3), []);  // only problems that are objects count
});

prueba("spreadProbs: cada problema una vez, y en el orden del camino", () => {
  const g = [[P("a1", true)], [P("b1", true)], [P("c1", true)], [P("d1", true)]];
  const r = ts(spreadProbs(g, 3));
  assert.equal(new Set(r).size, 3);
  assert.deepEqual(r, [...r].sort());
});

// The real data: every materia's path, with the problems of its readings (data/lecturas.json) and of its tramos (the
// detail of each route, data/rutas/<id>.json).
function realProbs() {
  const L = JSON.parse(fs.readFileSync(path.join(SITE, "data", "lecturas.json"), "utf8")), out = new Map();
  for (const [id, x] of Object.entries(L)) out.set("l:" + id, (x.control || []).filter(c => c && typeof c === "object"));
  for (const f of fs.readdirSync(path.join(SITE, "data", "rutas"))) {
    const d = JSON.parse(fs.readFileSync(path.join(SITE, "data", "rutas", f), "utf8"));
    for (const r of d.rows || []) out.set("t:" + r.id, (r.control || []).filter(c => c && typeof c === "object"));
  }
  return out;
}

prueba("spreadProbs con los datos: en cada materia, tres repartidos por su camino cuando los hay", () => {
  const probs = realProbs(), bad = [];
  let spread = 0, withSol = 0;
  for (const m of indiceReal().materias) {
    const ks = m.camino || [], groups = ks.map(k => probs.get(k) || []), total = groups.reduce((a, g) => a + g.length, 0);
    const got = spreadProbs(groups, 3), third = p => { const i = groups.findIndex(g => g.includes(p)); return Math.floor(i * 3 / ks.length) };
    if (got.length !== Math.min(3, total)) bad.push(`${m.id}: ${got.length} de ${total}`);
    const thirdsWith = new Set(groups.flatMap((g, i) => g.length ? [Math.floor(i * 3 / ks.length)] : []));
    if (new Set(got.map(third)).size < Math.min(3, thirdsWith.size)) bad.push(`${m.id}: no toma uno de cada tercio con problemas`);
    for (const p of got) { const j = third(p); if (!p.sol && groups.some((g, i) => Math.floor(i * 3 / ks.length) === j && g.some(q => q.sol) && !got.some(q => q !== p && q.sol && third(q) === j))) bad.push(`${m.id}: ${p.t} sin solución, y su tercio tiene uno con solución`) }
    if (new Set(got.map(p => groups.findIndex(g => g.includes(p)))).size > 1) spread++;
    if (got.some(p => p.sol)) withSol++;
  }
  assert.deepEqual(bad, []);
  assert.ok(spread >= 15, `solo ${spread} materias toman problemas de más de una pieza`);
});
