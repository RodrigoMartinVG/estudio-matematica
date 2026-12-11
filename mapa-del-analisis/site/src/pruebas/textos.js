// Los textos de las rutas pasan por `md`: escapa el HTML, convierte **negrita** y *cursiva* sin tocar las estrellas
// matemáticas (K*, §2.5*) y cambia cada enlace simbólico (DISENO-MODELO-V3.md, sección 2.4) por el nombre actual de la
// pieza, con un enlace a su lugar: [[l:…]] una lectura (a su materia), [[t:…]] un tramo, [[m:…]] una materia, [[r:…]] una ruta.
"use strict";
const assert = require("assert/strict");
const {prueba, modelo, indiceReal} = require("./cargar.js");

const INDICE = {
  lecturas: {
    grupos: {t: "Grupos: acciones y teoremas de Sylow", corto: "grupos y acciones", main: []},
    propia: {t: "Una lectura propia: con subtítulo", main: []},
    am: {t: "Álgebra conmutativa", corto: "*Atiyah–Macdonald*, caps. 1–3", main: []},
    suelta: {t: "Sin materia", main: []},
  },
  materias: [{id: "algebra", t: "Grupos y anillos", camino: ["l:grupos"], opcionales: ["l:am"]}, {id: "medida", t: "Medida", camino: ["t:r1:1"], primera_vuelta: ["l:propia"]}],
  grafo: {},
  rutas: [{id: "r1", tag: "Medida", short: "Medida", units: [{lectura: "propia"}], pasos: [],
           tramos: [{id: "r1:1", num: "1–2", name: "Riemann", bname: "Axler, *MIRA*", a: 1, b: 9}]}],
};
const a = (href, text) => `<a class="lk" href="${href}">${text}</a>`;

prueba("md: escapa el HTML", () => {
  modelo(INDICE);
  assert.equal(md('<script>alert("x")</script> & \'y\''), "&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt; &amp; &#39;y&#39;");
  assert.equal(md(""), "");
  assert.equal(md(null), "");
  assert.equal(md(undefined), "");
});

prueba("md: negrita y cursiva, y las estrellas matemáticas quedan como están", () => {
  modelo(INDICE);
  assert.equal(md("**Teorema** de *Fubini*."), "<b>Teorema</b> de <i>Fubini</i>.");
  assert.equal(md("(ver *Rudin*)"), "(ver <i>Rudin</i>)");
  assert.equal(md("«*Analysis*»"), "«<i>Analysis</i>»");
  assert.equal(md("el dual K* y T*, §2.5* y ⊩*"), "el dual K* y T*, §2.5* y ⊩*");
  assert.equal(md("a * b * c"), "a * b * c");
  assert.equal(md("x*y*z"), "x*y*z");
});

prueba("[[l:…]]: el nombre corto de la lectura y su materia, con cualquier papel en ella", () => {
  modelo(INDICE);
  assert.equal(md("se apoya en [[l:grupos]]."), `se apoya en ${a("#materia/algebra/grupos", "grupos y acciones")}.`);
  // una lectura que lista una ruta va igual a su materia (desde la etapa C, la materia es el único contenedor)
  assert.equal(md("y en [[l:propia]]"), `y en ${a("#materia/medida/propia", "Una lectura propia")}`);  // sin corto: el título hasta los dos puntos
  assert.equal(md("[[l:suelta]]"), a("#materias", "Sin materia"));
});

prueba("[[l:…]] y [[m:…]]: con mayúscula al empezar una oración", () => {
  modelo(INDICE);
  assert.equal(md("[[l:grupos]] va primero"), `${a("#materia/algebra/grupos", "Grupos y acciones")} va primero`);
  assert.equal(md("Hecho. [[l:grupos]] sigue"), `Hecho. ${a("#materia/algebra/grupos", "Grupos y acciones")} sigue`);
  assert.equal(md("¿Y después? [[m:algebra]]"), `¿Y después? ${a("#materia/algebra", "Grupos y anillos")}`);
  assert.equal(md("Se apoya en [[m:algebra]]"), `Se apoya en ${a("#materia/algebra", "grupos y anillos")}`);
});

prueba("[[t:…]]: el autor del libro y el número del tramo, con enlace a su ruta", () => {
  modelo(INDICE);
  assert.equal(md("Pide [[t:r1:1]]."), `Pide ${a("#ruta/r1/r1:1", "Axler 1–2")}.`);
  assert.equal(md("[[t:r1:1]] empieza"), `${a("#ruta/r1/r1:1", "Axler 1–2")} empieza`);  // un tramo no cambia de mayúscula
});

prueba("[[r:…]]: la etiqueta de la ruta", () => {
  modelo(INDICE);
  assert.equal(md("después de [[r:r1]]"), `después de ${a("#ruta/r1", "Medida")}`);
});

