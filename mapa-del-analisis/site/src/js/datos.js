// Lo que se pide a la red después de data/indice.json (que carga arranque.js): el detalle de cada ruta
// (data/rutas/<id>.json), los textos largos de las lecturas (data/lecturas.json) y las fichas de las materias con los
// exámenes (data/materias.json y data/examenes.json), una vez cada uno.
// The long texts: a route's own (its notes on each unit, its tramos) in data/rutas/<id>.json, and every reading's in
// data/lecturas.json, loaded once with the first route opened. A unit's own `trata` replaces its reading's.

const DETAIL={},LECD_F=["temas_lista","trata","clave","aprender","ej","comp","alt","optr","control"];
let LECD_P=null;
function loadLecD(){return LECD_P||(LECD_P=fetch("data/lecturas.json",{cache:"no-cache"}).then(r=>{if(!r.ok)throw new Error("data/lecturas.json: "+r.status);return r.json()}).then(d=>{LECD=d}).catch(e=>{LECD_P=null;throw e}))}
function loadDetail(p){const url=p.sinRuta?"data/sin_ruta/"+encodeURIComponent(p.libro)+".json":"data/rutas/"+encodeURIComponent(p.id)+".json";  // a book without a route has its long texts apart
  return DETAIL[p.id]||(DETAIL[p.id]=Promise.all([fetch(url,{cache:"no-cache"}).then(r=>{if(!r.ok)throw new Error(url+": "+r.status);return r.json()}),loadLecD()]).then(([d])=>{
  Object.assign(p,d.ruta||{});const U=Object.fromEntries(p.units.map(u=>[u.lectura,u]));
  for(const u of p.units){const x=LECD[u.lectura]||{};for(const f of LECD_F)if(x[f]!==undefined&&u[f]===undefined)u[f]=x[f]}
  for(const x of d.units||[])if(U[x.lectura])Object.assign(U[x.lectura],x);
  if(p.next){const R=Object.fromEntries(p.next.rows.map(r=>[r.id,r]));for(const x of d.rows||[])if(R[x.id])Object.assign(R[x.id],x)}
  p._full=true}).catch(e=>{delete DETAIL[p.id];throw e}))}
// The ficha of every materia (data/materias.json) and the exams (data/examenes.json: their programs and classes), loaded
// once with the first materia page opened.
let FICHAS=null,EXAMS=null,FICHAS_P=null;
function loadFichas(){return FICHAS_P||(FICHAS_P=Promise.all(["materias","examenes"].map(f=>fetch("data/"+f+".json",{cache:"no-cache"}).then(r=>{if(!r.ok)throw new Error("data/"+f+".json: "+r.status);return r.json()}))).then(([a,b])=>{FICHAS=a;EXAMS=b}).catch(e=>{FICHAS_P=null;throw e}))}
