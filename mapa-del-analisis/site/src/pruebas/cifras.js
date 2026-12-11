// Las cifras de «Acerca de» (cifras.js): lo que cuenta cifrasSitio de un índice (y de los de los destinos y los planes,
// cuando llegan), las frases de cifrasTextos y, con los
// datos reales, que lo que el generador cuenta de los problemas de examen (`problemas` en data/indice.json) coincida con
// lo que hay en data/lecturas.json y en el detalle de cada ruta.
"use strict";
const assert = require("assert/strict");
const fs = require("fs");
const path = require("path");
const {prueba, indiceReal, SITE} = require("./cargar.js");

const IDX = {destinos: {libros: {x: {}, y: {}}}, planes: {planes: [{id: "p"}, {id: "q"}, {id: "r"}]}};
const juguete = () => ({
  rutas: [{id: "a", tramos: [{id: "a:1"}, {id: "a:2"}]}, {id: "b", tramos: [{id: "b:1"}]}, {id: "c", kind: "profundizacion", tramos: []}],
  lecturas: {x: {}, y: {}, z: {}, w: {}},
  materias: [{id: "m1"}, {id: "m2"}],
  problemas: {distintos: 10, lugares: 12, con_sol: 3, con_ref: 4, lecturas: 2, tramos: 3, max_lectura: 5, max_tramo: 4},
});

prueba("cifrasSitio: libros de destino y planes (cuando llegan sus índices), lecturas, tramos y materias, y los problemas del generador", () => {
  const sin = {libros: null, planes: null, lecturas: 4, tramos: 3, materias: 2,
    problemas: 10, lugares: 12, conSol: 3, conRef: 4, lecturasCon: 2, tramosCon: 3, maxLectura: 5, maxTramo: 4};
  assert.deepEqual(cifrasSitio(juguete()), sin);
  assert.deepEqual(cifrasSitio(juguete(), IDX), {...sin, libros: 2, planes: 3});
});

prueba("cifrasSitio: sin índice, o con datos raros, ceros y null, nunca undefined ni NaN", () => {
  for (const pr of [undefined, null, {}, {rutas: "x", lecturas: null, materias: 3, problemas: {distintos: "946", con_sol: -1, lugares: 2.5}}]) {
    for (const idx of [undefined, null, {destinos: {libros: null}, planes: {planes: "x"}}]) {
      const c = cifrasSitio(pr, idx);
      for (const [k, v] of Object.entries(c)) assert.ok(v === null || (Number.isInteger(v) && v >= 0), `${k}: ${v}`);
      assert.equal(c.tramos, 0); assert.equal(c.libros, null); assert.equal(c.planes, null); assert.equal(c.problemas, null); assert.equal(c.conSol, null);
    }
  }
});

prueba("cifrasTextos: las frases con las cifras del juguete", () => {
  const t = cifrasTextos(cifrasSitio(juguete()));
  assert.equal(t.tamano, "Hoy hay 4 lecturas y 3 tramos de los libros de destino, y la base de posgrado junta 2 materias.");
  assert.equal(cifrasTextos(cifrasSitio(juguete(), IDX)).tamano, "Hoy hay 2 libros de destino y 3 planes sugeridos, con 4 lecturas y 3 tramos, y la base de posgrado junta 2 materias.");
  assert.equal(t.comprueba, "«Comprobá» enlaza 10 problemas de examen distintos, clasificados uno por uno según la lectura o el tramo que evalúan.");
  assert.equal(t.problemas, "Hoy son 10 problemas distintos. Algunos sirven para más de una lectura o tramo: en total aparecen 12 veces, en 2 lecturas y 3 tramos.");
  assert.equal(t.pocos, "A lo sumo 4 por tramo y 5 por lectura. Si ningún problema le corresponde de verdad a una pieza, no lleva ninguno.");
  assert.equal(t.sol, "Son 3 los que enlazan la solución que publicó el departamento o la cátedra.");
  assert.equal(t.ref, "De los que no la tienen, 4 dicen dónde se prueba el resultado en un libro del sitio.");
});

