// El catálogo de materias (#materias), la ficha de cada una (#materia/<id>), las correlativas en los dos sentidos y el
// examen como destino (#examen/<bloque>), con su simulacro: lo puro de materias-calculo.js y los textos de texto.js. Con
// los datos reales, la página calcula las horas desde cero como el generador.
"use strict";
const assert = require("assert/strict");
const fs = require("fs");
const path = require("path");
const {prueba, modelo, indiceReal, SITE} = require("./cargar.js");

const FICHAS_R = JSON.parse(fs.readFileSync(path.join(SITE, "data", "materias.json"), "utf8"));
const EXAMS_R = JSON.parse(fs.readFileSync(path.join(SITE, "data", "examenes.json"), "utf8"));
const plain = h => h.replace(/<[^>]+>/g, "");
const horas = d => JSON.stringify({minimo: d.minimo, aconsejado: d.aconsejado});

// ---- the catalog

prueba("catalogoGrupos: con los datos reales, 66 a la vista por nivel (grado, calificación, área) y por área; la especialidad aparte", () => {
  const I = indiceReal();
  modelo(I);
  setAreas(I.areas);
  const areas = AREAS.map(a => a[0]), G = catalogoGrupos(MATS, areas), n = G.flatMap(g => g.areas.flatMap(a => a.ms)).length;
  assert.deepEqual(G.map(g => g.n), ["grado", "calificacion", "area"]);
  assert.equal(n, 66);
  assert.equal(MATS.filter(m => m.nivel === "especialidad").length, 39);
  for (const g of G) {
    const ix = g.areas.map(a => areas.indexOf(a.a));
    assert.deepEqual(ix, [...ix].sort((a, b) => a - b), `${g.n}: las áreas en el orden de las rutas`);
    for (const a of g.areas) for (const m of a.ms) assert.ok(m.nivel === g.n && m.area === a.a, m.id);
  }
});

prueba("catalogoGrupos: un área que no es de las rutas va al final, y un nivel sin materias no aparece", () => {
  const ms = [{id: "a", nivel: "area", area: "Z"}, {id: "b", nivel: "area", area: "X"}, {id: "c", nivel: "grado", area: "Y"}, {id: "d", nivel: "especialidad", area: "X"}];
  assert.deepEqual(catalogoGrupos(ms, ["X", "Y"]).map(g => [g.n, g.areas.map(a => a.a)]), [["grado", ["Y"]], ["area", ["X", "Z"]]]);
});

// ---- the correlatives, both ways

// m1 has path [a, b]; m2's path [c] uses b and advises a; m3's path [d] asks for m1 whole; m4's path [e] uses the
// equivalence x, one of whose forms is [b]; r1 reads a and b as its own units.
const lec = (t, book, a, b, ex) => ({t, main: [{book, label: "", a, b, n: b - a + 1, ...(ex ? {exigencia: ex} : {})}], horas: 1});
const TOY = {
  lecturas: {a: lec("A", "L", 1, 10), b: lec("B", "L", 11, 30, "guiada"), c: lec("C", "C", 1, 15, "densa"), d: lec("D", "D", 1, 6), e: lec("E", "E", 1, 3), f: lec("F", "L", 25, 40),
             "lenguaje-y-demostracion": lec("Lenguaje", "LD", 1, 20)},
  materias: [
    {id: "m1", t: "Uno", nivel: "grado", camino: ["l:a", "l:b"], rutas: {fuerte: ["r1"], puntual: []}},
    {id: "m2", t: "Dos", nivel: "area", camino: ["l:c"], rutas: {fuerte: [], puntual: []}},
    {id: "m3", t: "Tres", nivel: "area", camino: ["l:d"], rutas: {fuerte: [], puntual: []}},
    {id: "m4", t: "Cuatro", nivel: "area", camino: ["l:e"], rutas: {fuerte: [], puntual: []}},
    {id: "demostraciones", t: "Lenguaje y demostración", nivel: "grado", camino: ["l:lenguaje-y-demostracion"], rutas: {fuerte: [], puntual: []}},
  ],
  equivalencias: [{id: "x", t: "X", formas: [{t: "B", piezas: ["l:b"]}, {t: "F", piezas: ["l:f"]}]}],
  grafo: {"l:b": [["l:a", "fuerte"]], "l:c": [["l:b", "fuerte"], ["l:a", "fuerte", "madurez"]], "l:d": [["m:m1", "fuerte"]], "l:e": [["e:x", "fuerte"]], "l:a": [["l:lenguaje-y-demostracion", "fuerte"]]},
  rutas: [{id: "r1", tag: "R1", units: [{lectura: "a"}, {lectura: "b"}], tramos: [], pasos: []}, {id: "r2", tag: "R2", units: [{lectura: "a"}], tramos: [], pasos: []}],
  cero: {k: "l:lenguaje-y-demostracion"},
};

