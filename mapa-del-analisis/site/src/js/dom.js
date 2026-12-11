// Lo común de la página que toca el DOM: $, el aviso para lectores de pantalla (announce), el foco después de redibujar
// (viewRoot, refocus), el aviso de un pedido que falló (netFail), qué vistas quedan por dibujar (STALE, redrawStale:
// solo se dibuja la que está en pantalla), lo que redibuja un cambio del progreso o del plan (redrawProgress), lo
// plegable que recuerda si quedó abierto (OPEN) y arma su cuerpo al abrirse (LAZY), y los enlaces viejos a una unidad de
// una ruta (data-goto).

const $=s=>document.querySelector(s);
// Progress changes are announced to screen readers (a polite live region), and the checkbox keeps the focus after the
// page is redrawn, so marking with the keyboard does not lose your place.
const announce=msg=>{const L=$("#live");if(!L)return;L.textContent="";setTimeout(()=>{L.textContent=msg},60)};
const keyText=k=>{const d=document.createElement("div");d.innerHTML=keyLink(k)||"";return d.textContent.trim()};
// After marking a piece with «Mi plan» on screen, how far the plan is.
const routePct=()=>{if(document.body.dataset.cur!=="mi-plan")return"";const s=mpSeguir();return s?` Llevás ${s.Y.pct} % de tu plan.`:""};
// The focus goes back to the checkbox in the view on screen: a hidden view may keep an older copy of it.
const viewRoot=()=>document.querySelector("[data-tab]:not([hidden])")||document;
const refocus=(attr,val,cls,inRow)=>{const all=[...viewRoot().querySelectorAll(`input[${attr}="${CSS.escape(val)}"]`)];const el=all.find(x=>x.className===cls&&!!x.closest(".srow")===inRow)||all[0];if(el)el.focus({preventScroll:true})};
// A request that fails (a route's detail, the readings' texts, the start) says so in a short notice with «Reintentar»,
// which asks again for what failed; a new failure replaces the notice, and going to another view closes it.
let netRetry=null;
function netFail(msg,retry){const n=$("#netErr");if(!n)return;netRetry=retry||null;n.innerHTML=`<span>${esc(msg)}</span>${retry?'<button type="button" class="tab" data-net-retry>Reintentar</button>':""}<button type="button" class="neterr-x" data-net-close aria-label="Cerrar el aviso">×</button>`;n.hidden=false}
const netClear=()=>{const n=$("#netErr");if(n&&!n.hidden){n.hidden=true;n.innerHTML=""}netRetry=null};
document.addEventListener("click",e=>{if(!e.target.closest)return;if(e.target.closest("[data-net-retry]")){const r=netRetry;netClear();if(r)r()}else if(e.target.closest("[data-net-close]"))netClear()});
// Only the view on screen is drawn. A change made in another one (marking a piece in the base, a destination added to
// the plan) leaves the hidden views in STALE, and showTab draws them when they open.
const STALE=new Set(),HOME_TABS=["inicio","empezar"];
const onScreen=t=>document.body.dataset.cur===t;
const redrawStale=t=>{if(!STALE.has(t))return;STALE.delete(t);if(t==="mi-plan")renderPlan();else if(HOME_TABS.includes(t))renderHome()};
// A change of the progress or of the plan redraws the view on screen; the home pages and «Mi plan», when hidden, wait in
// STALE (renderHome marks them itself).
function redrawProgress(){renderHome();if(!onScreen("mi-plan"))STALE.add("mi-plan");
  if(onScreen("mi-plan"))renderPlan();else if(onScreen("destino"))renderDestino();else if(onScreen("sugerido"))renderPlanSug();else if(onScreen("planes"))renderPlanes();
  else if(onScreen("materias"))renderBase();else if(onScreen("examen"))renderExamen()}
// Folded things remember whether they were open (OPEN, by their data-key), across redraws.
document.addEventListener("toggle",e=>{const d=e.target;if(d&&d.matches&&d.matches("details.unit,details.more[data-key],details.phd"))OPEN[d.dataset.key]=d.open},true);
// The body of a folded card is built when it opens (a page draws only the summaries, and marking a piece redraws a page a
// fraction of the size): LAZY holds, for the ones drawn closed, how to build it (its child with data-lazy).
const LAZY=new Map();
document.addEventListener("toggle",e=>{const d=e.target;if(!(d&&d.open&&d.matches&&d.matches("details")))return;const ub=d.querySelector(":scope>[data-lazy]");if(!ub)return;const f=LAZY.get(ub.dataset.lazy);if(f){ub.innerHTML=f();ub.removeAttribute("data-lazy")}},true);
// A link to unit or tramo n of route id (data-goto, «<ruta>|<n>»): since stage D of model v4 there is no route view, so it
// goes where the route leads, to that piece (rutaHash, once the plans' index is there; if it fails, the notice offers to
// try again).
function openUnit(id,n){loadIdx().then(()=>{const h=rutaHash(id,n);location.hash="#"+(h||"planes")},()=>netFail("No se pudo abrir el enlace.",()=>openUnit(id,n)))}
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-goto]");if(!b)return;const [id,n]=b.dataset.goto.split("|");openUnit(id,n)});
