// Cada página una vez: `pageMeter` (el contador de «Mi plan») y `planCalc` (el total del plan). Una pieza que comparte
// con las anteriores una o dos páginas (una sección que empieza en la página donde termina otra) se muestra como nueva,
// pero suma solo sus páginas nuevas; con más páginas compartidas, se muestra la parte nueva y quién tenía el resto. Con
// los datos reales, el plan de una sola ruta tiene que dar el costo que calcula el generador.
"use strict";
const assert = require("assert/strict");
const {prueba, modelo, indiceReal} = require("./cargar.js");

const pages = (book, a, b) => { const s = new Set(); for (let i = a; i <= b; i++) s.add(book + "|" + i); return s };
const near = (x, y, msg) => assert.ok(Math.abs(x - y) < 1e-9, `${msg || ""} ${x} ≠ ${y}`);
const r6 = x => +x.toFixed(6);  // fractions of pages add up with float error

prueba("pageMeter: lo nuevo cuenta entero; lo ya leído, nada, y dice quién lo tenía", () => {
  const M = pageMeter(null);
  assert.deepEqual(M.take(pages("A", 1, 10), "a"), {f: 1, x: 1, d: 0, by: []});
  assert.deepEqual(M.take(pages("A", 1, 10), "otra vez a"), {f: 0, x: 0, d: 0, by: ["a"]});
  assert.deepEqual(M.take(pages("A", 3, 8), "dentro de a"), {f: 0, x: 0, d: 0, by: ["a"]});
});

prueba("pageMeter: una o dos páginas compartidas se muestran como nuevas, pero suman solo lo nuevo", () => {
  const M = pageMeter(null);
  M.take(pages("A", 1, 10), "a");
  const one = M.take(pages("A", 10, 19), "b");  // empieza en la página donde termina a
  assert.equal(one.f, 1); near(one.x, 0.9); assert.deepEqual(one.by, []);
  const two = M.take(pages("A", 18, 27), "c");  // comparte 18 y 19 con b
  assert.equal(two.f, 1); near(two.x, 0.8); assert.deepEqual(two.by, []);
  const three = M.take(pages("A", 25, 34), "d");  // comparte tres páginas con c: ya no es un borde
  near(three.f, 0.7); near(three.x, 0.7); assert.deepEqual(three.by, ["c"]);
});

prueba("pageMeter: lo compartido con varias piezas nombra a cada una, una vez", () => {
  const M = pageMeter(null);
  M.take(pages("A", 1, 5), "a");
  M.take(pages("A", 6, 10), "b");
  const r = M.take(pages("A", 1, 20), "c");
  near(r.f, 0.5); assert.deepEqual(r.by.sort(), ["a", "b"]);
});

prueba("pageMeter: una pieza sin páginas conocidas cuenta entera", () => {
  const M = pageMeter(null);
  assert.deepEqual(M.take(new Set(), "x"), {f: 1, x: 1, d: 0, by: []});
  assert.deepEqual(M.take(undefined, "y"), {f: 1, x: 1, d: 0, by: []});
});

prueba("pageMeter: `d` es la parte de la pieza que lo marcado ya cubre, contando solo sus páginas nuevas", () => {
  const cov = new Map([...pages("A", 1, 4), ...pages("A", 9, 12)].map(pg => [pg, ["l:otra"]]));
  const M = pageMeter(cov);
  near(M.take(pages("A", 1, 10), "a").d, 0.6);  // 1–4 y 9–10
  near(M.take(pages("A", 9, 18), "b").d, 0.2);  // 9 y 10 ya los tenía a: solo cuentan 11 y 12
});