prueba("abreDe: lo que la pide directamente, entera, en parte o como una forma de una equivalencia; lo aconsejado aparte", () => {
  modelo(TOY);
  assert.deepEqual(abreDe("m1"), {pide: [{m: "m2", como: "parte"}, {m: "m3", como: "entera"}, {m: "m4", como: "eq"}], aconseja: []});
  assert.deepEqual(abreDe("m2"), {pide: [], aconseja: []});
  assert.deepEqual(abreDe("nada"), {pide: [], aconseja: []});
  // only advised: c advises a (of m1) but also uses b, so m2 goes in `pide` only
  const T = JSON.parse(JSON.stringify(TOY));
  T.grafo["l:c"] = [["l:a", "fuerte", "madurez"]];
  modelo(T);
  assert.deepEqual(abreDe("m1").aconseja, [{m: "m2", como: "parte"}]);
  assert.ok(!abreDe("m1").pide.some(x => x.m === "m2"));
});

prueba("abreDe con los datos: lo inverso de las fichas, solo lo directo", () => {
  modelo(indiceReal());
  const ab = abreDe("grupos-anillos"), ids = ab.pide.map(x => x.m);
  for (const m of ["modulos", "galois", "representaciones", "conmutativa"]) assert.ok(ids.includes(m), m);
  assert.ok(ids.length < 20, `${ids.length}: lo transitivo no entra`);
  // a materia that one asks for directly in its path is in what it asks for (the ficha's `pide`, transitive)
  // (Lenguaje y demostración stays out of every ficha, as out of every cost)
  for (const m of MATS.filter(m => m.id !== "demostraciones")) for (const x of abreDe(m.id).pide) {
    const f = FICHAS_R[x.m];
    assert.ok([...(f.pide || []), ...(f.aconseja || [])].some(y => y.m === m.id) || x.como === "eq", `${x.m} pide ${m.id}, pero su ficha no lo dice`);
  }
  // topología general se pide como una de las formas de la topología general básica
  assert.ok(abreDe("topologia-general").pide.some(x => x.como === "eq"));
});

prueba("pasanPor: las rutas que leen sus pasos como propios, primero las que leen todos", () => {
  modelo(TOY);
  assert.deepEqual(pasanPor(MAT.m1).map(x => [x.q.id, x.n]), [["r1", 2], ["r2", 1]]);
  assert.deepEqual(pasanPor(MAT.m2), []);
});

// ---- the hours

prueba("costoDe: cada página una vez, al ritmo de su libro, sin las páginas ya leídas", () => {
  modelo(TOY);
  assert.deepEqual(costoDe(["l:a"]), {paginas: 10, horas: 7});                  // 10 / 1,5
  assert.deepEqual(costoDe(["l:b"]), {paginas: 20, horas: 8});                  // 20 / 2,5 (guided)
  assert.deepEqual(costoDe(["l:c"]), {paginas: 15, horas: 15});                 // dense
  assert.deepEqual(costoDe(["l:b", "l:f"]).paginas, 30);                        // pages 25–30 once
  assert.deepEqual(costoDe(["l:f"], pg => pg <= "L|30" && pg >= "L|25").paginas, 10);  // the pages read already do not count
});

