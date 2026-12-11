// Cada página una vez: `pageMeter`, el contador de lo que falta del núcleo de la base (coreLeft). Una pieza que comparte
// con las anteriores una o dos páginas (una sección que empieza en la página donde termina otra) se muestra como nueva,
// pero suma solo sus páginas nuevas; con más páginas compartidas, se muestra la parte nueva y quién tenía el resto. Las
// cuentas de «Mi plan» están en miplan.js.
"use strict";
const assert = require("assert/strict");
const {prueba} = require("./cargar.js");

const pages = (book, a, b) => { const s = new Set(); for (let i = a; i <= b; i++) s.add(book + "|" + i); return s };
const near = (x, y, msg) => assert.ok(Math.abs(x - y) < 1e-9, `${msg || ""} ${x} ≠ ${y}`);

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