prueba("[[…|texto]]: el texto dado, tal cual, con el mismo enlace", () => {
  modelo(INDICE);
  assert.equal(md("[[l:grupos|este capítulo]] va primero"), `${a("#materia/algebra/grupos", "este capítulo")} va primero`);
  assert.equal(md("[[m:algebra|la materia]]"), a("#materia/algebra", "la materia"));
  assert.equal(md("[[r:r1|la ruta de Medida]]"), a("#ruta/r1", "la ruta de Medida"));
});

prueba("los nombres con un libro en cursiva lo muestran en cursiva", () => {
  modelo(INDICE);
  assert.equal(md("se lee en [[l:am]]"), `se lee en ${a("#materia/algebra/am", "<i>Atiyah–Macdonald</i>, caps. 1–3")}`);
});

prueba("un enlace a algo que no existe deja el texto dado o el identificador, sin enlace", () => {
  modelo(INDICE);
  assert.equal(md("[[l:nada]]"), "nada");
  assert.equal(md("[[t:r1:9|el tramo 9]]"), "el tramo 9");
  assert.equal(md("[[m:otra]] y [[r:otra]]"), "otra y otra");
});

prueba("enlaces, negrita y cursiva juntos", () => {
  modelo(INDICE);
  assert.equal(md("**Antes**: [[l:grupos]] y *luego* [[r:r1]]."),
               `<b>Antes</b>: ${a("#materia/algebra/grupos", "grupos y acciones")} y <i>luego</i> ${a("#ruta/r1", "Medida")}.`);
});

prueba("con los datos reales, cada enlace simbólico de site/data/ apunta a algo que existe", () => {
  const indice = indiceReal();
  modelo(indice);
  const bad = [];
  let n = 0;
  const walk = (x, where) => {
    if (typeof x === "string") {
      for (const m of x.matchAll(/\[\[([lmtr]):([^\]|]+)(?:\|([^\]]*))?\]\]/g)) {
        n++;
        if (!md(m[0]).startsWith('<a class="lk" href="#')) bad.push(`${where}: ${m[0]}`);
      }
    } else if (Array.isArray(x)) x.forEach(y => walk(y, where));
    else if (x && typeof x === "object") Object.entries(x).forEach(([k, y]) => walk(y, where));
  };
  const fs = require("fs"), path = require("path"), {SITE} = require("./cargar.js"), data = path.join(SITE, "data");
  walk(indice, "data/indice.json");
  walk(JSON.parse(fs.readFileSync(path.join(data, "lecturas.json"), "utf8")), "data/lecturas.json");
  for (const f of fs.readdirSync(path.join(data, "rutas"))) walk(JSON.parse(fs.readFileSync(path.join(data, "rutas", f), "utf8")), "data/rutas/" + f);
  assert.deepEqual(bad.slice(0, 10), [], `${bad.length} enlaces rotos`);
  assert.ok(n > 1000, `solo ${n} enlaces simbólicos`);
});

// The later edition of a book (progtool/libros, `ed_posterior`) is a tag next to it; false means there is none.
prueba("bookTags: la edición posterior es una etiqueta, solo cuando es un texto", () => {
  const t = bookTags({ed_posterior: "6ª ed., 2025", ed_posterior_nota: "Con un capítulo <nuevo>."});
  assert.match(t, />hay una posterior: 6ª ed\., 2025<\/span>$/);
  assert.match(t, /title="Las páginas son de la edición que figura junto al nombre\. Hay una posterior: 6ª ed\., 2025\. Con un capítulo &lt;nuevo&gt;\."/);
  assert.equal(bookTags({ed_posterior: false}), "");
  assert.equal(bookTags({}), "");
});

// Solutions published online by the authors or the publisher (`soluciones_url`) count as solutions: the tag links to them,
// and «Comprobá» says so; never for a range that says it has none, nor with a link that is not https.
prueba("bookTags y solsHTML: las soluciones en línea son un enlace en la etiqueta y en «Comprobá»", () => {
  const u = {url: "https://stat110.net", nota: "Los autores las publican."};
  assert.match(bookTags({soluciones: "seleccionadas", soluciones_url: u}), /^<a class="tag sol" href="https:\/\/stat110\.net" target="_blank" rel="noopener" title="Trae respuestas, soluciones o pistas para una parte de los ejercicios\. Los autores las publican\.">soluciones de algunos ejercicios, en línea<\/a>$/);
  assert.equal(bookTags({soluciones: "seleccionadas"}), '<span class="tag" title="Trae respuestas, soluciones o pistas para una parte de los ejercicios">soluciones de algunos ejercicios</span>');
  assert.equal(bookTags({soluciones: "ninguna", soluciones_url: u}), "", "sin soluciones no hay etiqueta");
  assert.doesNotMatch(bookTags({soluciones: "completas", soluciones_url: {url: "http://stat110.net", nota: ""}}), /<a /, "solo enlaces https");
  const h = solsHTML({main: [{book: "Blitzstein–Hwang", soluciones: "seleccionadas", soluciones_url: u}], comp: [{book: "Sasane", soluciones: "completas"}, {book: "Otro", soluciones: "ninguna"}]});
  assert.equal(h, '<p class="small" style="margin:6px 0 0">En esta lectura traen soluciones: Blitzstein–Hwang (soluciones de algunos ejercicios, <a href="https://stat110.net" target="_blank" rel="noopener">en línea</a>) y Sasane (con soluciones).</p>');
  assert.match(solsHTML({main: [{book: "Folland", soluciones: "ninguna"}]}, "este tramo"), /Ninguno de los libros de este tramo trae soluciones/);
});

