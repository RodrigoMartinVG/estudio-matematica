// El mínimo y el aconsejado son cerrados (etapa C del modelo v4): cada requisito fuerte de tipo `usa` de cada pieza (el
// tramo anterior de su libro incluido) se cumple adentro, con lo que ya está: la pieza está, la materia o la equivalencia
// tiene una forma entera, o la pieza pedida es de una forma de una equivalencia cuya otra forma está entera (es repaso).
// El repaso no cumple ningún requisito: hasta el 11 de diciembre contaba como hecho, y el mínimo de un destino podía
// quedarse sin ninguna forma de lo que pedía (Topología y geometría del examen, sin el grupo fundamental). Y sumar una
// materia a un destino no baja sus horas, salvo cuando cambia la forma que se elige de una materia o una equivalencia.
// El generador comprueba lo mismo (`no_cerrado`, en progtool/build_programs.py).
"use strict";
const assert = require("assert/strict");
const fs = require("fs");
const path = require("path");
const {prueba, modelo, indiceReal, SITE} = require("./cargar.js");

const datos = f => JSON.parse(fs.readFileSync(path.join(SITE, "data", f), "utf8"));
const sorted = s => [...s].sort();

// The generator's `no_cerrado`: what leaves a minimum or an advised cost S (with `have` there already) not closed, each
// start of R and each requirement it does not meet. Unit 0, which every closure leaves out, counts as there; a piece of a
// form of an equivalence whose other form is whole there, or of a materia whose other form is whole in `have` (review, in
// a step of a plan), too, when that form covers it (`cubreF`). A materia or an equivalence is met when a form of it has
// each piece there in that sense (since stage E an equivalence can join two materias: Stein–Shakarchi's Fourier, review
// after Grafakos §§2.1–2.2 and 3.1–3.3, does not leave Fourier elemental without its form).
function noCerrado(S, have = new Set(), R = []) {
  const H = new Set([...S, ...have, CERO_K]);
  const hay = k => H.has(k) || optKeys().some(e => { const fs = mOpts(e), en = isE(e) ? H : have; return fs.some(f => f.includes(k) && fs.some(g => g.length && !g.includes(k) && g.every(q => en.has(q)) && cubreF(e, fs, g, f))) });
  const ok = z => isM(z) ? mOpts(z).some(f => f.length && f.every(hay)) : hay(z);
  const out = R.filter(r => !ok(r));
  for (const x of S) for (const [z, w, t] of reqOf(x)) if (w === "fuerte" && usaT(t) && !ok(z)) out.push(`${x} → ${z}`);
  return out;
}

const lec = (t, book, a, b) => ({t, main: [{book, label: "", a, b, n: b - a + 1}], horas: (b - a + 1) / 2});
// El tema X tiene dos formas, B (que usa A, larga) o C1–C2; la materia MB las tiene como camino y como alternativa, y MD
// usa C2. El tema Y tiene dos formas, P o Q, y Q usa B; K usa Q y G usa P.
const TOY = {
  lecturas: {a: lec("A", "A", 1, 60), b: lec("B", "B", 1, 10), c1: lec("C1", "C", 1, 10), c2: lec("C2", "C", 11, 20), d: lec("D", "D", 1, 10),
             p: lec("P", "P", 1, 10), q: lec("Q", "Q", 1, 10), k: lec("K", "K", 1, 10), g: lec("G", "G", 1, 10),
             "lenguaje-y-demostracion": lec("Lenguaje", "L", 1, 100)},
  materias: [{id: "demostraciones", t: "Lenguaje y demostración", camino: ["l:lenguaje-y-demostracion"]},
             {id: "mb", t: "MB", camino: ["l:b"], alternativas: [{piezas: ["l:c1", "l:c2"]}]}, {id: "md", t: "MD", camino: ["l:d"]}],
  equivalencias: [{id: "x", t: "Tema X", formas: [{t: "B", piezas: ["l:b"]}, {t: "C", piezas: ["l:c1", "l:c2"]}], por: "Las dos cubren X."},
                  {id: "y", t: "Tema Y", formas: [{t: "P", piezas: ["l:p"]}, {t: "Q", piezas: ["l:q"]}], por: "Las dos cubren Y."}],
  grafo: {"l:b": [["l:a", "fuerte"]], "l:c2": [["l:c1", "fuerte", "libro"]], "l:d": [["l:c2", "fuerte"]],
          "l:q": [["l:b", "fuerte"]], "l:k": [["l:q", "fuerte"]], "l:g": [["l:p", "fuerte"]]},
  rutas: [],
  cero: {k: "l:lenguaje-y-demostracion"},
};

