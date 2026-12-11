// «Mi plan» (modelo v4, etapa D), lo puro de miplan-calculo.js con los datos reales: copiar un plan sugerido da, paso por
// paso, las cifras del generador (también el del examen); un cambio en el plan sugerido se avisa y se aplica o se ignora;
// los planes guardados se crean, se renombran, se duplican, se borran y se eligen; cada edición hace lo que dice y deja
// las cuentas como las da cadenaDe; el repaso nunca suma; los bloques del recorrido cortan en las paradas y suman lo
// que suma el plan; el perfil exportado vuelve igual; y el plan del usuario (el del apéndice A de la propuesta 2) da
// 2.366 y 2.652 h, más 132 h de la primera vuelta de Pinter.
"use strict";
const assert = require("assert/strict");
const fs = require("fs");
const path = require("path");
const {prueba, modelo, indiceReal, SITE} = require("./cargar.js");

const D = f => JSON.parse(fs.readFileSync(path.join(SITE, "data", f), "utf8"));
let CARGADO = false;
const datos = () => {
  modelo(indiceReal());
  if (!CARGADO) { PLANS = D("planes.json"); DESTS = D("destinos.json"); for (const p of PLANS.planes) PLAN_FULL[p.id] = D(`planes/${p.id}.json`); CARGADO = true }
};
const libro = b => DEST_FULL[b] || (DEST_FULL[b] = D(`destinos/${b}.json`));
const copia = (id, plan = mpVacio("p1")) => mpCopiar(plan, id, mpPasosDe(id, PLAN_FULL), mpParadasDe(id, PLAN_FULL), "agregar");
const horas = z => [z.minimo.horas, z.aconsejado.horas];
const fila = (x, s) => x.cadena.find(r => r.plan === s.de && r.id === s.id);

// The user's plan (DISENO / propuesta 2, appendix A): the three suggested plans, without the analysis exam, Folland
// whole after point-set topology (a stop), Hatcher for the fundamental group, and Pinter's first pass before point-set
// topology ∥ Artin 2, 6–7, the first contact with groups ("Pinter va justo antes" of step 4, in the appendix).
// vistas.js and tools/prueba_navegador.py use it too (it is exported).
function planDelUsuario() {
  datos();
  let plan = mpVacio("p1", "Mi plan");
  for (const id of ["fundamentos-analisis", "topologia-algebraica", "geometria-algebraica"]) plan = copia(id, plan);
  plan = mpSacar(plan, plan.pasos.find(s => s.id === "examen-analisis").uid);
  plan = mpAgregar(plan, {de: null, id: null, tipo: "d", d: "folland", t: mpTituloLibro("folland", null), R: mpLibroR(libro("folland").piezas), prefer: []});
  const f = plan.pasos[plan.pasos.length - 1].uid, tg = plan.pasos.find(s => s.id === "topologia-general").uid;
  plan = mpParadaSwitch(mpMoverA(plan, f, tg), f);
  plan = mpElegir(plan, plan.pasos.find(s => s.id === "grupo-fundamental").uid, 1);
  const v = PLAN_FULL["fundamentos-algebra"].vueltas[0];
  return mpAgregarVuelta(plan, {de: "fundamentos-algebra", t: v.t, piezas: v.piezas}, tg);
}

