// Los tramos que cambian de identificador (una meta que pasa a otra edición): `applyRenames` lleva las marcas y las
// notas de las claves viejas a las nuevas una sola vez, con las tablas de data/indice.json (`renombres`, que arma el
// generador desde progtool/renombres/).
"use strict";
const assert = require("assert/strict");
const {prueba, modelo, indiceReal} = require("./cargar.js");

const T = [{id: "x1-a-x2", pasa: {"t:x2:1": ["t:x1:1"], "t:x2:2": ["t:x1:1", "t:x1:2"]}, notas: {"t:x2:3": ["t:x1:3"]}}];
const datos = (marcas, notas = {}, extra = {}) => ({v: 2, marcas, notas, practicada: {"t:x1:1": "2026-01-02"}, ...extra});

prueba("una clave nueva queda marcada si todas sus viejas lo estaban, con la última fecha", () => {
  const r = applyRenames(datos({"t:x1:1": "2026-01-05", "t:x1:2": "2026-02-01"}), T, "2026-12-06");
  assert.equal(r.changed, true);
  assert.equal(r.data.marcas["t:x2:1"], "2026-01-05");
  assert.equal(r.data.marcas["t:x2:2"], "2026-02-01");
  assert.equal(r.data.marcas["t:x1:1"], "2026-01-05");  // las marcas viejas quedan guardadas
  assert.deepEqual(r.data.renombres, {"x1-a-x2": "2026-12-06"});
  assert.deepEqual(r.data.practicada, {"t:x1:1": "2026-01-02"});  // ejercicios y controles no pasan
});

prueba("con una sola de sus viejas marcada, la clave nueva no se marca", () => {
  const r = applyRenames(datos({"t:x1:2": "2026-02-01"}), T, "2026-12-06");
  assert.equal("t:x2:2" in r.data.marcas, false);
  assert.equal("t:x2:1" in r.data.marcas, false);
});

prueba("las notas pasan, también las de la tabla «notas», sin repetirse", () => {
  const r = applyRenames(datos({}, {"t:x1:1": "duda A", "t:x1:3": "duda C", "t:x2:2": "mía"}), T, "2026-12-06");
  assert.equal(r.data.notas["t:x2:1"], "duda A");
  assert.equal(r.data.notas["t:x2:2"], "mía\n\nduda A");
  assert.equal(r.data.notas["t:x2:3"], "duda C");
  assert.equal("t:x2:3" in r.data.marcas, false);
});

prueba("una tabla se aplica una vez: desmarcar después no se deshace", () => {
  const una = applyRenames(datos({"t:x1:1": "2026-01-05"}), T, "2026-12-06").data;
  delete una.marcas["t:x2:1"];
  const otra = applyRenames(una, T, "2026-12-07");
  assert.equal(otra.changed, false);
  assert.equal(otra.data, una);
  assert.equal("t:x2:1" in otra.data.marcas, false);
});

prueba("sin claves viejas en el progreso no cambia nada ni se anota la tabla", () => {
  const d = datos({"l:otra": "2026-01-01"});
  const r = applyRenames(d, T, "2026-12-06");
  assert.equal(r.changed, false);
  assert.equal(r.data, d);
  assert.equal(applyRenames(d, [], "2026-12-06").data, d);
});

prueba("las tablas del sitio llevan a piezas que existen y vienen de claves que ya no están", () => {
  const ind = indiceReal();
  modelo(ind);
  const vivo = k => TRAMO_OF.has(k) || (k.startsWith("l:") && k.slice(2) in LEC);
  const mal = [];
  for (const t of ind.renombres || []) {
    for (const [nk, ks] of [...Object.entries(t.pasa), ...Object.entries(t.notas || {})]) {
      if (!vivo(nk)) mal.push(`${t.id}: ${nk} no existe`);
      for (const k of ks) if (vivo(k)) mal.push(`${t.id}: ${k} todavía existe`);
    }
  }
  assert.deepEqual(mal, []);
});