prueba("pickOpt: una forma con una pieza de repaso no se elige si hay otra, y no trae el repaso", () => {
  modelo(TOY);
  // sin repaso, la forma que la ruta lee como propia; con C1 de repaso, B, aunque C esté empezada
  assert.deepEqual(pickOpt("m:mb", new Set(["l:c2"]), null, new Set(["l:c1", "l:c2"])), ["l:c1"]);
  assert.deepEqual(pickOpt("m:mb", new Set(["l:c2"]), null, new Set(["l:c1", "l:c2"]), null, new Set(["l:c1"])), ["l:b"]);
  assert.deepEqual(pickOpt("e:x", new Set(), null, null, null, new Set(["l:b"])), ["l:c1", "l:c2"]);
});

prueba("desdeCero: pedir dos materias no cuesta menos que una, y el repaso no cumple nada (Variable compleja básica con Variable compleja)", () => {
  modelo(TOY);
  const md = desdeCero(["m:md"]), mb = desdeCero(["m:mb"]), dos = desdeCero(["m:mb", "m:md"]);
  assert.deepEqual(sorted(md.mn), ["l:c1", "l:c2", "l:d"]);  // D usa C2, de la segunda forma del tema X
  assert.deepEqual(sorted(mb.mn), ["l:a", "l:b"]);
  // Con las dos, las dos formas de X están en el paso: queda la primera, B, y C1–C2 es repaso. Hasta el arreglo el repaso
  // contaba como hecho: MB quedaba cumplida por C1–C2, B salía, y el mínimo era solo D, menos que MD sola y sin forma de MB.
  assert.deepEqual(sorted(dos.mn), ["l:a", "l:b", "l:d"]);
  assert.deepEqual(sorted(dos.rm), ["l:c1", "l:c2"]);
  assert.ok(dos.minimo.horas >= md.minimo.horas && dos.minimo.horas >= mb.minimo.horas, `${dos.minimo.horas}`);
  for (const S of [dos.mn, dos.ac]) assert.deepEqual(noCerrado(S, new Set(), ["m:mb", "m:md"]), []);
  // lo que daba antes no era cerrado: le faltaba MB, y D pedía C2 sin ninguna forma de X
  assert.deepEqual(noCerrado(new Set(["l:d"]), new Set(), ["m:mb", "m:md"]), ["m:mb", "l:d → l:c2"]);
});

prueba("un requisito directo a una pieza de repaso se cumple con la forma que queda de su equivalencia, y esa forma se recorre", () => {
  modelo(TOY);
  // D trae C1–C2 y K trae Q, que trae B: las dos formas de X y las dos de Y están en el paso. Quedan B y P (las primeras);
  // C1–C2 y Q son repaso. Sin Q, nada más trae B: D, que pide C2, se cumple con B, que se recorre y trae A (como Davidson
  // 5.1–5.5, que pide Brezis 1–2, con *MIRA* 6 como forma de Baire y Hahn–Banach), y K, que pide Q, con P.
  const z = desdeCero(["l:d", "l:k", "l:g"]);
  assert.deepEqual(sorted(z.rm), ["l:c1", "l:c2", "l:q"]);
  assert.deepEqual(sorted(z.mn), ["l:a", "l:b", "l:d", "l:g", "l:k", "l:p"]);
  for (const S of [z.mn, z.ac]) assert.deepEqual(noCerrado(S, new Set(), ["l:d", "l:k", "l:g"]), []);
  // con B ya hecha (un paso de un plan), C1–C2 es repaso y el requisito de D a C2 se cumple con lo hecho: no trae nada
  const r = minimoDe(["l:d", "l:k"], new Set(["l:b", "l:a"]), new Set(), new Map());
  assert.deepEqual(sorted(r.rm), ["l:c1", "l:c2"]);
  assert.deepEqual(sorted(r.mn), ["l:d", "l:k", "l:q"]);
  assert.deepEqual(noCerrado(r.mn, new Set(["l:b", "l:a"]), ["l:d", "l:k"]), []);
});

prueba("en un paso con las dos formas de una equivalencia queda la que tiene una pieza del objetivo (Lee *Smooth* con Hall)", () => {
  modelo(TOY);
  // Q es del objetivo y G pide P: las dos formas de Y están en el paso. Hasta la etapa E quedaba P, la primera, y Q, que es
  // lo que se pide, era repaso (con Lee *Smooth* y Hall en un paso, Lee 14–16 era repaso de Munkres 5–8, que pide Hall)
  const z = desdeCero(["l:q", "l:g"]);
  assert.deepEqual(sorted(z.rm), ["l:p"]);
  assert.deepEqual(sorted(z.mn), ["l:a", "l:b", "l:g", "l:q"]);
  for (const S of [z.mn, z.ac]) assert.deepEqual(noCerrado(S, new Set(), ["l:q", "l:g"]), []);
});

