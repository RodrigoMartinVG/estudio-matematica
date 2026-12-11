// Los planes sugeridos y los destinos (modelo v4, etapa D), lo puro de destinos-calculo.js con los datos reales: la página
// vuelve a calcular cada paso de cada plan (cadenaDe) y da las cifras del generador (progtool/planes.py), paso por paso,
// con el repaso y los totales; el plan del examen, con los programas de su regla, da lo común y todo; cada destino da su
// mínimo, su aconsejado, su repaso y las cifras de sus paradas. Y adónde lleva cada enlace viejo a una ruta.
"use strict";
const assert = require("assert/strict");
const fs = require("fs");
const path = require("path");
const {prueba, modelo, indiceReal, SITE} = require("./cargar.js");

const D = f => JSON.parse(fs.readFileSync(path.join(SITE, "data", f), "utf8"));
const RD = JSON.parse(fs.readFileSync(path.join(SITE, "..", "progtool", "rutas_destino.json"), "utf8")).rutas;
const indices = () => { PLANS = D("planes.json"); DESTS = D("destinos.json") };

prueba("cadenaDe: cada paso de cada plan suma lo que dice el generador, en el mínimo, en el aconsejado y en el repaso", () => {
  modelo(indiceReal()); indices();
  let n = 0;
  for (const p of PLANS.planes) {
    if (p.grupo === "examen") continue;
    const x = D(`planes/${p.id}.json`), C = cadenaDe(x.cadena), off = x.cadena.length - x.pasos.length;
    assert.equal(C.pasos.length, x.cadena.length, p.id);
    x.cadena.forEach((r, i) => {
      const z = C.pasos[i];
      if (r.etapa_e) { assert.ok(z.e, `${p.id}, ${r.id}: un paso de la etapa E no se calcula`); return }
      n++;
      assert.deepEqual([z.minimo.horas, z.aconsejado.horas], [r.minimo, r.aconsejado], `${p.id}, paso ${r.plan}/${r.id}`);
      assert.deepEqual(z.acumulado, r.acumulado, `${p.id}, ${r.id}: lo acumulado`);
    });
    x.pasos.forEach((r, i) => { if (!r.etapa_e) assert.deepEqual(C.pasos[off + i].repaso, r.repaso, `${p.id}, ${r.id}: el repaso`) });
    assert.deepEqual({minimo: C.minimo, aconsejado: C.aconsejado}, x.desde_cero, `${p.id}: desde cero`);
    assert.deepEqual({minimo: C.minimo - x.base.minimo, aconsejado: C.aconsejado - x.base.aconsejado}, x.despues, `${p.id}: después de lo que continúa`);
    // the index carries the same figures as the plan
    assert.deepEqual([p.desde_cero, p.despues], [x.desde_cero, x.despues], `${p.id}: el índice`);
  }
  assert.ok(n > 250, `${n} pasos`);
});

prueba("cadenaDe: un paso de la etapa E se muestra y no suma; «uno de» cuenta la opción elegida", () => {
  modelo(indiceReal()); indices();
  const conE = PLANS.planes.filter(p => p.grupo !== "examen" && D(`planes/${p.id}.json`).cadena.some(r => r.etapa_e));
  assert.ok(conE.length > 0, "algún plan tiene un paso de la etapa E");
  for (const p of conE) {
    const x = D(`planes/${p.id}.json`), C = cadenaDe(x.cadena);
    x.cadena.forEach((r, i) => { if (r.etapa_e) { assert.ok(C.pasos[i].e && !r.R, `${p.id}, ${r.id}`); assert.ok(!("minimo" in r), `${p.id}, ${r.id}: sin horas`) } });
  }
  // Fundamentos de topología: el grupo fundamental por Lee (141 h, el elegido) o por Hatcher (92 h)
  const x = D("planes/fundamentos-topologia.json"), r = x.pasos.find(s => s.tipo === "uno_de");
  assert.equal(r.elegido, 0);
  assert.deepEqual(r.opciones.map(o => o.minimo), [141, 92]);
  assert.equal(r.minimo, r.opciones[0].minimo);
  // each option, computed after the earlier steps, costs what the generator says
  const C = cadenaDe(x.cadena), i = x.cadena.findIndex(s => s.id === r.id), U = new Set(), UA = new Set();
  for (const z of C.pasos.slice(0, i)) { z.mn.forEach(k => U.add(k)); z.ac.forEach(k => UA.add(k)) }
  for (const o of r.opciones) assert.equal(pasoDe(o.R, o.prefer, U, UA).minimo.horas, o.minimo, o.t);
});

