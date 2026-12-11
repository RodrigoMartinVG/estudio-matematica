// Carga los archivos puros de la página (los de «puros» en site/src/js/orden.json, en ese orden) en el ámbito global de
// Node, como los cargaría el navegador: sus declaraciones de nivel superior quedan a la vista de las pruebas, que las
// llaman por su nombre (pickOpt, mpCalculo, md…). No hay DOM ni almacenamiento: un archivo puro que los tocara al cargar
// fallaría acá, y puros.js revisa que tampoco los nombren.
//
// También da lo que comparten las pruebas: `prueba(nombre, fn)` para registrar una, `modelo(indice, perfil)` para armar
// el modelo de la página desde un data/indice.json (de juguete o el real), `indiceReal()` y `detalles()`.
"use strict";
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const SITE = path.join(__dirname, "..", "..");  // site/
const JS = path.join(SITE, "src", "js");
const ORDEN = JSON.parse(fs.readFileSync(path.join(JS, "orden.json"), "utf8"));
for (const f of ORDEN.puros) vm.runInThisContext(fs.readFileSync(path.join(JS, f), "utf8"), {filename: path.join(JS, f)});

const PRUEBAS = [];
const ESTADO = {archivo: ""};  // the test file being loaded (correr.js sets it before requiring each one)
const prueba = (nombre, fn) => { PRUEBAS.push({archivo: ESTADO.archivo, nombre, fn}) };

// The page's model from an index like data/indice.json, as the page builds it after loading (setModel, indexPages), with
// no marks and the given answers of «Por dónde empezar» (`demostraciones: "si"` leaves «Lenguaje y demostración» out).
function modelo(indice, perfil = {demostraciones: "si"}) {
  setModel(JSON.parse(JSON.stringify(indice)));  // setModel writes into the routes: keep the caller's copy intact
  indexPages();
  PROG.done = {};
  PROG.data = {v: 2, marcas: {}, perfil};
}

let REAL = null;
const indiceReal = () => REAL || (REAL = JSON.parse(fs.readFileSync(path.join(SITE, "data", "indice.json"), "utf8")));

// The detail of every owner of tramos, as [its path under data/, its contents]: each route (data/rutas/<id>.json) and each
// book without a route (data/sin_ruta/<libro>.json, stage E; the folder may be missing or empty).
function detalles() {
  const out = [];
  for (const dir of ["rutas", "sin_ruta"]) {
    const d = path.join(SITE, "data", dir);
    if (fs.existsSync(d)) for (const f of fs.readdirSync(d).sort()) out.push([dir + "/" + f, JSON.parse(fs.readFileSync(path.join(d, f), "utf8"))]);
  }
  return out;
}
// The detail of one owner, as the page loads it (loadDetail): a route by its id, a book without a route by its book.
const detalle = p => JSON.parse(fs.readFileSync(path.join(SITE, "data", p.sinRuta ? "sin_ruta" : "rutas", (p.sinRuta ? p.libro : p.id) + ".json"), "utf8"));

module.exports = {prueba, PRUEBAS, ESTADO, modelo, indiceReal, detalles, detalle, SITE, JS, ORDEN};