// Two routes: r1 needs a and b, r2 needs b and c. c starts on the page where b ends.
const lec = (t, book, a, b, horas) => ({t, casa: "ruta:r1", main: [{book, label: "", a, b, n: b - a + 1}], horas});
const INDICE = {
  lecturas: {
    a: lec("A", "A", 1, 10, 4), b: lec("B", "A", 11, 30, 8), c: lec("C", "A", 30, 49, 10),
    o: lec("Opcional", "O", 1, 6, 3), "lenguaje-y-demostracion": lec("Lenguaje", "L", 1, 100, 40),
  },
  materias: [],
  grafo: {},
  rutas: [
    // `objetivo`: what each route studies for its own sake (model v4, stage A); with no requirements, it is its minimum
    {id: "r1", tag: "R1", units: [{lectura: "a"}, {lectura: "b"}, {lectura: "o", opt: true}], tramos: [], pasos: [], objetivo: ["l:a", "l:b"], cierre: ["l:a", "l:b"]},
    {id: "r2", tag: "R2", units: [{lectura: "b"}, {lectura: "c"}], tramos: [], pasos: [], objetivo: ["l:b", "l:c"], cierre: ["l:b", "l:c"]},
  ],
  cero: {k: "l:lenguaje-y-demostracion"},
};

prueba("planCalc: una pieza que piden dos rutas cuenta una vez, en la primera", () => {
  modelo(INDICE);
  const {rows, tot, U} = planCalc(["r1", "r2"], [], new Map());
  assert.deepEqual(rows.map(r => [r.q.id, r6(r.p)]), [["r1", 30], ["r2", 19]]);  // b va en r1; de c, 19 páginas nuevas
  assert.equal(r6(tot.p), 49);  // A 1–49, cada página una vez
  near(tot.h, 4 + 8 + 10 * 19 / 20);
  assert.deepEqual([...U].sort(), ["l:a", "l:b", "l:c"]);
});

prueba("planCalc: el orden de las rutas cambia de quién es cada pieza, no el total", () => {
  modelo(INDICE);
  const {rows, tot} = planCalc(["r2", "r1"], [], new Map());
  assert.deepEqual(rows.map(r => [r.q.id, r6(r.p)]), [["r2", 39], ["r1", 10]]);
  assert.equal(r6(tot.p), 49);
});

prueba("planCalc: lo hecho cuenta entero; lo cubierto por otras marcas, en su parte", () => {
  modelo(INDICE);
  PROG.done = {"l:a": true};
  const {tot} = planCalc(["r1", "r2"], [], coverage());
  assert.equal(r6(tot.dp), 10);
  near(tot.dh, 4);
  // con b hecho, c tiene cubierta su primera página (la 30, la última de b), que ya no es nueva: no suma
  PROG.done = {"l:b": true};
  const r = planCalc(["r2"], [], coverage());
  assert.equal(r6(r.tot.dp), 20);
  assert.equal(r6(r.tot.p), 39);
});

prueba("planCalc: «Lenguaje y demostración» suma una vez, solo si todavía no se escriben demostraciones", () => {
  modelo(INDICE, {demostraciones: "si"});
  assert.equal(r6(planCalc(["r1", "r2"], [], new Map()).tot.p), 49);
  modelo(INDICE, {demostraciones: "no"});
  const {rows, tot} = planCalc(["r1", "r2"], [], new Map());
  assert.equal(r6(tot.p), 149);
  assert.equal(r6(rows[0].p), 130);
});

prueba("planCalc: una unidad opcional suma si se agregó al plan", () => {
  modelo(INDICE);
  assert.equal(r6(planCalc(["r1"], ["o"], new Map()).tot.p), 36);
  assert.equal(r6(planCalc(["r1"], [], new Map()).tot.p), 30);
});