prueba("el plan del examen: con los programas de su regla, la página da lo común, cada paso y todo como el generador", () => {
  modelo(indiceReal()); indices();
  const x = D("planes/examen.json"), E = D("examenes.json"), F = D("materias.json");
  const rows = examenFilas(x.regla, E.bloques, x.regla.programas, (p, m) => marcaDe(F, p, m), (p, m) => fueraMarca(F, p, m));
  assert.deepEqual(rows.map(r => [r.id, r.tipo, r.R]), x.pasos.map(r => [r.id, r.tipo, r.R]));
  const C = cadenaDe(rows);
  assert.deepEqual(C.pasos.map(z => [z.minimo.horas, z.aconsejado.horas]), x.pasos.map(r => [r.minimo, r.aconsejado]));
  assert.deepEqual({minimo: C.minimo, aconsejado: C.aconsejado}, x.lo_comun);
  const T = examenTodo(rows, C.U);
  assert.deepEqual({minimo: T.minimo.horas, aconsejado: T.aconsejado.horas, materias: T.materias, fuera: T.fuera}, x.todo);
  // since stage E (A6): «todo» shows apart what the programs ask outside their materias, and both add up to it
  for (const c of ["minimo", "aconsejado"]) assert.equal(x.todo.materias[c] + x.todo.fuera[c], x.todo[c], c);
  assert.ok(x.todo.fuera.minimo > 0 && x.todo.materias.minimo >= x.lo_comun.minimo, "lo de fuera suma, y las materias no bajan de lo común");
  // its second step adds less in the advised cost than in the minimum: what the first brought as advised (the page explains it)
  assert.ok(x.pasos[1].aconsejado < x.pasos[1].minimo);
  // with one program only, the blocks it does not evaluate are left out
  const one = examenFilas(x.regla, E.bloques, ["UN"], (p, m) => marcaDe(F, p, m), (p, m) => fueraMarca(F, p, m));
  assert.ok(one.every(r => r.bloques.every(b => b.evalua.length === 1 && b.evalua[0] === "UN")));
});

prueba("los destinos: el mínimo, el aconsejado, el repaso y las paradas de cada libro son los del generador", () => {
  modelo(indiceReal()); indices();
  for (const b of Object.keys(DESTS.libros)) {
    const x = D(`destinos/${b}.json`), z = pasoDe(x.piezas, []), e = DESTS.libros[b];
    assert.deepEqual([z.minimo, z.aconsejado], [x.minimo, x.aconsejado], b);
    assert.deepEqual(z.repaso, x.repaso, `${b}: el repaso`);
    assert.deepEqual([e.minimo, e.aconsejado], [x.minimo, x.aconsejado], `${b}: el índice`);
    for (const p of x.paradas) {
      const y = pasoDe(x.piezas.slice(0, x.piezas.indexOf(p.hasta) + 1), []);
      assert.deepEqual([y.minimo.horas, y.aconsejado.horas], [p.minimo, p.aconsejado], `${b}, parada ${p.hasta}`);
    }
    // the list: in each mode, every piece of the set, each after what it uses; the stops are on it
    for (const m of ["minimo", "aconsejado"]) {
      const L = destinoLista(x, m), S = m === "minimo" ? z.mn : z.ac;
      assert.deepEqual(new Set(L.lista), S, `${b}, ${m}`);
      const pos = new Map(L.lista.map((k, i) => [k, i]));
      for (const k of L.lista) for (const [y, w, t] of reqOf(k)) if (w === "fuerte" && (!t || t === "usa" || t === "libro") && pos.has(y)) assert.ok(pos.get(y) < pos.get(k), `${b}, ${m}: ${y} antes que ${k}`);
      assert.equal(L.paradas.length, x.paradas.length, `${b}: las paradas están en la lista del ${m}`);
      // the marks of the list (tipoRowHTML): the advised ones and the review, in the mode that has them
      const tp = (x.tipos || {})[m] || {};
      for (const k of L.lista) if (tp[k]) assert.equal(tp[k].t, "aconsejada", `${b}, ${m}: ${k}`);
      for (const k of L.repaso) assert.equal((tp[k] || {}).t, "repaso", `${b}, ${m}: ${k} es repaso`);
    }
  }
});

