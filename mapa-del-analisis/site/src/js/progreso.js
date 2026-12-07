// El progreso y las preferencias. El progreso se guarda en la base de datos del artifact o, en GitHub Pages y en una copia
// local, en este navegador (initProgress, scheduleSave, saveNow, recoverPend); acá se atiende lo que se marca en cada
// pieza: hecha, ejercicios, control, notas, las listas de «Comprobá» y «La cubrió mi carrera». Las preferencias de este
// navegador (la vista de las rutas, el camino desde cero, los filtros del catálogo) van aparte, en localStorage.
// The route last opened, a convenience of this browser.

const progKey="programa-v1";
let INTERLEAVE=true;try{const v=localStorage.getItem("intercalar-v1");if(v!==null)INTERLEAVE=v==="1"}catch(_){}
// «El camino desde cero» (DISENO-MODELO-V3.md, section 4.1): the route's steps with, before each one, what it needs from
// the base and from other routes and is not there yet (the route's `camino`, from the generator). A convenience of this browser.
let CAMINO=false;try{CAMINO=localStorage.getItem("camino-cero-v1")==="1"}catch(_){}
document.addEventListener("change",e=>{const t=e.target.closest&&e.target.closest("input[data-camino]");if(t){CAMINO=t.checked;try{localStorage.setItem("camino-cero-v1",CAMINO?"1":"0")}catch(_){}renderPrograms();const n=document.querySelector("input[data-camino]");if(n)n.focus()}});
// How a route lists its steps: «resumen» (one line per step, with its checkbox, title, book, chapters and pages; nothing
// opens by itself) or «detalle» (topics and chips in each step, and the next step open). A convenience of this browser.
let RVIEW="resumen";try{const v=localStorage.getItem("vista-ruta-v1");if(v==="detalle")RVIEW=v}catch(_){}
let ASSUME=new Set();try{ASSUME=new Set(JSON.parse(localStorage.getItem("suponer-v1")||"[]"))}catch(_){}
const OPEN={};
// Filters of «Todas las rutas», a convenience of this browser (not part of the progress): area, stage the route reaches,
// how it starts, and the order (by area, or by cost from scratch or with Medida done).
const FILT0={area:"",hasta:"",arr:"",orden:"area"};let FILT={...FILT0};try{FILT={...FILT0,...JSON.parse(localStorage.getItem("filtros-v1")||"{}")}}catch(_){}
document.addEventListener("change",e=>{const s=e.target.closest&&e.target.closest("select[data-filt]");if(!s)return;FILT[s.dataset.filt]=s.value;try{localStorage.setItem("filtros-v1",JSON.stringify(FILT))}catch(_){}renderHome();const n=document.querySelector(`select[data-filt="${s.dataset.filt}"]`);if(n)n.focus()});
document.addEventListener("click",e=>{if(!(e.target.closest&&e.target.closest("[data-filt-clear]")))return;FILT={...FILT0};try{localStorage.removeItem("filtros-v1")}catch(_){}renderHome();const n=document.querySelector('select[data-filt="area"]');if(n)n.focus()});
let progRef=null,progTimer=null,saveT=null,saving=false,dirty=false,pendingSave=false;
let PENDING_IMPORT=null,migrating=false,backupRef=null;
const dateOf=(k,map)=>((PROG.data&&PROG.data[map||"marcas"])||{})[k]||"";
const dateTag=(k,map)=>{const t=fechaTxt(dateOf(k,map));return t?` <span class="mute small">· ${t}</span>`:""};
// Personal notes, by reading or tramo key (a reading shared by several routes shares its note; a goal step uses its first
// tramo's key, the same one its checkbox marks). Saved with the progress, without redrawing the page while you type.
const notaOf=k=>((PROG.data&&PROG.data.notas)||{})[k]||"";
const notaRow=k=>progOnNow()?`<div class="ul"><span class="k">Tus notas</span><div class="rds"><textarea class="nota" data-nota="${esc(k)}" rows="${notaOf(k)?4:2}" placeholder="Dudas, ejercicios para rehacer, hasta dónde llegaste…" aria-label="Tus notas"${PROG.mode==="ro"?" disabled":""}>${esc(notaOf(k))}</textarea></div></div>`:"";
// «Comprobá» (from the reading's own data): the key results become a list to mark the ones you rewrote without the book
// (two are asked for), and «what you should be able to do» becomes a checklist. Saved with the progress in `lista`
// ({key: {c: [indices], a: [indices]}}); the summary row says how far you are and, when it is done, offers «Pasé el
// control». It informs and blocks nothing.
const listaOf=(k,part)=>(((PROG.data&&PROG.data.lista)||{})[k]||{})[part]||[];
const checkRow=(label,items,k,part,cls,lc,hint)=>{if(!items||!items.length)return"";if(!progOnNow())return listRow(label,items,cls,lc);const on=new Set(listaOf(k,part));
  return `<div class="ul${cls?" "+cls:""}"><span class="k">${label}</span><div class="rds">${hint?`<p class="small mute" style="margin:0 0 4px">${hint}</p>`:""}<ul class="tl chkl${lc?" "+lc:""}">${items.map((x,i)=>`<li><label class="chk"><input type="checkbox" data-lista="${esc(k+"|"+part+"|"+i)}"${on.has(i)?" checked":""}${PROG.mode==="ro"?" disabled":""}> <span>${md(x)}</span></label></li>`).join("")}</ul></div></div>`};