prueba("copiar cada plan sugerido a un plan vacío da las cifras del generador, paso por paso, con el repaso, las paradas y el total", () => {
  datos();
  let n = 0;
  for (const p of PLANS.planes) {
    if (p.grupo === "examen") continue;
    const x = PLAN_FULL[p.id], plan = copia(p.id), K = mpCalculo(plan);
    assert.deepEqual({minimo: K.minimo, aconsejado: K.aconsejado}, x.desde_cero, `${p.id}: desde cero`);
    K.pasos.forEach(({s, z}) => {
      const r = fila(x, s);
      assert.ok(r, `${p.id}: ${s.de}|${s.id} está en la cadena`);
      if (r.etapa_e) { assert.ok(z.e, `${p.id}, ${r.id}: la etapa E no suma`); return }
      n++;
      assert.deepEqual(horas(z), [r.minimo, r.aconsejado], `${p.id}, ${r.plan}/${r.id}`);
      assert.deepEqual(z.acumulado, r.acumulado, `${p.id}, ${r.id}: lo acumulado`);
      const own = x.pasos.find(q => r.plan === p.id && q.id === r.id);
      if (own) assert.deepEqual(z.repaso, own.repaso, `${p.id}, ${r.id}: el repaso`);
    });
    // what was left out adds nothing in either cost and has no review; the stops are the plan's, and its last step
    for (const r of x.cadena) if (!plan.pasos.some(s => s.de === r.plan && s.id === r.id)) assert.ok(!r.etapa_e && !r.minimo && !r.aconsejado && !r.repaso?.minimo && !r.repaso?.aconsejado, `${p.id}: ${r.plan}/${r.id} no agrega nada`);
    const stops = mpParadasDe(p.id, PLAN_FULL);
    for (const s of plan.pasos) if (stops.has(s.de + "|" + s.id)) assert.ok(s.parada, `${p.id}: parada en ${s.id}`);
    assert.ok(plan.pasos[plan.pasos.length - 1].parada, `${p.id}: el último paso es una parada`);
    assert.equal(plan.origen.length, 1);
  }
  assert.ok(n > 250, `${n} pasos`);
});

prueba("copiar el plan del examen da lo común del generador; copiar dos veces no repite pasos", () => {
  datos();
  const x = PLAN_FULL.examen, E = D("examenes.json"), F = D("materias.json");
  const rows = examenFilas(x.regla, E.bloques, x.regla.programas, (p, m) => marcaDe(F, p, m), (p, m) => fueraMarca(F, p, m));
  let plan = mpCopiar(mpVacio("p1"), "examen", mpDeExamen(rows), new Set(), "agregar");
  const K = mpCalculo(plan);
  assert.deepEqual({minimo: K.minimo, aconsejado: K.aconsejado}, x.lo_comun);
  assert.ok(plan.pasos.some(s => s.tipo === "en_paralelo"), "los bloques de a dos, en paralelo");
  const again = mpCopiar(plan, "examen", mpDeExamen(rows), new Set(), "agregar");
  assert.equal(again.pasos.length, plan.pasos.length);
  // a plan that continues another: the steps already there are not copied again
  plan = copia("topologia-algebraica", copia("fundamentos-topologia"));
  assert.equal(new Set(plan.pasos.map(mpClave)).size, plan.pasos.length);
  assert.deepEqual({minimo: mpCalculo(plan).minimo, aconsejado: mpCalculo(plan).aconsejado}, PLAN_FULL["topologia-algebraica"].desde_cero);
});

