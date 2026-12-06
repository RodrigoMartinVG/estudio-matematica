// Lo que se pide a la red después de data/indice.json (que carga arranque.js): el detalle de cada ruta
// (data/rutas/<id>.json) y los textos largos de las lecturas (data/lecturas.json), una vez cada uno.
// The long texts: a route's own (its notes on each unit, its tramos) in data/rutas/<id>.json, and every reading's in
// data/lecturas.json, loaded once with the first route opened. A unit's own `trata` replaces its reading's.

const DETAIL={},LECD_F=["temas_lista","trata","clave","aprender","ej","comp","alt","optr","control"];
let LECD_P=null;
function loadLecD(){return LECD_P||(LECD_P=fetch("data/lecturas.json",{cache:"no-cache"}).then(r=>{if(!r.ok)throw new Error("data/lecturas.json: "+r.status);return r.json()}).then(d=>{LECD=d}).catch(e=>{LECD_P=null;throw e}))}
function loadDetail(p){return DETAIL[p.id]||(DETAIL[p.id]=Promise.all([fetch("data/rutas/"+encodeURIComponent(p.id)+".json",{cache:"no-cache"}).then(r=>{if(!r.ok)throw new Error("data/rutas/"+p.id+".json: "+r.status);return r.json()}),loadLecD()]).then(([d])=>{
  Object.assign(p,d.ruta||{});const U=Object.fromEntries(p.units.map(u=>[u.lectura,u]));
  for(const u of p.units){const x=LECD[u.lectura]||{};for(const f of LECD_F)if(x[f]!==undefined&&u[f]===undefined)u[f]=x[f]}
  for(const x of d.units||[])if(U[x.lectura])Object.assign(U[x.lectura],x);
  if(p.next){const R=Object.fromEntries(p.next.rows.map(r=>[r.id,r]));for(const x of d.rows||[])if(R[x.id])Object.assign(R[x.id],x)}
  p._full=true}).catch(e=>{delete DETAIL[p.id];throw e}))}