// How to check what you wrote, and where to get it corrected (from the report on the entry barriers, section 5.5 and its
// draft texts). Folded inside «Comprobá»; it starts with the books of this unit that have solutions.
const AUTOCORR=`<p class="small" style="margin:8px 0 2px"><b>Antes de dar por buena una demostración tuya:</b></p><ol class="tl small" style="margin:0">
  <li>¿Usaste todas las hipótesis? Si alguna sobra, o el resultado es más fuerte de lo que creías o hay un error.</li>
  <li>¿Cada paso sale de una definición, de un resultado que podés citar o de un paso anterior?</li>
  <li>¿Probaste un ejemplo concreto y un caso borde?</li>
  <li>Si sacás una hipótesis, ¿encontrás un contraejemplo?</li>
  <li>¿Se la podés explicar a otra persona sin el papel?</li></ol>
  <p class="small" style="margin:10px 0 2px"><b>Dónde pedir una corrección, y sus límites:</b></p><ul class="tl small" style="margin:0">
  <li><b>Un libro con soluciones.</b> Mirala recién después de intentarlo; una solución distinta de la tuya puede estar igual de bien.</li>
  <li><b>Un grupo de estudio.</b> Otra persona que lee tus demostraciones ve lo que vos no ves; intercambiar correcciones sirve a los dos.</li>
  <li><b>Cursar como oyente o rendir libre en una universidad.</b> Es la corrección más completa, con docente; muchas unidades dicen a qué materia de la carrera corresponden.</li>
  <li><b>Un foro como <a href="https://math.stackexchange.com" target="_blank" rel="noopener">Math Stack Exchange</a>.</b> Buscá antes: muchas preguntas ya están respondidas. Al preguntar, mostrá lo que intentaste y dónde te trabás.</li>
  <li><b>Un asistente de demostraciones, como <a href="https://leanprover-community.github.io/" target="_blank" rel="noopener">Lean</a></b>, con el libro gratuito <a href="https://leanprover-community.github.io/mathematics_in_lean/" target="_blank" rel="noopener"><i>Mathematics in Lean</i></a>. Verifica cada paso, pero formalizar lleva mucho tiempo y no todo está en su biblioteca: sirve para algunas unidades.</li>
  <li><b>Un programa de cálculo.</b> Para la parte de cuenta (una forma de Jordan, un grupo de Galois, residuos, una tabla de caracteres, la homología de un complejo), <a href="https://www.sagemath.org/" target="_blank" rel="noopener">SageMath</a>, <a href="https://www.gap-system.org/" target="_blank" rel="noopener">GAP</a> o <a href="https://pari.math.u-bordeaux.fr/" target="_blank" rel="noopener">PARI/GP</a> verifican el resultado; no verifican la demostración.</li>
  <li><b>Un asistente de IA.</b> Puede señalarte un hueco o explicarte un paso, pero también se equivoca, y con seguridad: verificá vos cada corrección, y no le pidas la solución antes de intentarlo.</li></ul>`;
