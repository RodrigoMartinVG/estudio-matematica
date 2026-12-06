// El mapa de dependencias de cada ruta («Cómo se conecta con otras rutas», renderGraph), los nombres cortos de sus nodos
// (PAB: cada ruta nueva necesita el suyo) y «¿Qué me falta para llegar acá?» (faltaHTML).

let GRAPH=null,gSel=null,gProg,gFor,gZoom=1,gView=null,gViewAll="list",PEND=null,gWeak=false;  // «Todas las rutas» opens as a list; one route, as a map (a list on a phone)
// A cross-route edge is weak when every reference it stands for is puntual or opt: the map hides it unless asked.
const gWeakEdge=e=>(e.w&&e.w!=="fuerte")||(e.t&&Object.values(e.t).every(w=>w!=="fuerte"));
// Short names for the node labels; colours by area.
const PAB={"cardinales-grandes":"CGran","algebra-conmutativa":"ACon","combinatoria-probabilistica":"CProb","medida-geometrica":"MGeo","baja-dimension":"BajaD","algebra-homologica":"AHom","edp-no-lineales":"EDPnl","esquemas":"Esq","cuerpos-de-clases":"CClas","homotopia":"Homot","formas-modulares":"Mod","clases-caracteristicas":"Clas","simplectica":"Simp","mira":"Med","geometria-compleja":"GCom","analisis-estocastico":"Estoc","algebras-operadores":"Oper","descriptiva":"Desc","dinamica":"Din","lie":"Lie","analisis-armonico":"Arm","orden-categorias":"Ord","algebra":"Alg","combinatoria":"Comb","topologia-general":"TopG","variable-compleja":"Compl","topologia-algebraica":"Topo","geometria-algebraica":"GAlg","aritmetica":"Arit","riemann":"TAN","geometria-diferencial":"Dif","analisis-funcional":"Func","probabilidad":"Prob","superficies-riemann":"Sup","representaciones":"Rep","logica":"Lóg"};
const pab=id=>PAB[id]||tagOf(id);
const pcol=id=>ACOL[areaOf(id)]||"var(--mute)";
// The dependency map (data/indice.json, `mapa`): a node per reading and per route's goal, an edge from what is required
// to what requires it. What a node needs: its fuerte edges are followed; a puntual or opt one is only consulted (shown
// with «lo que solo se consulta»).
let G_UP=null;
function gUp(start,weak){if(!G_UP||G_UP.g!==GRAPH){const pre={};for(const e of GRAPH.edges)(pre[e.z]=pre[e.z]||[]).push(e);G_UP={g:GRAPH,pre,c:{}}}
  const ck=start+(weak?"|w":"");if(G_UP.c[ck])return G_UP.c[ck];const seen=new Set(),todo=[start];
  while(todo.length){const x=todo.pop();for(const e of G_UP.pre[x]||[]){if(seen.has(e.a))continue;if(!gWeakEdge(e)){seen.add(e.a);todo.push(e.a)}else if(weak)seen.add(e.a)}}
  seen.delete(start);return G_UP.c[ck]=seen}
