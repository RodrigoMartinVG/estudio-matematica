// Los destinos (modelo v4, etapa D): «¿Adónde querés llegar?» en la portada, el catálogo (#destinos: los libros de
// posgrado por área, los bloques del examen y las materias) y la página de cada libro (#destino/<libro>[/<pieza>]): lo
// que supone, cuánto lleva desde cero y con lo que ya hiciste, sus paradas, su lista en orden en el mínimo o en el
// aconsejado, los planes que pasan por él, lo que las rutas le dejaron y sus problemas de examen. Un bloque del examen
// como destino (#destino/examen:<bloque>) es la vista de siempre (examen.js). Los cálculos están en destinos-calculo.js.
//
// The indexes load after the first paint (loadIdx, from boot); a destination or a plan loads whole when its page opens.
// When they arrive, the figures of «Acerca de» count the books and the plans (cifrasAlDia, in arranque.js).
// A failed request says so with «Reintentar» (netFail), like every other one.

let IDX_P=null;
const getJSON=f=>fetch(f,{cache:"no-cache"}).then(r=>{if(!r.ok)throw new Error(f+": "+r.status);return r.json()});
function loadIdx(){if(PLANS&&DESTS)return Promise.resolve();
  if(!IDX_P)IDX_P=Promise.all([getJSON("data/planes.json"),getJSON("data/destinos.json")]).then(([p,d])=>{PLANS=p;DESTS=d;cifrasAlDia()}).catch(e=>{IDX_P=null;throw e});return IDX_P}
const loadDest=b=>DEST_FULL[b]?Promise.resolve(DEST_FULL[b]):getJSON(`data/destinos/${b}.json`).then(x=>DEST_FULL[b]=x);
const loadPlanFull=id=>PLAN_FULL[id]?Promise.resolve(PLAN_FULL[id]):getJSON(`data/planes/${id}.json`).then(x=>PLAN_FULL[id]=x);
let DMAT=null;  // the four books read as a materia: their contract and the texts of their routes (data/destinos/materias.json)
const loadDestMaterias=()=>DMAT?Promise.resolve(DMAT):getJSON("data/destinos/materias.json").then(x=>DMAT=x);
// What a view needs before it can be drawn: drawn again when it arrives, if it is still on screen; a failure, noticed.
function needData(ps,tab,draw,msg){Promise.all(ps).then(()=>{if(onScreen(tab))draw()},()=>netFail(msg,draw))}

// The area of a destination: the one of the route that read it; for a destination that is a reading (Humphreys), its
// materia's; or of the route of its first tramo, when no plan reads it; or of the first plan that does.
function destArea(e){const r=(e.rutas||[])[0];if(r&&PROGS.find(q=>q.id===r))return areaOf(r);
  const m=(isL(e.primera||"")||(tramoOf(e.primera)||{p:{}}).p.sinRuta)&&matOf(e.primera);if(m&&m.area)return m.area;const t=!(e.planes||[]).length&&tramoOf(e.primera);if(t)return areaOf(t.p.id);
  const p=(PLANS&&PLANS.planes||[]).find(x=>x.id===(e.planes||[])[0]),f=p&&famDe(p.familia),a=f&&AREAD.find(x=>x.id===f[2]);return a?a.t:""}
const planT=id=>((PLANS&&PLANS.planes||[]).find(p=>p.id===id)||{}).t||id;
// The drawing of a destination: the one of a route that read it or, if none did, of the route of its first piece.
function destRuta(e){const r=(e.rutas||[]).find(x=>PROGS.find(q=>q.id===x));if(r)return r;const t=tramoOf(e.primera);if(t&&!t.p.sinRuta)return t.p.id;
  const q=PROGS.find(q=>q.units.some(u=>"l:"+u.lectura===e.primera));return q?q.id:null}
