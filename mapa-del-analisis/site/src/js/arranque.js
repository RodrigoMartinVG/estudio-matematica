// Las pestañas y el hash (showTab, applyHash), los enlaces «Volver» y «recargar la página», y el arranque: cargar
// data/indice.json, armar el modelo y dibujar. Va último porque al cargar usa todo lo demás.

// #inicio (what the site is), #empezar (orientation in four steps), #rutas (the catalogue) and #ruta/<id> (one route, with its dependency map inside);
// #materias (the catalog of materias) and #materia/<id> (one materia, with its ficha); #examen (the qualifying exams as a
// destination) and #examen/<bloque> (one block, with the programs you choose and its mock exams);
// #estudiar is the study guide, and #estudiar/<section> goes to one of its sections (the heading with id «e-<section>»).
// Old #programas and #dependencias links open the last route (the latter at its map); old links to the analysis library
// (#temario, #biblioteca...) land on the routes.
// The hash, decoded; a malformed one («#glosario/100%») is used as is instead of throwing and leaving the page blank.
let routeMissing=false;  // the route view shows «no hay una ruta…» until a real route is opened
const hashStr=()=>{const h=(location.hash||"").slice(1);try{return decodeURIComponent(h)}catch(_){return h}};
const tabFromHash=()=>{const h=hashStr();if(h.startsWith("ruta/")||h==="programas"||h==="medida"||h==="dependencias")return "programas";if(h==="materias"||h.startsWith("materia/")||h==="base"||h.startsWith("base/"))return "materias";if(h==="examen"||h.startsWith("examen/"))return "examen";if(h==="plan")return "plan";if(h==="glosario"||h.startsWith("glosario/"))return "glosario";if(h==="estudiar"||h.startsWith("estudiar/"))return "estudiar";if(h==="acerca")return "acerca";if(h.startsWith("area/"))return "area";if(h==="rutas")return "rutas";if(h==="empezar")return "empezar";return "inicio"};
// The site menu marks the view on screen (navMark, in menu.js): a route and an area's card belong to «Rutas».
function showTab(t){netClear();document.querySelectorAll("[data-tab]").forEach(s=>{s.hidden=s.dataset.tab!==t});document.body.dataset.cur=t;document.body.dataset.view="rutas";navMark(t);redrawStale(t)}
function applyHash(){{const n=hashNuevo(hashStr());if(n)history.replaceState(null,"","#"+n)}const h=hashStr(),t=tabFromHash();
  if(h.startsWith("ruta/")&&PROGS.length){const [rid,...rest]=h.slice(5).split("/"),sub=rest.join("/"),i=PROGS.findIndex(q=>q.id===rid);if(i<0){routeMissing=true;showTab("programas");const pv=$("#progView");let m=$("#progMissing");if(!m&&pv){m=document.createElement("p");m.id="progMissing";m.className="empty";pv.before(m)}if(pv)pv.hidden=true;if(m){m.hidden=false;m.innerHTML=`No hay una ruta «${esc(rid)}». <a href="#rutas">Ver todas las rutas</a>, o <button class="goto" type="button" data-reload>recargar la página</button> por si es nueva.`}window.scrollTo({top:0});return}if(i>=0&&!PROGS[i]._full){loadDetail(PROGS[i]).then(applyHash,()=>netFail(`No se pudo cargar la ruta «${plainT(PROGS[i].tag||PROGS[i].short)}».`,applyHash));return}
    if(i>=0&&sub){const q=PROGS[i],u=q.units.find(x=>x.lectura===sub||x.n===sub),r=q.next&&q.next.rows.find(x=>x.id===sub);  // a direct link opens that unit or tramo
      if(u)PENDING_OPEN=unitKey(q,u);else if(r){PENDING_OPEN=metaKey(q,r)}if(PENDING_OPEN)OPEN[PENDING_OPEN]=true}
    if(i>=0&&routeMissing){const pv=$("#progView"),m=$("#progMissing");if(pv)pv.hidden=false;if(m)m.hidden=true}
    if(i>=0&&(i!==progOn||routeMissing)){routeMissing=false;progOn=i;try{localStorage.setItem(progKey,PROGS[i].id)}catch(_){}renderPrograms()}}
  showTab(t);
  if(t==="examen"){EXAMEN_ON=h.startsWith("examen/")?h.slice(7):null;renderExamen();window.scrollTo({top:0});return}
  if(t==="materias"){const [mid,piece]=h.startsWith("materia/")?h.slice(8).split("/"):[null,null];BASE_ON=mid&&MAT[mid]?mid:null;if(BASE_ON&&piece)OPEN[matCardKey(MAT[BASE_ON],piece.includes(":")?piece:"l:"+piece)]=true;renderBase();
    const d=piece&&document.querySelector(`#baseView details[data-key="${CSS.escape(matCardKey(MAT[BASE_ON],piece.includes(":")?piece:"l:"+piece))}"]`);if(d)d.scrollIntoView({block:"start"});else window.scrollTo({top:0});return}
  if(t==="plan"){renderPlan();window.scrollTo({top:0});return}
  if(t==="area"){renderArea(h.slice(5));window.scrollTo({top:0});return}
  if(t==="glosario"){const d=h.startsWith("glosario/")&&document.getElementById("g-"+h.slice(9));document.querySelectorAll(".gloss dt.hl").forEach(x=>x.classList.remove("hl"));if(d){d.scrollIntoView({block:"start"});d.classList.add("hl");setTimeout(()=>d.classList.remove("hl"),2500)}else window.scrollTo({top:0});return}
  if(t==="estudiar"){const d=h.startsWith("estudiar/")&&document.getElementById("e-"+h.slice(9));if(d)d.scrollIntoView({block:"start"});else window.scrollTo({top:0});return}
  if(h==="dependencias"){OPEN.deps=true;renderPrograms();const d=document.querySelector("details.deps");if(d){d.scrollIntoView({block:"start"});return}}
  if(t==="programas"&&PENDING_OPEN){const k=PENDING_OPEN;PENDING_OPEN=null;renderPrograms();const d=[...document.querySelectorAll("#progView details.unit")].find(x=>x.dataset.key===k);if(d){d.scrollIntoView({block:"start"});return}}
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
// The start. If a request fails, the notice offers to try again: nothing has been drawn from the data yet, so it starts
// over. An error while drawing is not a network failure: it keeps its message on the home page, without «Reintentar».
function boot(){fetch("data/indice.json",{cache:"no-cache"}).then(r=>{if(!r.ok)throw new Error("data/indice.json: "+r.status);return r.json()}).then(pr=>{
  setModel(pr);GRAPH=MAPA;PEND=pr.pending||null;BASE=pr.base||null;setAreas(pr.areas);{const t=$("#refTabla");if(t)t.innerHTML=refTablaHTML(pr.referencia)}fillCifras(cifrasTextos(cifrasSitio(pr)));let k=null;try{k=localStorage.getItem(progKey)}catch(_){}const i=PROGS.findIndex(q=>q.id===k);if(i>=0)progOn=i;{const h=hashStr();if(h.startsWith("ruta/")){const j=PROGS.findIndex(q=>q.id===h.slice(5).split("/")[0]);if(j>=0)progOn=j}}
  return PROGS[progOn]?loadDetail(PROGS[progOn]):undefined;
}).then(()=>{indexPages();renderPrograms();initProgress();if(hashStr())applyHash()},err=>{$("#homeView").innerHTML=`<p class="empty">No se pudieron cargar las rutas (${esc(err.message)}).</p>`;netFail("No se pudieron cargar las rutas.",boot)
}).catch(err=>{$("#homeView").innerHTML=`<p class="empty">No se pudieron cargar las rutas (${esc(err.message)}).</p>`})}
boot();
