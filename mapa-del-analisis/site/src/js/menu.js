// El menú del sitio: marca la vista activa (navMark, que llama showTab), abre y cierra «Más» y, en el celular, «Menú», y
// esconde la barra al bajar y la muestra al subir. Lo puro (navDe, masActivo, barraOculta) está en menu-calculo.js.
//
// «Más» y «Menú» son botones que muestran u ocultan su lista (aria-expanded, aria-controls): Enter o Espacio los abren, Tab
// recorre las opciones, Esc cierra y devuelve el foco al botón, y un clic afuera, elegir una opción o llevar el foco
// fuera de la lista también cierran. En el celular, «Más» no se ve: sus opciones van dentro de «Menú», con las demás.

const SN=document.querySelector(".sitenav");
let snOpen=null;  // the list open: "mas", "menu" or none
const snBtn=k=>SN&&SN.querySelector(`[data-sn-open="${k}"]`);
// What belongs to an open list, for a click or the focus: its button and the list itself.
const snInside=(k,el)=>{const b=snBtn(k),l=b&&document.getElementById(b.getAttribute("aria-controls"));return!!el&&(!!b&&b.contains(el)||!!l&&l.contains(el))};
function snSet(k,refocus){if(!SN)return;const was=snOpen;snOpen=k||null;
  SN.querySelectorAll("[data-sn-open]").forEach(b=>b.setAttribute("aria-expanded",String(b.dataset.snOpen===snOpen)));
  if(snOpen){SN.dataset.abierto=snOpen;snShow()}else delete SN.dataset.abierto;
  if(was&&!snOpen&&refocus){const b=snBtn(was);if(b)b.focus({preventScroll:true})}}
// The view on screen: its entry carries aria-current, and «Más» looks active when the entry is inside it.
function navMark(t){const n=navDe(t);document.querySelectorAll(".sitenav [data-nav]").forEach(a=>{if(a.dataset.nav===n&&n!=="inicio")a.setAttribute("aria-current","page");else a.removeAttribute("aria-current")});
  const m=SN&&SN.querySelector(".sn-more-btn");if(m)m.classList.toggle("on",masActivo(t));if(snOpen)snSet(null)}
document.addEventListener("click",e=>{if(!e.target.closest||!SN)return;const b=e.target.closest(".sitenav [data-sn-open]");
  if(b){snSet(snOpen===b.dataset.snOpen?null:b.dataset.snOpen);return}
  if(!snOpen)return;
  // choosing an option closes the list; the focus, if it was in it, goes back to the button (the option is hidden now)
  if(e.target.closest(".sitenav a[href]")&&snInside(snOpen,e.target)){snSet(null,snInside(snOpen,document.activeElement));return}
  if(!snInside(snOpen,e.target))snSet(null)});
document.addEventListener("keydown",e=>{if(e.key==="Escape"&&snOpen){e.preventDefault();snSet(null,true)}});
// The keyboard's focus leaving the list (Tab past its last option, or back before its button) closes it.
if(SN)SN.addEventListener("focusout",e=>{if(snOpen&&e.relatedTarget&&!snInside(snOpen,e.relatedTarget))snSet(null)});
// Crossing to or from the phone's layout closes whatever was open: «Más» and «Menú» are not on screen at the same time.
{const ph=matchMedia("(max-width:600px)");if(ph.addEventListener)ph.addEventListener("change",()=>snSet(null))}

// Going down hides the bar, going up brings it back (barraOculta). It stays while a list is open or the keyboard's focus
// is in it, and comes back as soon as the focus gets there (Tab from «Saltar al contenido», say). One check per frame.
let snY=Math.max(0,scrollY),snOff=false,snTick=false;
function snShow(){if(snOff){snOff=false;document.body.classList.remove("sn-off")}}
const snKeyFocus=()=>{try{return!!SN.querySelector(":focus-visible")}catch(_){return SN.contains(document.activeElement)}};
function snScroll(){snTick=false;if(!SN)return;const y=Math.max(0,scrollY),off=barraOculta(snOff,snY,y,SN.offsetHeight,!!snOpen||snKeyFocus());snY=y;
  if(off!==snOff){snOff=off;document.body.classList.toggle("sn-off",off)}}
addEventListener("scroll",()=>{if(!snTick){snTick=true;requestAnimationFrame(snScroll)}},{passive:true});
if(SN)SN.addEventListener("focusin",snShow);