const destCard=(b,e)=>{const a=destArea(e),r=destRuta(e);return `<a class="rc dest-c" href="#destino/${esc(b)}" style="--ac:${ACOL[a]||"var(--mute)"}">${r?`<span class="rc-art">${artSVG(r)}</span>`:""}<span class="rc-t">${md(e.t)}</span><span class="rc-g">Desde cero, ${dosCifras(e.minimo.horas,e.aconsejado.horas)}.${e.paradas.length?` ${e.paradas.length===1?"Una parada":`${e.paradas.length} paradas`} antes del final.`:""}</span><span class="rc-m">${e.planes.length?`En ${e.planes.length===1?"un plan sugerido":`${e.planes.length} planes sugeridos`}`:"Todavía en ningún plan sugerido"}</span></a>`};
const destPorArea=()=>{const g=new Map();for(const [b,e] of Object.entries(DESTS.libros)){const a=destArea(e)||"Otros";(g.get(a)||g.set(a,[]).get(a)).push([b,e])}
  const ord=AREAD.map(a=>a.t);return [...g].sort((x,y)=>(ord.indexOf(x[0])+1||99)-(ord.indexOf(y[0])+1||99)).map(([a,xs])=>[a,xs.sort((p,q)=>p[1].minimo.horas-q[1].minimo.horas)])};
const examBloques=()=>((PLANS&&PLANS.planes||[]).find(p=>p.grupo==="examen")||{}).bloques||[];

// «¿Adónde querés llegar?», on the home page: the three kinds of destination, each with a way in.
function adondeHTML(){if(!DESTS||!PLANS)return '<p class="mute small">Cargando los destinos…</p>';
  const ex=examBloques(),areas=destPorArea();
  return `<div class="adonde">
    <div class="ad-c"><h4>A un examen de calificación</h4><p class="small mute">Los cuatro bloques de los exámenes generales, con los programas que elijas: lo que piden todos, lo que piden algunos y cuánto lleva.</p><ul class="ad-l">${ex.map(b=>`<li><a href="#destino/examen:${esc(b.id)}">${esc(b.t)}</a></li>`).join("")}</ul><p class="small"><a href="#examen">Elegir los programas</a> · <a href="#plan/examen">El plan del examen</a></p></div>
    <div class="ad-c"><h4>A un libro de posgrado</h4><p class="small mute">${nf(Object.keys(DESTS.libros).length)} libros, por área: qué supone cada uno, sus paradas y cuánto lleva desde cero y con lo que ya hiciste.</p><ul class="ad-l">${areas.map(([a,xs])=>`<li><a href="#destinos/${esc((AREAD.find(x=>x.t===a)||{}).id||"")}">${esc(a)}</a> <span class="mute">· ${xs.length}</span></li>`).join("")}</ul><p class="small"><a href="#destinos">Todos los libros</a></p></div>
    <div class="ad-c"><h4>A una materia</h4><p class="small mute">Las ${nf(MATS.length)} materias, una por una: las de calificación, las de grado, las de área y las de especialidad, con lo que ya cubrió tu carrera.</p><p class="small"><a href="#materias">Ver las materias</a></p></div></div>`}

