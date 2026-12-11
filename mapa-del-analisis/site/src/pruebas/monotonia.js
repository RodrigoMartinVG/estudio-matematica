// La monotonía del repaso (etapa E, A4): sumar un destino a un plan nunca baja el aconsejado de otro. Se prueba con
// todos los pares de destinos: los 51 libros de progtool/destinos.json (45 destinos de libro, con Shafarevich t. 2 y
// Bump adentro del libro del que son parte, y los 4 que se leen como materia, por su materia) y los bloques del examen,
// hasta lo común y hasta todo (como los arma el plan del examen). Cada par, de dos maneras: en cadena (uno
// después del otro, como dos pasos de un plan) y en paralelo (un solo paso con los dos, como «Mi plan» en paralelo).
//
// Quedan dos clases de casos, y no son un error:
// - Cambia la forma que se elige de una materia o de una equivalencia (la misma excepción que la prueba de las materias en
//   cierre.js): el mínimo elige formas, no busca la más barata. Topología y geometría, sola, lee Hatcher 1.1–1.3; después
//   de Hatcher *3-manifolds*, que trae la lectura de Lee del grupo fundamental, esa forma ya está y Hatcher 1.1–1.3 es
//   repaso. Se mira en el mínimo y en el aconsejado: lo que el mínimo elige es una forma entera en él, aunque el
//   aconsejado complete otra (cuando una pieza aconseja leer antes una primera pasada, como Aluffi VII con Artin).
// - Un paso anterior completó una forma de una materia y vuelve repaso lo que el paso, solo, leía de otra forma en parte:
//   Matsumura solo lee Aluffi III.1–III.7 (lo pide el producto tensorial de Aluffi) al lado del camino de Módulos; después
//   de Atiyah–Macdonald, que completa ese camino, son repaso (799 h solo, 754 h después). Adentro de un paso, en cambio, una
//   forma leída en parte no es repaso. Se probó hacerla repaso también ahí, y vuelve el error de antes (H191): sumar una
//   materia que completa una forma baja el aconsejado de otra que leía la otra forma en parte (Álgebra homológica con
//   Módulos, 425 → 379 h). Esto pasa solo cuando lo de antes ya está, casi entero, en lo que el paso lee solo.
// Lo que sí se arregló (A4): adentro de un paso, cuando dos formas de una materia están enteras, una queda y la otra es
// repaso, como en una equivalencia. Antes se contaban las dos: «todo» de Álgebra leía Módulos por Artin y por Aluffi, y
// después de Atiyah–Macdonald bajaba de 2945 a 2868 h.
"use strict";
const assert = require("assert/strict");
const fs = require("fs");
const path = require("path");
const {prueba, modelo, indiceReal, SITE} = require("./cargar.js");

const datos = f => JSON.parse(fs.readFileSync(path.join(SITE, "data", f), "utf8"));

// The goals: each book destination by its pieces, each book read as a materia by its materia, each exam block up to lo
// común and up to todo.
function destinos() {
  const D = datos("destinos.json"), ex = datos("planes/examen.json"), out = [];
  for (const b of Object.keys(D.libros)) out.push({id: b, R: datos(`destinos/${b}.json`).piezas});
  for (const m of Object.keys(D.materias || {})) out.push({id: "m:" + m, R: ["m:" + m]});
  for (const b of ex.bloques) {
    out.push({id: b.id + ", lo común", R: [...b.comun.map(m => "m:" + m), ...(b.fuera_comun || [])]});
    out.push({id: b.id + ", todo", R: [...[...b.comun, ...b.algunos.map(a => a.m)].map(m => "m:" + m), ...(b.fuera || [])]});
  }
  return out;
}
// The form chosen of each materia and equivalence in a set: the first one that is whole there.
const formas = S => new Map(optKeys().map(z => [z, mOpts(z).findIndex(f => f.length && f.every(k => S.has(k)))]).filter(([, i]) => i >= 0));
// The first class: a form whole in X (the goal alone) gives way to another in Y (with the other goal), and is not whole there.
const cambia1 = (X, Y) => { const fy = formas(Y); return [...formas(X)].some(([z, i]) => fy.has(z) && fy.get(z) !== i && !mOpts(z)[i].every(q => Y.has(q))) };
const cambiaForma = (x, mn, ac) => cambia1(x.mn, mn) || cambia1(x.ac, ac);
// The second class, in a chain: what the goal alone counts and the chain does not is review in its step: a piece of a
// form of a materia that the goal alone reads in part, while another form is whole before (in `antes`) and in the goal
// alone, or a piece that only those use (it comes with their review: Aluffi III.1–III.4, for III.5–III.7).
const formaEnParte = (X, Y, rep, antes) => {
  const falta = [...X].filter(k => !Y.has(k));
  const parte = k => MATS.some(m => { const fs = mOpts("m:" + m.id).filter(f => f.length);
    return fs.some(f => f.includes(k) && !f.every(q => X.has(q)) && fs.some(g => g !== f && !g.includes(k) && g.every(q => antes.has(q) && X.has(q)))) });
  const trae = k => [...X].filter(x => (USES[x] || []).includes(k)).every(x => falta.includes(x));
  return falta.some(parte) && falta.every(k => rep.has(k) && (parte(k) || trae(k)));
};

prueba("sumar un destino a un plan nunca baja el aconsejado de otro: todos los pares de destinos y bloques, en cadena y en paralelo", () => {
  modelo(indiceReal());
  const ds = destinos(), solo = new Map(ds.map(d => [d.id, pasoDe(d.R, [])])), off = [];
  let n = 0, formas1 = 0, parte = 0;
  for (const a of ds) {
    const za = solo.get(a.id);
    for (const b of ds) {
      if (a === b) continue;
      n++;
      // in a chain: b after a, as two steps of a plan (cadenaDe)
      const zb = pasoDe(b.R, [], za.mn, za.ac), total = za.aconsejado.horas + zb.aconsejado.horas, x = solo.get(b.id);
      if (total < x.aconsejado.horas) {
        const Y = new Set([...za.ac, ...zb.ac]);
        if (cambiaForma(x, new Set([...za.mn, ...zb.mn]), Y)) formas1++;
        else if (formaEnParte(x.ac, Y, zb.ra, za.ac)) parte++;
        else off.push(`${a.id}, después ${b.id}: ${total} h < ${x.aconsejado.horas} h de ${b.id} solo`);
      }
      // in parallel: one step with both, each pair once
      if (a.id >= b.id) continue;
      const z = pasoDe([...new Set([...a.R, ...b.R])], []);
      for (const y of [a, b]) {
        const s = solo.get(y.id);
        if (z.aconsejado.horas < s.aconsejado.horas && !cambiaForma(s, z.mn, z.ac)) off.push(`${a.id} ∥ ${b.id}: ${z.aconsejado.horas} h < ${s.aconsejado.horas} h de ${y.id} solo`);
        else if (z.aconsejado.horas < s.aconsejado.horas) formas1++;
      }
    }
  }
  assert.ok(ds.length >= 57 && n >= 57 * 56, `${ds.length} destinos, ${n} pares`);
  assert.deepEqual(off, []);
  // the two classes stay few: a new case of either is worth a look (today: 16 changes of form and 4 forms read in part)
  assert.ok(formas1 <= 24 && parte <= 6, `${formas1} cambios de forma y ${parte} formas leídas en parte`);
});
