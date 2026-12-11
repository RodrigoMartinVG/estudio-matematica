// Los planes sugeridos (modelo v4, etapa D): el árbol (#planes: Fundamentos, Troncos, cada área, Entre áreas y el examen,
// cada plan con lo que continúa y sus dos cifras) y la página de cada plan (#plan/<id>[/<pieza>]): por qué es así, a
// quién le conviene y qué tener en cuenta, la cadena paso a paso con lo que suma cada paso, sus paradas, los totales y
// cómo sigue. El plan del examen se arma con los programas que elegiste (examenFilas). «Mi plan» (#plan) es otra cosa:
// plan.js. Los cálculos están en destinos-calculo.js; la carga, en destinos.js.
//
// «Copiar a Mi plan» se ve, inactivo: la tarea de «Mi plan» lo conecta (data-copiar-plan, con el id del plan; la cadena
// resuelta está en planCadena(id), que devuelve los pasos con sus piezas).

const GRUPO_T={fundamentos:"Fundamentos",tronco:"Troncos",entre_areas:"Entre áreas",examen:"El examen de calificación"};
const GRUPO_1={fundamentos:"Fundamentos",tronco:"Tronco",entre_areas:"Entre áreas",examen:"Examen de calificación"};
const famT=f=>(famDe(f)||[])[1]||"";
const planIdx=id=>(PLANS&&PLANS.planes||[]).find(p=>p.id===id);
const planA=id=>`<a href="#plan/${esc(id)}">${md(planT(id))}</a>`;
// «Continúa X» (or «Continúa X, hasta su paso Y»): what a plan extends.
const continuaHTML=p=>(p.extiende||[]).length?`Continúa ${listY(p.extiende.map(e=>`${planA(e.plan)}${e.hasta?` <span class="mute">(hasta su paso «${md(e.hasta_t||e.hasta)}»)</span>`:""}`))}`:"";
const hijosDe=id=>(PLANS&&PLANS.planes||[]).filter(p=>(p.extiende||[]).some(e=>e.plan===id));
// The two figures of a plan: from nothing, and after what it extends (the exam plan: «lo común» and «todo»).
const planCifras=p=>p.grupo==="examen"?`Lo común, ${dosCifras(p.lo_comun.minimo,p.lo_comun.aconsejado)} · todo, ${dosCifras(p.todo.minimo,p.todo.aconsejado)}`
  :`Desde cero, ${dosCifras(p.desde_cero.minimo,p.desde_cero.aconsejado)}${(p.extiende||[]).length?` · después de lo que continúa, ${dosCifras(p.despues.minimo,p.despues.aconsejado)}`:""}`;
const planAc=p=>{const f=famDe(p.familia),a=f&&AREAD.find(x=>x.id===f[2]);return a&&ACOL[a.t]||"var(--acc)"};
// The drawing of a plan: the one of a route that leads to it or, if none does, of the route of the last book it reads
// that has one (Neukirch's, for «Teoría algebraica de números»).
function planRuta(p){const ok=r=>PROGS.find(q=>q.id===r),r=(p.rutas||[]).find(ok);if(r)return r;
  const ds=Object.values((DESTS&&DESTS.libros)||{}).filter(e=>(e.planes||[]).includes(p.id)&&(e.rutas||[]).some(ok));return ds.length?ds[ds.length-1].rutas.find(ok):null}
function planCard(p){const r=planRuta(p),ch=hijosDe(p.id);
  return `<div class="rc plan-c" style="--ac:${planAc(p)}">${r?`<span class="rc-art">${artSVG(r)}</span>`:""}<a class="rc-t" href="#plan/${esc(p.id)}">${md(p.t)}</a>${(p.extiende||[]).length?`<span class="rc-dep">${continuaHTML(p)}</span>`:""}${p.conviene?`<span class="rc-g">Te conviene si ${md(p.conviene)}</span>`:""}<span class="rc-m">${planCifras(p)}</span>${ch.length?`<span class="rc-s small">Lo ${ch.length===1?"continúa":"continúan"} ${listY(ch.map(q=>planA(q.id)))}</span>`:""}</div>`}