// Since stage E an equivalence can join two materias (Munkres 5–8 and Lee *Smooth* 14–16; Stein–Shakarchi's Fourier and
// Grafakos §§2.1–2.2 and 3.1–3.3): a form that is review does not leave its materia without its form. Tried as the
// generator tries it, with both forms: its materias in one step, and each after another one.
prueba("con los datos reales, una equivalencia entre materias es cerrada con sus dos formas: sus materias en un paso y cada una después de otra", () => {
  modelo(indiceReal());
  const off = [];
  let n = 0;
  for (const id of Object.keys(EQ)) {
    const ms = [...new Set(mOpts("e:" + id).flat().map(k => MAT_OF[k]).filter(Boolean))];
    if (ms.length < 2) continue;
    n++;
    const R = ms.map(m => "m:" + m), z = desdeCero(R);
    if (noCerrado(z.mn, new Set(), R).length || noCerrado(z.ac, z.mn, R).length) off.push(`${id}: ${ms.join(" y ")} en un paso`);
    for (const m of ms) for (const o of ms) {
      if (o === m) continue;
      const a = desdeCero(["m:" + m]), b = pasoDe(["m:" + o], [], a.mn, a.ac);
      if (noCerrado(b.mn, a.mn, ["m:" + o]).length || noCerrado(b.ac, new Set([...a.ac, ...b.mn]), ["m:" + o]).length) off.push(`${id}: ${o} después de ${m}`);
    }
  }
  assert.ok(n >= 2, `${n} equivalencias entre materias`);
  assert.deepEqual(off, []);
});

// An equivalence from less to more (`de_menos_a_mas`): Lee *Smooth* 14–16 covers Munkres 5–8, not the other way round.
// After Lee *Smooth*, Hall's Munkres is review; after Hall, Lee *Riemannian* still reads Lee *Smooth* from chapter 1: with
// a plain equivalence Lee 14–16 was review of Munkres, and Lee 1–13, which Lee *Riemannian* asks for only through Lee 16,
// left its minimum (the plan cost 1.145 h with Hall, against 1.263 h without it).
prueba("con los datos reales, una equivalencia de menos a más: Lee *Smooth* cubre a Munkres y Munkres no cubre a Lee", () => {
  modelo(indiceReal());
  const R = b => datos(`destinos/${b}.json`).piezas;
  const a = cadenaDe([{R: R("lee_sm"), prefer: []}, {R: R("hall_lie2"), prefer: []}]).pasos[1];
  assert.ok(a.rm.has("l:formas-y-stokes") && !a.mn.has("l:formas-y-stokes"));
  const b = cadenaDe([{R: R("hall_lie2"), prefer: []}, {R: R("lee_rm2"), prefer: []}]);
  assert.ok(!b.pasos[1].rm.has("t:lee_sm:16") && b.pasos[1].mn.has("t:lee_sm:1") && b.pasos[1].mn.has("t:lee_sm:16"));
  assert.ok(b.aconsejado >= cadenaDe([{R: R("lee_rm2"), prefer: []}]).aconsejado);
});

// Until stage D the first loop went over the routes, from scratch and after Medida (`planStep`); since the page shows
// destinations and plans, it goes over each book destination from scratch and over each step of each suggested plan,
// after the steps before it (what «después de Medida» checked: a goal with something already there).
prueba("con los datos reales, el mínimo y el aconsejado son cerrados: destinos, cada paso de cada plan, materias, bloques y programas", () => {
  modelo(indiceReal());
  const E = datos("examenes.json"), off = [];
  const ver = (donde, R, z, have = new Set(), haveA = have) => {
    // for the advised cost the minimum counts as there, as in the generator's `aconsejado` and `cerrado`
    for (const [n, S, H] of [["mínimo", z.mn, have], ["aconsejado", z.ac, new Set([...haveA, ...z.mn])]]) {
      const f = noCerrado(S, H, R);
      if (f.length) off.push(`${donde}, ${n}: ${f.slice(0, 3).join(", ")}`);
    }
  };
  for (const b of Object.keys(datos("destinos.json").libros)) { const x = datos(`destinos/${b}.json`); ver(`destino ${b}`, x.piezas, pasoDe(x.piezas, [])) }
  let pasos = 0;
  for (const p of datos("planes.json").planes) {
    if (p.grupo === "examen") continue;
    let U = new Set(), UA = new Set();
    for (const r of datos(`planes/${p.id}.json`).cadena) {
      if (r.etapa_e || !r.R) continue;
      const z = pasoDe(r.R, r.prefer, U, UA);
      ver(`plan ${p.id}, paso ${r.plan}/${r.id}`, r.R, z, U, UA); pasos++;
      U = new Set([...U, ...z.mn]); UA = new Set([...UA, ...z.ac]);
    }
  }
  assert.ok(pasos > 250, `${pasos} pasos`);
  for (const m of MATS) { ver(m.id, m.camino, desdeCero(m.camino)); ver("m:" + m.id, ["m:" + m.id], desdeCero(["m:" + m.id])) }
  const dest = (donde, ms, ks = []) => { const R = [...ms.map(m => "m:" + m), ...ks]; ver(donde, R, desdeCero(R)) };
  for (const b of E.bloques) { dest(`${b.id}, lo común`, b.comun); dest(`${b.id}, todo`, [...b.comun, ...b.algunos], b.fuera); dest(`${b.id}, sus materias`, b.materias) }
  dest("calificación, lo común", E.calificacion.comun);
  dest("calificación, todo", [...E.calificacion.comun, ...E.calificacion.algunos], E.calificacion.fuera);
  for (const p of E.programas) { dest(`${p.id}, entera`, p.entera); dest(`${p.id}, todo`, [...p.entera, ...p.en_parte], p.fuera) }
  assert.deepEqual(off, []);
});