prueba("la madurez de pieza en pieza (etapa E, A3): cada pieza aconsejada de cada destino tiene su cadena, y la ficha la dice", () => {
  modelo(indiceReal()); indices();
  // the advised cost follows the maturity of every piece of the minimum and of what is advised, not only the goal's:
  // every advised piece has its chain from the goal, of `usa` and `madurez` links, and in some the advice comes from a
  // piece that is not the goal's (Diamond–Shurman 8.1–8.4 uses Silverman V, which advises the finite fields first)
  let n = 0, hondas = [];
  for (const b of Object.keys(DESTS.libros)) {
    const x = D(`destinos/${b}.json`), z = pasoDe(x.piezas, []);
    for (const [k, t] of Object.entries((x.tipos || {}).aconsejado || {})) {
      if (t.t !== "aconsejada") continue;
      n++;
      const c = (x.por_que || {})[k];
      assert.ok(c && c.length >= 2 && x.piezas.includes(c[0][0]), `${b}: ${k} no tiene su cadena desde la meta`);
      assert.ok(c.slice(1).every(l => l[1] === "usa" || l[1] === "madurez") && c.some(l => l[1] === "madurez"), `${b}: la cadena de ${k}`);
      assert.ok(z.ac.has(k) && !z.mn.has(k), `${b}: ${k} está en el aconsejado y no en el mínimo`);
      if (c.findIndex((l, i) => i && l[1] === "madurez") >= 2) hondas.push([b, x, z, k]);
    }
  }
  assert.ok(n > 0 && hondas.length > 0, `${n} piezas aconsejadas, ${hondas.length} por la madurez de una pieza que no es de la meta`);
  const [b, x, z, k] = hondas[0], c = x.por_que[k];
  const txt = porQueHTML(destinoCtx(b, x, z, "aconsejado"), k).replace(/<[^>]+>/g, "");
  assert.ok(txt.includes("aconseja leer antes") && txt.includes(", que "), txt);
  assert.ok(c.every(l => txt.includes(pieceA(l[0], destinoCtx(b, x, z, "aconsejado")).replace(/<[^>]+>/g, ""))), txt);
});