// The groups of the tree, in order: Fundamentos, Troncos, each area, Entre áreas, the exam.
function planGrupos(){const P=PLANS.planes,g=[];const add=(t,xs,id)=>{if(xs.length)g.push({t,xs,id})};
  add(GRUPO_T.fundamentos,P.filter(p=>p.grupo==="fundamentos"),"fundamentos");add(GRUPO_T.tronco,P.filter(p=>p.grupo==="tronco"),"troncos");
  for(const [f,t] of FAMILIAS)add(t,P.filter(p=>p.grupo==="area"&&p.familia===f),f);
  add("Otros planes de área",P.filter(p=>p.grupo==="area"&&!famDe(p.familia)),"otros");
  add(GRUPO_T.entre_areas,P.filter(p=>p.grupo==="entre_areas"),"entre-areas");add(GRUPO_T.examen,P.filter(p=>p.grupo==="examen"),"examen");return g}
// The carousel of the home page: one card per plan, every group.
const planCarCard=(p,dup)=>{const r=planRuta(p),a=p.grupo==="area"?famT(p.familia):GRUPO_1[p.grupo]||"";
  return `<a class="cc" href="#plan/${esc(p.id)}" style="--ac:${planAc(p)}"${dup?' tabindex="-1"':""}>${r?`<span class="cc-art">${artSVG(r)}</span>`:""}<span class="cc-a"><i></i>${esc(a)}</span><span class="cc-t">${md(p.t)}</span><span class="cc-g">${p.grupo==="examen"?`Lo común, ${dosCifras(p.lo_comun.minimo,p.lo_comun.aconsejado)}`:`Desde cero, ${dosCifras(p.desde_cero.minimo,p.desde_cero.aconsejado)}`}</span></a>`};

function renderPlanes(){const el=$("#planesView");if(!el)return;if(!PROGS.length){el.innerHTML='<p class="mute">Cargando los planes…</p>';return}
  if(!PLANS||!DESTS){el.innerHTML='<p class="mute">Cargando los planes…</p>';needData([loadIdx()],"planes",renderPlanes,"No se pudieron cargar los planes.");return}
  const G=planGrupos(),miss=ROUTE_MISSING;ROUTE_MISSING=null;
  el.innerHTML=`${miss?`<p class="empty">No hay una ruta «${esc(miss)}»: las rutas llevan ahora a su destino o a su plan. Buscala entre los planes, o <button class="goto" type="button" data-reload>recargá la página</button> por si es nueva.</p>`:""}<nav class="dest-nav small" aria-label="Grupos de planes">${G.map((g,i)=>`${i?" · ":""}<a href="#planes" data-pgrupo="${esc(g.id)}">${esc(g.t)}</a>`).join("")}</nav>
    <details class="more" data-key="planes-ley"${OPEN["planes-ley"]?" open":""}><summary>Cómo leer el árbol</summary><p class="small mute" style="max-width:72ch">Cada plan es una cadena de pasos: un libro hasta una parada, una materia o un bloque del examen. Los de Fundamentos empiezan del grado; los demás continúan otro, y sus pasos empiezan donde termina aquel. Cada tarjeta da dos cifras: lo que lleva desde cero, con todo lo que continúa, y lo que suma después de eso. Un paso puede ser «uno de» varios caminos o leer dos cosas en paralelo.</p></details>
    ${G.map(g=>`<div class="area pgrupo" id="pg-${esc(g.id)}"><h3 class="area-h"><i style="background:${famDe(g.id)?planAc(g.xs[0]):"var(--acc)"}"></i>${esc(g.t)}</h3><div class="rcs">${g.xs.map(planCard).join("")}</div></div>`).join("")}`}
document.addEventListener("click",e=>{const a=e.target.closest&&e.target.closest("[data-pgrupo]");if(!a)return;e.preventDefault();const d=document.getElementById("pg-"+a.dataset.pgrupo);if(d){d.scrollIntoView({block:"start"});const h=d.querySelector("h3");if(h){h.tabIndex=-1;h.focus({preventScroll:true})}}});

// ---------- one plan ----------

