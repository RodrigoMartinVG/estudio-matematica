// El nivel de cada materia y su ficha (modelo v4, etapa C; DECISIONES-V3.md, sección 16): el generador mide el nivel con
// los temarios de progtool/examenes.json y lo explica en data/materias.json. La página agrupa la base por nivel, marca el
// borde (las de calificación entre 2,5 y 3 de 5) y escribe la ficha: los exámenes que toman la materia, los problemas de
// su camino por clase de examen y sus horas desde cero. Con los datos reales, cuenta lo mismo que el generador.
"use strict";
const assert = require("assert/strict");
const fs = require("fs");
const path = require("path");
const {prueba, modelo, indiceReal, detalle, SITE} = require("./cargar.js");

const leer = f => JSON.parse(fs.readFileSync(path.join(SITE, "data", f), "utf8"));
const FICHAS = leer("materias.json"), EXAMS = leer("examenes.json");

prueba("los cuatro niveles, cada uno con materias; cada materia tiene su ficha y su porqué", () => {
  const I = indiceReal(), n = {};
  for (const m of I.materias) {
    n[m.nivel] = (n[m.nivel] || 0) + 1;
    const f = FICHAS[m.id];
    assert.ok(f, `${m.id}: sin ficha`);
    assert.ok(typeof f.nivel_por === "string" && f.nivel_por.length > 10, `${m.id}: sin nivel_por`);
  }
  assert.deepEqual(Object.keys(n).sort(), ["area", "calificacion", "especialidad", "grado"]);
  assert.equal(Object.keys(FICHAS).length, I.materias.length);
});

prueba("el umbral: las de calificación suman al menos 2,5 de 5 en los temarios generales, y ninguna otra llega", () => {
  const gen = new Set(EXAMS.programas.filter(p => p.clase === "general").map(p => p.id));
  assert.equal(gen.size, 5);
  for (const m of indiceReal().materias) {
    const f = FICHAS[m.id];
    const s = (f.piden || []).filter(x => gen.has(x.p) && typeof x.marca === "number").reduce((a, x) => a + x.marca, 0);
    assert.equal(Math.round(100 * s), Math.round(100 * f.puntaje), `${m.id}: el puntaje no es la suma de sus marcas`);
    assert.equal(s >= EXAMS.umbral, m.nivel === "calificacion", `${m.id}: ${s} de 5, nivel ${m.nivel}`);
  }
});

prueba("el borde: las de calificación con menos de 3 de 5, y solo ellas, llevan la marca en el índice y en la ficha", () => {
  assert.ok(indiceReal().materias.some(m => m.borde), "ninguna materia en el borde");
  for (const m of indiceReal().materias) {
    const b = m.nivel === "calificacion" && FICHAS[m.id].puntaje < EXAMS.borde;
    assert.equal(!!m.borde, b, m.id);
    assert.equal(!!FICHAS[m.id].borde, b, m.id);
  }
});

prueba("los bloques del examen: cada materia de calificación en uno, con lo común (3 o más de 5) y lo que piden algunos", () => {
  const I = indiceReal(), cal = I.materias.filter(m => m.nivel === "calificacion").map(m => m.id).sort();
  const en = EXAMS.bloques.flatMap(b => [...b.comun, ...b.algunos]).sort();
  assert.deepEqual(en, cal);
  for (const b of EXAMS.bloques) {
    for (const id of b.comun) assert.ok(FICHAS[id].puntaje >= 3, id);
    for (const id of b.algunos) assert.ok(FICHAS[id].puntaje < 3, id);
    for (const h of Object.values(b.horas)) assert.ok(h.minimo.horas <= h.aconsejado.horas, b.id);
  }
  assert.equal(EXAMS.calificacion.comun.length + EXAMS.calificacion.algunos.length, cal.length);
});