const solsHTML=(u,w="esta unidad")=>{const seen=new Set(),rs=[...(u.main||[]),...(u.comp||[]),...(u.alt||[])].filter(r=>SOLN[r.soluciones]&&!seen.has(r.book)&&seen.add(r.book));
  return `<p class="small" style="margin:6px 0 0">${rs.length?`En ${w} traen soluciones: ${listY(rs.map(r=>`${md(r.book)} (${SOLN[r.soluciones][0]})`))}.`:`Ninguno de los libros de ${w} trae soluciones: para corregirte, apoyate en los otros caminos.`}</p>`};
const comprobaRow=(k,u,w)=>{if(!progOnNow())return"";const nc=(u.clave||[]).length,na=(u.aprender||[]).length;if(!nc&&!na&&!(u.control||[]).length)return"";
  const c=Math.min(2,marcasVigentes(listaOf(k,"c"),nc)),a=marcasVigentes(listaOf(k,"a"),na),ready=(!nc||c>=Math.min(2,nc))&&a>=na,done=!!((PROG.data&&PROG.data.comprobada)||{})[k];
  // where the problem is proved (`ref`, with pages like a reading at the side), folded, to open after trying it
  const ref=(x,i)=>{const r=x.ref,dk="ref:"+k+":"+i;return r&&r.book&&r.label?`<details class="more" data-key="${esc(dk)}"${OPEN[dk]?" open":""} style="margin:2px 0 6px"><summary>Dónde se prueba</summary>${readingHTML(r)}</details>`:""};
  const ctl=(u.control||[]).map((x,i)=>typeof x==="string"?md(x):`${x.url&&/^https:\/\//.test(x.url)?`<a href="${esc(x.url)}" target="_blank" rel="noopener">${md(x.t||"")}</a>`:md(x.t||"")}${x.x?` · ${md(x.x)}`:""}${x.sol&&/^https:\/\//.test(x.sol)?` · <a href="${esc(x.sol)}" target="_blank" rel="noopener">solución</a>`:""}${ref(x,i)}`);
  return `<div class="ul"><span class="k">Comprobá</span><div class="rds"><p class="small" style="margin:0">${nc?`Al día siguiente de leer, elegí dos resultados clave y reescribí su demostración sin el libro (marcalos arriba). `:""}${na?`Repasá la lista de lo que deberías poder hacer.`:""}</p>${ctl.length?`<div class="small" style="margin-top:6px"><b>Problemas de examen:</b><ul class="tl">${ctl.map(x=>`<li>${x}</li>`).join("")}</ul></div>`:""}<p class="small" style="margin:6px 0">${nc?`Reescrituras: ${c} de ${Math.min(2,nc)}. `:""}${na?`Lista: ${a} de ${na}. `:""}${done?"":ready?"<b>Listo:</b> podés marcar que pasaste el control.":""}</p><label class="chk"><input type="checkbox" data-state="comprobada" data-key="${esc(k)}"${done?" checked":""}${PROG.mode==="ro"?" disabled":""}> <span>Pasé el control${dateTag(k,"comprobada")}</span></label> <a class="small" href="#glosario/estados">¿qué es?</a><details class="more autoc" data-key="autoc:${esc(k)}"${OPEN["autoc:"+k]?" open":""}><summary>Cómo revisar lo que escribiste y dónde pedir una corrección</summary>${solsHTML(u,w)}${AUTOCORR}</details></div></div>`};