prueba("un tramo opcional no suma al destino (etapa E): sale de sus piezas, salvo que otra pieza lo use, y va aparte", () => {
  modelo(indiceReal()); indices();
  let n = 0, quedan = 0;
  for (const b of Object.keys(DESTS.libros)) {
    const x = D(`destinos/${b}.json`), z = pasoDe(x.piezas, []), opc = x.opcionales || [];
    const sin = x.piezas.filter(k => !(MAT[MAT_OF[k]].opcionales || []).includes(k)), w = pasoDe(sin, []);
    // the optional tramos that stay are in the minimum anyway: the figures are those of the destination without them
    assert.deepEqual([z.minimo, z.aconsejado], [w.minimo, w.aconsejado], `${b}: los opcionales que quedan no cambian las cifras`);
    quedan += x.piezas.length - sin.length;
    for (const k of opc) {
      n++;
      assert.ok((MAT[MAT_OF[k]].opcionales || []).includes(k), `${b}: ${k} es opcional en su materia`);
      assert.ok(!x.piezas.includes(k) && !z.mn.has(k), `${b}: ${k} no está en el mínimo`);
      for (const m of ["minimo", "aconsejado"]) { const L = destinoLista(x, m); assert.ok(L.opcionales.includes(k) || L.lista.includes(k) || L.repaso.includes(k), `${b}, ${m}: ${k} se ve`) }
    }
  }
  assert.ok(n >= 1 && quedan >= 1, `${n} opcionales aparte y ${quedan} que otra pieza usa`);
});

prueba("rutaHash: cada ruta lleva adonde dice progtool/rutas_destino.json, con su unidad o su tramo", () => {
  modelo(indiceReal()); indices();
  const want = x => { const [k, id] = x.split(/:(.*)/); return (k === "plan" ? "plan/" : k === "destino" ? "destino/" : "materia/") + id };
  for (const [rid, x] of Object.entries(RD)) {
    assert.equal(rutaHash(rid), want(x.lleva_a), rid);
    const q = PROGS.find(p => p.id === rid);
    if (!q) continue;
    for (const u of q.units) {
      const h = rutaHash(rid, String(u.n));
      assert.equal(rutaHash(rid, u.lectura), h, `${rid}/${u.lectura}`);
      assert.ok(h === `${want(x.lleva_a)}/l:${u.lectura}` || h === `materia/${x.lleva_a.slice(8)}/${u.lectura}`, `${rid}/${u.n}: ${h}`);
    }
    for (const r of q.tramos || []) {
      const h = rutaHash(rid, r.id);
      assert.equal(rutaHash(rid, metaKey(q, r).slice(rid.length + 1)), h, `${rid}: «meta:…»`);
      const d = destinoDeLibro(libroDe("t:" + r.id));
      assert.ok(d, `${r.id}: su libro es un destino o una materia`);
      assert.equal(h, d.m ? `materia/${d.m}/t:${r.id}` : `destino/${d.d}/t:${r.id}`, r.id);
      // and the piece is there: in its destination's pieces or its optional tramos (stage E), or in its materia
      if (d.d) { const x = D(`destinos/${d.d}.json`); assert.ok(x.piezas.includes("t:" + r.id) || (x.opcionales || []).includes("t:" + r.id), `${r.id} en ${d.d}`) }
      else assert.equal(matOf("t:" + r.id).id === d.m || MAT[d.m] !== undefined, true);
    }
  }
  assert.equal(rutaHash("no-existe"), null);
  assert.equal(rutaHash("mira", "no-es-nada"), "plan/fundamentos-analisis");
  // a tramo of a book that is part of another goes to the other's page (Bump, in Hall's)
  assert.deepEqual(destinoDeLibro("bump_lie"), {d: "hall_lie2"});
  assert.deepEqual(destinoDeLibro("munkres"), {m: "topologia-general"});
});

prueba("pieceHash: una lectura va a su materia; un tramo, al destino de su libro", () => {
  modelo(indiceReal()); indices();
  assert.equal(pieceHash("l:lenguaje-y-demostracion"), "materia/demostraciones/lenguaje-y-demostracion");
  assert.equal(pieceHash("t:hatcher:1.3"), "destino/hatcher/t:hatcher:1.3");
  for (const k of TRAMO_OF.keys()) assert.match(pieceHash(k), /^(destino\/[^/]+|materia\/[^/]+)\/t:/, k);
  // before the index loads, a tramo names its own book (applyHash sends it on)
  DESTS = null;
  assert.equal(pieceHash("t:munkres:2"), "destino/munkres/t:munkres:2");
});