prueba("verifTxt: los problemas de examen del camino, por clase, sin contar dos veces el mismo", () => {
  modelo(indiceReal());
  const clases = {G: {t: "Calificación general"}, P3: {t: "Part III"}, C: {t: "Final de curso"}};
  assert.equal(verifTxt({problemas: {G: [["l:a", 0], ["l:a", 1]], P3: [["l:b", 0]], C: [["l:b", 1]]}}, clases),
    "4 problemas de examen en su camino: 2 de calificación general, 1 de Part III y 1 de final de curso.");
  assert.equal(verifTxt({problemas: {G: [["l:a", 0]]}}, clases), "1 problema de examen en su camino: 1 de calificación general.");
  assert.equal(verifTxt({}, EXAMS.clases), "Todavía no hay problemas de examen en su camino.");
  // the page's own count, from the readings' texts and the detail of the routes and of the books without one, is the generator's
  const LECD = leer("lecturas.json"), det = {}, rows = p => (det[p.id] || (det[p.id] = detalle(p))).rows;
  const control = k => {
    if (k.startsWith("l:")) return (LECD[k.slice(2)] || {}).control || [];
    const x = tramoOf(k), r = rows(x.p).find(y => y.id === x.r.id) || {};
    return r.control || [];
  };
  for (const m of indiceReal().materias) {
    const seen = new Set();
    for (const k of m.camino) for (const c of control(k).filter(c => c && typeof c === "object")) seen.add(c.t + "\u0000" + c.url);
    const n = Object.values(FICHAS[m.id].problemas || {}).reduce((a, ps) => a + ps.length, 0);
    assert.equal(n, seen.size, `${m.id}: ${n} problemas en la ficha, ${seen.size} en su camino`);
  }
});

prueba("examenesTxt: los temarios que toman una materia, enteros y en parte, los de grado y los que la dan por sabida", () => {
  const progs = [{id: "Hv", t: "Harvard", clase: "general"}, {id: "St", t: "Stanford", clase: "general"}, {id: "UA", t: "UCLA (áreas)", clase: "general"},
                 {id: "Bk", t: "Berkeley", clase: "grado"}, {id: "UB", t: "UCLA (Basic)", clase: "grado"}];
  assert.equal(examenesTxt({piden: [{p: "Hv", marca: 0.5}, {p: "St", marca: 1}, {p: "UA", marca: 1}]}, progs), "Calificaciones generales: Stanford y UCLA (áreas); en parte, Harvard.");
  assert.equal(examenesTxt({piden: [{p: "Hv", marca: 0.5}, {p: "Bk", marca: 1}, {p: "UB", marca: 0.5}, {p: "St", marca: "supone"}]}, progs),
    "Calificaciones generales: en parte, Harvard. Referencias de grado: Berkeley; en parte, UCLA (Basic). La da por sabida: Stanford.");
  assert.equal(examenesTxt({piden: [], examenes_de_area: [{t: "UCLA, lógica", url: "https://x"}]}, progs), "Examen de área: «UCLA, lógica».");
  assert.equal(examenesTxt({piden: [], examenes_de_area: [{t: "A, b"}, {t: "C"}]}, progs), "Exámenes de área: «A, b» y «C».");
  assert.equal(examenesTxt({}, progs), "Ningún temario de calificación la toma.");
  // with the real data: a materia of calificacion names the general exams that take it
  for (const m of indiceReal().materias.filter(m => m.nivel === "calificacion")) assert.match(examenesTxt(FICHAS[m.id], EXAMS.programas), /^Calificaciones generales: /, m.id);
});

prueba("horasTxt: desde cero, el mínimo y, si suma, lo aconsejado", () => {
  const h = FICHAS.medida.desde_cero.minimo;
  assert.equal(horasTxt(FICHAS.medida), `Desde cero, con todo lo que pide antes: ${nf(h.paginas)} pág., unas ${nf(h.horas)} h.`);
  assert.equal(horasTxt({desde_cero: {minimo: {paginas: 10, horas: 5}, aconsejado: {paginas: 20, horas: 9}}}),
    "Desde cero, con todo lo que pide antes: 10 pág., unas 5 h; con lo que se aconseja leer antes, unas 9 h.");
  // every materia costs something from scratch, Lenguaje y demostración too (it is what is read, not left out)
  for (const m of indiceReal().materias) {
    const d = FICHAS[m.id].desde_cero;
    assert.ok(d.minimo.horas > 0 && d.aconsejado.horas >= d.minimo.horas, `${m.id}: desde cero ${JSON.stringify(d)}`);
  }
});