document.addEventListener("change",e=>{const c=e.target.closest&&e.target.closest("input[data-lista]");if(!c)return;const [k,part,i]=c.dataset.lista.split("|"),L={...((PROG.data&&PROG.data.lista)||{})},o={...(L[k]||{})},set=new Set(o[part]||[]);
  if(c.checked)set.add(+i);else set.delete(+i);o[part]=[...set].sort((x,y)=>x-y);if(!Object.values(o).some(x=>x&&x.length))delete L[k];else L[k]=o;PROG.data={...(PROG.data||emptyData()),lista:L};
  const sel=c.dataset.lista;if(document.body.dataset.cur==="base")renderBase();else renderPrograms();scheduleSave();const again=viewRoot().querySelector(`input[data-lista="${CSS.escape(sel)}"]`);if(again)again.focus({preventScroll:true});announce(part==="c"?`Reescrituras: ${Math.min(2,(o.c||[]).length)} de 2.`:part==="e"?`Control de entrada: ${(o.e||[]).length} marcadas.`:`Lista: ${(o.a||[]).length} marcadas.`)});
const notaChip=k=>notaOf(k)?'<span class="ch nt" title="Tiene notas tuyas">nota</span>':"";
document.addEventListener("input",e=>{const t=e.target.closest&&e.target.closest("textarea[data-nota]");if(!t)return;const n={...((PROG.data&&PROG.data.notas)||{})},v=t.value;if(v.trim())n[t.dataset.nota]=v;else delete n[t.dataset.nota];PROG.data={...(PROG.data||emptyData()),notas:n};scheduleSave()});
const emptyData=()=>({v:2,marcas:{},practicada:{},comprobada:{},cubiertas:{},perfil:{},notas:{},lista:{},parcial:{},desfase:{},huerfanos:{},renombres:{}});
// Progress, version 2: {v:2, marcas:{key: date}, practicada, comprobada, notas, parcial, desfase, huerfanos, renombres}. marcas is «leída»;
// practicada (exercises done) and comprobada (control passed) have the same shape and are optional. An object of the first
// version ({key:true} or {done:{...}}) is no longer translated: its keys go to huerfanos, never away.
async function normData(src){const out=emptyData();if(!src||typeof src!=="object")return out;
  if(src.v===2){for(const k of ["marcas","practicada","comprobada","cubiertas","perfil","notas","lista","parcial","desfase","huerfanos","renombres"])if(src[k]&&typeof src[k]==="object")out[k]={...src[k]};return out}
  const v1=src.done&&typeof src.done==="object"?src.done:src;for(const k of Object.keys(v1))if(v1[k]===true)out.huerfanos[k]=true;
  return out}
