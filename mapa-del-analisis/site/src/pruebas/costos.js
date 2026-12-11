// The hours of each materia in the catalog and in its ficha, «Pide» of each ficha, what is left of the core (`coreLeft`)
// and the marks «hasta acá queda completa la materia X» of each step of a suggested plan. Until stage D these tests also
// checked the hours of each route by parts (`hoursSplit`) and its marks of a complete materia (`compMarks`); the page no
// longer shows routes, so those functions and their tests are gone (the generator still fails if a route's parts do not
// add up to its cost from scratch).
"use strict";
const assert = require("assert/strict");
const {prueba, modelo, indiceReal} = require("./cargar.js");

const plain = h => h.replace(/<[^>]+>/g, "").replace(/(\d)\.(?=\d{3})/g, "$1");  // «1.844» → «1844»

// Las horas de cada materia en su tarjeta del catálogo (`costo` del índice: su camino y, desde la etapa C, las de desde
// cero, que son las de la fila «Horas» de su ficha) y lo que falta del núcleo con lo que piden antes (`coreLeft`, que usan
// la base y «Mi plan»). Hasta la etapa C la cabecera de la ficha decía aparte lo que el camino pide fuera de los caminos
// de la base (`fuera`, `costo_real`); ahora eso está en «Pide», y sus horas, en «Horas».
prueba("la tarjeta de cada materia: las horas desde cero, mínimo y aconsejado, son las de su ficha y las que calcula la página", () => {
  const fs = require("fs"), path = require("path");
  const F = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "..", "data", "materias.json"), "utf8"));
  modelo(indiceReal());
  for (const m of MATS) {
    const z = F[m.id].desde_cero, c = m.costo, d = desdeCero(m.camino);
    assert.equal(c.horas_desde_cero, z.minimo.horas, m.id);
    assert.equal(c.horas_aconsejado ?? c.horas_desde_cero, z.aconsejado.horas, m.id);
    assert.ok(z.aconsejado.horas > z.minimo.horas || !("horas_aconsejado" in c), `${m.id}: el aconsejado va solo si es más`);
    assert.equal(d.minimo.horas, c.horas_desde_cero, m.id);
    assert.equal(d.aconsejado.horas, c.horas_aconsejado ?? c.horas_desde_cero, m.id);
    for (const k of ["fuera", "fuera_aconsejado", "costo_real", "costo_real_aconsejado"]) assert.ok(!(k in m), `${m.id}: ${k} ya no se publica`);
  }
  const of = id => MATS.find(m => m.id === id);
  assert.equal(plain(horasCard(of("analisis-real").costo)), `unas ${of("analisis-real").costo.horas} h`);  // asks nothing before
  assert.equal(horasCard({horas: 71, horas_desde_cero: 169}), "unas 71 h · desde cero, unas 169 h");
  assert.equal(horasCard({horas: 123, horas_desde_cero: 567, horas_aconsejado: 593}), "unas 123 h · desde cero, unas 567 h (aconsejado, unas 593 h)");
  assert.equal(horasCard({horas: 40, horas_desde_cero: 40, horas_aconsejado: 52}), "unas 40 h · desde cero, unas 40 h (aconsejado, unas 52 h)");
  assert.equal(horasCard({horas: 1500, horas_desde_cero: 2500}), `unas ${nf(1500)} h · desde cero, unas ${nf(2500)} h`);
});

prueba("«Pide» de cada ficha es lo que la página cuenta desde cero fuera del camino; lo que nombraba el párrafo viejo está ahí o es repaso", () => {
  const fs = require("fs"), path = require("path");
  const F = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "..", "data", "materias.json"), "utf8"));
  modelo(indiceReal());
  const inPath = new Set(MATS.flatMap(m => m.camino || []));
  const named = xs => [...new Set((xs || []).flatMap(x => x.entera ? [...(mOpts("m:" + x.m)[x.forma || 0] || []), ...(x.ademas || [])] : (x.piezas || [])))].sort();
  for (const m of MATS) {
    const z = desdeCero(m.camino), own = new Set(m.camino), out = ks => [...ks].filter(k => !own.has(k) && k !== CERO_K).sort();
    // the minimum and the advised cost of the page, without the path: «Imprescindible» and «Aconsejado antes» of the ficha
    // (a materia's own pieces outside its path go last, as «Esta misma materia, fuera de su camino»)
    assert.deepEqual(named(F[m.id].pide), out(z.mn), `${m.id}: imprescindible`);
    assert.deepEqual(named(F[m.id].aconseja), out([...z.ac].filter(k => !z.mn.has(k))), `${m.id}: aconsejado`);
    assert.ok(!(F[m.id].pide || []).slice(0, -1).some(x => x.m === m.id), `${m.id}: lo suyo va al final`);
    // what the old paragraph listed («Pide además»: the closure of type `usa` of the path, outside every path) is in
    // «Pide» or is review: another form of something the minimum already has whole, with its hours apart
    for (const k of closureSet(m.camino || [], new Set(), null, true, false)) if (!inPath.has(k) && k !== CERO_K)
      assert.ok(z.mn.has(k) || z.rm.has(k), `${m.id}: ${k}`);
  }
  // Variable compleja: el análisis real de una variable, que el prólogo de la serie supone (p. vi), y Stein–Shakarchi 1 y
  // 2.1–2.4, la otra forma de Variable compleja básica; Homología: Hatcher 0–1.3, la otra forma del grupo fundamental;
  // Probabilidad: Durrett 1–2, su repaso, que su camino usa
  assert.deepEqual(F.compleja.pide, [{m: "analisis-real", entera: true}, {m: "compleja-basica", entera: true, forma: 1}]);
  assert.deepEqual(mOpts("m:compleja-basica")[1], ["t:stein2:1", "t:stein2:2.1-2.4"]);
  assert.ok(named(F.homologia.pide).includes("t:hatcher:0"));
  assert.deepEqual(F.probabilidad.pide[F.probabilidad.pide.length - 1], {m: "probabilidad", piezas: ["t:durrett:d1", "t:durrett:d2"]});
  // Aluffi III.5–III.7 es repaso en Homología (repite lo que Módulos ya trae): la ficha no lo aconseja, como hacía el
  // párrafo; tampoco Brezis 8–9 en Evolución, la otra forma de Sobolev, que su mínimo ya trae entera
  assert.ok(!named([...(F.homologia.pide || []), ...(F.homologia.aconseja || [])]).includes("t:aluffi0:iii.5-iii.7"));
  assert.ok(desdeCero(MAT.homologia.camino).ra.has("t:aluffi0:iii.5-iii.7"));
  assert.ok(!named(F.evolucion.pide).includes("t:brezis:b9") && desdeCero(MAT.evolucion.camino).rm.has("t:brezis:b9"));
});