prueba("un cambio en el plan sugerido se avisa (lo que agrega, lo que saca, lo que cambia) y se aplica o se ignora", () => {
  datos();
  const id = "fundamentos-topologia", plan = copia(id), now0 = mpPasosDe(id, PLAN_FULL);
  assert.deepEqual(mpCambios(plan, () => now0), [], "sin cambios, no avisa");
  // the suggested plan changes: one step changes its pieces, one goes away, one is new
  assert.ok(now0.length >= 2);
  const now = mpClon(now0), ch = now[0], gone = now[now.length - 1];
  if (ch.tipo === "en_paralelo") { ch.partes[0].R = [...ch.partes[0].R, "l:lenguaje-y-demostracion"]; mpUnion(ch) }  // a part changes
  else ch.R = [...(ch.R || []), "l:lenguaje-y-demostracion"];
  now.splice(now.indexOf(gone), 1);
  now.push({de: id, id: "nuevo", tipo: "d", t: "Un paso nuevo", d: "materia:demostraciones", R: ["m:demostraciones"], prefer: []});
  const marked = mpParadaSwitch(plan, plan.pasos.find(s => mpClave(s) === mpClave(ch)).uid);  // your stop on the changed step
  const [c] = mpCambios(marked, k => k === id ? now : null);
  assert.equal(c.plan, id);
  assert.deepEqual(c.agrega.map(mpClave), [id + "|nuevo"]);
  assert.deepEqual(c.saca.map(x => x.clave), [mpClave(gone)]);
  assert.deepEqual(c.cambia.map(mpClave), [mpClave(ch)]);
  // ignore: the notice goes, the steps stay
  const ign = mpIgnorar(marked, id, now);
  assert.deepEqual(mpCambios(ign, () => now), []);
  assert.deepEqual(ign.pasos, marked.pasos);
  // apply: the steps follow the suggested plan; the changed one keeps its place, its uid and your stop
  const ap = mpAplicar(marked, id, now), cs = ap.pasos.find(s => mpClave(s) === mpClave(ch)), old = marked.pasos.find(s => mpClave(s) === mpClave(ch));
  assert.deepEqual(mpCambios(ap, () => now), []);
  assert.deepEqual(cs.R, ch.R);
  assert.equal(cs.uid, old.uid);
  assert.ok(cs.parada !== undefined || old.parada === undefined);
  assert.ok(!ap.pasos.some(s => mpClave(s) === mpClave(gone)) && ap.pasos.some(s => mpClave(s) === id + "|nuevo"));
});

prueba("los planes guardados: crear, renombrar, duplicar, elegir el activo y borrar; los datos raros se descartan", () => {
  datos();
  let P = mpNorm(null);
  assert.deepEqual(P, {activo: null, guardados: []});
  P = mpCrear(P, "Análisis");
  assert.equal(mpActivo(P).nombre, "Análisis");
  P = mpConPlan(P, copia("fundamentos-analisis", mpActivo(P)));
  P = mpCrear(P, "Análisis");
  assert.equal(mpActivo(P).nombre, "Análisis 2", "un nombre libre");
  assert.equal(P.guardados.length, 2);
  P = mpRenombrar(P, mpActivo(P).id, "  Topología  ");
  assert.equal(mpActivo(P).nombre, "Topología");
  P = mpRenombrar(P, mpActivo(P).id, "   ");
  assert.equal(mpActivo(P).nombre, "Topología", "un nombre vacío no cambia nada");
  P = mpActivar(P, "p1");
  P = mpDuplicar(P, "p1");
  const d = mpActivo(P);
  assert.equal(d.nombre, "Análisis (copia)");
  assert.deepEqual(d.pasos, P.guardados[0].pasos);
  assert.notEqual(d.id, "p1");
  P = mpBorrar(P, d.id);
  assert.equal(P.guardados.length, 2);
  assert.ok(P.guardados.some(p => p.id === P.activo), "borrar el activo elige otro");
  P = mpActivar(P, "no-existe");
  assert.ok(P.guardados.some(p => p.id === P.activo));
  // what comes from a file is checked: no plan without id, no step without uid, no unknown cost
  const raro = mpNorm({activo: "x", guardados: [{id: "x", nombre: "X", pasos: [{uid: "s1", tipo: "d", t: "A", R: ["l:a", 3]}, {t: "sin uid"}], costo: "barato"}, {nombre: "sin id"}, {id: "x"}]});
  assert.equal(raro.guardados.length, 1);
  assert.deepEqual(raro.guardados[0].pasos.map(s => s.uid), ["s1"]);
  assert.deepEqual(raro.guardados[0].pasos[0].R, ["l:a"]);
  assert.equal(raro.guardados[0].costo, "minimo");
});