// The marks of renamed tramos go to their new keys (applyRenames). Nothing is saved for it: the result is the same on
// every load until the next save, which records it, so a snapshot from the cache never writes over the account.
function setData(d){PROG.data=applyRenames(d&&d.v===2?d:emptyData(),RENOMBRES,today()).data;PROG.done=cleanDone(PROG.data.marcas);if(document.body.dataset.cur==="base")setTimeout(renderBase);if(document.body.dataset.cur==="plan")setTimeout(renderPlan)}
async function initProgress(){
  if(!window.claude||typeof window.claude.use!=="function"){let d=null;try{d=JSON.parse(localStorage.getItem("progreso-v2")||"null")}catch(_){}
    if(!d||d.v!==2){let v1=null;try{v1=JSON.parse(localStorage.getItem("progreso-v1")||"null")}catch(_){}d=await normData(v1);if(v1)try{localStorage.setItem("progreso-v2",JSON.stringify(d))}catch(_){}} // progreso-v1 stays as it was: it is the backup
    setData(d);PROG.mode="local";renderPrograms();return}
  PROG.mode="loading";
  const [db,user]=await Promise.all([window.claude.use("db"),window.claude.use("user")]);
  const uid=user?await user.id():null;progUid=uid;
  if(!db||!uid){PROG.mode="off";PROG.note="Para guardar tu progreso, abrí la página con tu cuenta de Claude.";renderPrograms();return}
  try{progRef=db.doc("data/users/"+uid+"/progreso");backupRef=db.doc("data/users/"+uid+"/progreso-v1-respaldo")}catch(_){PROG.mode="off";renderPrograms();return}
  progTimer=setTimeout(()=>{PROG.note="Tu progreso todavía no cargó; lo que ves puede estar desactualizado.";renderPrograms()},10000);
  progRef.onSnapshot(snap=>{if(!snap.metadata.fromCache){clearTimeout(progTimer);if(PROG.mode!=="ro")PROG.note=""}const d=snap.exists?snap.data():null;
    const confirmed=!snap.metadata.fromCache&&!snap.metadata.hasPendingWrites;if(confirmed)seenFp=progFp(d);  // what the account holds, not our own write on its way
    if(d&&d.v!==2&&d.done&&!migrating){migrating=true;migrateDb(d).finally(()=>{migrating=false});return}
    if(confirmed&&!recovered){recovered=true;if(recoverPend(d))return}
    // a snapshot that only echoes our own write, or arrives while a change is waiting to be saved, would overwrite it:
    // skip it (the save that follows writes the page's state); while a note is being typed, don't redraw under it
    if(PROG.mode==="db"&&(pendingSave||saving))return;if(d&&PROG.data&&JSON.stringify(d)===JSON.stringify(PROG.data))return;
    const typing=document.activeElement&&document.activeElement.matches&&document.activeElement.matches("textarea[data-nota]");
    setData(d&&d.v===2?d:null);if(PROG.mode!=="ro")PROG.mode="db";if(!typing)renderPrograms()},
    ()=>{clearTimeout(progTimer);PROG.mode="off";PROG.note="No se pudo cargar tu progreso.";renderPrograms()});
}
// Version-1 progress in the account: keep an untouched copy, then write version 2 (the snapshot listener picks it up).
async function migrateDb(d){const v2=await normData(d);let saved=false;try{const b=await backupRef.get();saved=!!(b&&b.exists)}catch(_){}
  if(!saved)try{await backupRef.set({...d,respaldo:today()})}catch(_){}
  if(PROG.mode==="ro"){setData(v2);renderPrograms();return}
  try{await progRef.set(v2)}catch(_){setData(v2);PROG.mode="db";renderPrograms()}}
function scheduleSave(){pendingSave=true;clearTimeout(saveT);saveT=setTimeout(flushSave,600)}
// Saving when the page goes away. A change is saved 600 ms after the last one; if the page is closed, reloaded or hidden
// before that (on a phone, a hidden page may be closed without notice), it is saved right then. In this browser
// (localStorage) that is immediate. In the account the write is asynchronous and may not finish, so a copy goes first
// to this browser (PEND_KEY, synchronous), with the fingerprints of the account's progress it can replace: the last one
// the account confirmed and the one being written. On the next visit, once the account answers: if it already holds
// the copy, the copy is dropped; if it still holds one of those, the copy is saved; if it holds something else (another
// device or tab saved after), that newer progress stays and the copy is dropped.
const PEND_KEY="progreso-pendiente-v1";
let progUid=null,seenFp=null,inflightFp=null,recovered=false;
const stableJSON=x=>JSON.stringify(x===undefined?null:x,(k,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.keys(v).sort().map(j=>[j,v[j]])):v);
const progFp=x=>{const t=stableJSON(x);let a=0x811c9dc5,b=0x01000193;for(let i=0;i<t.length;i++){const c=t.charCodeAt(i);a=Math.imul(a^c,0x01000193);b=Math.imul(b^c,0x5bd1e995)^(b>>>15)}return (a>>>0).toString(36)+"."+(b>>>0).toString(36)+"."+t.length};
const readPend=()=>{try{const b=JSON.parse(localStorage.getItem(PEND_KEY)||"null");return b&&b.uid===progUid&&b.data&&typeof b.data==="object"?b:null}catch(_){return null}};
const dropPend=()=>{try{localStorage.removeItem(PEND_KEY)}catch(_){}};
function saveNow(){if(!pendingSave&&!saving)return;
  if(PROG.mode==="db"&&progRef&&progUid)try{localStorage.setItem(PEND_KEY,JSON.stringify({uid:progUid,base:[seenFp,inflightFp].filter(Boolean),data:PROG.data||emptyData(),t:Date.now()}))}catch(_){}
  if(pendingSave){clearTimeout(saveT);flushSave()}}
