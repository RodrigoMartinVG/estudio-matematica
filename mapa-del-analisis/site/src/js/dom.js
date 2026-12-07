// Lo común de la página que toca el DOM: $, el aviso para lectores de pantalla (announce), el foco después de redibujar
// (viewRoot, refocus), el aviso de un pedido que falló (netFail) y qué vistas quedan por dibujar (STALE, redrawStale:
// solo se dibuja la que está en pantalla).

const $=s=>document.querySelector(s);
// Progress changes are announced to screen readers (a polite live region), and the checkbox keeps the focus after the
// page is redrawn, so marking with the keyboard does not lose your place.
const announce=msg=>{const L=$("#live");if(!L)return;L.textContent="";setTimeout(()=>{L.textContent=msg},60)};
const keyText=k=>{const d=document.createElement("div");d.innerHTML=keyLink(k)||"";return d.textContent.trim()};
const routePct=()=>{if(document.body.dataset.cur!=="programas")return"";const p=PROGS[progOn];if(!p)return"";const st=progStats(p,coverage());return st.total?` Llevás ${Math.round(100*st.done/st.total)} % de ${p.tag||p.short}.`:""};
// The focus goes back to the checkbox in the view on screen: a hidden view may keep an older copy of it.
const viewRoot=()=>document.querySelector("[data-tab]:not([hidden])")||document;
const refocus=(attr,val,cls,inRow)=>{const all=[...viewRoot().querySelectorAll(`input[${attr}="${CSS.escape(val)}"]`)];const el=all.find(x=>x.className===cls&&!!x.closest(".srow")===inRow)||all[0];if(el)el.focus({preventScroll:true})};
// A request that fails (a route's detail, the readings' texts, the start) says so in a short notice with «Reintentar»,
// which asks again for what failed; a new failure replaces the notice, and going to another view closes it.
let netRetry=null;
function netFail(msg,retry){const n=$("#netErr");if(!n)return;netRetry=retry||null;n.innerHTML=`<span>${esc(msg)}</span>${retry?'<button type="button" class="tab" data-net-retry>Reintentar</button>':""}<button type="button" class="neterr-x" data-net-close aria-label="Cerrar el aviso">×</button>`;n.hidden=false}
const netClear=()=>{const n=$("#netErr");if(n&&!n.hidden){n.hidden=true;n.innerHTML=""}netRetry=null};
document.addEventListener("click",e=>{if(!e.target.closest)return;if(e.target.closest("[data-net-retry]")){const r=netRetry;netClear();if(r)r()}else if(e.target.closest("[data-net-close]"))netClear()});
// Only the view on screen is drawn. A change made in another one (marking a step in the base, a route opened from the
// catalogue) leaves the hidden views in STALE, and showTab draws them when they open: marking a step used to redraw the
// home page, the catalogue and «Empezar», with every route's drawing, while they were hidden. The dependency map inside
// a route waits, the same way, until its «Cómo se conecta con otras rutas» is opened.
const STALE=new Set(),HOME_TABS=["inicio","rutas","empezar"];let graphStale=true;
const onScreen=t=>document.body.dataset.cur===t;
const redrawStale=t=>{if(!STALE.has(t))return;if(t==="programas")renderPrograms();else if(HOME_TABS.includes(t))renderHome()};