let PLAN_ON=null,PLAN_SUB=null;
// Where a step leads: a book's destination (from or up to a piece of it), a materia's page or a block of the exam.
const pasoHref=x=>{const d=String(x.d||"");return d.startsWith("materia:")?`#materia/${d.slice(8)}`:d.startsWith("examen:")?`#destino/${d}`:d?`#destino/${d}`:""};
// The title of a step of the chain: its parts in parallel (joined in the data with « ∥ »), said in words.
const cadenaT=t=>md(listY(String(t).split(" ∥ ")));
const pasoA=x=>{const h=pasoHref(x);return h?`<a href="${esc(h)}">${md(x.t)}</a>`:md(x.t)};
const traeTxt=tp=>listY(Object.entries(tp||{}).map(([k,h])=>{const m=k.startsWith("materia:")&&MAT[k.slice(8)];return `${m?`<a href="#materia/${esc(m.id)}">${esc(m.t)}</a>`:pieceA(k,null)} (${nf(h)} h)`}));
const matsA=ms=>listY(ms.map(m=>MAT[m]?`<a href="#materia/${esc(m)}">${esc(MAT[m].t)}</a>`:esc(m)));
// The resolved chain of a plan from nothing (cadenaDe over its `cadena`): what the «Mi plan» task copies.
const PCAD={};
function planCadena(id){const x=PLAN_FULL[id];if(!x)return null;if(x.grupo==="examen"){if(!FICHAS)return null;const rows=examRows();return cadenaDe(rows)}return PCAD[id]||(PCAD[id]=cadenaDe(x.cadena))}
const examRows=()=>examenFilas(PLAN_FULL.examen.regla,(EXAMS&&EXAMS.bloques)||[],examProgs(),examMarca,examFuera);
// The pieces a step adds, folded: the minimum's, the advised ones (marked) and its review.
function pasoPiezas(id,z,i){if(!z||z.e)return"";const mn=[...z.nuevos.minimo],ac=[...z.nuevos.aconsejado].filter(k=>!z.nuevos.minimo.has(k)),rv=[...z.rm,...z.ra].filter((k,j,a)=>a.indexOf(k)===j);
  const n=mn.length+ac.length,key=`ps:${id}:${i}`;if(!n&&!rv.length)return"";
  const S=new Set([...mn,...ac]),ord=ordenPiezas(S,z.r.R.filter(k=>!isM(k))),cov=coverage();
  const body=()=>`${ord.map(k=>pieceCard(k,{pre:`p:${id}:${i}:`,cov,chip:ac.includes(k)?'<span class="tag tipo-aconsejada" title="Conviene antes, pero lo que sigue no la usa: está en el aconsejado, no en el mínimo">aconsejada</span>':""})).join("")}${rv.length?`<p class="small mute" style="margin:10px 0 4px">Repaso, aparte y sin sumar: otra forma de algo que ya está.</p>${ordenPiezas(new Set(rv),[]).map(k=>pieceCard(k,{pre:`pr:${id}:${i}:`,cov,chip:'<span class="tag tipo-repaso">repaso</span>'})).join("")}`:""}`;
  LAZY.set(key,body);const open=!!OPEN[key];
  return `<details class="more ppz" data-key="${esc(key)}"${open?" open":""}><summary>Las piezas de este paso: ${n}${ac.length?`, ${ac.length} de ellas aconsejadas`:""}${rv.length?`, y ${rv.length} de repaso`:""}</summary><div${open?"":` data-lazy="${esc(key)}"`}>${open?body():""}</div></details>`}
