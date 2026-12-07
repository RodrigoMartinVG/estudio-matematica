// El botón del tema, al final del menú: claro u oscuro. La elección se guarda en este navegador (tema-v1) y se aplica antes
// de dibujar la página (el script del principio de pagina.html); sin elección, la página sigue al sistema, o al tema que
// fije quien la muestra con data-theme. Lo puro (themeOf, themeToggle) está en utilidades.js.

const THEME_KEY="tema-v1",SYS_DARK=matchMedia("(prefers-color-scheme: dark)"),THEME_SET=typeof TEMA_ATTR==="string"?TEMA_ATTR:null;
let themeChosen=null;try{themeChosen=localStorage.getItem(THEME_KEY)}catch(_){}
const themeCur=()=>themeOf(themeChosen,THEME_SET,SYS_DARK.matches);
function themeApply(){const r=document.documentElement,c=themeChosen==="light"||themeChosen==="dark"?themeChosen:THEME_SET;if(c)r.setAttribute("data-theme",c);else r.removeAttribute("data-theme");
  const b=document.querySelector("[data-theme-toggle]");if(b){const l=themeCur()==="dark"?"Pasar al tema claro":"Pasar al tema oscuro";b.setAttribute("aria-label",l);b.title=l}}
document.addEventListener("click",e=>{if(!(e.target.closest&&e.target.closest("[data-theme-toggle]")))return;const {theme,store}=themeToggle(themeCur(),themeOf(null,THEME_SET,SYS_DARK.matches));themeChosen=store;
  try{if(store)localStorage.setItem(THEME_KEY,store);else localStorage.removeItem(THEME_KEY)}catch(_){}themeApply();announce(theme==="dark"?"Tema oscuro.":"Tema claro.")});
if(SYS_DARK.addEventListener)SYS_DARK.addEventListener("change",themeApply);
themeApply();
