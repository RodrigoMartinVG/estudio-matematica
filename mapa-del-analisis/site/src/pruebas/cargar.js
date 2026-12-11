// Carga los archivos puros de la página (los de «puros» en site/src/js/orden.json, en ese orden) en el ámbito global de
// Node, como los cargaría el navegador: sus declaraciones de nivel superior quedan a la vista de las pruebas, que las
// llaman por su nombre (pickOpt, mpCalculo, md…). No hay DOM ni almacenamiento: un archivo puro que los tocara al cargar
// fallaría acá, y puros.js revisa que tampoco los nombren.
//
// También da lo que comparten las pruebas: `prueba(nombre, fn)` para registrar una, `modelo(indice, perfil)` para armar
// el modelo de la página desde un data/indice.json (de juguete o el real) y `indiceReal()`.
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

module.exports = {prueba, PRUEBAS, ESTADO, modelo, indiceReal, SITE, JS, ORDEN};