prueba("cada edición: agregar, sacar, mover, cambiar la parada, elegir una opción, dejar solo esa, unir y separar; el total en paralelo no cambia", () => {
  datos();
  let plan = copia("fundamentos-analisis");
  const n = plan.pasos.length, K0 = mpCalculo(plan);
  // add a materia and a book up to a stop; take one out
  plan = mpAgregar(plan, {de: null, id: null, tipo: "d", d: "materia:galois", t: "Galois", R: ["m:galois"], prefer: []});
  assert.equal(plan.pasos.length, n + 1);
  assert.ok(mpTiene(plan, "materia:galois"));
  const H = libro("hatcher"), stop = (DESTS.libros.hatcher.paradas || [])[0];
  plan = mpAgregar(plan, {de: null, id: null, tipo: "d", d: "hatcher", t: mpTituloLibro("hatcher", null), R: mpLibroR(H.piezas), prefer: []}, 0);
  assert.equal(plan.pasos[0].d, "hatcher", "agregado al principio");
  const hu = plan.pasos[0].uid;
  if (stop) {
    const a = mpCalculo(plan).pasos[0].z.minimo.horas;
    plan = mpCambiarParada(plan, hu, -1, stop.hasta, H.piezas);
    assert.equal(plan.pasos[0].hasta, stop.hasta);
    assert.equal(plan.pasos[0].R[plan.pasos[0].R.length - 1], stop.hasta);
    assert.equal(mpCalculo(plan).pasos[0].z.minimo.horas, stop.minimo, "hasta la parada, desde cero: la cifra del generador");
    assert.ok(stop.minimo <= a);
    plan = mpCambiarParada(plan, hu, -1, null, H.piezas);
    assert.equal(plan.pasos[0].hasta, undefined);
  }
  // move: down, up, after another
  plan = mpMover(plan, hu, 1);
  assert.equal(plan.pasos[1].uid, hu);
  plan = mpMover(plan, hu, -1);
  assert.equal(plan.pasos[0].uid, hu);
  plan = mpMover(plan, hu, -1);
  assert.equal(plan.pasos[0].uid, hu, "el primero no sube más");
  const last = plan.pasos[plan.pasos.length - 1].uid;
  plan = mpMoverA(plan, hu, last);
  assert.equal(plan.pasos[plan.pasos.length - 1].uid, hu);
  plan = mpSacar(plan, hu);
  assert.ok(!mpTiene(plan, "hatcher"));
  plan = mpSacar(plan, plan.pasos.find(s => s.d === "materia:galois").uid);
  assert.deepEqual([mpCalculo(plan).minimo, mpCalculo(plan).aconsejado], [K0.minimo, K0.aconsejado], "sacar lo agregado vuelve al total");
  // uno de: choose, then keep only that option
  let t = copia("topologia-algebraica");
  const u = t.pasos.find(s => s.tipo === "uno_de");
  assert.ok(u, "Topología algebraica tiene un «uno de»");
  const e1 = mpElegir(t, u.uid, 1), z1 = mpCalculo(e1);
  assert.equal(e1.pasos.find(s => s.uid === u.uid).elegido, 1);
  const solo = mpSoloOpcion(e1, u.uid), s1 = solo.pasos.find(s => s.uid === u.uid);
  assert.equal(s1.tipo, u.opciones[1].etapa_e ? "etapa_e" : "d");
  assert.deepEqual([mpCalculo(solo).minimo, mpCalculo(solo).aconsejado], [z1.minimo, z1.aconsejado], "dejar solo la opción elegida no cambia el total");
  assert.deepEqual(mpElegir(t, u.uid, 9).pasos, t.pasos, "una opción que no existe no cambia nada");
  // join with the next and separate: the total does not change; a stop on either stays
  t = copia("fundamentos-algebra");
  const i = t.pasos.findIndex((s, j) => s.tipo === "d" && t.pasos[j + 1]?.tipo === "d");
  assert.ok(i >= 0);
  const a = t.pasos[i], b = t.pasos[i + 1], Kt = mpCalculo(t);
  const j = mpUnir(t, a.uid), sj = j.pasos[i];
  assert.equal(sj.tipo, "en_paralelo");
  assert.equal(j.pasos.length, t.pasos.length - 1);
  assert.deepEqual([mpCalculo(j).minimo, mpCalculo(j).aconsejado], [Kt.minimo, Kt.aconsejado], "en paralelo, el total no cambia");
  assert.deepEqual(sj.partes.map(p => p.de + "|" + p.id), [mpClave(a), mpClave(b)]);
  const sp = mpSeparar(j, sj.uid);
  assert.deepEqual(sp.pasos.map(mpClave), t.pasos.map(mpClave), "separar devuelve los dos pasos, con su plan y su id");
  assert.deepEqual([mpCalculo(sp).minimo, mpCalculo(sp).aconsejado], [Kt.minimo, Kt.aconsejado]);
  // a step in parallel from a suggested plan, separated, gets back each part's plan and id
  const g = copia("geometria-algebraica"), par = g.pasos.find(s => s.tipo === "en_paralelo");
  if (par) { const gs = mpSeparar(g, par.uid); assert.equal(gs.pasos.length, g.pasos.length + par.partes.length - 1) }
  // the stop switch, the costs and the ways through
  const ps = mpParadaSwitch(t, a.uid);
  assert.equal(!!ps.pasos[i].parada, !a.parada);
  assert.equal(mpConfig(t, "costo", "aconsejado").costo, "aconsejado");
  assert.equal(mpConfig(t, "costo", "otro").costo, t.costo);
  assert.equal(mpConfig(t, "recorrido", "libros-enteros").recorrido, "libros-enteros");
  assert.equal(mpConfig(t, "modo", "turnos").modo, "turnos");
});

