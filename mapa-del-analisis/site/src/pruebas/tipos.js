// Los tipos de requisito, las equivalencias y los dos costos (modelo v4, etapa A; DECISIONES-V3.md, sección 14): el
// mínimo sigue los requisitos que se usan (`usa`); el aconsejado suma lo que conviene leer antes (`madurez`); lo que solo
// se consulta no suma en ninguno. Una equivalencia (`e:`) se cumple con cualquiera de sus formas, y lo que repite otra
// forma de algo que ya está es repaso: va aparte, no suma y no trae requisitos. Con los datos reales, la página calcula lo
// mismo que el generador.
"use strict";
const assert = require("assert/strict");
const {prueba, modelo, indiceReal, SITE} = require("./cargar.js");
const datos = f => JSON.parse(require("fs").readFileSync(require("path").join(SITE, "data", f), "utf8"));
// A book destination from scratch, as its page shows it (destinos.js): its file, what pasoDe computes and the context its
// pieces are shown in, in one mode. Until stage D these tests went over the routes (`planStep`, data/rutas/<id>.json).
const destino = (b, modo = "aconsejado") => { const x = datos(`destinos/${b}.json`), z = pasoDe(x.piezas, []); return {x, z, ctx: destinoCtx(b, x, z, modo)} };

const lec = (t, book, a, b) => ({t, main: [{book, label: "", a, b, n: b - a + 1}], horas: (b - a + 1) / 2});
// g, la meta de r1, usa a y b, aconseja leer antes d y consulta h; k usa el tema X, que tiene dos formas: b (que pide a)
// o c. r2 lee c y después k.
const INDICE = {
  lecturas: {
    a: lec("A", "A", 1, 10), b: lec("B", "A", 11, 30), c: lec("C", "C", 1, 40),
    d: lec("D", "D", 1, 16), g: lec("G", "G", 1, 20), h: lec("H", "H", 1, 8),
    k: lec("K", "K", 1, 12), "lenguaje-y-demostracion": lec("Lenguaje", "L", 1, 100),
  },
  materias: [{id: "demostraciones", t: "Lenguaje y demostración", camino: ["l:lenguaje-y-demostracion"]}],
  equivalencias: [{id: "x", t: "Tema X", formas: [{t: "B", piezas: ["l:b"]}, {t: "*Libro C*", piezas: ["l:c"]}], por: "Las dos cubren X."}],
  grafo: {
    "l:g": [["l:a", "fuerte"], ["l:b", "fuerte"], ["l:d", "fuerte", "madurez", "Conviene haber visto D."], ["l:h", "puntual", "consulta", "Se consulta H."]],
    "l:b": [["l:a", "fuerte"]],
    "l:k": [["e:x", "fuerte"]],
  },
  rutas: [
    {id: "r1", tag: "R1", units: [{lectura: "g"}], tramos: [], pasos: [], objetivo: ["l:g"], secuencia: ["l:a", "l:b", "l:d", "l:g"],
     tipos: {"l:d": {t: "aconsejada", por: ["Conviene haber visto D."]}, "l:h": {t: "consulta", por: ["Se consulta H."]}},
     por_que: {"l:d": [["l:g"], ["l:d", "madurez"]], "l:a": [["l:g"], ["l:b", "usa"], ["l:a", "usa"]]}},
    {id: "r2", tag: "R2", units: [{lectura: "c"}, {lectura: "k"}], tramos: [], pasos: [], objetivo: ["l:c", "l:k"], secuencia: ["l:c", "l:k"]},
  ],
  cero: {k: "l:lenguaje-y-demostracion"},
};
const S = (...ks) => new Set(ks.map(k => "l:" + k));
const sorted = s => [...s].sort();

prueba("closureOf: con `usa` sigue solo lo que se usa; sin él suma lo aconsejado; lo consultado, nunca", () => {
  modelo(INDICE);
  assert.deepEqual(sorted(closureOf("l:g", {usa: true})), ["l:a", "l:b"]);
  assert.deepEqual(sorted(closureOf("l:g")), ["l:a", "l:b", "l:d"]);
});