// The reference bibliography of «Acerca de» (progtool/referencia.json): a row per materia, a line per book with the tags of
// its registry entry (free, solutions, a later edition, not the demand), «—» as an empty cell and the note in a row below.
prueba("refTablaHTML: una fila por materia, un renglón por libro con sus etiquetas, «—» como celda vacía y la nota debajo", () => {
  modelo(INDICE);
  const h = refTablaHTML([{materia: "Álgebra", materias: ["grupos-anillos"],
    referencia: [{t: "Artin, *Algebra*", libro: "artin2", exigencia: "estandar"}], siguiente: [],
    alternativas: [{t: "Judson", libro: "judson", soluciones: "seleccionadas", libre: {url: "https://judsonbooks.org/", nota: "GFDL"}},
                   {t: "Knapp", libro: "knapp_ba", soluciones: "ninguna", ed_posterior: "3ª ed., 2030"}],
    castellano: [{t: "Cortiñas (complemento)", libro: "dm_cortinas_alg2"}], programas: "Dummit y Foote", nota: "La ruta sigue con *Aluffi*."}]);
  assert.match(h, /<th scope="col">En castellano<\/th><th scope="col">En muchos programas<\/th>/);
  assert.match(h, /<tr class="cn"><th scope="row">Álgebra<\/th><td data-l="Referencia"><span class="ri">Artin, <i>Algebra<\/i><\/span><\/td><td class="none" data-l="Nivel siguiente">—<\/td>/);
  assert.doesNotMatch(h, /libro estándar/, "la tabla no muestra la exigencia");
  assert.match(h, /<span class="ri">Judson<a class="tag libre" href="https:\/\/judsonbooks\.org\/"[^>]*>libre y legal<\/a><span class="tag"[^>]*>soluciones de algunos ejercicios<\/span><\/span><span class="ri">Knapp<span class="tag"[^>]*>hay una posterior: 3ª ed\., 2030<\/span><\/span>/);
  assert.match(h, /<td data-l="En castellano"><span class="ri">Cortiñas \(complemento\)<\/span><\/td><td data-l="En muchos programas"><span class="ri">Dummit y Foote<\/span><\/td><\/tr>/);
  assert.match(h, /<\/tr><tr class="rnota"><td colspan="6"><span class="rnota-k">Nota\.<\/span> La ruta sigue con <i>Aluffi<\/i>\.<\/td><\/tr><\/tbody>/);
  assert.equal(refTablaHTML([]), "");
  assert.equal(refTablaHTML(undefined), "");
});

prueba("la tabla de referencia del índice real: cada libro con su clave, una fila por materia de calificación", () => {
  const filas = indiceReal().referencia, M = indiceReal().materias;
  assert.ok(Array.isArray(filas) && filas.length >= 30, "faltan filas");
  for (const f of filas) {
    assert.deepEqual(Object.keys(f).filter(k => k !== "nota").sort(), ["alternativas", "castellano", "materia", "materias", "programas", "referencia", "siguiente"], f.materia);
    for (const c of ["referencia", "siguiente", "alternativas", "castellano"])
      for (const x of f[c]) assert.ok(typeof x.t === "string" && x.t && typeof x.libro === "string" && x.libro, `${f.materia}, ${c}: un libro sin texto o sin clave`);
    assert.equal(typeof f.programas, "string");
  }
  assert.equal(new Set(filas.map(f => f.materia)).size, filas.length, "una materia repetida");
  const con = new Set(filas.flatMap(f => f.materias));
  for (const m of M) if (m.nivel === "calificacion") assert.ok(con.has(m.id), `${m.id} no tiene fila`);
  const tags = refTablaHTML(filas);
  assert.match(tags, /class="tag libre"/); assert.match(tags, />con soluciones</);
});