prueba("una primera vuelta suma sus horas aparte, no cumple nada y va antes de su paso; si su paso se va, pasa al siguiente", () => {
  datos();
  let plan = copia("fundamentos-algebra");
  const artin = plan.pasos.find(s => s.id === "artin"), v = PLAN_FULL["fundamentos-algebra"].vueltas[0], K0 = mpCalculo(plan);
  plan = mpAgregarVuelta(plan, {de: "fundamentos-algebra", t: v.t, piezas: v.piezas}, artin.uid);
  assert.equal(plan.vueltas.length, 1);
  assert.deepEqual(mpAgregarVuelta(plan, {t: v.t, piezas: v.piezas}, artin.uid).vueltas.length, 1, "la misma vuelta no se agrega dos veces");
  const K = mpCalculo(plan);
  assert.deepEqual([K.minimo, K.aconsejado], [K0.minimo, K0.aconsejado], "no cambia el total del plan");
  assert.deepEqual([K.vueltasH.minimo, K.vueltasH.aconsejado], [v.minimo, v.aconsejado], "sus horas, las del generador");
  K.pasos.forEach((x, i) => assert.deepEqual(horas(x.z), horas(K0.pasos[i].z), "no cumple nada de lo que viene después"));
  const before = plan.pasos[plan.pasos.findIndex(s => s.uid === artin.uid) + 1];
  plan = mpSacar(plan, artin.uid);
  assert.equal(plan.vueltas[0].antes, before ? before.uid : plan.pasos[plan.pasos.length - 1].uid);
  assert.equal(mpSacarVuelta(plan, plan.vueltas[0].uid).vueltas.length, 0);
});