// Two materias that need the same piece outside their paths (an optional of a third); the second also needs a piece of
// the first.
const lecT = (t, book, a, b, horas) => ({t, main: [{book, label: "", a, b, n: b - a + 1}], horas});
const TOY = {
  lecturas: {a1: lecT("A1", "A", 1, 10, 4), b1: lecT("B1", "B", 1, 10, 4),
             x: lecT("X", "X", 1, 25, 10), y: lecT("Y", "Y", 1, 5, 2), z: lecT("Z", "A", 6, 15, 4)},
  materias: [{id: "ma", t: "MA", camino: ["l:a1"]}, {id: "mb", t: "MB", camino: ["l:b1"]}, {id: "mc", t: "MC", camino: [], opcionales: ["l:x", "l:y", "l:z"]}],
  grafo: {"l:a1": [["l:x", "fuerte"]], "l:b1": [["l:x", "fuerte"], ["l:a1", "fuerte"], ["l:y", "fuerte"], ["l:z", "fuerte"]], "l:y": [["l:x", "puntual"]]},
  rutas: [],
};

prueba("coreLeft: cada materia trae lo que pide antes una sola vez, en la primera que lo pide, sin lo que ya está", () => {
  modelo(TOY);
  const two = MATS.slice(0, 2), r = coreLeft(two, () => false, []);
  assert.deepEqual(r.map(x => x.left), [["l:a1"], ["l:b1"]]);
  assert.deepEqual(r[0].pre, ["l:x"]);
  assert.deepEqual(r[1].pre.sort(), ["l:y", "l:z"]);  // x ya vino con ma, y a1 es de ma
  assert.equal(Math.round(r[0].h), 4); assert.equal(Math.round(r[0].hp), 10);
  // z lee las páginas A 6–15, y A 6–10 ya están en a1: solo cuentan las cinco nuevas
  assert.equal(Math.round(r[1].hp * 10) / 10, 2 + 4 * 5 / 10);
  const s = coreLeft(two, k => k === "l:x" || k === "l:a1", ["l:x", "l:a1"]);
  assert.deepEqual(s.map(x => x.left), [[], ["l:b1"]]);
  assert.deepEqual(s[1].pre.sort(), ["l:y", "l:z"]);
  assert.equal(Math.round(s[1].hp * 10) / 10, 2 + 4 * 5 / 10);  // las páginas de a1 están: z suma solo lo suyo
});

// The marks «hasta acá queda completa la materia X» of each step of a suggested plan (`completa`, from
// progtool/planes.py): the generator's rule, with the page's closure. What is there after a step is what every step up
// to it added in the minimum (cadenaDe, also the steps of what the plan continues); a materia is complete at the first
// step after which one of its forms is all there. Until stage D the same was checked on the three lists of each route.
const completas = S => MATS.filter(m => mOpts("m:" + m.id).some(f => f.length && f.every(k => S.has(k)))).map(m => m.id);

prueba("completa: las marcas de cada paso de cada plan son las que da el cierre de la página", () => {
  const fs = require("fs"), path = require("path");
  const D = f => JSON.parse(fs.readFileSync(path.join(__dirname, "..", "..", "data", f), "utf8"));
  modelo(indiceReal());
  let n = 0;
  for (const p of D("planes.json").planes) {
    if (p.grupo === "examen") continue;
    const x = D(`planes/${p.id}.json`), C = cadenaDe(x.cadena), off = x.cadena.length - x.pasos.length;
    let U = new Set();
    C.pasos.forEach((z, i) => {
      if (z.e) return;
      const antes = new Set(completas(U)), U2 = new Set([...U, ...z.mn]);
      if (i >= off) { n++; assert.deepEqual(completas(U2).filter(m => !antes.has(m)), x.pasos[i - off].completa || [], `${p.id}, ${x.pasos[i - off].id}`) }
      U = U2;
    });
  }
  assert.ok(n > 80, `${n} pasos`);
  // Fundamentos de análisis: Espacios métricos ∥ Álgebra lineal completes its two materias, and the real analysis of the
  // exam, Medida, Banach–Hilbert and the Radon measures
  const fa = D("planes/fundamentos-analisis.json").pasos, at = id => fa.find(r => r.id === id).completa;
  assert.deepEqual(at("metricos-y-lineal"), ["metricos-rn", "algebra-lineal"]);
  assert.deepEqual(at("examen-analisis"), ["medida", "banach-hilbert", "medidas-radon"]);
});