window.addEventListener("pagehide",saveNow);
document.addEventListener("visibilitychange",()=>{if(document.visibilityState==="hidden")saveNow()});
// The first time the account answers: finish a save the last visit left on its way, if nothing newer replaced it.
function recoverPend(d){const b=readPend();if(!b||PROG.mode==="ro"||(d&&d.v!==2))return false;
  const cur=progFp(d);
  if(progFp(b.data)===cur){dropPend();return false}  // it got there
  if(pendingSave||saving||!(b.base||[]).includes(cur)){dropPend();if(!pendingSave&&!saving)PROG.note="Un cambio de tu última visita no llegó a guardarse. Como tu progreso en la cuenta ya no era el mismo (quizás lo cambiaste desde otro dispositivo), quedó el de la cuenta.";return false}
  setData({...b.data,v:2});PROG.mode="db";renderPrograms();scheduleSave();return true}  // the copy is dropped once saved
async function flushSave(){pendingSave=false;
  if(PROG.mode==="local"){try{localStorage.setItem("progreso-v2",JSON.stringify(PROG.data||emptyData()));if(PROG.note&&PROG.note.startsWith("No se pudo guardar en este navegador")){PROG.note="";renderPrograms()}}catch(_){PROG.note="No se pudo guardar en este navegador (sin espacio, o con el almacenamiento bloqueado). Exportá el progreso para no perderlo.";renderPrograms()}return}
  if(PROG.mode!=="db"||!progRef)return;
  if(saving){dirty=true;return}
  saving=true;const body={...(PROG.data||emptyData())};inflightFp=progFp(body);let ok=false;
  try{await progRef.set(body);ok=true}catch(e){
    if(e&&e.code==="unavailable"){await new Promise(r=>setTimeout(r,700+Math.random()*900));try{await progRef.set(body);ok=true}catch(_){PROG.note="No se pudo guardar el último cambio. Probá de nuevo en un rato.";renderPrograms()}}
    else if(e&&e.code==="invalid_argument"){PROG.mode="ro";PROG.note="Tu acceso a esta página no permite guardar progreso.";renderPrograms()}
    else{PROG.note="No se pudo guardar el último cambio.";renderPrograms()}
  }
  if(ok){seenFp=inflightFp;const b=readPend();if(b&&progFp(b.data)===seenFp)dropPend()}  // the copy of an exit is no longer needed
  inflightFp=null;saving=false;if(dirty){dirty=false;flushSave()}
}
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-rview]");if(!b)return;RVIEW=b.dataset.rview;try{localStorage.setItem("vista-ruta-v1",RVIEW)}catch(_){}renderPrograms();const n=document.querySelector(`[data-rview="${RVIEW}"]`);if(n)n.focus()});
document.addEventListener("change",e=>{const t=e.target.closest&&e.target.closest("input[data-interleave]");if(t){INTERLEAVE=t.checked;try{localStorage.setItem("intercalar-v1",INTERLEAVE?"1":"0")}catch(_){}renderPrograms()}});
document.addEventListener("change",e=>{const a=e.target.closest&&e.target.closest("input[data-assume]");if(a){if(a.checked)ASSUME.add(a.dataset.assume);else ASSUME.delete(a.dataset.assume);try{localStorage.setItem("suponer-v1",JSON.stringify([...ASSUME]))}catch(_){}renderPrograms()}});
// Export and import: a JSON file with the version-2 progress (an old file is migrated on import). The import asks for
// confirmation inside the page, because the artifact viewer ignores confirm().
document.addEventListener("click",async e=>{const x=e.target.closest&&e.target.closest("[data-export],[data-import-ok],[data-import-cancel]");if(!x)return;
  if(x.hasAttribute("data-import-cancel")){PENDING_IMPORT=null;renderPrograms();return}
  if(x.hasAttribute("data-import-ok")){if(PENDING_IMPORT){const d=PENDING_IMPORT;d.huerfanos={...((PROG.data&&PROG.data.huerfanos)||{}),...d.huerfanos};PENDING_IMPORT=null;setData(d);PROG.note="Progreso importado.";renderPrograms();scheduleSave()}return}
  const data=JSON.stringify({...(PROG.data||emptyData()),exportado:today()},null,1),name="progreso-rutas-"+today()+".json";
  try{const dl=window.claude&&typeof window.claude.use==="function"?await window.claude.use("downloads"):null;if(dl){await dl.save({filename:name,data});return}}catch(_){}
  try{const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([data],{type:"application/json"}));a.download=name;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},1000)}catch(_){PROG.note="No se pudo bajar el archivo.";renderPrograms()}});
