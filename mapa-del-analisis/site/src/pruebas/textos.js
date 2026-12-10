// Los textos de las rutas pasan por `md`: escapa el HTML, convierte **negrita** y *cursiva* sin tocar las estrellas
// matemáticas (K*, §2.5*) y cambia cada enlace simbólico (DISENO-MODELO-V3.md, sección 2.4) por el nombre actual de la
// pieza, con un enlace a su casa: [[l:…]] una lectura, [[t:…]] un tramo, [[m:…]] una materia, [[r:…]] una ruta.
"use strict";
const assert = require("assert/strict");
const {prueba, modelo, indiceReal} = require("./cargar.js");

const INDICE = {
  lecturas: {
    grupos: {t: "Grupos: acciones y teoremas de Sylow", corto: "grupos y acciones", casa: "materia:algebra", main: []},
    propia: {t: "Una lectura propia: con subtítulo", casa: "ruta:r1", main: []},
    am: {t: "Álgebra conmutativa", corto: "*Atiyah–Macdonald*, caps. 1–3", casa: "materia:algebra", main: []},
    suelta: {t: "Sin casa", main: []},
  },
  materias: [{id: "algebra", t: "Grupos y anillos", camino: ["l:grupos"]}],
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

prueba("[[l:…]]: el nombre corto de la lectura y su casa, la materia o la ruta", () => {
  modelo(INDICE);
  assert.equal(md("se apoya en [[l:grupos]]."), `se apoya en ${a("#base/algebra/grupos", "grupos y acciones")}.`);
  assert.equal(md("y en [[l:propia]]"), `y en ${a("#ruta/r1/propia", "Una lectura propia")}`);  // sin corto: el título hasta los dos puntos
  assert.equal(md("[[l:suelta]]"), a("#base", "Sin casa"));
});

prueba("[[l:…]] y [[m:…]]: con mayúscula al empezar una oración", () => {
  modelo(INDICE);
  assert.equal(md("[[l:grupos]] va primero"), `${a("#base/algebra/grupos", "Grupos y acciones")} va primero`);
  assert.equal(md("Hecho. [[l:grupos]] sigue"), `Hecho. ${a("#base/algebra/grupos", "Grupos y acciones")} sigue`);
  assert.equal(md("¿Y después? [[m:algebra]]"), `¿Y después? ${a("#base/algebra", "Grupos y anillos")}`);
  assert.equal(md("Se apoya en [[m:algebra]]"), `Se apoya en ${a("#base/algebra", "grupos y anillos")}`);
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
  assert.equal(md("[[l:grupos|este capítulo]] va primero"), `${a("#base/algebra/grupos", "este capítulo")} va primero`);
  assert.equal(md("[[m:algebra|la materia]]"), a("#base/algebra", "la materia"));
  assert.equal(md("[[r:r1|la ruta de Medida]]"), a("#ruta/r1", "la ruta de Medida"));
});

prueba("los nombres con un libro en cursiva lo muestran en cursiva", () => {
  modelo(INDICE);
  assert.equal(md("se lee en [[l:am]]"), `se lee en ${a("#base/algebra/am", "<i>Atiyah–Macdonald</i>, caps. 1–3")}`);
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
               `<b>Antes</b>: ${a("#base/algebra/grupos", "grupos y acciones")} y <i>luego</i> ${a("#ruta/r1", "Medida")}.`);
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

// The reference bibliography of «Acerca de» (progtool/referencia.json): a row per materia, «—» as an empty cell.
prueba("refTablaHTML: una fila por materia, los libros en cursiva y «—» como celda vacía", () => {
  modelo(INDICE);
  const h = refTablaHTML([{materia: "Álgebra", referencia: "Artin, *Algebra*", siguiente: "—", alternativas: "Judson", castellano: "Cortiñas (complemento)", programas: "Dummit y Foote"}]);
  assert.match(h, /<th scope="row">Álgebra<\/th><td data-l="Referencia">Artin, <i>Algebra<\/i><\/td><td class="none" data-l="Nivel siguiente">—<\/td>/);
  assert.match(h, /<td data-l="Alternativas">Judson<\/td><td data-l="En castellano">Cortiñas \(complemento\)<\/td><td data-l="En muchos programas">Dummit y Foote<\/td><\/tr>/);
  assert.match(h, /<th scope="col">En castellano<\/th><th scope="col">En muchos programas<\/th>/);
  assert.equal(refTablaHTML([]), "");
  assert.equal(refTablaHTML(undefined), "");
});

prueba("la tabla de referencia del índice real: seis textos por fila y una fila por materia", () => {
  const filas = indiceReal().referencia;
  assert.ok(Array.isArray(filas) && filas.length >= 30, "faltan filas");
  for (const f of filas) assert.deepEqual(Object.keys(f).sort(), ["alternativas", "castellano", "materia", "programas", "referencia", "siguiente"]);
  assert.equal(new Set(filas.map(f => f.materia)).size, filas.length, "una materia repetida");
});