// #destinos[/<area>]: the books by area (or those of one area), the exam's blocks, the materias and the search.
let DEST_AREA=null;
function renderDestinos(){const el=$("#destinosView");if(!el)return;if(!PROGS.length){el.innerHTML='<p class="mute">Cargando los destinos…</p>';return}
  if(!DESTS||!PLANS){el.innerHTML='<p class="mute">Cargando los destinos…</p>';needData([loadIdx()],"destinos",renderDestinos,"No se pudieron cargar los destinos.");return}
  const all=destPorArea(),sel=DEST_AREA&&AREAD.find(a=>a.id===DEST_AREA),areas=sel?all.filter(([a])=>a===sel.t):all;
  el.innerHTML=`${searchBox("todo")}
    <nav class="dest-nav small" aria-label="Áreas"><a href="#destinos"${!sel?' aria-current="page"':""}>Todas</a>${all.map(([a])=>{const id=(AREAD.find(x=>x.t===a)||{}).id||"";return ` · <a href="#destinos/${esc(id)}"${sel&&sel.t===a?' aria-current="page"':""}>${esc(a)}</a>`}).join("")}</nav>
    <h3 class="sub-h">A un libro de posgrado</h3><p class="small mute" style="max-width:72ch">Cada libro dice qué supone, según el propio libro; dónde conviene parar; y cuánto lleva desde cero en el mínimo (lo que usa de verdad) y en el aconsejado (con las lecturas de madurez que conviene hacer antes).</p>
    ${areas.map(([a,xs])=>`<div class="area"><h4 class="area-h"><i style="background:${ACOL[a]||"var(--mute)"}"></i>${areaId(a)?`<a href="#area/${esc(areaId(a))}">${esc(a)}</a>`:esc(a)}</h4><div class="rcs">${xs.map(([b,e])=>destCard(b,e)).join("")}</div></div>`).join("")}
    ${sel?"":`<h3 class="sub-h">A un examen de calificación</h3><div class="rcs ex-bl">${examBloques().map(b=>`<a class="rc ex-c" href="#destino/examen:${esc(b.id)}"><span class="rc-t">${esc(b.t)}</span><span class="rc-g">Lo que piden los programas que elijas, desde cero y con lo que ya hiciste, y exámenes reales para simular.</span></a>`).join("")}</div><p class="small"><a href="#examen">Todos los bloques, con los programas</a> · <a href="#plan/examen">El plan del examen, bloque por bloque</a></p>
    <h3 class="sub-h">A una materia</h3><p class="small" style="max-width:72ch">Las ${nf(MATS.length)} materias tienen su página: su camino, sus otras formas, qué piden antes y qué examen las evalúa. <a href="#materias">Ver las materias</a></p>`}`}

// ---------- one book ----------