function gClosure(start,dir){if(dir==="up")return gUp(start,gWeak);const out=new Set();for(const n of GRAPH.nodes)if(n.id!==start&&gUp(n.id,gWeak).has(start))out.add(n.id);return out}
// a reading is done as anywhere else; a goal, when all its tramos are read
function gDone(n){if(!PROGS.length)return false;const cov=coverage();if(n.goal){const q=PROGS.find(x=>x.id===n.id.slice(2));return !!q&&!!q.next&&q.next.rows.every(r=>pieceStatus(pkT(r),cov).state!=="none")}return pieceStatus(n.id,cov).state!=="none"}
// where a node's reading is read: its materia in the base and the routes that list it as a unit
const gHome=n=>{if(n.goal)return{label:"meta de "+tagOf(n.id.slice(2)),col:pcol(n.id.slice(2))};const m=matOf(n.id),q=homeRoute(n.id);return m?{label:m.t,col:ACOL[m.area]||"var(--mute)"}:q?{label:tagOf(q.id),col:pcol(q.id)}:{label:"",col:"var(--mute)"}};
// The depth of a reading in the map: a topological order for lists with no path of their own.
let GLV=null;const gLvl=k=>{if(!GLV){GLV=new Map();for(const n of (MAPA&&MAPA.nodes)||[])GLV.set(n.id,n.level)}return GLV.has(k)?GLV.get(k):1e9};
// «¿Qué me falta para llegar acá?»: everything a piece rests on (its closure in the graph, following fuerte requirements, as
// the cost does), across the base and the routes, without what is marked or covered by what is marked, what is in a
// materia your degree covered, and «Lenguaje y demostración» unless you said you do not write proofs yet. The missing
// pieces go by their home: the base by materia, in its order, then the routes. `fk` is «piece@route», the route it is
// asked from, for the links.
function faltaHTML(fk){const [k,pid]=fk.split("@"),p=PROGS.find(q=>q.id===pid)||null,on=progOnNow(),cov=coverage();
  const cub=new Set();if(PROG.data&&PROG.data.cubiertas)for(const m of MATS)if(PROG.data.cubiertas[m.id])for(const x of matKeys(m))cub.add(x);
  // a requirement to a materia: met by what is done or covered; seen from a route, its own way through it first
  const all=[...closureOf(k,{have:x=>cub.has(x)||(on&&pieceStatus(x,cov).state!=="none"),prefer:p?OWN.get(p.id):null})];
  const left=all.filter(x=>!cub.has(x)&&!(on&&pieceStatus(x,cov).state!=="none"));
  if(!all.length)return `<p class="small">No pide nada antes: se puede empezar por acá.</p>`;
  if(!left.length)return `<p class="small">Ya tenés todo lo que pide antes (${all.length} paso${all.length===1?"":"s"}).</p>`;
  const B=new Map(),R=new Map();
  for(const x of left){const mk=p?markOf(p,x):(matOf(x)?{de:"base",m:matOf(x)}:{de:"otra",q:homeRoute(x)});
    if(mk.de==="base")(B.get(mk.m.id)||B.set(mk.m.id,[]).get(mk.m.id)).push(x);else{const id=mk.de==="ruta"?p.id:(mk.q?mk.q.id:"");(R.get(id)||R.set(id,[]).get(id)).push(x)}}
  const h=left.reduce((a,x)=>a+pieceHours(x),0),hh=xs=>xs.reduce((a,x)=>a+pieceHours(x),0),many=B.size+R.size>1;
  const pieces=(xs,rk)=>{const ls=xs.filter(isL).sort((a,b)=>rk(a)-rk(b)||gLvl(a)-gLvl(b)),ts=xs.filter(x=>!isL(x)).sort((a,b)=>tramoOf(a).i-tramoOf(b).i),out=ls.map(x=>pieceA(x,p));
    const byR=new Map();for(const t of ts){const y=tramoOf(t);(byR.get(y.p.id)||byR.set(y.p.id,[]).get(y.p.id)).push(y.r)}
    for(const [rid,rows] of byR)out.push(`<a href="#ruta/${esc(rid)}/${esc(rows[0].id)}">${esc(refsText(rows.map(r=>({p:rid,meta:r.num})),p))}</a>`);return out.join("; ")};
  const bl=[...B].sort((a,b)=>MATS.indexOf(MAT[a[0]])-MATS.indexOf(MAT[b[0]])).map(([m,xs])=>`<li><a href="#base/${esc(m)}"><b>${esc(MAT[m].t)}</b></a> <span class="mute">(base)</span>: ${pieces(xs,x=>{const i=(MAT[m].camino||[]).indexOf(x);return i<0?1e9:i})}${many?` <span class="mute">· unas ${nf(Math.round(hh(xs)))} h</span>`:""}</li>`);
  const rl=planOrder([...R.keys()].filter(Boolean)).concat(R.has("")?[""]:[]).map(id=>{const q=PROGS.find(x=>x.id===id),xs=R.get(id);return `<li><b>${q?esc(q.tag||q.short):"Otras"}</b>${q&&p&&q.id===p.id?' <span class="mute">(esta ruta)</span>':""}: ${pieces(xs,x=>{const i=q?q.units.findIndex(u=>"l:"+u.lectura===x):-1;return i<0?1e9:i})}${many?` <span class="mute">· unas ${nf(Math.round(hh(xs)))} h</span>`:""}</li>`});
  return `<p class="small" style="margin:0">${all.length===left.length?`Pide ${all.length} paso${all.length===1?"":"s"} antes`:`Pide ${all.length} pasos antes y ya tenés ${all.length-left.length}`}; ${all.length===left.length?"son":"te faltan"} unas ${nf(Math.round(h))} h:</p><ul class="tl small falta-l">${bl.join("")}${rl.join("")}</ul>`}
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-falta]");if(!b)return;const k=b.dataset.falta,ok="falta:"+k;OPEN[ok]=!OPEN[ok];b.setAttribute("aria-expanded",OPEN[ok]);
  const box=document.querySelector(`[data-falta-box="${CSS.escape(k)}"]`);if(box)box.innerHTML=OPEN[ok]?faltaHTML(k):""});