prueba("pickOpt: una equivalencia trae su primera forma si no hay nada, y nada si alguna forma ya está", () => {
  modelo(INDICE);
  assert.deepEqual(pickOpt("e:x", new Set()), ["l:b"]);
  assert.deepEqual(pickOpt("e:x", S("c")), []);
  assert.deepEqual(pickOpt("e:x", S("b")), []);
  assert.deepEqual(pickOpt("e:x", new Set(), null, S("c")), ["l:c"]);  // la forma que la ruta lee como propia
});

prueba("minimoDe y aconsejadoDe: el mínimo sin lo aconsejado; el aconsejado, con todo lo del mínimo", () => {
  modelo(INDICE);
  const pos = new Map(INDICE.rutas[0].secuencia.map((k, i) => [k, i]));
  const m = minimoDe(["l:g"], new Set(), S("g"), pos), a = aconsejadoDe(["l:g"], new Set(), S("g"), pos);
  assert.deepEqual(sorted(m.mn), ["l:a", "l:b", "l:g"]);
  assert.deepEqual(sorted(a.ac), ["l:a", "l:b", "l:d", "l:g"]);
  assert.equal(m.rm.size + a.ra.size, 0);
  for (const k of m.mn) assert.ok(a.ac.has(k), k);
});

// Desde la etapa C, una pieza puede ser el repaso de su materia (Munkres 1, Durrett 1, tom Dieck 11…): repite algo que el
// camino supone. No entra en el aconsejado por madurez; si algo la usa, entra en el mínimo como cualquier pieza.
prueba("el papel de repaso: no entra en el aconsejado por madurez, y sí en el mínimo si algo la usa", () => {
  const conRepaso = {...INDICE, materias: [...INDICE.materias, {id: "m", t: "M", camino: ["l:a"], repaso: ["l:d"]}]};
  modelo(conRepaso);
  const pos = new Map(INDICE.rutas[0].secuencia.map((k, i) => [k, i]));
  const a = aconsejadoDe(["l:g"], new Set(), S("g"), pos);
  assert.deepEqual(sorted(a.ac), ["l:a", "l:b", "l:g"]);
  assert.deepEqual(sorted(a.ra), ["l:d"]);
  assert.deepEqual(sorted(closureOf("l:g")), ["l:a", "l:b", "l:d"]);  // el orden de las listas la sigue poniendo antes
  // si la meta la usa, está en el mínimo (y en el aconsejado), y no es repaso
  modelo({...conRepaso, grafo: {...conRepaso.grafo, "l:g": [["l:a", "fuerte"], ["l:b", "fuerte"], ["l:d", "fuerte"]]}});
  const m = minimoDe(["l:g"], new Set(), S("g"), pos), b = aconsejadoDe(["l:g"], new Set(), S("g"), pos);
  assert.ok(m.mn.has("l:d") && b.ac.has("l:d") && !b.ra.has("l:d"));
});

prueba("el papel de repaso, con los datos reales: tom Dieck 11 es el repaso de Álgebra homológica básica para llegar a Hatcher", () => {
  modelo(indiceReal());
  const {z, ctx} = destino("hatcher"), k = "l:homologica-para-topologia";
  assert.ok(REPASO.has(k) && matOf(k).id === "homologica");
  assert.equal(tipoOf(ctx, k), "repaso");
  assert.ok(!z.ac.has(k) && z.ra.has(k));
  assert.match(tipoRowHTML(ctx, k), /Es el repaso de la materia <a href="#materia\/homologica">Álgebra homológica básica<\/a>/);
  // Lee, *Complex Manifolds* uses it (chapter 5): it is in that destination's minimum
  assert.ok(destino("lee_cm").z.mn.has(k));
});

prueba("repasoDe: lo que repite una forma que ya está es repaso, y no trae lo que pide", () => {
  modelo(INDICE);
  // con c hecho (la otra forma del tema X), b es repaso: no está en el mínimo, y a, que solo pedía b... sigue, porque g
  // también la usa
  const m = minimoDe(["l:g"], S("c"), S("g"), new Map());
  assert.deepEqual(sorted(m.rm), ["l:b"]);
  assert.deepEqual(sorted(m.mn), ["l:a", "l:g"]);
  // dentro de un mismo paso, una equivalencia con sus dos formas deja la propia y la otra es repaso
  assert.deepEqual(sorted(repasoDe(S("b", "c", "a"), new Set(), new Map(), S("c"))), ["l:b"]);
});