// One step: where it leads, what it adds in each mode and its review, the hours so far, what it brings from other
// materias and what it completes; «uno de» with every option's cost, «en paralelo» with its parts, stage E as coming.
function pasoHTML(id,r,z,i,n0){const num=`<span class="pp-n" aria-hidden="true">${String(n0+i+1).padStart(2,"0")}</span>`;
  if(r.etapa_e)return `<li class="pp pp-e">${num}<div><h4 class="pp-t">${md(r.t)} <span class="tag">próximamente</span></h4><p class="small mute">Todavía no tiene sus tramos en el sitio: el paso se ve, pero no suma horas.</p>${(r.opciones||r.partes||[]).length?`<ul class="tl small">${(r.opciones||r.partes).map(o=>`<li>${md(o.t)}</li>`).join("")}</ul>`:""}</div></li>`;
  const kind=r.tipo==="uno_de"?'<span class="tag">uno de</span>':r.tipo==="en_paralelo"?'<span class="tag">en paralelo</span>':"";
  const titulo=r.tipo==="uno_de"?`Uno de ${r.opciones.length} caminos`:r.tipo==="en_paralelo"?listY((r.partes||[]).map(pasoA)):pasoA(r);
  const opts=r.tipo==="uno_de"?`<ul class="tl small pp-o">${r.opciones.map((o,j)=>`<li>${o.etapa_e?`${md(o.t)} <span class="tag">próximamente</span>`:`${pasoA(o)}: ${dosCifras(o.minimo,o.aconsejado)}${j===r.elegido?' <span class="mute">· el que cuentan las cifras</span>':""}${o.trae?`; trae unas ${nf(o.trae)} h de otras materias`:""}`}</li>`).join("")}</ul>`:"";
  const parts=r.tipo==="en_paralelo"?`<p class="small">Se leen al mismo tiempo, como un solo paso: ${listY(r.partes.map(o=>o.etapa_e?`${md(o.t)} (próximamente)`:`${pasoA(o)} (${dosCifras(o.minimo,o.aconsejado)} sola)`))}.${(r.solapa||[]).length?" Una parte está casi entera dentro de otra.":""}</p>`:"";
  const rep=r.repaso&&(r.repaso.minimo||r.repaso.aconsejado)?`, y unas ${nf(Math.max(r.repaso.minimo,r.repaso.aconsejado))} h de repaso, aparte`:"";
  return `<li class="pp" id="pp-${esc(id)}-${i}">${num}<div><h4 class="pp-t">${titulo} ${kind}</h4>${opts}${parts}
    <p class="small pp-c">Suma ${dosCifras(r.minimo,r.aconsejado)}${rep}. <span class="mute">Hasta acá, desde cero: ${dosCifras(z.acumulado.minimo,z.acumulado.aconsejado)}.</span></p>
    ${r.aconsejado<r.minimo?`<p class="small mute pp-x">En el aconsejado suma menos que en el mínimo: parte de lo que pide ya la trajo un paso anterior, como lectura aconsejada.</p>`:""}
    ${r.trae?`<p class="small">Trae de otras materias unas ${nf(r.trae)} h: ${traeTxt(r.trae_por)}.</p>`:""}
    ${(r.completa||[]).length?`<p class="mcomp">Hasta acá: ${r.completa.length>1?"quedan completas las materias":"queda completa la materia"} ${matsA(r.completa)}</p>`:""}
    ${pasoPiezas(id,z,n0+i)}</div></li>`}