// Sumar una materia a un destino nunca baja sus horas, salvo que cambie la forma que se elige de una materia o de una
// equivalencia: una forma entera sin la materia que, con ella, deja su lugar a otra. Quedan casos así, y no son un error:
// el mínimo elige formas (la primera, si no hay nada empezado; en un paso con dos formas de una equivalencia, la primera,
// y la otra es repaso), no busca la más barata. Teoría analítica de números elemental pide Stein–Shakarchi 3.1–3.4, que
// pide Variable compleja básica: sola, toma su primera forma, Sasane, con el cálculo y el álgebra lineal que usa (570 h);
// con Variable compleja, cuyo camino lee Stein–Shakarchi 1–2.4 por el orden del libro, esa forma ya está y Sasane no
// entra (480 h). Igual 3-variedades con Grupo fundamental (Hatcher 1.1–1.3 se cambia por la lectura de Lee) y cuatro
// materias de análisis con Banach–Hilbert (Brezis 3 se cambia por Folland §§5.3–5.4).
prueba("con los datos reales, sumar una materia de calificación a cualquier materia no baja sus horas, salvo que cambie una forma", () => {
  modelo(indiceReal());
  const cal = MATS.filter(m => m.nivel === "calificacion").map(m => m.id), solo = new Map(MATS.map(m => [m.id, desdeCero(["m:" + m.id])]));
  const formas = S => new Map(optKeys().map(z => [z, mOpts(z).findIndex(f => f.length && f.every(k => S.has(k)))]).filter(([, i]) => i >= 0));
  const off = [];
  for (const m of MATS) for (const c of cal) {
    if (m.id === c) continue;
    const x = solo.get(m.id), y = desdeCero(["m:" + m.id, "m:" + c]);
    for (const [k, s] of [["minimo", "mn"], ["aconsejado", "ac"]]) {
      if (y[k].horas >= x[k].horas) continue;
      const fy = formas(y[s]), sw = [...formas(x[s])].filter(([z, i]) => fy.has(z) && fy.get(z) !== i && !mOpts(z)[i].every(q => y[s].has(q)));
      if (!sw.length) off.push(`${m.id} + ${c}, ${k}: ${x[k].horas} → ${y[k].horas}`);
    }
  }
  assert.deepEqual(off, []);
});

prueba("con los datos reales, en cada bloque y con cada elección de programas, todo lo que piden no cuesta menos que lo común, y los dos son cerrados", () => {
  modelo(indiceReal());
  const E = datos("examenes.json"), F = datos("materias.json"), P = E.programas.map(p => p.id), off = [];
  for (const b of E.bloques) for (let s = 1; s < 1 << P.length; s++) {
    // as the block's page counts them (bloqueHTML): lo común, with the pieces outside its materias that all ask; todo, with all,
    // starting from the forms lo común chose
    const ps = P.filter((_, i) => s >> i & 1), d = destinoDe(b.materias, ps, (p, m) => marcaDe(F, p, m)), Z = fueraDe(b.materias, d.evalua, (p, m) => fueraMarca(F, p, m));
    const Rc = [...d.comun.map(m => "m:" + m), ...Z.comun], Rt = [...[...d.comun, ...d.algunos.map(x => x.m)].map(m => "m:" + m), ...Z.piezas.map(x => x.k)];
    const c = desdeCero(Rc), t = desdeCero(Rt, null, null, c.mn), who = `${b.id} (${ps.join(", ")})`;
    for (const k of ["minimo", "aconsejado"]) if (t[k].horas < c[k].horas) off.push(`${who}, ${k}: ${c[k].horas} → ${t[k].horas}`);
    for (const [R, z] of [[Rc, c], [Rt, t]]) if (noCerrado(z.mn, new Set(), R).length || noCerrado(z.ac, z.mn, R).length) off.push(`${who}: no es cerrado`);
  }
  assert.deepEqual(off, []);
});
