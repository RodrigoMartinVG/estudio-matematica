// El requisito a una materia (DISENO-MODELO-V3.md, sección 2; DECISIONES-V3.md, sección 12): `pickOpt` elige qué camino
// de la materia trae, con la misma regla que `pick_option` del generador, y `closureOf` sigue los requisitos fuertes de
// una pieza, con lo que ya cuenta como hecho (`have`) y las piezas que conviene usar (`prefer`).
"use strict";
const assert = require("assert/strict");
const {prueba, modelo} = require("./cargar.js");

const lec = (t, casa, book, a, b) => ({t, casa, main: [{book, label: "", a, b, n: b - a + 1}], horas: (b - a + 1) / 2});
// Materia «M»: su camino es a (10 páginas) y b (20), y vale igual c (50 páginas, del libro B). e lee casi lo mismo que c
// (B 1–45) y f, B 1–30; z pide la materia, d es lo que pide c, y «Lenguaje y demostración» es la unidad 0.
const INDICE = {
  lecturas: {
    a: lec("A", "materia:M", "A", 1, 10), b: lec("B", "materia:M", "A", 11, 30), c: lec("C", "materia:M", "B", 1, 50),
    d: lec("D", "ruta:r1", "D", 1, 8), e: lec("E", "ruta:r1", "B", 1, 45), f: lec("F", "ruta:r1", "B", 1, 30),
    z: lec("Z", "ruta:r1", "Z", 1, 12), "lenguaje-y-demostracion": lec("Lenguaje", "materia:demostraciones", "L", 1, 100),
  },
  materias: [
    {id: "M", t: "Materia M", camino: ["l:a", "l:b"], alternativas: [{piezas: ["l:c"]}]},
    {id: "demostraciones", t: "Lenguaje y demostración", camino: ["l:lenguaje-y-demostracion"]},
  ],
  grafo: {
    "l:z": [["m:M", "fuerte"], ["l:e", "puntual"]],
    "l:a": [["l:lenguaje-y-demostracion", "fuerte"]],
    "l:c": [["l:d", "fuerte"]],
  },
  rutas: [{id: "r1", tag: "R1", short: "R1", units: ["d", "e", "f", "z"].map(lectura => ({lectura})), tramos: [], pasos: []}],
  cero: {k: "l:lenguaje-y-demostracion"},
};
const S = (...ks) => new Set(ks.map(k => "l:" + k));
const L = (...ks) => ks.map(k => "l:" + k);
const sorted = s => [...s].sort();

prueba("pickOpt: sin nada hecho trae el camino de la materia", () => {
  modelo(INDICE);
  assert.deepEqual(pickOpt("m:M", new Set()), L("a", "b"));
});

prueba("pickOpt: nada si un camino ya está completo, sea el principal o uno que vale igual", () => {
  modelo(INDICE);
  assert.deepEqual(pickOpt("m:M", S("a", "b")), []);
  assert.deepEqual(pickOpt("m:M", S("c")), []);
});

prueba("pickOpt: `have` cuenta como hecho", () => {
  modelo(INDICE);
  assert.deepEqual(pickOpt("m:M", new Set(), k => k === "l:a" || k === "l:b"), []);
  assert.deepEqual(pickOpt("m:M", new Set(), k => k === "l:c"), []);
});

prueba("pickOpt: el camino que `prefer` completa, aunque otro esté empezado", () => {
  modelo(INDICE);
  assert.deepEqual(pickOpt("m:M", new Set(), null, S("c")), L("c"));
  assert.deepEqual(pickOpt("m:M", S("a"), null, S("c")), L("c"));
  assert.deepEqual(pickOpt("m:M", S("a"), null, S("b")), L("b"));
});

prueba("pickOpt: empezado, el camino que suma menos páginas nuevas", () => {
  modelo(INDICE);
  // a hecho: lo que falta del camino (b, 20 páginas) suma menos que c (50)
  assert.deepEqual(pickOpt("m:M", S("a")), L("b"));
  // con e hecho, c suma 5 páginas nuevas y b, 20: conviene c
  assert.deepEqual(pickOpt("m:M", S("a", "e")), L("c"));
  // e solo no empieza ningún camino: va el camino de la materia
  assert.deepEqual(pickOpt("m:M", S("e")), L("a", "b"));
});

prueba("pickOpt: si dos caminos suman lo mismo, el de la materia (como el generador)", () => {
  modelo(INDICE);
  // con f hecho, c suma 20 páginas nuevas, las mismas que b
  assert.deepEqual(pickOpt("m:M", S("a", "f")), L("b"));
});

prueba("pickOpt: una materia que no existe no trae nada", () => {
  modelo(INDICE);
  assert.deepEqual(pickOpt("m:otra", new Set()), []);
});

prueba("closureOf: sigue el requisito a la materia, sin la pieza misma ni lo que solo se consulta", () => {
  modelo(INDICE);
  assert.deepEqual(sorted(closureOf("l:z")), L("a", "b"));  // e es puntual: no entra
  assert.deepEqual(sorted(closureOf("l:c")), L("d"));
  assert.deepEqual(sorted(closureOf("l:d")), []);
});

prueba("closureOf: la unidad 0 entra solo si todavía no se escriben demostraciones", () => {
  modelo(INDICE, {demostraciones: "si"});
  assert.deepEqual(sorted(closureOf("l:z")), L("a", "b"));
  modelo(INDICE, {demostraciones: "no"});
  assert.deepEqual(sorted(closureOf("l:z")), L("a", "b", "lenguaje-y-demostracion"));
  modelo(INDICE, {demostraciones: "algo"});
  assert.ok(closureOf("l:z").has("l:lenguaje-y-demostracion"));
});

prueba("closureOf: con `have`, la materia trae solo lo que falta del camino empezado", () => {
  modelo(INDICE);
  assert.deepEqual(sorted(closureOf("l:z", {have: k => k === "l:a"})), L("b"));
  assert.deepEqual(sorted(closureOf("l:z", {have: k => k === "l:c"})), []);
});

prueba("closureOf: con `prefer`, el camino que la ruta ya lee, con lo que ese camino pide", () => {
  modelo(INDICE);
  assert.deepEqual(sorted(closureOf("l:z", {prefer: S("c")})), L("c", "d"));
});

prueba("closureOf: sin contexto guarda el resultado, aparte según las demostraciones; con contexto, no", () => {
  modelo(INDICE, {demostraciones: "si"});
  const a = closureOf("l:z");
  assert.equal(closureOf("l:z"), a);
  PROG.data.perfil = {demostraciones: "no"};
  assert.notEqual(closureOf("l:z"), a);
  assert.ok(closureOf("l:z").has("l:lenguaje-y-demostracion"));
  assert.notEqual(closureOf("l:z", {prefer: S("c")}), closureOf("l:z", {prefer: S("c")}));
});

prueba("closureOf: con los datos reales, ninguna pieza se pide a sí misma y todo lo que trae existe", () => {
  const {indiceReal} = require("./cargar.js");
  modelo(indiceReal());
  const known = k => (k.startsWith("l:") && LEC[k.slice(2)]) || TRAMO_OF.has(k);
  let n = 0;
  for (const k of Object.keys(GR)) {
    const c = closureOf(k);
    assert.ok(!c.has(k), `${k} se pide a sí misma`);
    for (const x of c) assert.ok(known(x), `${k} trae ${x}, que no es una lectura ni un tramo`);
    n++;
  }
  assert.ok(n > 500, `solo ${n} piezas con requisitos`);
});