document.addEventListener("change",async e=>{const f=e.target.closest&&e.target.closest("input[data-import]");if(!f||!f.files||!f.files[0])return;let src=null;try{src=JSON.parse(await f.files[0].text())}catch(_){}f.value="";
  if(!src||typeof src!=="object"){PROG.note="Ese archivo no es un progreso.";renderPrograms();return}PENDING_IMPORT=await normData(src);renderPrograms()});
document.addEventListener("change",e=>{const c=e.target.closest&&e.target.closest("input[data-done]");if(!c)return;const k=c.dataset.done,m={...((PROG.data&&PROG.data.marcas)||{})};if(c.checked){if(!(k in m))m[k]=today()}else delete m[k];PROG.data={...(PROG.data||emptyData()),marcas:m};PROG.done=cleanDone(m);const fv=c.dataset.done,fc=c.className,fr=!!c.closest(".srow");renderPrograms();if(document.body.dataset.cur==="base")renderBase();if(document.body.dataset.cur==="plan")renderPlan();scheduleSave();refocus("data-done",fv,fc,fr);announce(`${c.checked?"Marcado":"Desmarcado"}: ${keyText(k)||"este paso"}.${routePct()}`)});
// Segmented controls (hours per week, how routes take turns, where the base goes) always keep one value: clicking the
// chosen one leaves it chosen. The other answers toggle off.
const PF_RADIO=new Set(["horas","planModo","basePos"]);
document.addEventListener("click",e=>{const b=e.target.closest("[data-pf]");if(!b)return;const [k,v]=b.dataset.pf.split("=");const pf={...perfil()};if(pf[k]===v&&!PF_RADIO.has(k))delete pf[k];else pf[k]=v;PROG.data={...(PROG.data||emptyData()),perfil:pf};renderPrograms();if(document.body.dataset.cur==="plan")renderPlan();scheduleSave()});
document.addEventListener("change",e=>{const c=e.target.closest&&e.target.closest("input[data-state]");if(!c)return;const k=c.dataset.state,m={...((PROG.data&&PROG.data[k])||{})};if(c.checked)m[c.dataset.key]=today();else delete m[c.dataset.key];PROG.data={...(PROG.data||emptyData()),[k]:m};const fk=c.dataset.key,fc=c.className,fr=!!c.closest(".srow");renderPrograms();if(document.body.dataset.cur==="base")renderBase();scheduleSave();{const all=[...viewRoot().querySelectorAll(`input[data-state="${k}"][data-key="${CSS.escape(fk)}"]`)];const el=all.find(x=>x.className===fc)||all[0];if(el)el.focus({preventScroll:true})}announce(`${k==="practicada"?(c.checked?"Ejercicios hechos":"Ejercicios sin marcar"):(c.checked?"Control pasado":"Control sin marcar")}: ${keyText(fk)||"este paso"}.`)});
document.addEventListener("change",e=>{const c=e.target.closest&&e.target.closest("input[data-cubre]");if(!c)return;const m={...((PROG.data&&PROG.data.cubiertas)||{})};if(c.checked)m[c.dataset.cubre]=today();else delete m[c.dataset.cubre];PROG.data={...(PROG.data||emptyData()),cubiertas:m};const fv=c.dataset.cubre;renderBase();renderHome();scheduleSave();{const el=viewRoot().querySelector(`input[data-cubre="${CSS.escape(fv)}"]`);if(el)el.focus({preventScroll:true})}announce(c.checked?"Materia marcada como cubierta por tu carrera.":"Materia sin marcar como cubierta.")});