// Desde la etapa C, el repaso trae lo que su forma necesita: lo que usa una pieza de repaso y no está en el cierre, si es a
// su vez otra forma de algo completo en el mínimo, también es repaso, aparte y sin sumar (Aluffi III.1–III.4, que lee
// antes Aluffi III.5–III.7, cuando Artin ya está). Dos formas de una materia pueden compartir piezas (Aluffi IV está en
// los dos caminos de Grupos y anillos): lo que comparten no cuenta para decir que la otra está completa.
const TRAE = {
  lecturas: {p: lec("P", "P", 1, 10), s: lec("S", "S", 1, 10), q1: lec("Q1", "Q", 1, 8), q2: lec("Q2", "Q", 9, 20), n: lec("N", "N", 1, 6),
             r: lec("R", "R", 1, 14), g: lec("G", "G", 1, 20), z: lec("Z", "Z", 1, 4), "lenguaje-y-demostracion": lec("Lenguaje", "L", 1, 100)},
  materias: [{id: "demostraciones", t: "Lenguaje y demostración", camino: ["l:lenguaje-y-demostracion"]},
             {id: "m", t: "M", camino: ["l:p", "l:s"], alternativas: [{piezas: ["l:q1", "l:q2", "l:s"]}]},
             {id: "nn", t: "N", camino: ["l:n"], alternativas: [{piezas: ["l:r"]}]}],
  equivalencias: [],
  grafo: {"l:g": [["l:p", "fuerte"], ["l:n", "fuerte"], ["l:r", "fuerte", "madurez", "Conviene una primera pasada por R."]],
          "l:r": [["l:q2", "fuerte"], ["l:z", "fuerte"]], "l:q2": [["l:q1", "fuerte"]]},
  rutas: [{id: "t1", tag: "T1", units: [{lectura: "g"}], tramos: [], pasos: [], objetivo: ["l:g"], secuencia: ["l:p", "l:n", "l:q1", "l:q2", "l:r", "l:g"]}],
  cero: {k: "l:lenguaje-y-demostracion"},
};

prueba("repasoTrae: lo que usa una pieza de repaso, si repite algo que el mínimo ya trae, es repaso; lo que no, no se trae", () => {
  modelo(TRAE);
  const pos = new Map(TRAE.rutas[0].secuencia.map((k, i) => [k, i]));
  const a = aconsejadoDe(["l:g"], new Set(), S("g"), pos);
  assert.deepEqual(sorted(a.mn), ["l:g", "l:n", "l:p"]);
  assert.deepEqual(sorted(a.ac), ["l:g", "l:n", "l:p"]);  // los dos costos, como antes
  // r repite N (el mínimo trae n); q2 la usa r y q1 la usa q2: son de la otra forma de M, cuyo camino sin lo compartido (p)
  // está en el mínimo. z, que r también usa, no es forma de nada: no es repaso ni entra en ningún costo
  assert.deepEqual(sorted(a.ra), ["l:q1", "l:q2", "l:r"]);
  assert.deepEqual(otraForma("l:q2", a.mn), ["m:m"]);
  assert.deepEqual(otraForma("l:z", a.mn), []);
  assert.deepEqual(otraForma("l:s", a.mn), []);  // s está en las dos formas: no repite nada
  // sin p en el mínimo, M no está, y lo que r usa de ella no es repaso
  modelo({...TRAE, grafo: {...TRAE.grafo, "l:g": [["l:n", "fuerte"], ["l:r", "fuerte", "madurez", "Conviene."]]}});
  assert.deepEqual(sorted(aconsejadoDe(["l:g"], new Set(), S("g"), pos).ra), ["l:r"]);
});