prueba("el repaso va aparte y nunca suma: ni al total, ni a lo hecho, en los dos costos; «libros enteros» suma los capítulos repetidos", () => {
  datos();
  let n = 0;
  for (const p of PLANS.planes) {
    if (p.grupo === "examen") continue;
    const plan = copia(p.id), K = mpCalculo(plan);
    const sum = m => K.pasos.reduce((a, x) => a + (x.z.e ? 0 : x.z[m].horas), 0);
    assert.equal(sum("minimo"), K.minimo, `${p.id}: el mínimo es la suma de lo que agrega cada paso`);
    assert.equal(sum("aconsejado"), K.aconsejado, `${p.id}: el aconsejado también`);
    for (const x of K.pasos) if (!x.z.e) for (const k of [...x.z.rm]) assert.ok(!x.z.nuevos.minimo.has(k), `${p.id}: ${k} es repaso y no es nuevo`);
    for (const k of [...K.U]) for (const x of K.pasos) if (!x.z.e && x.z.rm.has(k)) assert.ok(K.pasos.some(y => !y.z.e && y.z.nuevos.minimo.has(k)), `${p.id}: ${k}`);
    if (K.repaso.minimo || K.repaso.aconsejado) n++;
    // everything done except the review: done is the total; the review alone done: nothing
    const all = pagesOfSet(K.U), rep = pagesOfSet(new Set(K.pasos.flatMap(x => x.z.e ? [] : [...x.z.rm].filter(k => !K.U.has(k)))));
    assert.equal(mpHecho(K, "minimo", pg => all.has(pg)).hecho, K.minimo, `${p.id}: todo hecho`);
    const soloRep = mpHecho(K, "minimo", pg => rep.has(pg) && !all.has(pg));
    assert.equal(soloRep.hecho, 0, `${p.id}: el repaso hecho no suma a lo hecho`);
    assert.ok(K.entero.minimo >= K.minimo && K.entero.aconsejado >= K.aconsejado, `${p.id}: libros enteros`);
  }
  assert.ok(n >= 5, `${n} planes con repaso`);
});

prueba("los bloques del recorrido cortan en las paradas, cada página una vez, y suman el total y las primeras vueltas", () => {
  datos();
  const plan = planDelUsuario(), K = mpCalculo(plan);
  for (const modo of ["secuencial", "turnos"]) for (const costo of ["minimo", "aconsejado"]) for (const target of [60, 120, 250]) {
    const q = {...plan, modo, costo}, T = mpTurnos(q, K, target), tot = costo === "minimo" ? K.minimo + K.vueltasH.minimo : K.aconsejado + K.vueltasH.aconsejado;
    assert.ok(Math.abs(T.horas - tot) <= 0.02 * tot, `${modo}, ${costo}, ${target}: ${T.horas} ≈ ${tot}`);
    // segments: one per stop (and the end), in order; no block mixes two
    const stops = plan.pasos.map((s, i) => s.parada || i === plan.pasos.length - 1 ? i : -1).filter(i => i >= 0);
    assert.equal(T.segmentos.length, stops.length, `${modo}: un segmento por parada`);
    let seg = 0;
    for (const b of T.bloques) { assert.ok(b.seg >= seg, `${modo}: los segmentos en orden`); seg = b.seg }
    // what comes before a stop is placed before what comes after it
    const segOf = new Map(); T.bloques.forEach(b => b.piezas.forEach(x => { if (!x.repaso) segOf.set(x.k, b.seg) }));
    K.pasos.forEach((x, i) => { if (x.z.e) return; const sg = stops.findIndex(j => j >= i); for (const k of x.z.nuevos[costo]) assert.equal(segOf.get(k), sg, `${modo}: ${k} en el segmento de su paso`) });
    // each piece once; blocks of about `target` hours
    const ks = T.bloques.flatMap(b => b.piezas.filter(x => !x.repaso).map(x => x.k));
    assert.equal(new Set(ks).size, ks.length, `${modo}: cada pieza una vez`);
    for (const b of T.bloques) assert.ok(b.h <= target * 1.15 + 60, `${modo}: un bloque de ${b.h} h`);
  }
  // no turn for the core of the base: every piece of the blocks is in the plan or its first passes
  const T = mpTurnos(plan, K, 120), en = new Set([...K.U, ...plan.vueltas.flatMap(v => [...mpCalculo(plan).vueltas[0].nuevos.minimo])]);
  for (const b of T.bloques) for (const x of b.piezas) if (!x.repaso) assert.ok(en.has(x.k), `${x.k}: está en el plan`);
  // «libros enteros»: each book's chapters of review are back in its lane, marked and without hours (without the user's
  // changes, Hatcher 1.1–1.3 are review after the fundamental group of the base)
  let tres = mpVacio("p1");
  for (const id of ["fundamentos-analisis", "topologia-algebraica", "geometria-algebraica"]) tres = copia(id, tres);
  const K3 = mpCalculo(tres), A = mpTurnos(tres, K3, 120), E = mpTurnos({...tres, recorrido: "libros-enteros"}, K3, 120), r = E.bloques.flatMap(b => b.piezas.filter(x => x.repaso));
  assert.ok(K3.entero.minimo > K3.minimo);
  assert.ok(r.length > 0 && r.every(x => x.h === 0), "los capítulos de repaso, sin horas");
  assert.ok(r.every(x => K3.pasos.some(y => y.propio.minimo.has(x.k))), "solo los del propio libro");
  assert.ok(Math.abs(E.horas - A.horas) < 1e-6, "el repaso no suma horas al recorrido");
});

