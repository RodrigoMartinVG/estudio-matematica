// La búsqueda de «Destinos», sobre data/busqueda.json, que se carga la primera vez que se usa.
// Search over titles, topics and key results of every reading and tramo (data/busqueda.json, loaded on first use).
// «Destinos» searches everything (scope «todo»); a route's scope, only that route (no view uses it since stage D). A
// reading goes to its materia's page; a tramo, to its book's destination.

let SEARCH=null,searchErr=false;const SQ={};
const fold=t=>String(t||"").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"");
function searchBox(scope){return `<div class="srch"><input type="search" data-search="${esc(scope)}" value="${esc(SQ[scope]||"")}" placeholder="${scope==="todo"?"Buscar un tema o un resultado en todos los libros y materias: Sylow, Fubini, Stokes…":"Buscar un tema o un resultado en esta ruta"}" aria-label="Buscar temas y resultados"><div class="qres" data-qres="${esc(scope)}">${searchResults(scope)}</div></div>`}
function searchResults(scope){const q=(SQ[scope]||"").trim();if(q.length<2)return"";if(!SEARCH){if(searchErr)return'<p class="small">No se pudo cargar la búsqueda. <button class="goto" type="button" data-search-retry>Reintentar</button></p>';loadSearch();return'<p class="small mute">Buscando…</p>'}
  const toks=fold(q).split(/\s+/).filter(x=>x.length>1);if(!toks.length)return"";
  const list=x=>Array.isArray(x)?x:(x?[x]:[]),hits=[];
  const consider=(e,kind)=>{const title=fold(e.t),items=[...list(e.temas),...list(e.clave)],hay=title+" "+fold(items.join(" "));if(!toks.every(t=>hay.includes(t)))return;
    let score=toks.reduce((a,t)=>a+(title.includes(t)?3:1),0);const snip=items.find(x=>toks.some(t=>fold(x).includes(t)));hits.push({e,kind,score,snip})};
  // the index loads on first use, so after a new version is published it can name routes this page, opened before,
  // does not know: those hits are left out, with a note to reload
  const known=new Set(PROGS.map(x=>x.id)),stale=(SEARCH.tramos||[]).some(e=>!known.has(e.p))||(SEARCH.lecturas||[]).some(e=>(e.en||[]).some(x=>!known.has(x))||!LEC[e.id]);
  const newer=stale?'<p class="small">El sitio se actualizó desde que abriste esta página: <button class="goto" type="button" data-reload>recargala</button> para ver todo.</p>':"";
  for(const e of SEARCH.lecturas||[]){const en=(e.en||[]).filter(x=>known.has(x));if(scope==="todo"?(en.length||LEC[e.id]):en.includes(scope))consider({...e,en},"l")}
  for(const e of SEARCH.tramos||[])if(known.has(e.p)&&(scope==="todo"||e.p===scope))consider(e,"t");
  hits.sort((a,b)=>b.score-a.score);if(!hits.length)return newer+'<p class="small mute">Nada con eso. Probá con otra palabra, en castellano o como la escribe el libro.</p>';
  const mark=t=>{let h=">"+md(t)+"<";for(const k of toks){const re=new RegExp("("+k.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")+")","gi");h=h.replace(/>([^<]*)</g,(m,x)=>">"+x.replace(re,"<mark>$1</mark>")+"<")}return h.slice(1,-1)};
  // each result goes to the piece's home: a reading of a materia to its page in the base (in a route, to its unit there)
  const item=h=>{if(h.kind==="l"){const e=h.e,k="l:"+e.id,q=scope==="todo"?null:PROGS.find(x=>x.id===scope),m=matOf(k),hr=homeRoute(k),u=q&&q.units.find(x=>x.lectura===e.id);
      const where=u?`${esc(tagOf(q.id))}, unidad ${esc(u.n)}`:m?`${esc(m.t)} (base)${(e.en||[]).length?` · en ${esc(listY((e.en||[]).map(tagOf)))}`:""}`:hr?esc(tagOf(hr.id)):"";
      return `<li>${pieceA(k,q,md(e.t))} <span class="small mute">${where}</span>${h.snip?`<div class="small">${mark(h.snip)}</div>`:""}</li>`}
    const e=h.e,q2=PROGS.find(x=>x.id===e.p),r=q2&&q2.next?q2.next.rows.find(x=>x.id===e.id):null;
    const k="t:"+e.id,d=destinoDeLibro(libroDe(k)),dt=d&&d.d?md(DESTS.libros[d.d].t):d&&d.m&&MAT[d.m]?esc(MAT[d.m].t):"";
    return `<li><a class="goto" href="#${esc(pieceHash(k))}">${esc(r?bookShort(r):"")} ${esc(e.num)} · ${md(e.t)}</a>${dt?` <span class="small mute">destino: ${dt}</span>`:""}${h.snip?`<div class="small">${mark(h.snip)}</div>`:""}</li>`};
  return `${newer}<ul class="qlist">${hits.slice(0,12).map(item).join("")}</ul>${hits.length>12?`<p class="small mute">Y ${hits.length-12} más: agregá otra palabra para afinar.</p>`:""}`}
let searchLoading=null;
const searchRedraw=()=>document.querySelectorAll("[data-qres]").forEach(el=>{el.innerHTML=searchResults(el.dataset.qres)});
function loadSearch(){if(!searchLoading)searchLoading=fetch("data/busqueda.json",{cache:"no-cache"}).then(r=>{if(!r.ok)throw new Error("data/busqueda.json: "+r.status);return r.json()}).then(d=>{SEARCH=d;searchErr=false;searchRedraw()}).catch(()=>{searchLoading=null;searchErr=true;searchRedraw()})}
document.addEventListener("click",e=>{if(!(e.target.closest&&e.target.closest("[data-search-retry]")))return;searchErr=false;searchRedraw()});
document.addEventListener("input",e=>{const i=e.target.closest&&e.target.closest("input[data-search]");if(!i)return;const sc=i.dataset.search;SQ[sc]=i.value;const el=document.querySelector(`[data-qres="${CSS.escape(sc)}"]`);if(el)el.innerHTML=searchResults(sc)});
document.addEventListener("focusin",e=>{if(e.target.closest&&e.target.closest("input[data-search]")&&!SEARCH)loadSearch()});