let DEST_ON=null,DEST_SUB=null,DMODO="minimo";try{if(localStorage.getItem("modo-destino-v1")==="aconsejado")DMODO="aconsejado"}catch(_){}
const DLISTA={};  // the list of each destination in each mode: it does not depend on your progress
const destLista=(b,x,m)=>DLISTA[b+"|"+m]||(DLISTA[b+"|"+m]=destinoLista(x,m));
const citaTxt=c=>c&&c.cita?` <span class="cita">«${esc(c.cita)}»</span>`:"";
// where the book says it: the place and the printed page; a passage read in another edition (`ed`) says which one
const dondeTxt=c=>c&&(c.donde||c.pag)?` <span class="mute">(${[c.donde,c.pag?`p. ${c.pag}`:""].filter(Boolean).map(esc).join(", ")}${c.ed?`; en otra edición: ${md(c.ed)}`:""})</span>`:"";
const ordenTxt=v=>v===true||v==="si"?"sí":v===false?"no":String(v||"");
// an item of the lists of `supone`: a materia, a piece (m:…, l:…, t:…) or the start of a materia's path up to a piece
const matHasta=x=>{if(typeof x==="string")return destRef(x);const m=MAT[x.m];return `${m?`<a href="#materia/${esc(m.id)}">${esc(m.t)}</a>`:esc(x.m||"")}${x.hasta?` (hasta ${pieceA(x.hasta,null)})`:""}`};
const destRef=d=>{const s=String(d||"");if(s.startsWith("m:")){const m=MAT[s.slice(2)];return m?`<a href="#materia/${esc(m.id)}">${esc(m.t)}</a>`:esc(s)}if(s.startsWith("destino:")){const e=DESTS&&DESTS.libros[s.slice(8)];return `<a href="#destino/${esc(s.slice(8))}">${e?md(e.t):esc(s.slice(8))}</a>`}return s.startsWith("l:")||s.startsWith("t:")?pieceA(s,null):esc(s)};
// The entry contract: what the book takes as known (with its words and where it says it), what can be skipped, whether it
// is read in order and what is worth reading before it.
// When the book does not say what it takes as known (`supone` null), its note says where that was looked for. What the book
// says only for a part of it (`parcial`, the opening of a chapter) says so, and so does an order the book does not state
// (`inferido`: deduced from how the book is built).
function contratoHTML(c){if(!c)return"";const s=c.supone,o=c.en_orden;
  return `${s?`<div class="ul"><span class="k">Supone</span><div class="rds"><div class="rd">${s.parcial?`<p class="small mute" style="margin:0 0 4px">Lo dice para una parte del libro, no para todo.</p>`:""}${md(s.texto)}${citaTxt(s)}${dondeTxt(s)}${(s.usa||[]).length?`<p class="small" style="margin:6px 0 0">Lo usa: ${listY(s.usa.map(matHasta))}.</p>`:""}${(s.conviene||[]).length?`<p class="small" style="margin:6px 0 0">Conviene tener: ${listY(s.conviene.map(matHasta))}.</p>`:""}</div></div></div>`:c.nota?`<div class="ul"><span class="k">Supone</span><div class="rds"><div class="rd">${md(c.nota)}</div></div></div>`:""}
    ${(c.saltear||[]).length?`<div class="ul"><span class="k">Se puede saltear</span><div class="rds"><ul class="tl">${c.saltear.map(x=>`<li>${md(x.texto)}${dondeTxt(x)}</li>`).join("")}</ul></div></div>`:""}
    ${o?`<div class="ul"><span class="k">En orden</span><div class="rds"><div class="rd"><b>${esc(ordenTxt(o.valor))}</b>${o.inferido?` <span class="mute">(deducido de cómo está armado el libro, que no lo dice)</span>`:""}${o.nota?`: ${md(o.nota)}`:""}${citaTxt(o)}${dondeTxt(o)}</div></div></div>`:""}
    ${(c.conviene_antes||[]).length?`<div class="ul"><span class="k">Conviene antes</span><div class="rds"><ul class="tl">${c.conviene_antes.map(x=>`<li>${destRef(x.destino||x.m||x.k)}${citaTxt(x)}${dondeTxt(x)}</li>`).join("")}</ul></div></div>`:""}`}
const parteT=x=>{for(const k of TRAMO_OF.keys())if(libroDe(k)===x)return md(String(tramoOf(k).r.bname||x));return esc(x)};
// The «Comprobá» problems of the book's pieces, by class of exam: their texts come with the pieces' (the readings', and
// the routes' of its tramos) and the names of the classes with the exams (loadFichas), so they load when it opens.
function compruebaHTML(b,x){const P=x.problemas||{},cs=Object.keys(P),n=cs.reduce((a,c)=>a+P[c].length,0);if(!n)return"";
  const routes=[...new Set(x.piezas.map(k=>tramoOf(k)).filter(Boolean).map(t=>t.p))],ready=OPEN["dcomp:"+b]&&LECD&&FICHAS&&routes.every(q=>q._full);
  const ct=c=>(((EXAMS&&EXAMS.clases)||{})[c]||{}).t;
  const list=()=>cs.map(c=>`<h4 class="dtx-h">${esc(claseT(ct(c)||"otra clase"))} <span class="mute small">· ${P[c].length}</span></h4><ul class="tl small">${P[c].map(([k,i])=>{const p=probsOf(k)[i];return p?`<li>${probA(p)} <span class="mute">· ${pieceA(k,null)}</span>${p.x||p.sol?`<details class="more px"><summary>Ver el tema${p.sol?" y la solución":""}</summary><p class="small">${p.x?md(p.x):""}${p.sol&&/^https:\/\//.test(p.sol)?`${p.x?" · ":""}<a href="${esc(p.sol)}" target="_blank" rel="noopener">solución</a>`:""}</p></details>`:""}</li>`:""}).join("")}</ul>`).join("");
  return `<details class="more dcomp" data-key="dcomp:${esc(b)}" data-dcomp="${esc(b)}"${OPEN["dcomp:"+b]?" open":""}><summary>Comprobá: ${nf(n)} ${n===1?"problema":"problemas"} de examen sobre este libro, por clase de examen</summary>${ready?list():OPEN["dcomp:"+b]?'<p class="small mute">Cargando los problemas…</p>':""}</details>`}