prueba("el perfil exportado vuelve igual al importarlo, con todos los planes guardados", () => {
  datos();
  let P = mpCrear(mpNorm(null), "Mi plan");
  P = mpConPlan(P, planDelUsuario());
  P = mpCrear(P, "Examen");
  P = mpConPlan(P, copia("fundamentos-compleja", mpActivo(P)));
  const file = JSON.parse(JSON.stringify({v: 2, marcas: {"l:a": true}, perfil: {horas: "15", planes: P}}));
  assert.deepEqual(mpNorm(file.perfil.planes), P);
  assert.deepEqual(mpNorm(mpNorm(file.perfil.planes)), P, "normalizar dos veces no cambia nada");
  for (const p of P.guardados) assert.deepEqual(mpCalculo(mpNorm(file.perfil.planes).guardados.find(q => q.id === p.id)).minimo, mpCalculo(p).minimo);
});

prueba("el plan del usuario da las cifras del apéndice A: 2.366 y 2.652 h, más 132 h de Pinter, con sus paradas", () => {
  datos();
  const plan = planDelUsuario(), K = mpCalculo(plan);
  assert.deepEqual([K.minimo, K.aconsejado], [2366, 2652]);
  assert.deepEqual([K.vueltasH.minimo, K.vueltasH.aconsejado], [132, 132]);
  const acc = K.pasos.filter(x => x.s.parada).map(x => [x.z.acumulado.minimo, x.z.acumulado.aconsejado]);
  // the stops of the appendix: MIRA (623), Folland (973), Hatcher (1.267/1.293), Shafarevich (1.744/1.974), Vakil 21
  // (2.224/2.510), and the end, Vakil 29
  assert.deepEqual(acc, [[623, 623], [973, 973], [1267, 1293], [1744, 1974], [2224, 2510], [2366, 2652]]);
  // each step adds what the appendix's table says
  assert.deepEqual(K.pasos.map(x => horas(x.z)), [[98, 98], [319, 319], [206, 206], [185, 185], [165, 165], [92, 92], [202, 228], [89, 89], [388, 592], [480, 536], [142, 142]]);
  // Pinter goes right before point-set topology ∥ Artin 2, 6–7, and comes first in the blocks of its stretch
  assert.equal(K.vueltas.length, 1);
  assert.equal(K.pasos[K.vueltas[0].i].s.id, "topologia-general");
  const T = mpTurnos(plan, K, 120), b = T.bloques.filter(x => x.seg === T.bloques.find(y => y.item.tipo === "vuelta").seg);
  assert.equal(b[0].item.tipo, "vuelta", "la primera vuelta abre su tramo");
  assert.equal(K.entero.minimo, K.minimo, "sin repaso propio de un libro, «libros enteros» da lo mismo");
  assert.deepEqual([K.repaso.minimo, K.repaso.aconsejado], [0, 96]);
});

module.exports = {planDelUsuario};
