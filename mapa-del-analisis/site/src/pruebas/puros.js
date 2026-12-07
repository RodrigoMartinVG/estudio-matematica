// Los archivos puros (los de «puros» en site/src/js/orden.json) no tocan el DOM, el almacenamiento ni la red, ni al
// cargar ni después: así se pueden probar con Node. Cargar ya lo comprueba para lo que corre al cargar (cargar.js no
// tiene DOM); esta prueba busca, fuera de los comentarios, los nombres del navegador que no deberían aparecer.
"use strict";
const assert = require("assert/strict");
const fs = require("fs");
const path = require("path");
const {prueba, JS, ORDEN} = require("./cargar.js");

const BROWSER = /\b(document|window|localStorage|sessionStorage|indexedDB|location|history|navigator|fetch|XMLHttpRequest|setTimeout|setInterval|requestAnimationFrame|getComputedStyle|matchMedia|IntersectionObserver|ResizeObserver|CSS)\b/;

prueba("los archivos puros no nombran el DOM, el almacenamiento ni la red", () => {
  const bad = [];
  for (const f of ORDEN.puros) {
    fs.readFileSync(path.join(JS, f), "utf8").split("\n").forEach((line, i) => {
      const code = line.replace(/^\s*\/\/.*$/, "").replace(/(^|[\s;,{}()])\/\/\s.*$/, "$1");  // full-line and trailing comments
      const m = BROWSER.exec(code);
      if (m) bad.push(`${f}:${i + 1}: ${m[1]}`);
    });
  }
  assert.deepEqual(bad, []);
});

prueba("orden.json nombra cada archivo de js/ una vez, y los puros van antes", () => {
  const listed = ORDEN.puros.concat(ORDEN.dom), there = fs.readdirSync(JS).filter(f => f.endsWith(".js")).sort();
  assert.deepEqual([...listed].sort(), there);
  assert.equal(new Set(listed).size, listed.length);
});

prueba("marcasVigentes cuenta solo las marcas que apuntan a un elemento que sigue en la lista", () => {
  // una lista de 6 que antes tenía 8: las marcas 6 y 7 quedaron guardadas y no cuentan («Lista: 7 de 6»)
  assert.equal(marcasVigentes([0, 1, 2, 3, 4, 5, 6, 7], 6), 6);
  assert.equal(marcasVigentes([6, 7], 6), 0);
  assert.equal(marcasVigentes([0, 0, 2], 6), 2);  // repetidas, una vez
  assert.equal(marcasVigentes([-1, 1.5, "2", 3], 6), 1);  // solo enteros en rango
  assert.equal(marcasVigentes(undefined, 6), 0);
  assert.equal(marcasVigentes([0, 1], 0), 0);
});
