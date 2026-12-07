// La práctica con problemas de examen: spreadProbs («¿Ya la tenés?», en la página de una materia) y las tandas mezcladas
// de la base (tandaPools, mixedSet).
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

const item = (t, k, extra = {}) => ({p: {t, url: "https://x/" + t, x: "tema " + t, ...extra}, k});

prueba("mixedSet: la misma semilla da la misma tanda; otra fecha, en general, otra", () => {
  const pool = Array.from({length: 20}, (_, i) => item("p" + i, "k" + (i % 7)));
  const a = mixedSet(pool, 5, "2026-12-07|Análisis"), b = mixedSet(pool, 5, "2026-12-07|Análisis");
  assert.deepEqual(a, b);
  const days = new Set(Array.from({length: 10}, (_, d) => ts(mixedSet(pool, 5, `2026-12-${10 + d}|Análisis`).map(x => x.p)).join()));
  assert.ok(days.size >= 8, `solo ${days.size} tandas distintas en 10 días`);
  assert.notDeepEqual(ts(mixedSet(pool, 5, "2026-12-07|Álgebra").map(x => x.p)), ts(a.map(x => x.p)));  // each block, its own mix
});

prueba("mixedSet: primero los que tienen solución o «dónde se prueba», cada uno de otra pieza mientras alcancen", () => {
  const pool = [item("a", "k1"), item("b", "k1", {sol: "https://s/b"}), item("c", "k2"), item("d", "k3", {ref: "Folland 2.4"}), item("e", "k4"), item("f", "k5"), item("g", "k6")];
  for (let d = 1; d <= 20; d++) {
    const s = mixedSet(pool, 5, "2026-12-" + d);
    assert.equal(s.length, 5);
    assert.ok(s.some(x => x.p.t === "b") && s.some(x => x.p.t === "d"), "faltan los que tienen sol o ref");
    assert.equal(new Set(s.map(x => x.k)).size, 5, "dos de la misma pieza, habiendo otras");
  }
});

prueba("mixedSet: el orden no delata la prioridad, y con pocas piezas repite antes de quedarse corto", () => {
  const pool = [item("s1", "k1", {sol: "x"}), item("s2", "k2", {sol: "x"}), item("n1", "k3"), item("n2", "k4"), item("n3", "k5")];
  const firstIsSol = Array.from({length: 40}, (_, d) => mixedSet(pool, 5, "d" + d)[0].p.sol ? 1 : 0).reduce((a, b) => a + b, 0);
  assert.ok(firstIsSol > 4 && firstIsSol < 36, `el primero tiene solución ${firstIsSol} veces de 40`);
  const few = [item("a", "k1"), item("b", "k1"), item("c", "k1"), item("d", "k2")];
  assert.equal(mixedSet(few, 5, "x").length, 4);
  assert.deepEqual(mixedSet([], 5, "x"), []);
});

prueba("tandaPools: por bloque de examen, solo lo hecho, cada pieza una vez y en el orden de los exámenes", () => {
  const mats = [
    {area: "Topología", camino: ["l:t1", "l:t2"]},
    {area: "Álgebra y geometría algebraica", camino: ["l:a1"], alternativas: [{piezas: ["l:a2"]}]},
    {area: "Análisis", camino: ["l:r1", "l:a1"], opcionales: ["l:r2"]},
    {area: "Geometría diferencial y compleja", primera_vuelta: ["l:g1"], camino: []},
    {area: "Fundamentos y lógica", camino: ["l:f1"]},
  ];
  const probs = {"l:t1": [{t: "T1"}], "l:t2": [{t: "T2"}], "l:a1": [{t: "A1"}, {t: "A1b"}], "l:a2": [{t: "A2"}], "l:r1": [{t: "R1"}], "l:r2": [], "l:g1": [{t: "G1"}], "l:f1": ["texto"]};
  const done = new Set(["l:t1", "l:a1", "l:a2", "l:r1", "l:r2", "l:g1", "l:f1"]);
  const pools = tandaPools(mats, k => probs[k], k => done.has(k));
  assert.deepEqual(pools.map(([a]) => a), ["Análisis", "Álgebra", "Topología y geometría"]);  // Fundamentos: no problems
  const by = Object.fromEntries(pools.map(([a, ps]) => [a, ps.map(x => x.p.t + "@" + x.k)]));
  assert.deepEqual(by["Análisis"], ["R1@l:r1"]);                       // l:a1 counts once, in Álgebra, where it came first
  assert.deepEqual(by["Álgebra"], ["A1@l:a1", "A1b@l:a1", "A2@l:a2"]);
  assert.deepEqual(by["Topología y geometría"], ["T1@l:t1", "G1@l:g1"]); // l:t2 is not done
  assert.deepEqual(tandaPools(mats, k => probs[k], () => false), []);
});

prueba("las tandas con los datos: con todo hecho, los tres bloques del examen y cinco problemas de piezas distintas", () => {
  const probs = realProbs(), mats = indiceReal().materias;
  const pools = tandaPools(mats, k => probs.get(k) || [], () => true);
  const names = pools.map(([a]) => a);
  assert.deepEqual(names.slice(0, 3), ["Análisis", "Álgebra", "Topología y geometría"]);
  for (const [a, pool] of pools.slice(0, 3)) {
    const s = mixedSet(pool, 5, "2026-12-07|" + a);
    assert.equal(s.length, 5, a);
    assert.equal(new Set(s.map(x => x.k)).size, 5, `${a}: dos de la misma pieza`);
    if (pool.some(x => x.p.sol)) assert.ok(s.some(x => x.p.sol), `${a}: ninguno con solución, habiendo`);
  }
});

prueba("las tandas prefieren una solución a un «dónde se prueba», y este a nada", () => {
  const pool = [
    {k: "l:a", p: {t: "sin nada"}}, {k: "l:b", p: {t: "con ref", ref: {book: "B", label: "x"}}},
    {k: "l:c", p: {t: "con sol", sol: "https://x"}}, {k: "l:d", p: {t: "otro sin nada"}},
  ];
  for (const seed of ["2026-12-07|A", "2026-12-08|A", "otra"]) {
    const s = mixedSet(pool, 2, seed).map(x => x.p.t).sort();
    assert.deepEqual(s, ["con ref", "con sol"], seed);
  }
  const one = spreadProbs([[{t: "n1"}, {t: "r1", ref: {book: "B", label: "x"}}]], 1);
  assert.deepEqual(one.map(p => p.t), ["r1"]);
});
