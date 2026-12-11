// Las pestañas y el hash (showTab, applyHash), los enlaces «Volver» y «recargar la página», y el arranque: cargar
// data/indice.json, armar el modelo y dibujar. Va último porque al cargar usa todo lo demás.

// #inicio (what the site is, and «¿Adónde querés llegar?»), #empezar (orientation in four steps); #destinos[/<area>] (the
// books by area, the exam's blocks, the materias) and #destino/<libro>[/<pieza>] (one book, opened at a piece);
// #destino/examen:<bloque> is the exam's view of that block; #planes (the tree of suggested plans) and #plan/<id>[/<pieza>]
// (one plan); #mi-plan is «Mi plan» (#plan alone was, until stage D, and goes there: hashNuevo); #materias (the catalog of materias) and #materia/<id> (one materia, with
// its ficha); #examen (the qualifying exams as a destination) and #examen/<bloque> (one block, with the programs you
// choose and its mock exams); #estudiar is the study guide, and #estudiar/<section> goes to one of its sections (the
// heading with id «e-<section>»). Since stage D there is no route view: #ruta/<id>[/<unit or tramo>] goes to its plan or
// destination (rutaHash), and so do the old #programas, #dependencias (the last route opened, remembered in this browser
// as programa-v1) and #medida (MIRA's); #rutas goes to #planes (hashNuevo). Old links to the analysis library (#temario, #biblioteca...) land on the home page.
// The hash, decoded; a malformed one («#glosario/100%») is used as is instead of throwing and leaving the page blank.
let ROUTE_MISSING=null;  // an old link to a route the site does not know: #planes says so, once
const progKey="programa-v1";  // the last route opened, before stage D: where the old #programas and #dependencias go
// The last destination or suggested plan opened, a convenience of this browser: «Seguí donde quedaste», on the home
// page, offers it when there is no «Mi plan».
const ULTIMO_K="ultimo-v1";
const ultimoAbierto=()=>{try{const h=localStorage.getItem(ULTIMO_K)||"";return /^(destino|plan)\/[^/]+$/.test(h)?h:null}catch(_){return null}};
const hashStr=()=>{const h=(location.hash||"").slice(1);try{return decodeURIComponent(h)}catch(_){return h}};
const tabFromHash=()=>{const h=hashStr();if(h.startsWith("ruta/")||h==="programas"||h==="medida"||h==="dependencias"||h==="planes")return "planes";
  if(h==="destinos"||h.startsWith("destinos/"))return "destinos";if(h.startsWith("destino/examen:"))return "examen";if(h.startsWith("destino/"))return "destino";if(h.startsWith("plan/"))return "sugerido";if(h==="materias"||h.startsWith("materia/")||h==="base"||h.startsWith("base/"))return "materias";if(h==="examen"||h.startsWith("examen/"))return "examen";if(h==="mi-plan"||h==="plan")return "mi-plan";if(h==="glosario"||h.startsWith("glosario/"))return "glosario";if(h==="estudiar"||h.startsWith("estudiar/"))return "estudiar";if(h==="acerca")return "acerca";if(h.startsWith("area/"))return "area";if(h==="empezar")return "empezar";return "inicio"};
// The site menu marks the view on screen (navMark, in menu.js): a book's page belongs to «Destinos»; a plan and an
// area's card, to «Planes».
function showTab(t){netClear();document.querySelectorAll("[data-tab]").forEach(s=>{s.hidden=s.dataset.tab!==t});document.body.dataset.cur=t;document.body.dataset.view="rutas";navMark(t);redrawStale(t)}
function applyHash(){{const n=hashNuevo(hashStr());if(n)history.replaceState(null,"","#"+n)}let h=hashStr();
  const wait=(tab,msg)=>{showTab(tab);loadIdx().then(applyHash,()=>netFail(msg,applyHash))};
  // an old link to a route (or to the last one opened) goes to its plan or destination, at the piece it named
  if(h==="programas"||h==="dependencias"||h==="medida"){h="ruta/"+(h==="medida"?"mira":(PROGS[progOn]||{}).id||"");history.replaceState(null,"","#"+h)}
  if(h.startsWith("ruta/")){if(!PROGS.length)return;if(!PLANS)return wait("planes","No se pudo abrir el enlace a la ruta.");
    const [rid,...rest]=h.slice(5).split("/"),n=rutaHash(rid,rest.join("/"));if(!n)ROUTE_MISSING=rid;history.replaceState(null,"","#"+(n||"planes"));h=hashStr()}
  // a tramo's link drawn before the index loaded names its own book: a part of another book, or a book read as a
  // materia, goes on to where it is read
  if(h.startsWith("destino/")&&!h.startsWith("destino/examen:")&&PROGS.length){if(!DESTS)return wait("destino","No se pudo cargar el destino.");
    const [b,...rest]=h.slice(8).split("/"),sub=rest.join("/"),d=!DESTS.libros[b]&&destinoDeLibro(b);
    if(d){history.replaceState(null,"","#"+(d.m?`materia/${d.m}`:`destino/${d.d}`)+(sub?"/"+sub:""));h=hashStr()}}
  const t=tabFromHash();
  showTab(t);
  if(t==="destinos"){DEST_AREA=h.startsWith("destinos/")?h.slice(9):null;renderDestinos();window.scrollTo({top:0});return}
  if(t==="destino"){const [b,...rest]=h.slice(8).split("/");try{localStorage.setItem(ULTIMO_K,"destino/"+b)}catch(_){}DEST_ON=b;DEST_SUB=rest.join("/")||null;if(!renderDestino())window.scrollTo({top:0});return}
  if(t==="planes"){renderPlanes();window.scrollTo({top:0});return}
  if(t==="sugerido"){const [id,...rest]=h.slice(5).split("/");try{localStorage.setItem(ULTIMO_K,"plan/"+id)}catch(_){}PLAN_ON=id;PLAN_SUB=rest.join("/")||null;if(!renderPlanSug())window.scrollTo({top:0});return}
  if(t==="examen"){EXAMEN_ON=h.startsWith("examen/")?h.slice(7):h.startsWith("destino/examen:")?h.slice(15):null;renderExamen();window.scrollTo({top:0});return}
  if(t==="materias"){const [mid,piece]=h.startsWith("materia/")?h.slice(8).split("/"):[null,null];BASE_ON=mid&&MAT[mid]?mid:null;if(BASE_ON&&piece)OPEN[matCardKey(MAT[BASE_ON],piece.includes(":")?piece:"l:"+piece)]=true;renderBase();
    const d=piece&&document.querySelector(`#baseView details[data-key="${CSS.escape(matCardKey(MAT[BASE_ON],piece.includes(":")?piece:"l:"+piece))}"]`);if(d)d.scrollIntoView({block:"start"});else window.scrollTo({top:0});return}
  if(t==="mi-plan"){renderPlan();window.scrollTo({top:0});return}
  if(t==="area"){renderArea(h.slice(5));window.scrollTo({top:0});return}
  if(t==="glosario"){const d=h.startsWith("glosario/")&&document.getElementById("g-"+h.slice(9));document.querySelectorAll(".gloss dt.hl").forEach(x=>x.classList.remove("hl"));if(d){d.scrollIntoView({block:"start"});d.classList.add("hl");setTimeout(()=>d.classList.remove("hl"),2500)}else window.scrollTo({top:0});return}
  if(t==="estudiar"){const d=h.startsWith("estudiar/")&&document.getElementById("e-"+h.slice(9));if(d)d.scrollIntoView({block:"start"});else window.scrollTo({top:0});return}
  window.scrollTo({top:0})}