prueba("desdeCero: lo que no está, sin caminar lo marcado ni contar sus páginas; Lenguaje y demostración, solo si es la meta", () => {
  modelo(TOY);
  const z = desdeCero(["m:m2"]);
  assert.deepEqual([...z.mn].sort(), ["l:a", "l:b", "l:c"]);                      // a is used by b: it is in the minimum too
  assert.deepEqual(z.minimo.paginas, 45);
  const ya = desdeCero(["m:m2"], new Set(["l:a"]), pg => /^L\|([1-9]|10)$/.test(pg));
  assert.deepEqual([...ya.mn].sort(), ["l:b", "l:c"]);
  assert.equal(ya.minimo.paginas, 35);
  assert.ok(!desdeCero(["l:a"]).mn.has(CERO_K), "lo pide a, pero no entra en el costo");
  assert.ok(desdeCero(["m:demostraciones"]).mn.has(CERO_K), "es la meta: entra");
  assert.ok(!desdeCero(["m:demostraciones"], new Set([CERO_K])).mn.has(CERO_K), "ya está hecho");
});

prueba("desdeCero con los datos: las horas desde cero de cada materia, cada bloque y cada programa son las del generador", () => {
  modelo(indiceReal());
  for (const m of MATS) assert.equal(horas(desdeCero(m.camino)), JSON.stringify(FICHAS_R[m.id].desde_cero), m.id);
  for (const b of EXAMS_R.bloques) for (const [k, ms] of [["comun", b.comun], ["todo", [...b.comun, ...b.algunos]]])
    if (b.horas[k]) assert.equal(horas(desdeCero(ms.map(x => "m:" + x))), JSON.stringify(b.horas[k]), `${b.id} ${k}`);
  for (const p of EXAMS_R.programas) for (const [k, ms] of [["entera", p.entera], ["todo", [...p.entera, ...p.en_parte]]])
    if (p.horas[k]) assert.equal(horas(desdeCero(ms.map(x => "m:" + x))), JSON.stringify(p.horas[k]), `${p.id} ${k}`);
});

prueba("haveDe: lo hecho, lo que cubre lo hecho y el camino de las materias que cubrió la carrera; sin progreso, nada", () => {
  modelo(TOY);
  PROG.mode = "local";
  PROG.done = {"l:b": true};
  const h = haveDe(coverage(), {m3: "2026-12-11"});
  assert.deepEqual([...h].sort(), ["l:b", "l:d", "l:f"]);  // f, the other form of the equivalence x, is covered by b
  PROG.mode = "off";
  assert.equal(haveDe(coverage(), {m3: "x"}).size, 0);
  PROG.done = {};
});

// ---- the exam as a destination

prueba("destinoDe: lo que piden todos los que evalúan el bloque, lo que piden solo algunos y lo que dan por sabido", () => {
  const M = {P: {a: 1, b: 0.5, c: 1, e: "supone"}, Q: {a: 1, b: 1, d: 0.5}, R: {}};
  const marca = (p, m) => (M[p] || {})[m];
  const d = destinoDe(["a", "b", "c", "d", "e", "f"], ["P", "Q", "R"], marca);
  assert.deepEqual(d.evalua, ["P", "Q"]);
  assert.deepEqual(d.no, ["R"]);
  assert.deepEqual(d.comun, ["a", "b"]);                       // en parte counts as asking
  assert.deepEqual(d.algunos, [{m: "c", por: ["P"]}, {m: "d", por: ["Q"]}]);
  assert.deepEqual(d.supone, ["e"]);
  assert.deepEqual(destinoDe(["a"], [], marca), {evalua: [], no: [], comun: [], algunos: [], supone: []});
  // one program: everything it asks is common
  assert.deepEqual(destinoDe(["a", "b", "c"], ["P"], marca).comun, ["a", "b", "c"]);
});

prueba("destinoDe con los datos: Princeton no evalúa topología; con los cinco, el álgebra común son las que piden todos", () => {
  modelo(indiceReal());
  const B = Object.fromEntries(EXAMS_R.bloques.map(b => [b.id, b])), marca = (p, m) => marcaDe(FICHAS_R, p, m), cinco = ["Hv", "St", "UA", "Pr", "UN"];
  const top = destinoDe(B["topologia-geometria"].materias, cinco, marca);
  assert.ok(top.no.includes("Pr") && !top.evalua.includes("Pr"));
  const alg = destinoDe(B.algebra.materias, cinco, marca);
  for (const m of alg.comun) for (const p of cinco) assert.equal(typeof marca(p, m), "number", `${m}: ${p}`);
  assert.ok(alg.comun.includes("grupos-anillos") && alg.comun.includes("galois"));
  assert.ok(alg.algunos.some(x => x.m === "representaciones"), "la UNAM no la pide");
  // only Harvard: what Harvard asks of analysis is all common
  const hv = destinoDe(B["analisis-real"].materias, ["Hv"], marca);
  assert.deepEqual(hv.algunos, []);
  assert.ok(hv.comun.includes("probabilidad"));
  assert.equal(marcaDe(FICHAS_R, "Hv", "medida"), 1);
  assert.equal(marcaDe(FICHAS_R, "Pr", "grupo-fundamental"), undefined);
});