document.addEventListener("toggle",e=>{const d=e.target;if(!(d&&d.matches&&d.matches("details[data-dcomp]"))||!d.open)return;const b=d.dataset.dcomp,x=DEST_FULL[b];if(!x)return;OPEN["dcomp:"+b]=true;
  const routes=[...new Set(x.piezas.map(k=>tramoOf(k)).filter(Boolean).map(t=>t.p))].filter(q=>!q._full);
  needData([...(LECD?[]:[loadLecD()]),...(FICHAS?[]:[loadFichas()]),...routes.map(loadDetail)],"destino",renderDestino,"No se pudieron cargar los problemas.");if(!routes.length&&LECD&&FICHAS)renderDestino()},true);
const DEST_EXPL="El mínimo es lo que el libro usa de verdad: lo que hace falta para seguir sus pruebas. El aconsejado suma lo que conviene leer antes aunque el libro lo desarrolle por su cuenta: lecturas de madurez, marcadas, con su motivo. El repaso es otra forma de algo que ya está en la lista: va aparte y no suma. Las horas salen de las páginas, según lo exigente de cada libro, y cada página cuenta una sola vez.";
function renderDestino(){const el=$("#destinoView");if(!el)return;const b=DEST_ON;if(!PROGS.length){el.innerHTML='<p class="mute">Cargando el destino…</p>';return}
  if(!DESTS||!PLANS){el.innerHTML='<p class="mute">Cargando el destino…</p>';needData([loadIdx()],"destino",renderDestino,"No se pudo cargar el destino.");return}
  const e=DESTS.libros[b],back='<a class="back" href="#destinos" data-back>← Volver</a>';
  if(!e){el.innerHTML=`${back}<p class="empty">No hay un destino «${esc(b)}». <a href="#destinos">Ver todos los destinos</a>.</p>`;return}
  const x=DEST_FULL[b];if(!x){el.innerHTML=`${back}<p class="mute">Cargando ${md(e.t)}…</p>`;needData([loadDest(b)],"destino",renderDestino,`No se pudo cargar ${plainT(e.t)}.`);return}
  // a link to a piece (#destino/<libro>/<pieza>) opens it where it is: in this mode's list, in the other's, or in the review
  const sub=DEST_SUB;DEST_SUB=null;let modo=DMODO;
  if(sub){const inM=m=>destLista(b,x,m).lista.includes(sub),inR=m=>destLista(b,x,m).repaso.includes(sub);
    if(!inM(modo)&&!inR(modo)&&(inM(modo==="minimo"?"aconsejado":"minimo")||inR(modo==="minimo"?"aconsejado":"minimo")))modo=DMODO=modo==="minimo"?"aconsejado":"minimo";
    if(inM(modo))OPEN["d:"+b+":"+sub]=true;else if(inR(modo)){OPEN["drep:"+b]=true;OPEN["dr:"+b+":"+sub]=true}
    else if(destLista(b,x,modo).opcionales.includes(sub))OPEN["do:"+b+":"+sub]=true
    else{const h=pieceHash(sub);if(!h.startsWith("destino/"+b+"/")){location.replace("#"+h);return}}}
  const L=destLista(b,x,modo),ctx=destinoCtx(b,x,L.z,modo),cov=coverage(),on=progOnNow();
  const have=on?haveDe(cov,(PROG.data&&PROG.data.cubiertas)||{}):new Set(),y=have.size?pasoDe(x.piezas,[],have,have,pg=>cov.has(pg)):null;
  const a=destArea(e),r0=(e.rutas||[])[0],lede=((x.textos||[]).find(t=>t.campo==="lede"&&t.ruta===r0)||{}).x;
  const fin=new Map(L.paradas.map(p=>[p.hasta,p]));
  const card=(k,pre)=>pieceCard(k,{pre,p:ctx,cov});
  const lista=L.lista.map(k=>`${card(k,"d:"+b+":")}${fin.has(k)?`<p class="mcomp dparada">Hasta acá: <b>${md(fin.get(k).t)}</b> <span class="mcomp-h">(desde cero, ${dosCifras(fin.get(k).minimo,fin.get(k).aconsejado)})</span></p>`:""}`).join("");
  const rep=L.repaso.length?`<details class="more drep" data-key="drep:${esc(b)}"${OPEN["drep:"+b]?" open":""}><summary>Repaso: ${L.repaso.length} ${L.repaso.length===1?"pieza":"piezas"}, unas ${nf(modo==="aconsejado"?x.repaso.aconsejado:x.repaso.minimo)} h aparte</summary><p class="small mute">Otra forma de algo que ya está en la lista, o el repaso de una materia: conviene hojearla, hacer sus ejercicios marcados y pasar su control (<a href="#estudiar/repaso">Repaso</a>). No suma horas.</p>${L.repaso.map(k=>pieceCard(k,{pre:"dr:"+b+":",p:destinoCtx(b,x,L.z,modo),cov})).join("")}</details>`:"";
  // its optional tramos (stage E): optional in their materia and used by no piece of the book, they do not count
  const opc=L.opcionales.length?`<h3 class="sub-h">Opcionales</h3><p class="small mute" style="max-width:72ch">Tramos del libro que su materia tiene como opcionales y que ninguna otra pieza usa: no suman horas, ni al mínimo ni al aconsejado.</p><div class="units dopc">${L.opcionales.map(k=>pieceCard(k,{pre:"do:"+b+":",opt:true,cov})).join("")}</div>`:"";
  const pl=[...new Map((x.planes||[]).map(p=>[p.plan,p])).keys()];
  const fig=(t,mn,ac,pmn,pac)=>`<div><span class="k">${t}</span><b>${dosCifras(mn,ac)}</b>${pmn!=null?` <span class="mute small">(${nf(pmn)}${pac>pmn?` y ${nf(pac)}`:""} pág.)</span>`:""}</div>`;
  el.innerHTML=`${back}<div class="rhero" style="--ac:${ACOL[a]||"var(--mute)"}"><div><div class="rh-area"><i></i>Destino${a?` · ${areaId(a)?`<a href="#area/${esc(areaId(a))}">${esc(a)}</a>`:esc(a)}`:""}</div><h2>${md(e.t)}</h2>${lede?`<p class="lede" style="margin-top:4px">${md(lede)}</p>`:""}</div>${destRuta(e)?`<div class="rhero-art">${artSVG(destRuta(e))}</div>`:""}</div>
    <div class="dcifras">${fig("Desde cero",x.minimo.horas,x.aconsejado.horas,x.minimo.paginas,x.aconsejado.paginas)}${y?fig("Con lo que ya hiciste, falta",y.minimo.horas,y.aconsejado.horas):""}${x.repaso.minimo||x.repaso.aconsejado?`<div class="small mute">Aparte, el repaso: unas ${nf(Math.max(x.repaso.minimo,x.repaso.aconsejado))} h, que no suman.</div>`:""}<details class="more rh-expl" data-key="dexpl"${OPEN.dexpl?" open":""}><summary>Qué cuenta cada cifra</summary><p class="small">${DEST_EXPL}</p></details></div>
    ${mpAddHTML("libro:"+b)}
    <h3 class="sub-h">Qué supone el libro</h3><div class="ficha dcontrato">${contratoHTML(x.contrato)}</div>${Object.entries(x.contratos_partes||{}).map(([p,c])=>`<h4 class="dtx-h">${parteT(p)}</h4><div class="ficha dcontrato">${contratoHTML(c)}</div>`).join("")}
    ${x.paradas.length?`<h3 class="sub-h">Paradas</h3><p class="small mute" style="max-width:72ch">Dónde conviene parar: lo que lleva llegar hasta ahí desde cero. Cada parada está marcada en la lista.</p><ul class="tl dparadas">${x.paradas.map(p=>`<li><a href="#destino/${esc(b)}/${esc(p.hasta)}">${md(p.t)}</a>: ${dosCifras(p.minimo,p.aconsejado)}</li>`).join("")}<li><b>El libro entero</b>: ${dosCifras(x.minimo.horas,x.aconsejado.horas)}</li></ul>`:""}
    <h3 class="sub-h">La lista, en orden</h3>
    <div class="rview"><div class="seg" role="group" aria-label="Qué lista ver"><button type="button" data-dmodo="minimo" aria-pressed="${modo==="minimo"}">Mínimo</button><button type="button" data-dmodo="aconsejado" aria-pressed="${modo==="aconsejado"}">Aconsejado</button></div></div>
    <p class="small mute" style="max-width:72ch">${modo==="minimo"?`El mínimo: lo que el libro usa de verdad, ${L.lista.length} piezas. Cada una va después de lo que necesita; las que no son del libro dicen por qué están.`:`El aconsejado: suma, marcadas, las lecturas que conviene hacer antes aunque el libro no las use: ${L.lista.length} piezas. El repaso va aparte.`}</p>
    <div class="units dlista">${lista}</div>${rep}${opc}
    <h3 class="sub-h">Los planes que pasan por acá</h3>${pl.length?`<ul class="tl small">${pl.map(id=>`<li><a href="#plan/${esc(id)}">${esc(planT(id))}</a>${(x.en_planes||[]).includes(id)?' <span class="mute">· lo lee entero</span>':""}</li>`).join("")}</ul>`:(x.sigue_de||[]).length?'<p class="small mute">Ningún plan sugerido lo lee en sus pasos; estos lo proponen para seguir.</p>':'<p class="small mute">Todavía ningún plan sugerido pasa por este libro: se lee desde esta página.</p>'}${(x.sigue_de||[]).length?`<p class="small">Para seguir después de: ${x.sigue_de.map(s=>`<a href="#plan/${esc(s.plan)}">${esc(planT(s.plan))}</a> (${s.minimo||s.aconsejado?`suma ${dosCifras(s.minimo,s.aconsejado)}`:"no suma horas después del plan"})`).join(" · ")}.</p>`:""}${x.sin_plan?`<p class="small mute">Unas ${nf(x.sin_plan)} h de este libro no las lee ningún plan sugerido.</p>`:""}
    ${compruebaHTML(b,x)}
    ${(x.textos||[]).length?`<h3 class="sub-h">Sobre este destino</h3>${textosRutaHTML(x.textos,{skip:["lede"],open:OPEN})}`:""}`;
  if(sub){const k=OPEN["d:"+b+":"+sub]?"d:"+b+":"+sub:OPEN["do:"+b+":"+sub]?"do:"+b+":"+sub:"dr:"+b+":"+sub,d=el.querySelector(`details[data-key="${CSS.escape(k)}"]`);if(d){d.scrollIntoView({block:"start"});return true}}}
document.addEventListener("click",e=>{const t=e.target.closest&&e.target.closest("[data-dmodo]");if(!t)return;DMODO=t.dataset.dmodo;try{localStorage.setItem("modo-destino-v1",DMODO)}catch(_){}renderDestino();
  {const el=viewRoot().querySelector(`[data-dmodo="${DMODO}"]`);if(el)el.focus({preventScroll:true})}announce(DMODO==="minimo"?"La lista del mínimo.":"La lista del aconsejado.")});