document.addEventListener("click",e=>{if(e.target.closest&&e.target.closest("a[data-back]")&&history.length>1){e.preventDefault();history.back()}});  // the glossary goes back to where it was opened
// The link of «No hay una ruta…» reloads the page, in case the route is new.
document.addEventListener("click",e=>{if(e.target.closest&&e.target.closest("[data-reload]"))location.reload()});
// «Saltar al contenido» moves the focus to the view; following its href would change the hash, which is the view.
document.addEventListener("click",e=>{const s=e.target.closest&&e.target.closest("a[data-skip]");if(!s)return;e.preventDefault();const m=$("#contenido");if(m){m.focus({preventScroll:true});m.scrollIntoView({block:"start"})}});
window.addEventListener("hashchange",applyHash);
showTab(tabFromHash());

// The figures of «Acerca de» (cifras.js), each sentence in its place (data-cifra); one without its figure stays hidden.
function fillCifras(t){document.querySelectorAll("[data-cifra]").forEach(el=>{const h=t[el.dataset.cifra]||"";el.innerHTML=h;el.hidden=!h})}
// Drawn again whenever the indexes of the destinations and the plans arrive (loadIdx), from boot or from any page that
// asked for them: until then, the sentence on the size of the site does without the books and the plans.
let PR_SITIO=null;
function cifrasAlDia(){if(PR_SITIO)fillCifras(cifrasTextos(cifrasSitio(PR_SITIO,PLANS&&DESTS?{destinos:DESTS,planes:PLANS}:null)))}
// The start. If a request fails, the notice offers to try again: nothing has been drawn from the data yet, so it starts
// over. An error while drawing is not a network failure: it keeps its message on the home page, without «Reintentar».
function boot(){fetch("data/indice.json",{cache:"no-cache"}).then(r=>{if(!r.ok)throw new Error("data/indice.json: "+r.status);return r.json()}).then(pr=>{
  PR_SITIO=pr;setModel(pr);BASE=pr.base||null;setAreas(pr.areas);{const t=$("#refTabla");if(t)t.innerHTML=refTablaHTML(pr.referencia)}cifrasAlDia();let k=null;try{k=localStorage.getItem(progKey)}catch(_){}const i=PROGS.findIndex(q=>q.id===k);if(i>=0)progOn=i;{const h=hashStr();if(h.startsWith("ruta/")){const j=PROGS.findIndex(q=>q.id===h.slice(5).split("/")[0]);if(j>=0)progOn=j}}
}).then(()=>{indexPages();redrawProgress();initProgress();if(hashStr())applyHash();
  // the indexes of the destinations and the plans, after the first paint: the home page's «¿Adónde querés llegar?» and
  // its carousel wait for them (a page that needs them asks itself, and says so if they fail)
  // (if they fail, the home page says so: renderHome asks for them again)
  loadIdx().then(()=>{if(onScreen("inicio"))renderHome();else STALE.add("inicio");if(onScreen("materias"))renderBase();if(onScreen("mi-plan"))renderPlan()},()=>{})},err=>{$("#homeView").innerHTML=`<p class="empty">No se pudieron cargar los datos del sitio (${esc(err.message)}).</p>`;netFail("No se pudieron cargar los datos del sitio.",boot)
}).catch(err=>{$("#homeView").innerHTML=`<p class="empty">No se pudieron cargar los datos del sitio (${esc(err.message)}).</p>`})}
boot();
