// Las horas de una ruta por partes (`hoursSplit`, `hoursLine`): con los datos reales, lo propio, el resto de la base y lo
// que trae de cada ruta que pide suman su costo desde cero, y la frase de la cabecera dice esas mismas cifras.
"use strict";
const assert = require("assert/strict");
const {prueba, modelo, indiceReal} = require("./cargar.js");

const plain = h => h.replace(/<[^>]+>/g, "").replace(/(\d)\.(?=\d{3})/g, "$1");  // «1.844» → «1844»

prueba("hoursSplit: lo propio, la base y cada ruta pedida suman el costo desde cero, en todas las rutas", () => {
  modelo(indiceReal());
  for (const p of PROGS) {
    const s = hoursSplit(p), sum = s.propias + s.base + s.rutas.reduce((a, x) => a + x.h - x.dentro, 0);
    assert.equal(sum, s.total, `${p.id}: ${s.propias} + ${s.base} + rutas = ${sum}, no ${s.total}`);
    for (const x of s.rutas) assert.ok(x.h > 0 && x.dentro >= 0 && x.dentro <= x.h, `${p.id}: ${x.q.id} trae ${x.h} h (${x.dentro} en sus unidades)`);
    assert.deepEqual(usedRoutes(p).map(q => q.id).sort(), s.rutas.map(x => x.q.id).sort(), `${p.id}: usedRoutes`);
  }
});

prueba("hoursSplit: los casos del veredicto (Simpléctica y Lie, 19 h de Representaciones; Formas modulares, 357 h de Aritmética)", () => {
  modelo(indiceReal());
  const of = (id, r) => hoursSplit(PROGS.find(p => p.id === id)).rutas.find(x => x.q.id === r) || {};
  assert.equal(of("simplectica", "representaciones").h, 19);
  assert.equal(of("lie", "representaciones").h, 19);
  assert.equal(of("lie", "representaciones").dentro, 19);  // Lie lee los grupos lineales como unidad propia
  assert.equal(of("formas-modulares", "aritmetica").h, 357);
  assert.equal(of("algebras-operadores", "analisis-funcional").h, 122);
  assert.equal(of("analisis-estocastico", "analisis-funcional").h, 225);
});

prueba("hoursLine: la frase de la cabecera dice las cifras de hoursSplit, y suman el total", () => {
  modelo(indiceReal());
  for (const p of PROGS) {
    const s = hoursSplit(p), t = plain(hoursLine(p));
    if (s.total <= s.propias) { assert.equal(t, "", p.id); continue }
    const m = /^Desde cero, unas (\d+) h: (.*)\.$/.exec(t);
    assert.ok(m, `${p.id}: ${t}`);
    assert.equal(+m[1], s.total, p.id);
    // the numbers outside parentheses add up to the total (inside them, the part of its own hours from another route)
    const outside = m[2].replace(/\([^)]*\)/g, ""), nums = (outside.match(/\b\d+\b/g) || []).map(Number);
    assert.equal(nums.reduce((a, b) => a + b, 0), s.total, `${p.id}: ${t}`);
    for (const x of s.rutas) assert.ok(t.includes(x.q.tag), `${p.id}: no nombra ${x.q.tag}`);
  }
  const lie = plain(hoursLine(PROGS.find(p => p.id === "lie")));
  assert.match(lie, /propias \(de ellas, 19 de Representaciones\)/);
  const fm = plain(hoursLine(PROGS.find(p => p.id === "formas-modulares")));
  assert.match(fm, /\(de ellas, 89 de Superficies\)/);
  assert.match(fm, /172 más de Superficies\./);
});

prueba("hoursLine: una ruta de juguete, con lo que trae de otra y sin base", () => {
  modelo({rutas: [
    {id: "a", tag: "A", units: [], tramos: [], costo: {horas_propias: 10, horas_desde_cero: 10}, resumen: {base: {fuerte: [], puntual: [], horas: 0}, rutas: {fuerte: [], puntual: []}}},
    {id: "b", tag: "B", units: [], tramos: [], costo: {horas_propias: 5, horas_desde_cero: 12}, resumen: {base: {fuerte: [], puntual: [], horas: 0}, rutas: {fuerte: [{r: "a", piezas: 1, horas: 7}], puntual: []}}},
  ], lecturas: {}, materias: [], grafo: {}});
  assert.equal(hoursLine(PROGS[0]), "");
  assert.equal(plain(hoursLine(PROGS[1])), "Desde cero, unas 12 h: 5 propias y 7 de A.");
  assert.deepEqual(usedRoutes(PROGS[1]).map(q => q.id), ["a"]);
});
