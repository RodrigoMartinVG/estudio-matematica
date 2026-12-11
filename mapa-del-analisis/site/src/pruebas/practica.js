// La práctica con problemas de examen: yaProbs («¿Ya la tenés?», en la ficha de una materia) y las tandas mezcladas de
// las materias (tandaPools, mixedSet).
"use strict";
const assert = require("assert/strict");
const fs = require("fs");
const path = require("path");
const {prueba, indiceReal, SITE} = require("./cargar.js");

const P = (t, sol) => sol ? {t, url: "https://x/" + t, x: "tema " + t, sol: "https://s/" + t} : {t, url: "https://x/" + t, x: "tema " + t};
const ts = xs => xs.map(p => p.t);

// «¿Ya la tenés?» (yaProbs): the class of each toy problem is the start of its title («G…», «A…», «C…»); its exam, the title
// up to «, problema».
const Q = (t, sol) => ({...P(t, sol), t});
const clT = p => p.t.split("-")[0];
prueba("yaProbs: primero los de calificación general, de exámenes distintos, repartidos por el camino", () => {
  const g = [[Q("G-x, problema 1"), Q("G-x, problema 2"), Q("C-a, problema 1")], [Q("A-b, problema 1")], [Q("C-c, problema 1")], [Q("G-y, problema 1")], [Q("G-x, problema 3")], [Q("G-z, problema 1")]];
  // three exams of class G (x, y, z): each once, the first the earliest, the next the farthest from it
  assert.deepEqual(ts(yaProbs(g, clT, 3)), ["G-x, problema 1", "G-y, problema 1", "G-z, problema 1"]);
});

prueba("yaProbs: si faltan de calificación general, siguen las otras clases en su orden, sin repetir examen", () => {
  const g = [[Q("G-x, problema 1"), Q("G-x, problema 2")], [Q("C-a, problema 1")], [Q("A-b, problema 1"), Q("A-b, problema 2")]];
  assert.deepEqual(ts(yaProbs(g, clT, 3)), ["G-x, problema 1", "C-a, problema 1", "A-b, problema 1"]);
  assert.deepEqual(ts(yaProbs(g, clT, 3, ["G", "C"])), ["G-x, problema 1", "C-a, problema 1", "A-b, problema 1"]);  // an unknown class goes last
  assert.deepEqual(ts(yaProbs([[Q("G-x, problema 1"), Q("G-x, problema 2")]], clT, 3)), ["G-x, problema 1"]);  // one exam: one problem
});

prueba("yaProbs: a igual distancia, el que tiene solución; sin camino o sin problemas, nada", () => {
  const g = [[Q("G-a, problema 1")], [], [Q("G-b, problema 1"), Q("G-c, problema 1", true)], [], [Q("G-d, problema 1")]];
  assert.deepEqual(ts(yaProbs(g, clT, 3)), ["G-a, problema 1", "G-c, problema 1", "G-d, problema 1"]);
  assert.deepEqual(yaProbs([], clT, 3), []);
  assert.deepEqual(yaProbs([[], undefined, ["texto suelto"]], clT, 3), []);
});

prueba("examId: el examen de un problema es su título hasta «problema» (la regla del simulacro)", () => {
  assert.equal(examId("UCLA, análisis, Fall 2019, problema 3"), "UCLA, análisis, Fall 2019");
  assert.equal(examId("Harvard, examen de calificación, Fall 2013, día 2, problema 3"), "Harvard, examen de calificación, Fall 2013, día 2");
  assert.equal(examId("UBA, final de Análisis I"), "UBA, final de Análisis I");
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

prueba("yaProbs con los datos: en cada materia, tres de exámenes distintos, de calificación general cuando los hay", () => {
  const probs = realProbs(), F = JSON.parse(fs.readFileSync(path.join(SITE, "data", "materias.json"), "utf8")), bad = [];
  let conG = 0;
  for (const m of indiceReal().materias) {
    const ks = m.camino || [], groups = ks.map(k => probs.get(k) || []), CL = new Map();
    for (const [c, xs] of Object.entries(F[m.id].problemas || {})) for (const [k, j] of xs) CL.set(k + "|" + j, c);
    const cl = new Map();groups.forEach((ps, i) => ps.forEach((x, j) => cl.set(x, CL.get(ks[i] + "|" + j))));
    const got = yaProbs(groups, x => cl.get(x)), exams = new Set(groups.flat().map(p => examId(p.t)));
    if (got.length !== Math.min(3, exams.size)) bad.push(`${m.id}: ${got.length} de ${exams.size} exámenes`);
    if (new Set(got.map(p => examId(p.t))).size !== got.length) bad.push(`${m.id}: repite examen`);
    const g = new Set(groups.flat().filter(p => cl.get(p) === "G").map(p => examId(p.t))).size;
    if (got.filter(p => cl.get(p) === "G").length !== Math.min(3, g)) bad.push(`${m.id}: no toma primero los de calificación general`);
    if (g) conG++;
  }
  assert.deepEqual(bad, []);
  assert.ok(conG >= 20, `solo ${conG} materias tienen problemas de calificación general`);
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
  const one = yaProbs([[{t: "E, problema 1"}, {t: "E2, problema 1", ref: {book: "B", label: "x"}}]], () => "G", 1);
  assert.deepEqual(one.map(p => p.t), ["E2, problema 1"]);  // «¿Ya la tenés?» too, at the same place on the path
});