const faltaBtn=(k,label)=>`<button class="goto" type="button" data-falta="${esc(k)}" aria-expanded="${!!OPEN["falta:"+k]}">${label}</button><div class="falta-box" data-falta-box="${esc(k)}" aria-live="polite">${OPEN["falta:"+k]?faltaHTML(k):""}</div>`;
function renderGraph(){
  if(!GRAPH||!PROGS.length)return;
  {const cur=PROGS[progOn]?PROGS[progOn].id:null;if(gFor!==cur){gFor=cur;gProg=cur;gSel=null;gZoom=1}}  // each route opens its own map
  if(gView===null)gView=window.innerWidth<700?"list":"map";const view=gProg?gView:gViewAll;
  const W=172,H=48,GX=18,GY=60,PAD=18,on=progOnNow();
  const byId=Object.fromEntries(GRAPH.nodes.map(n=>[n.id,n]));
  // One route: its readings, its goal, and what they rest on directly from the base and other routes. All routes: everything.
  const ext=new Set();let nodes=GRAPH.nodes;
  const gEdges=GRAPH.edges.filter(e=>gWeak||!gWeakEdge(e));
  if(gProg){const q=PROGS.find(x=>x.id===gProg),own=new Set([...(q?q.units.map(u=>"l:"+u.lectura):[]),"g:"+gProg]);for(const e of gEdges)if(own.has(e.z)&&!own.has(e.a))ext.add(e.a);nodes=GRAPH.nodes.filter(n=>own.has(n.id)||ext.has(n.id))}
  const ids=new Set(nodes.map(n=>n.id)),edges0=gEdges.filter(e=>ids.has(e.a)&&ids.has(e.z));
  const lvls=[...new Set(nodes.map(n=>n.level))].sort((a,b)=>a-b),li=Object.fromEntries(lvls.map((l,i)=>[l,i]));
  const rows={};for(const n of nodes)(rows[li[n.level]]=rows[li[n.level]]||[]).push(n);
  const maxN=Math.max(1,...Object.values(rows).map(r=>r.length)),VW=PAD*2+maxN*W+(maxN-1)*GX,nl=lvls.length,VH=PAD*2+nl*H+Math.max(0,nl-1)*GY;
  const P={};for(const [l,r] of Object.entries(rows)){r.sort((a,b)=>a.pos-b.pos);const rw=r.length*W+(r.length-1)*GX,x0=(VW-rw)/2;r.forEach((n,i)=>{P[n.id]={x:x0+i*(W+GX),y:PAD+(+l)*(H+GY)}})}
  const anc=gSel?gClosure(gSel,"up"):new Set(),desc=gSel?gClosure(gSel,"down"):new Set();
  const state=n=>gSel?(n.id===gSel?"sel":anc.has(n.id)?"anc":desc.has(n.id)?"desc":"dim"):"";
  const st=Object.fromEntries(nodes.map(n=>[n.id,state(n)]));
  const gname=x=>`${x.title} (${gHome(x).label})`;
  const gLink=n=>{if(n.goal)return `<a href="#ruta/${esc(n.id.slice(2))}">Ver la ruta</a>`;const q=gProg&&PROGS.find(x=>x.id===gProg);return pieceA(n.id,q,"Ver la lectura")};
  const infoBody=inList=>{const n=byId[gSel],dirUp=GRAPH.edges.filter(e=>e.z===gSel&&(gWeak||!gWeakEdge(e))).map(e=>byId[e.a]),dirDn=GRAPH.edges.filter(e=>e.a===gSel&&(gWeak||!gWeakEdge(e))).map(e=>byId[e.z]);
    const l=!n.goal&&lecOf(n.id),reads=!n.goal?(UNITS_OF.get(n.id)||[]).map(x=>`${tagOf(x.p.id)}, unidad ${x.u.n}`):[];
    const q=n.goal&&PROGS.find(x=>x.id===n.id.slice(2)),tk=n.goal?(q&&q.next?pkT(q.next.rows[q.next.rows.length-1]):null):n.id;
    return `${n.goal||inList?"":`<p class="small">${esc(gHome(n).label)}${reads.length?` · ${esc(listY(reads))}`:""}${n.paginas?` · ${nf(n.paginas)} pág.`:""} · ${gLink(n)}</p>`}${l?`<div class="rds">${(l.main||[]).map(readingHTML).join("")}</div>`:""}<p class="small"><b>Antes necesitás:</b> ${anc.size?`${anc.size} paso${anc.size>1?"s":""}; los directos son ${dirUp.map(x=>esc(gname(x))).join(", ")}.`:"nada."}</p><p class="small"><b>Te habilita:</b> ${dirDn.length?dirDn.map(x=>esc(gname(x))).join(", ")+"."+(desc.size>dirDn.length?` En total, ${desc.size} pasos más adelante dependen de ${n.goal?"esta meta":"esta lectura"}.`:""):"nada más."}</p>${tk?`<div class="small" style="margin-top:8px"><b>Lo que te falta${n.goal?" para terminar la meta":" para llegar acá"}:</b></div><div class="falta-box">${faltaHTML(tk+"@"+(gProg||""))}</div>`:""}<button type="button" data-gclear="1" style="margin-top:10px">Quitar la selección</button>`};
  const infoH=gSel&&byId[gSel]?infoBody(view==="list"):"";
  $("#gFilter").innerHTML=[[null,"Todas las rutas"],...PROGS.map(q=>[q.id,q.tag||q.short])].map(([id,l])=>`<button class="tab" aria-pressed="${gProg===id}" data-gprog="${id||""}">${esc(l)}</button>`).join("");
  $("#gCtl").innerHTML=`<div class="seg" role="group" aria-label="Vista"><button type="button" data-gview="map" aria-pressed="${view==="map"}">Mapa</button><button type="button" data-gview="list" aria-pressed="${view==="list"}">Lista</button></div>${view==="map"?`<div class="seg" role="group" aria-label="Zoom"><button type="button" data-gzoom="-" aria-label="Alejar">−</button><span>${Math.round(gZoom*100)} %</span><button type="button" data-gzoom="+" aria-label="Acercar">+</button></div>`:""}<label class="chk small"><input type="checkbox" data-gweak${gWeak?" checked":""}> Mostrar también lo que solo se consulta</label><span class="small mute">${gProg?`${esc(tagOf(gProg))}: ${(n=>`${n} lectura${n===1?"":"s"}`)(nodes.filter(n=>!ext.has(n.id)&&!n.goal).length)} y su meta${ext.size?`; ${ext.size} de la base o de otras rutas en las que se apoya (borde punteado)`:""}.`:`${nodes.filter(n=>!n.goal).length} lecturas y ${nodes.filter(n=>n.goal).length} metas.`}</span>`;
  $("#gWrap").classList.toggle("tall",!gProg&&view==="map");
  if(view==="list"){
    $("#gWrap").innerHTML=`<div style="padding:14px"><ol class="glist">${lvls.map((l,i)=>`<li><div class="gl-h">Nivel ${i+1}</div>${(rows[i]||[]).map(n=>{const ups=edges0.filter(e=>e.z===n.id).map(e=>byId[e.a]);return `<div class="gl-n${n.goal?" goal":""}${ext.has(n.id)?" ext":""}${on&&gDone(n)?" ok":""}${st[n.id]?" "+st[n.id]:""}"><b><button class="gl-t" type="button" data-gsel="${esc(n.id)}" aria-expanded="${gSel===n.id}">${md(n.title)}${n.goal?" · meta":""}</button></b><div class="gl-m">${esc(gHome(n).label)} · ${gLink(n)}${n.opt?' <span class="tag">opcional</span>':""}${ext.has(n.id)?' <span class="tag">de afuera de la ruta</span>':""}</div>${ups.length?`<div class="small mute">Antes: ${ups.map(x=>esc(gname(x))).join(", ")}</div>`:""}${gSel===n.id?`<div class="gl-info">${infoH}</div>`:""}</div>`}).join("")}</li>`).join("")}</ol></div>`;
  }else{
    const edges=edges0.map(e=>{const a=P[e.a],z=P[e.z];if(!a||!z)return"";const sa=st[e.a],sz=st[e.z];
      let cls="ge"+(gWeakEdge(e)?" wk":""),mk="ah";
      if(gSel){if((sa==="anc"||sa==="sel")&&(sz==="anc"||sz==="sel")){cls+=" ha";mk="ahI"}else if((sa==="desc"||sa==="sel")&&(sz==="desc"||sz==="sel")){cls+=" hd";mk="ahA"}else cls+=" dim"}
      let d;
      if(byId[e.a].level===byId[e.z].level){const x1=a.x+W/2,x2=z.x+W/2,y=a.y;d=`M${x1},${y} C${x1},${y-34} ${x2},${y-34} ${x2},${y}`}
      else{const x1=a.x+W/2,y1=a.y+H,x2=z.x+W/2,y2=z.y-2,m=(y2-y1)/2;d=`M${x1},${y1} C${x1},${y1+m} ${x2},${y2-m} ${x2},${y2}`}
      return `<path class="${cls}" d="${d}" marker-end="url(#${mk})"><title>${gWeakEdge(e)?"se consulta puntualmente":byId[e.z].goal?"lleva a la meta":"se apoya en"}</title></path>`}).join("");
    const trunc=(t,n)=>t.length>n?t.slice(0,n-1)+"…":t;
    const svgNodes=nodes.map(n=>{const p=P[n.id],s=st[n.id],done=on&&gDone(n),h=gHome(n);
      const full=n.title+(n.goal?" (meta)":" — "+h.label);
      return `<g class="gn${n.goal?" goal":""}${n.opt?" opt":""}${ext.has(n.id)?" ext":""}${s?" "+s:""}" data-gid="${esc(n.id)}" transform="translate(${p.x},${p.y})" tabindex="0" role="button" aria-label="${esc(full)}"><title>${esc(full)}</title><rect class="box" width="${W}" height="${H}" rx="9"/><rect x="0" y="8" width="4" height="${H-16}" rx="2" style="fill:${h.col}"/><text class="gt" x="12" y="19">${esc(trunc(plainT(n.title),n.goal?22:25))}</text><text class="gm" x="12" y="36"><tspan style="fill:${n.goal?"var(--acc)":h.col}">${esc(trunc(h.label,27))}</tspan></text>${done?`<circle cx="${W-12}" cy="12" r="8" style="fill:var(--acc)"/><path d="M${W-16},12 l3,3 l5,-6" style="fill:none;stroke:var(--bg);stroke-width:2"/>`:""}</g>`}).join("");
    const mk=(id,c)=>`<marker id="${id}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" style="fill:${c}"/></marker>`;
    // Scale so labels read at about 12 px: one route fits as is; the full map starts zoomed and scrolls.
    const size=gProg?`width:${Math.round(100*gZoom)}%;min-width:${Math.round(Math.min(VW,940)*gZoom)}px;max-width:${Math.round(VW*1.15*gZoom)}px;margin:0 auto`:`width:${Math.round(100*gZoom)}%;min-width:${Math.round(VW*0.9*gZoom)}px`;
    $("#gWrap").innerHTML=`<svg viewBox="0 0 ${VW} ${VH}" style="${size}" role="group" aria-label="Mapa de dependencias${gProg?" de "+esc(tagOf(gProg)):" entre las lecturas y las metas de todas las rutas"}"><defs>${mk("ah","var(--mute)")}${mk("ahI","var(--ink)")}${mk("ahA","var(--acc)")}</defs>${edges}${svgNodes}</svg>`;
    if(!gProg){const w=$("#gWrap");if(w.dataset.centered!==String(gZoom)){w.scrollLeft=(w.scrollWidth-w.clientWidth)/2;w.dataset.centered=String(gZoom)}}
  }
  $("#gInfo").innerHTML=view==="map"&&infoH?`<h3>${md(byId[gSel].title)}${byId[gSel].goal?" — meta":""}</h3>${infoH}`:"";
  $("#gCap").innerHTML=`Cada flecha va de una lectura a lo que se apoya en ella; las metas juntan sus tramos. <span class="gleg">${progsByArea().map(([a])=>`<span><i style="background:${ACOL[a]||"var(--mute)"}"></i>${esc(a)}</span>`).join("")}<span>el color es el área de su materia o de su ruta</span><span>borde punteado: opcional o de afuera de la ruta</span>${on?"<span>✓ hecha</span>":""}</span>`;
}
document.addEventListener("click",e=>{
  const g=e.target.closest(".gn");if(g){gSel=gSel===g.dataset.gid?null:g.dataset.gid;renderGraph();return}
  const f=e.target.closest("[data-gprog]");if(f){gProg=f.dataset.gprog||null;gSel=null;gZoom=1;renderGraph();return}
  const v=e.target.closest("[data-gview]");if(v){if(gProg)gView=v.dataset.gview;else gViewAll=v.dataset.gview;renderGraph();return}
  {const gs=e.target.closest("[data-gsel]");if(gs){const id=gs.dataset.gsel;gSel=gSel===id?null:id;renderGraph();const again=document.querySelector(`[data-gsel="${CSS.escape(id)}"]`);if(again)again.focus();return}}
  const z=e.target.closest("[data-gzoom]");if(z){const L=[0.6,0.8,1,1.3,1.7,2.2];let i=L.findIndex(x=>x>=gZoom-1e-9);if(i<0)i=2;i=Math.max(0,Math.min(L.length-1,i+(z.dataset.gzoom==="+"?1:-1)));gZoom=L[i];renderGraph();return}
  if(e.target.closest("[data-gclear]")){gSel=null;renderGraph();return}
  {const w=e.target.closest("[data-gweak]");if(w){gWeak=w.checked;renderGraph();return}}
  const go=e.target.closest("[data-ggo]");if(go){const [id,n]=go.dataset.ggo.split("|");{const q=PROGS.find(x=>x.id===id);if(q&&!q._full){loadDetail(q).then(()=>go.click(),()=>{});return}}history.pushState(null,"","#ruta/"+id);showTab("programas");const i=PROGS.findIndex(q=>q.id===id);if(i<0)return;progOn=i;try{localStorage.setItem(progKey,id)}catch(_){}OPEN[id+":"+n]=true;renderPrograms();const d=[...document.querySelectorAll("#progView details.unit")].find(x=>x.dataset.key===id+":"+n);if(d)d.scrollIntoView({block:"start"});return}
  if(e.target.closest("#gWrap svg")&&!e.target.closest(".gn")&&gSel){gSel=null;renderGraph()}
});
document.addEventListener("keydown",e=>{const g=e.target.closest&&e.target.closest(".gn");if(g&&(e.key==="Enter"||e.key===" ")){e.preventDefault();gSel=gSel===g.dataset.gid?null:g.dataset.gid;renderGraph();const again=document.querySelector(`.gn[data-gid="${CSS.escape(g.dataset.gid)}"]`);if(again)again.focus()}});