function renderPlanSug(){const el=$("#sugeridoView");if(!el)return;const id=PLAN_ON;if(!PROGS.length){el.innerHTML='<p class="mute">Cargando el plan…</p>';return}
  if(!PLANS||!DESTS){el.innerHTML='<p class="mute">Cargando el plan…</p>';needData([loadIdx()],"sugerido",renderPlanSug,"No se pudo cargar el plan.");return}
  const p=planIdx(id),back='<a class="back" href="#planes" data-back>← Volver</a>';
  if(!p){el.innerHTML=`${back}<p class="empty">No hay un plan «${esc(id)}». <a href="#planes">Ver los planes sugeridos</a>.</p>`;return}
  const x=PLAN_FULL[id],ex=p.grupo==="examen";
  if(!x||(ex&&!FICHAS)){el.innerHTML=`${back}<p class="mute">Cargando ${md(p.t)}…</p>`;needData([loadPlanFull(id),...(ex&&!FICHAS?[loadFichas()]:[])],"sugerido",renderPlanSug,`No se pudo cargar el plan «${plainT(p.t)}».`);return}
  const C=planCadena(id),rows=ex?examRows():x.cadena,off=ex?0:x.cadena.length-x.pasos.length,own=ex?rows:x.pasos;
  // a link to a piece (#plan/<id>/<pieza>) opens the step that adds it, and the piece in it; elsewhere, its own page
  const sub=PLAN_SUB;PLAN_SUB=null;let at=null;
  if(sub){const i=C.pasos.findIndex(z=>!z.e&&(z.nuevos.minimo.has(sub)||z.nuevos.aconsejado.has(sub)||z.rm.has(sub)||z.ra.has(sub)));
    if(i>=0){OPEN[`ps:${id}:${i}`]=true;const rv=!C.pasos[i].nuevos.minimo.has(sub)&&!C.pasos[i].nuevos.aconsejado.has(sub);OPEN[`${rv?"pr":"p"}:${id}:${i}:${sub}`]=true;at=`${rv?"pr":"p"}:${id}:${i}:${sub}`;if(i<off)OPEN["pbase:"+id]=true}
    else{location.replace("#"+pieceHash(sub));return}}
  const cov=coverage(),on=progOnNow(),have=on?haveDe(cov,(PROG.data&&PROG.data.cubiertas)||{}):new Set(),Y=have.size?cadenaDe(rows,have,pg=>cov.has(pg)):null;
  const tot=ex?{minimo:C.minimo,aconsejado:C.aconsejado}:x.desde_cero,T=ex?examenTodo(rows,C.U):null;
  const fig=(t,mn,ac)=>`<div><span class="k">${t}</span><b>${dosCifras(mn,ac)}</b></div>`;
  const base=ex?[]:x.cadena.slice(0,off),hijos=hijosDe(id);
  const paradas=new Map((x.paradas||[]).map(q=>[q.paso,q]));
  let Ue=new Set(),UAe=new Set();  // the exam: what the earlier blocks placed, for the cost of each part alone
  const items=own.map((r,i)=>{const z=C.pasos[off+i],row=ex?{...r,minimo:z.minimo.horas,aconsejado:z.aconsejado.horas,repaso:z.repaso,acumulado:z.acumulado,partes:r.bloques.length>1?r.bloques.map(b=>({t:b.t,d:"examen:"+b.id,...(q=>({minimo:q.minimo.horas,aconsejado:q.aconsejado.horas}))(pasoDe(b.R,[],Ue,UAe))})):undefined,d:r.bloques.length===1?"examen:"+r.bloques[0].id:undefined,t:r.bloques.length===1?`${r.bloques[0].t}, lo común`:r.t}:r;
    if(ex&&!z.e){Ue=new Set([...Ue,...z.mn]);UAe=new Set([...UAe,...z.ac])}
    const pq=paradas.get(r.id);return pasoHTML(id,row,z,i,base.length)+(pq?`<li class="pp-par"><p class="mcomp dparada">Parada: hasta acá, desde cero, ${dosCifras(pq.acumulado.minimo,pq.acumulado.aconsejado)}</p></li>`:"")}).join("");
  const selT=ex?listY(examProgs().map(progT)):"";
  el.innerHTML=`${back}<div class="rhero" style="--ac:${planAc(p)}"><div><div class="rh-area"><i></i>Plan sugerido · ${esc(p.grupo==="area"?famT(p.familia):GRUPO_1[p.grupo]||"")}</div><h2>${md(p.t)}</h2>${(p.extiende||[]).length?`<p class="rh-meta">${continuaHTML(p)}</p>`:""}</div>${planRuta(p)?`<div class="rhero-art">${artSVG(planRuta(p))}</div>`:""}</div>
    <div class="dcifras">${ex?fig("Lo común, desde cero",tot.minimo,tot.aconsejado)+fig("Todo lo que piden, desde cero",T.minimo.horas,T.aconsejado.horas):fig("Desde cero",tot.minimo,tot.aconsejado)+((p.extiende||[]).length?fig("Después de lo que continúa",x.despues.minimo,x.despues.aconsejado):"")}${Y?fig("Con lo que ya hiciste, falta",Y.minimo,Y.aconsejado):""}
      <div class="pcopiar"><button type="button" class="tab" data-copiar-plan="${esc(id)}" disabled aria-describedby="pcopiar-n">Copiar a Mi plan</button> <span class="small mute" id="pcopiar-n">Próximamente: vas a poder copiarlo a Mi plan y cambiar sus pasos.</span></div></div>
    ${ex?`<p class="small" style="max-width:72ch">Con los programas que elegiste: ${esc(selT)||"ninguno"}. <a href="#examen">Cambiarlos</a>. Los bloques van de a dos, en paralelo, en el orden de la regla del plan; cada uno hasta lo que piden todos.</p>`:""}
    ${x.motivo?`<h3 class="sub-h">Por qué este plan</h3><p style="max-width:72ch">${md(x.motivo.t)}</p>${(x.motivo.fuentes||[]).length?`<p class="small mute">Fuentes: ${x.motivo.fuentes.map(f=>httpsA(f.url,md(f.t))).join(" · ")}</p>`:""}`:""}
    ${x.te_conviene_si||x.tene_en_cuenta?`<div class="pconv">${x.te_conviene_si?`<p><b>Te conviene si</b> ${md(x.te_conviene_si)}</p>`:""}${x.tene_en_cuenta?`<p><b>Tené en cuenta:</b> ${md(x.tene_en_cuenta)}</p>`:""}</div>`:""}
    <h3 class="sub-h">El camino, paso a paso</h3>
    ${base.length?`<details class="more pbase" data-key="pbase:${esc(id)}"${OPEN["pbase:"+id]?" open":""}><summary>Antes, lo que continúa: ${base.length} ${base.length===1?"paso":"pasos"}, ${dosCifras(x.base.minimo,x.base.aconsejado)}</summary><ol class="pps">${base.map((r,i)=>r.etapa_e?`<li class="pp pp-e"><span class="pp-n" aria-hidden="true">${String(i+1).padStart(2,"0")}</span><div><h4 class="pp-t">${md(r.t)} <span class="tag">próximamente</span></h4></div></li>`:`<li class="pp"><span class="pp-n" aria-hidden="true">${String(i+1).padStart(2,"0")}</span><div><h4 class="pp-t">${cadenaT(r.t)}${r.t.includes(" ∥ ")?' <span class="tag">en paralelo</span>':""} <span class="mute small">· de ${planA(r.plan)}</span></h4><p class="small pp-c">Suma ${dosCifras(r.minimo,r.aconsejado)}. <span class="mute">Hasta acá: ${dosCifras(r.acumulado.minimo,r.acumulado.aconsejado)}.</span></p>${pasoPiezas(id,C.pasos[i],i)}</div></li>`).join("")}</ol></details>`:""}
    <ol class="pps">${items}</ol>
    <p class="ptot"><b>En total</b>, desde cero: ${dosCifras(tot.minimo,tot.aconsejado)}${!ex&&(p.extiende||[]).length?`; después de lo que continúa, ${dosCifras(x.despues.minimo,x.despues.aconsejado)}`:""}.</p>
    ${ex?`<h3 class="sub-h">Sigue con</h3><p class="small" style="max-width:72ch">Todo lo que piden los programas que elegiste, también lo que piden solo algunos: ${dosCifras(T.minimo.horas,T.aconsejado.horas)} desde cero. Cada bloque lo detalla: ${listY(((EXAMS&&EXAMS.bloques)||[]).map(b=>`<a href="#destino/examen:${esc(b.id)}">${esc(b.t)}</a>`))}.</p>`:""}
    ${(x.continuaciones||[]).length||hijos.length?`<h3 class="sub-h">Sigue con</h3>${(x.continuaciones||[]).length?`<ul class="tl small">${x.continuaciones.map(c=>`<li>${pasoA(c)}: ${dosCifras(c.minimo,c.aconsejado)} más</li>`).join("")}</ul>`:""}${hijos.length?`<p class="small">Planes que lo continúan: ${listY(hijos.map(q=>planA(q.id)))}.</p>`:""}`:""}
    ${(x.vueltas||[]).length?`<h3 class="sub-h">Primeras vueltas</h3><p class="small mute">Para entrar de a poco, antes del paso que las pide: no cuentan en las cifras.</p><ul class="tl small">${x.vueltas.map(v=>`<li>${md(v.t)}: ${listY(v.piezas.map(k=>pieceA(k,null)))} (${dosCifras(v.minimo,v.aconsejado)})</li>`).join("")}</ul>`:""}
    ${(x.textos||[]).length?`<h3 class="sub-h">Sobre este plan</h3>${textosRutaHTML(x.textos,{open:OPEN})}`:""}`;
  if(at){const d=el.querySelector(`details[data-key="${CSS.escape(at)}"]`);if(d){d.scrollIntoView({block:"start"});return true}}}