// ---- the mock exams

prueba("simulacrosDe: cada examen va al bloque con más problemas; los de los programas elegidos y, aparte, los generales de otros", () => {
  modelo(TOY);
  const bloques = [{id: "b1", materias: ["m1"]}, {id: "b2", materias: ["m2", "m3"]}];
  const sims = [
    {t: "P, 2020", clase: "G", prog: "P", p: [["problema 1", ["l:a"]], ["problema 2", ["l:b"]], ["problema 3", ["l:c"]]]},
    {t: "P, 2024", clase: "G", prog: "P", p: [["problema 1", ["l:a"]], ["problema 2", ["l:a", "l:b"]]]},
    {t: "Q, 2023", clase: "G", prog: "Q", p: [["problema 1", ["l:a"]], ["problema 2", ["l:b"]]]},
    {t: "Otra, 2022", clase: "G", p: [["problema 1", ["l:b"]], ["problema 2", ["l:b"]]]},
    {t: "Área, 2021", clase: "A", p: [["problema 1", ["l:a"]], ["problema 2", ["l:a"]]]},
    {t: "P, 2019", clase: "G", prog: "P", p: [["problema 1", ["l:c"]], ["problema 2", ["l:d"]]]},
  ];
  const done = k => k === "l:a";
  const S = simulacrosDe(sims, bloques, "b1", ["P"], done);
  // P 2024 has 1 of 2 ready, P 2020 1 of 3: the readiest first; Q is not chosen; the area exam of another program, never
  assert.deepEqual(S.propios.map(x => [x.s.t, x.listos, x.n]), [["P, 2024", 1, 2], ["P, 2020", 1, 3]]);
  assert.deepEqual(S.otros.map(x => x.s.t), ["Otra, 2022"]);
  assert.deepEqual(simulacrosDe(sims, bloques, "b2", ["P"], done).propios.map(x => x.s.t), ["P, 2019"]);
  // with nothing ready, the most recent first
  assert.deepEqual(simulacrosDe(sims, bloques, "b1", ["P", "Q"], () => false).propios.map(x => x.s.t), ["P, 2024", "Q, 2023", "P, 2020"]);
  assert.equal(bloqueDeSim({p: [["x", ["l:zz"]]]}, bloques), null);
  // a tie goes to the block with more problems in its core (`comun`); without that, to the first
  const tie = {p: [["problema 1", ["l:a"]], ["problema 2", ["l:c"]]]};
  assert.equal(bloqueDeSim(tie, bloques), "b1");
  assert.equal(bloqueDeSim(tie, [{id: "b1", materias: ["m1"], comun: []}, {id: "b2", materias: ["m2", "m3"], comun: ["m2"]}]), "b2");
});

prueba("simulacrosDe con los datos: cada examen de un programa en un solo bloque, y la UNAM con sus exámenes generales", () => {
  modelo(indiceReal());
  const B = EXAMS_R.bloques, todos = EXAMS_R.programas.map(p => p.id), seen = new Map();
  for (const b of B) for (const x of simulacrosDe(EXAMS_R.simulacro, B, b.id, todos, () => false).propios) {
    assert.ok(!seen.has(x.s.t), `${x.s.t}: en ${seen.get(x.s.t)} y en ${b.id}`);
    seen.set(x.s.t, b.id);
  }
  assert.ok(seen.size >= 80, `solo ${seen.size} exámenes con bloque`);
  const un = simulacrosDe(EXAMS_R.simulacro, B, "algebra", ["UN"], () => false).propios;
  assert.ok(un.length && un.every(x => x.s.prog === "UN" && x.s.t.startsWith("UNAM")));
  assert.ok(simulacrosDe(EXAMS_R.simulacro, B, "analisis-real", ["UA"], () => false).propios.some(x => x.s.t.startsWith("UCLA, análisis")));
  // each UCLA exam by area in its own block, though a problem of it falls in another as often (or in none, when all its
  // problems are in materias of specialty that no block names, as two of analysis, on Grafakos and Evans–Gariepy)
  let sin = 0;
  for (const [pre, bid] of [["UCLA, análisis", "analisis-real"], ["UCLA, álgebra", "algebra"], ["UCLA, geometría y topología", "topologia-geometria"]])
    for (const s of EXAMS_R.simulacro.filter(x => x.t.startsWith(pre + ","))) { const b = bloqueDeSim(s, B); if (b) assert.equal(b, bid, s.t); else sin++ }
  assert.ok(sin <= 3, `${sin} exámenes de UCLA sin bloque`);
});

