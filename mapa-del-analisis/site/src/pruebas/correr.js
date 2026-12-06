// Corre las pruebas unitarias de la página con Node, sin npm ni dependencias: carga los archivos puros (cargar.js) y cada
// archivo de pruebas de esta carpeta, y las corre en orden. Dice cuáles fallan, con el motivo, y termina con 1 si alguna
// falla. Lo corre el flujo de GitHub.
//
// Uso, desde mapa-del-analisis/: node site/src/pruebas/correr.js
"use strict";
const fs = require("fs");
const path = require("path");
const {PRUEBAS, ESTADO} = require("./cargar.js");

const archivos = fs.readdirSync(__dirname).filter(f => f.endsWith(".js") && !["cargar.js", "correr.js"].includes(f)).sort();
for (const f of archivos) {
  ESTADO.archivo = path.basename(f, ".js");
  require(path.join(__dirname, f));
}

(async () => {
  let fallas = 0;
  for (const p of PRUEBAS) {
    try {
      await p.fn();
    } catch (e) {
      fallas++;
      console.log(`FALLA ${p.archivo}: ${p.nombre}\n  ${String(e && e.message || e).split("\n").join("\n  ")}`);
    }
  }
  const por = archivos.map(f => `${path.basename(f, ".js")} ${PRUEBAS.filter(p => p.archivo === path.basename(f, ".js")).length}`);
  console.log(`pruebas: ${PRUEBAS.length} (${por.join(", ")}); fallas: ${fallas}`);
  process.exitCode = fallas ? 1 : 0;
})();