prueba("cifrasTextos: tramos sin problemas, singulares y cada problema en un solo lugar", () => {
  const c = {...cifrasSitio(juguete()), tramos: 10, tramosCon: 3};
  assert.match(cifrasTextos(c).pocos, /: hoy 7 de los 10 tramos no tienen\.$/);
  const uno = cifrasTextos({libros: 1, planes: 1, lecturas: 1, tramos: 1, materias: 1, problemas: 1, lugares: 1, conSol: 1, conRef: 1, lecturasCon: 1, tramosCon: 0});
  assert.equal(uno.tamano, "Hoy hay 1 libro de destino y 1 plan sugerido, con 1 lectura y 1 tramo, y la base de posgrado junta 1 materia.");
  assert.equal(cifrasTextos({libros: null, planes: null, lecturas: 1, tramos: 1, materias: 0}).tamano, "Hoy hay 1 lectura y 1 tramo de los libros de destino.");
  assert.equal(uno.comprueba, "«Comprobá» enlaza 1 problema de examen, clasificado según la lectura o el tramo que evalúa.");
  assert.equal(uno.problemas, "Hoy hay 1 problema. Está en 1 lectura.");
  assert.equal(uno.sol, "Uno enlaza la solución que publicó el departamento o la cátedra.");
  assert.equal(uno.ref, "De los que no la tienen, uno dice dónde se prueba el resultado en un libro del sitio.");
});

prueba("cifrasTextos: una frase sin su dato queda vacía, y ninguna dice undefined, NaN o null", () => {
  const vacio = cifrasTextos(cifrasSitio({}));
  assert.deepEqual(vacio, {tamano: "", comprueba: "", problemas: "", pocos: "", sol: "", ref: ""});
  const sinProblemas = cifrasTextos(cifrasSitio({...juguete(), problemas: undefined}));
  assert.notEqual(sinProblemas.tamano, "");
  assert.equal(sinProblemas.comprueba + sinProblemas.problemas + sinProblemas.pocos + sinProblemas.sol + sinProblemas.ref, "");
  for (const t of [vacio, sinProblemas, cifrasTextos(cifrasSitio(juguete())), cifrasTextos(undefined)])
    for (const v of Object.values(t)) assert.doesNotMatch(v, /undefined|NaN|null|\[object/);
});

// The exam problems of every reading (data/lecturas.json) and of every tramo (the detail of each route, which still holds
// the tramos of every book), counted the way
// the generator says it counts them: distinct by link and name; with a solution if any place gives one; with «dónde se
// prueba» if, without a solution, any place gives one.
function contarReal() {
  const L = JSON.parse(fs.readFileSync(path.join(SITE, "data", "lecturas.json"), "utf8")), listas = {lecturas: [], tramos: []};
  for (const x of Object.values(L)) listas.lecturas.push((x.control || []).filter(c => c && typeof c === "object"));
  for (const f of fs.readdirSync(path.join(SITE, "data", "rutas")))
    for (const r of JSON.parse(fs.readFileSync(path.join(SITE, "data", "rutas", f), "utf8")).rows || [])
      listas.tramos.push((r.control || []).filter(c => c && typeof c === "object"));
  const vistos = new Map(), con = k => listas[k].filter(cs => cs.length);
  for (const cs of [...listas.lecturas, ...listas.tramos]) for (const c of cs) {
    const k = JSON.stringify([c.url, c.t]), v = vistos.get(k) || {sol: false, ref: false};
    v.sol = v.sol || !!c.sol; v.ref = v.ref || !!c.ref; vistos.set(k, v);
  }
  const vs = [...vistos.values()];
  return {distintos: vistos.size, lugares: [...listas.lecturas, ...listas.tramos].reduce((a, cs) => a + cs.length, 0),
    con_sol: vs.filter(v => v.sol).length, con_ref: vs.filter(v => v.ref && !v.sol).length,
    lecturas: con("lecturas").length, tramos: con("tramos").length,
    max_lectura: Math.max(0, ...listas.lecturas.map(cs => cs.length)), max_tramo: Math.max(0, ...listas.tramos.map(cs => cs.length))};
}

prueba("con los datos: lo que el generador cuenta de los problemas de examen es lo que hay en las lecturas y los tramos", () => {
  assert.deepEqual(indiceReal().problemas, contarReal());
});

prueba("con los datos: las cifras de «Acerca de» salen enteras, sin frases vacías", () => {
  const D = f => JSON.parse(fs.readFileSync(path.join(SITE, "data", f), "utf8"));
  const pr = indiceReal(), idx = {destinos: D("destinos.json"), planes: D("planes.json")}, c = cifrasSitio(pr, idx), t = cifrasTextos(c);
  assert.equal(c.libros, Object.keys(idx.destinos.libros).length);
  assert.equal(c.planes, idx.planes.planes.length);
  assert.equal(c.tramos, pr.rutas.reduce((a, r) => a + r.tramos.length, 0));
  assert.match(t.tamano, /^Hoy hay \d+ libros de destino y \d+ planes sugeridos, con \d+ lecturas y \d+ tramos, y la base de posgrado junta \d+ materias\.$/);
  assert.ok(c.problemas > 0 && c.lugares >= c.problemas && c.conSol + c.conRef <= c.problemas, JSON.stringify(c));
  for (const [k, v] of Object.entries(t)) assert.ok(v.length > 20 && !/undefined|NaN|null/.test(v), `${k}: ${v}`);
});