// ---- the texts of the ficha and of the block

prueba("la ficha: «La piden» con la marca, los temas y la fuente; el temario con sus programas; lo que falta", () => {
  const progs = [{id: "Hv", t: "Harvard", examen: "Qualifying Exam"}, {id: "UN", t: "UNAM"}];
  const f = {piden: [{p: "UN", marca: 0.5, fuente: "https://u", temas: ["a", "b"]}, {p: "Hv", marca: "supone", fuente: "https://h", cita: "Known."}, {p: "Hv", marca: 1, fuente: "http://no"}],
             examenes_de_area: [{t: "X, examen", url: "https://x"}]};
  const h = pidenHTML(f, progs);
  // in the programs' order, the ones that take it as known last; then the exams of one area
  assert.equal(plain(h), "Harvard · Qualifying Exam: entera. FuenteUNAM: en parte — a; b. FuenteHarvard · Qualifying Exam: la da por sabida. Fuente«X, examen»: examen de área.");
  assert.match(h, /<a href="https:\/\/h" target="_blank" rel="noopener" title="Known.">Fuente<\/a>/);
  assert.ok(!h.includes('href="http://no"'), "solo enlaces https");
  assert.equal(pidenHTML({}, progs), "");
  assert.equal(plain(temaHTML({t: "Sylow", programas: ["Hv", "UN"]}, progs)), "Sylow · Harvard y UNAM");
  assert.equal(plain(temaHTML({t: "Sylow", programas: []}, progs)), "Sylow");
  assert.equal(MARCA_T(1) + "|" + MARCA_T(0.5) + "|" + MARCA_T(0.25) + "|" + MARCA_T("supone"), "entera|en parte|en parte|la da por sabida");
  const c = (mn, ac) => ({minimo: {horas: mn}, aconsejado: {horas: ac}});
  assert.equal(faltaTxt(c(120, 150), 40, 70), "Con lo que marcaste te faltan unas 120 h (aconsejado, unas 150 h); de eso, lo que pide antes: unas 40 h (aconsejado, unas 70 h).");
  assert.equal(faltaTxt(c(120, 120), 0, 0), "Con lo que marcaste te faltan unas 120 h.");
  assert.equal(faltaTxt(c(0, 30), 0, 30), "Con lo que marcaste, ya está lo imprescindible; lo aconsejado suma unas 30 h.");
  assert.equal(faltaTxt(c(0, 0), 0, 0), "Con lo que marcaste, ya está todo: su camino y lo que pide antes.");
  assert.equal(quienesTxt("a", ["Hv", "UN"], (p, m) => ({Hv: 1, UN: 0.5})[p], progs), "Harvard; en parte, UNAM");
  assert.equal(quienesTxt("a", ["Hv", "UN"], (p, m) => ({UN: 0.25})[p], progs), "en parte, UNAM");
});

prueba("la ficha con los datos: cada materia tiene «La piden» o un examen de área, salvo las que ningún temario toma", () => {
  const progs = EXAMS_R.programas;
  for (const [id, f] of Object.entries(FICHAS_R)) {
    const h = plain(pidenHTML(f, progs));
    assert.ok(!/undefined|null/.test(h), id);
    if ((f.piden || []).length || (f.examenes_de_area || []).length) assert.ok(h.length, id);
    for (const x of f.temario || []) assert.ok(!/undefined/.test(plain(temaHTML(x, progs))), id);
  }
});
