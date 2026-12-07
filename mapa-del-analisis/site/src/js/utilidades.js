// Utilidades sin estado ni DOM: escapar HTML (esc), listas y rangos en castellano (listY: «a, b y c»; ranges: «1–3, 5»),
// números (nf), fechas (fechaTxt, today), la primera letra en minúscula (lowF), un texto sin asteriscos (plainT), cuántas
// marcas de una lista siguen vigentes (marcasVigentes) y la dirección del sitio publicado (SITE_URL). Archivo puro: lo
// cargan las pruebas.

const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const MESES=["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"];
const fechaTxt=d=>{const m=/^(\d{4})-(\d\d)-(\d\d)$/.exec(d||"");if(!m)return"";return `${+m[3]} de ${MESES[+m[2]-1]}${+m[1]!==new Date().getFullYear()?` de ${m[1]}`:""}`};
const SITE_URL="https://rodrigomartinvg.github.io/estudio-matematica/",plainT=x=>String(x||"").replace(/\*/g,"").trim();
const today=()=>{const d=new Date();return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0")};
const nf=n=>n.toLocaleString("es-AR");
// The marks of a list that still point at one of its n items: a list that was shortened keeps the saved indices of the
// items it lost, and those must not count («Lista: 7 de 6»).
const marcasVigentes=(idx,n)=>new Set((idx||[]).filter(i=>Number.isInteger(i)&&i>=0&&i<n)).size;
const listY=a=>a.length>1?a.slice(0,-1).join(", ")+" y "+a[a.length-1]:a.join("");
const ranges=a=>{const n=a.map(Number).sort((x,y)=>x-y),out=[];for(let i=0;i<n.length;i++){let j=i;while(j+1<n.length&&n[j+1]===n[j]+1)j++;out.push(j>i?`${n[i]}–${n[j]}`:`${n[i]}`);i=j}return out.join(", ")};
// The theme in use: the one chosen with the menu's button, or else the one the viewer set (data-theme), or the system's.
const themeOf=(chosen,set,sysDark)=>chosen==="light"||chosen==="dark"?chosen:set==="light"||set==="dark"?set:sysDark?"dark":"light";
// Pressing the button gives the other theme. Choosing the one the page has by itself stores nothing: it follows it again.
const themeToggle=(cur,base)=>{const t=cur==="dark"?"light":"dark";return{theme:t,store:t===base?null:t}};
const lowF=t=>t[0].toLowerCase()+t.slice(1);