prueba("planCalc: una pieza sin páginas conocidas suma sus horas una vez y, si está hecha, entera", () => {
  // the page counter cannot tell that one was already counted, nor that the marks cover it: planCalc has to
  const sin = JSON.parse(JSON.stringify(INDICE));
  sin.lecturas.sin = {t: "Sin páginas", casa: "ruta:r1", main: [], horas: 5};
  for (const q of sin.rutas) { q.cierre.push("l:sin"); q.objetivo.push("l:sin"); q.units.push({lectura: "sin"}) }
  modelo(sin);
  const {tot} = planCalc(["r1", "r2"], [], new Map());
  assert.equal(r6(tot.p), 49);
  near(tot.h, 4 + 8 + 10 * 19 / 20 + 5);
  PROG.done = {"l:sin": true};
  const d = planCalc(["r1", "r2"], [], coverage()).tot;
  near(d.dh, 5);
  assert.equal(r6(d.dp), 0);
});

prueba("planCalc: una ruta que no existe no suma", () => {
  modelo(INDICE);
  assert.deepEqual(planCalc(["r1", "nada"], [], new Map()).rows.map(r => r.q.id), ["r1"]);
});

prueba("planCalc: con los datos reales, el plan de cada ruta da su costo desde cero", () => {
  const indice = indiceReal();
  modelo(indice);
  const off = [];
  for (const p of indice.rutas) {
    const {tot} = planCalc([p.id], [], new Map());
    if (Math.round(tot.p) !== p.costo.desde_cero) off.push(`${p.id}: ${Math.round(tot.p)} páginas, el costo dice ${p.costo.desde_cero}`);
    if (Math.abs(tot.h - p.costo.horas_desde_cero) > 1) off.push(`${p.id}: ${tot.h.toFixed(1)} h, el costo dice ${p.costo.horas_desde_cero}`);
  }
  assert.deepEqual(off, []);
  assert.ok(indice.rutas.length >= 30);
});

prueba("planCalc: con los datos reales, el mínimo, el aconsejado y el repaso de cada ruta sola son los del generador", () => {
  const indice = indiceReal();
  modelo(indice);
  const off = [];
  for (const p of indice.rutas) {
    const {tot} = planCalc([p.id], [], new Map()), c = p.costo;
    for (const [k, v] of [["ha", c.aconsejado.horas_desde_cero], ["hr", c.repaso.horas], ["hra", c.repaso_aconsejado.horas]])
      if (Math.abs(tot[k] - v) > 1) off.push(`${p.id}: ${k} ${tot[k].toFixed(1)}, el generador dice ${v}`);
    if (Math.round(tot.pa) !== c.aconsejado.desde_cero) off.push(`${p.id}: ${Math.round(tot.pa)} páginas aconsejadas, el generador dice ${c.aconsejado.desde_cero}`);
  }
  assert.deepEqual(off, []);
});

prueba("planCalc: con los datos reales, después de Medida cada ruta cuesta lo que dice el generador en los dos modos", () => {
  modelo(indiceReal());
  const off = [];
  for (const p of PROGS) {
    if (p.id === "mira") continue;
    const r = planCalc(["mira", p.id], [], new Map()).rows[1], c = p.costo;
    if (Math.abs(r.h - c.horas_tras_medida) > 1) off.push(`${p.id}: mínimo ${r.h.toFixed(1)}, el generador dice ${c.horas_tras_medida}`);
    if (Math.abs(r.ha - c.aconsejado.horas_tras_medida) > 1) off.push(`${p.id}: aconsejado ${r.ha.toFixed(1)}, el generador dice ${c.aconsejado.horas_tras_medida}`);
  }
  assert.deepEqual(off, []);
});

prueba("planCalc: con los datos reales, todas las rutas juntas cuentan cada página una vez", () => {
  // since stage A (model v4) a route of the plan adds only what the earlier ones lack: a piece that repeats a form they
  // already have is review and does not add up, so the plan is the union of what each step adds, each page once
  const indice = indiceReal();
  modelo(indice);
  const ids = indice.rutas.map(p => p.id), C = planCalc(ids, [], new Map()), all = new Set();
  for (const k of C.U) for (const pg of piecePages(k)) all.add(pg);
  assert.equal(Math.round(C.tot.p), all.size);
});