prueba("repasoTrae, con los datos reales: Aluffi III.1–III.4 vuelve como repaso donde Aluffi III.5–III.7 lo es, y Brezis repasa MIRA 10", () => {
  modelo(indiceReal());
  const k = "t:aluffi0:iii.1-iii.4";
  for (const b of ["hatcher", "milnor_stasheff"]) {
    const {z} = destino(b);
    assert.ok(z.ra.has(k) && z.ra.has("t:aluffi0:iii.5-iii.7") && !z.ac.has(k), b);
  }
  const {x, ctx} = destino("hatcher");
  assert.deepEqual(x.tipos.aconsejado[k].para, ["t:aluffi0:iii.5-iii.7"]);
  assert.match(tipoRowHTML(ctx, k).replace(/<a href="#destino\/[^"]*">|<\/a>(?=, que)/g, ""), /Es repaso porque la usa Aluffi III\.5–III\.7, que también es repaso, y repite lo que esta lista ya trae de la materia <a href="#materia\/grupos-anillos">Grupos y anillos<\/a>\./);
  // Shafarevich advises it directly: it is in its advised cost, not in the review
  assert.ok(destino("bag1").z.ac.has(k));
  // Brezis: Brezis 1–6 is a form of Banach–Hilbert, so MIRA 10, which its chapters advise reading before, is the other
  // form: review in the advised cost, outside both costs
  const br = destino("brezis"), m = "t:mira:10";
  assert.ok(br.z.ra.has(m) && !br.z.ac.has(m) && !br.z.mn.has(m));
  assert.deepEqual(br.x.tipos.aconsejado[m].de, ["m:banach-hilbert"]);
  assert.match(tipoRowHTML(br.ctx, m), /Es otra forma de la materia <a href="#materia\/banach-hilbert">/);
});

// Desde la etapa E, un requisito puede pedir el principio del camino de una materia, hasta una pieza ({"m", "hasta"}, la
// clave «m:<id>@<pieza>»): se cumple con cualquier forma de la materia, cortada después de esa pieza si la tiene, o entera
// si no. No es una materia: el repaso se juzga solo contra las formas enteras de las materias y las equivalencias.
const HASTA_IDX = {
  lecturas: {p1: lec("P1", "P", 1, 10), p2: lec("P2", "P", 11, 20), p3: lec("P3", "P", 21, 40), s: lec("S", "S", 1, 30),
             u: lec("U", "U", 1, 10), v: lec("V", "V", 1, 10), "lenguaje-y-demostracion": lec("Lenguaje", "L", 1, 100)},
  materias: [{id: "demostraciones", t: "Lenguaje y demostración", camino: ["l:lenguaje-y-demostracion"]},
             {id: "q", t: "Q", camino: ["l:p1", "l:p2", "l:p3"], alternativas: [{piezas: ["l:s"]}]}],
  equivalencias: [],
  grafo: {"l:u": [["m:q@l:p2", "fuerte"]], "l:v": [["m:q", "fuerte"]], "l:p2": [["l:p1", "fuerte"]], "l:p3": [["l:p2", "fuerte"]]},
  rutas: [],
  cero: {k: "l:lenguaje-y-demostracion"},
};

prueba("«hasta» en un requisito: el principio del camino, o una forma entera, y nunca repaso por un principio hecho", () => {
  modelo(HASTA_IDX);
  assert.deepEqual(mOpts("m:q@l:p2"), [["l:p1", "l:p2"], ["l:s"]]);
  assert.deepEqual(matIdDe("m:q@l:p2"), "q");
  assert.equal(pieceShort("m:q@l:p2"), "Q, hasta P2");
  assert.deepEqual(sorted(closureOf("l:u", {usa: true})), ["l:p1", "l:p2"]);  // no trae P3
  assert.deepEqual(sorted(closureOf("l:v", {usa: true})), ["l:p1", "l:p2", "l:p3"]);
  assert.deepEqual(pickOpt("m:q@l:p2", S("s")), []);  // la otra forma, entera, también lo cumple
  assert.deepEqual(pickOpt("m:q@l:p2", S("p1", "p2")), []);
  // con P1 y P2 hechos, el principio está, pero Q no: S no es repaso (sí, con Q entera), y V todavía pide P3
  assert.deepEqual(sorted(minimoDe(["l:s"], S("p1", "p2"), new Set(), new Map()).rm), []);
  assert.deepEqual(sorted(minimoDe(["l:s"], S("p1", "p2", "p3"), new Set(), new Map()).rm), ["l:s"]);
  assert.deepEqual(sorted(minimoDe(["l:v"], S("p1", "p2"), new Set(), new Map()).mn), ["l:p3", "l:v"]);
  // con S hecho, U no trae nada y el principio del camino de Q no se lee
  assert.deepEqual(sorted(minimoDe(["l:u"], S("s"), new Set(), new Map()).mn), ["l:u"]);
  // las formas que trae el generador (data/indice.json, `hasta`) mandan
  modelo({...HASTA_IDX, hasta: {"m:q@l:p2": [["l:p1", "l:p2"], ["l:s"]]}});
  assert.deepEqual(mOpts("m:q@l:p2"), [["l:p1", "l:p2"], ["l:s"]]);
  // la materia se abre «en parte» para lo que pide su principio
  modelo({...HASTA_IDX, materias: [...HASTA_IDX.materias, {id: "w", t: "W", camino: ["l:u", "l:v"]}]});
  assert.deepEqual(abreDe("q").pide, [{m: "w", como: "entera"}]);
  modelo({...HASTA_IDX, materias: [...HASTA_IDX.materias, {id: "w", t: "W", camino: ["l:u"]}]});
  assert.deepEqual(abreDe("q").pide, [{m: "w", como: "parte"}]);
});

prueba("Mi plan: el repaso va aparte, una vez, y no suma; en el aconsejado, lo que se aconseja suma", () => {
  modelo(INDICE);
  // the two routes' readings as two steps of «Mi plan», in each order
  const paso = (uid, R) => ({uid, tipo: "d", t: uid, R, prefer: []}), plan = pasos => ({...mpVacio("p1"), pasos});
  const K = mpCalculo(plan([paso("s1", ["l:c", "l:k"]), paso("s2", ["l:g"])]));
  assert.deepEqual([...K.pasos[1].z.rm], ["l:b"]);  // R2 ya trae c: el b de R1 es repaso
  const h = (...ks) => costoDe(ks.map(k => "l:" + k)).horas;
  assert.ok(h("b") > 0);
  assert.equal(K.pasos[1].z.repaso.minimo, h("b"));
  assert.equal(K.minimo, h("c", "k") + h("a", "g"));  // sin b; cada paso redondea lo suyo, como el generador
  assert.equal(K.aconsejado, h("c", "k") + h("a", "g", "d"));  // y d, aconsejada
  assert.equal(K.repaso.minimo, h("b"));
  // en el otro orden, R1 lee b, y c, que es unidad de R2, repite la otra forma del tema X: es repaso (como Evans 5–6
  // después de Brezis 8–9); k usa el tema X, y lo tiene con b
  const o = mpCalculo(plan([paso("s1", ["l:g"]), paso("s2", ["l:c", "l:k"])]));
  assert.deepEqual([...o.pasos[0].z.rm], []);
  assert.deepEqual([...o.pasos[1].z.rm], ["l:c"]);
  assert.ok(!o.U.has("l:c") && o.U.has("l:k"));
});

prueba("coverage: una forma hecha cubre la otra, que cuenta como hecha sin tildarse", () => {
  modelo(INDICE);
  PROG.done = {"l:c": true};
  const cov = coverage(), st = pieceStatus("l:b", cov);
  assert.equal(st.state, "auto");
  assert.equal(st.eq.id, "x");
  assert.deepEqual(st.form.piezas, ["l:c"]);
  assert.ok(!PROG.done["l:b"]);
  assert.match(eqCubre(st), /^Cuenta como hecha porque marcaste <i>Libro C<\/i>, que vale igual: las dos son formas de «Tema X»\. No queda tildada\.$/);
  assert.equal(pieceStatus("l:a", cov).state, "none");  // lo que pide la otra forma no queda cubierto
  PROG.done = {};
  assert.equal(pieceStatus("l:b", coverage()).state, "none");
});

prueba("textos: la marca de cada pieza, su porqué y la cadena desde la meta", () => {
  modelo(INDICE);
  const p = PROGS.find(q => q.id === "r1"), plain = h => h.replace(/<[^>]+>/g, "");
  assert.equal(tipoOf(p, "l:d"), "aconsejada");
  assert.equal(tipoOf(p, "l:a"), "");
  assert.match(tipoChipHTML(p, "l:d"), />aconsejada</);
  assert.match(tipoChipHTML(p, "l:h"), />para consultar</);
  assert.equal(tipoChipHTML(p, "l:a"), "");
  assert.equal(plain(tipoRowHTML(p, "l:d")), "AconsejadaConviene leer esto antes de G, aunque no es imprescindible: Conviene haber visto D. Por eso está en el aconsejado y no en el mínimo.");
  assert.equal(plain(tipoRowHTML(p, "l:h")), "Para consultarSe consulta H. Se tiene a mano mientras se lee: no suma horas.");
  assert.equal(plain(porQueHTML(p, "l:a")), "¿Por qué está esto en mi camino?G usa B, que usa A.");
  assert.equal(plain(porQueHTML(p, "l:d")), "¿Por qué está esto en mi camino?G aconseja leer antes D.");
  assert.equal(porQueHTML(p, "l:g"), "");
});

// The generator writes how each mode marks the pieces of a destination's list (`tipos`, progtool/planes.py tipos_de):
// in the minimum, only the review; in the advised cost, what it adds to the minimum (aconsejada) and its review. The
// page computes the lists itself (pasoDe), and they are the same sets. planes.js compares the hours.
prueba("con los datos reales, la página arma el mínimo, el aconsejado y el repaso de cada destino igual que el generador", () => {
  modelo(indiceReal());
  const off = [], de = (T, t) => Object.entries(T || {}).filter(([, v]) => v.t === t).map(([k]) => k);
  for (const b of Object.keys(datos("destinos.json").libros)) {
    const {x, z} = destino(b), T = x.tipos || {};
    const solo = [...z.ac].filter(k => !z.mn.has(k) && k !== CERO_K);
    for (const [mine, gen, name] of [[z.rm, de(T.minimo, "repaso"), "repaso"], [solo, de(T.aconsejado, "aconsejada"), "aconsejado"], [z.ra, de(T.aconsejado, "repaso"), "repaso aconsejado"]]) {
      if (sorted(mine).join(" ") !== [...gen].sort().join(" ")) off.push(`${b}, ${name}`);
    }
    if (Object.keys(T.minimo || {}).length !== z.rm.size) off.push(`${b}, el mínimo marca algo que no es repaso`);
  }
  assert.deepEqual(off, []);
});

prueba("con los datos reales, el plan de EDP en Mi plan repasa Evans 5–6 (Brezis 8–9 es la otra forma de Sobolev) y no lo suma", () => {
  const indice = indiceReal();
  modelo(indice);
  const D = f => JSON.parse(require("fs").readFileSync(require("path").join(SITE, "data", f), "utf8"));
  PLANS = D("planes.json"); DESTS = D("destinos.json");
  for (const p of PLANS.planes) if (!PLAN_FULL[p.id]) PLAN_FULL[p.id] = D(`planes/${p.id}.json`);
  const K = mpCalculo(mpCopiar(mpVacio("p1"), "edp", mpPasosDe("edp", PLAN_FULL), new Set(), "agregar"));
  const rep = new Set(K.pasos.flatMap(x => x.z.e ? [] : [...x.z.rm]));
  for (const k of ["t:evans_pde:e5", "t:evans_pde:e6"]) assert.ok(rep.has(k) && !K.U.has(k), k);
  assert.deepEqual({minimo: K.minimo, aconsejado: K.aconsejado}, PLAN_FULL.edp.desde_cero);
  assert.ok(K.repaso.minimo > 0);
});

prueba("con los datos reales, el mínimo nunca pasa del aconsejado, y todo requisito que no se usa dice por qué", () => {
  const indice = indiceReal();
  // each destination and each whole plan from scratch (a single step can: the advised cost of what came before may
  // choose another form)
  for (const [b, e] of Object.entries(datos("destinos.json").libros)) assert.ok(e.minimo.horas <= e.aconsejado.horas, b);
  for (const p of datos("planes.json").planes)
    for (const c of p.grupo === "examen" ? [p.lo_comun, p.todo] : [p.desde_cero]) assert.ok(c.minimo <= c.aconsejado, p.id);
  let n = 0;
  for (const es of Object.values(indice.grafo)) for (const [, w, t, por] of es) {
    if (t === "madurez" || t === "consulta") { n++; assert.ok(por && por.length > 10, por) }
    if (t === "consulta") assert.equal(w, "puntual");
  }
  assert.ok(n > 50);
  for (const e of indice.equivalencias) assert.ok(e.formas.length >= 2 && e.por, e.id);
});
