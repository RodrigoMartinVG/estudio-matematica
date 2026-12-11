// El examen de calificación como destino: #examen (los bloques, con los programas que elegís) y #examen/<bloque> (lo que
// piden de ese bloque, las horas desde cero y con lo que marcaste, y el simulacro con exámenes reales). Lo puro está en
// materias-calculo.js (destinoDe, desdeCero, simulacrosDe).
// The programs come from data/examenes.json (with the fichas: loadFichas); the ones you choose are saved with your
// answers (perfil.examProgs), the five general qualifying exams until you choose. A block's materias are all those its
// programs mark in it (examenes.json, `bloques`), whatever their level: what the chosen programs ask decides («lo que
// piden todos» is destinoDe's rule, not the generator's 3 of 5). What they ask under those materias that the paths do not
// bring (`fuera` of each mark, fueraDe) goes in a group of its own, and its pieces add to the hours.

let EXAMEN_ON=null;
const SIM_N=8;  // the mock exams in sight; the rest, folded
const EXAM_DEF=["Hv","St","UA","Pr","UN"];
const examProgs=()=>{const ids=((EXAMS&&EXAMS.programas)||[]).map(p=>p.id),x=perfil().examProgs;return (Array.isArray(x)?x:EXAM_DEF).filter(id=>ids.includes(id))};
const examMarca=(p,m)=>marcaDe(FICHAS,p,m),examFuera=(p,m)=>fueraMarca(FICHAS,p,m);
const progT=id=>(((EXAMS&&EXAMS.programas)||[]).find(p=>p.id===id)||{}).t||id;
function renderExamen(){const el=$("#examenView");if(!el)return;if(!MATS.length||!PROGS.length){el.innerHTML='<p class="mute">Cargando los exámenes…</p>';return}
  if(!FICHAS){el.innerHTML='<p class="mute">Cargando los exámenes…</p>';loadFichas().then(()=>{if(onScreen("examen"))renderExamen()},()=>netFail("No se pudieron cargar los exámenes.",renderExamen));return}
  const B=EXAMS.bloques||[],b=B.find(x=>x.id===EXAMEN_ON);
  el.innerHTML=b?bloqueHTML(b,B):examenesHTML(B)}
// The choice of programs: the general qualifying exams and the undergraduate references, each a checkbox.
function progSel(){const sel=examProgs(),P=EXAMS.programas||[],grp=(c,t)=>{const ps=P.filter(p=>p.clase===c);return ps.length?`<div class="psel-g"><span class="small mute">${t}</span><div class="psel-o">${ps.map(p=>`<label class="chk pchip"><input type="checkbox" data-examprog="${esc(p.id)}"${sel.includes(p.id)?" checked":""}> ${esc(p.t)}</label>`).join("")}</div></div>`:""};
  return `<fieldset class="psel"><legend>Los programas que te interesan</legend>${grp("general","Calificaciones generales")}${grp("grado","Referencias de grado")}</fieldset>`}
document.addEventListener("change",e=>{const c=e.target.closest&&e.target.closest("input[data-examprog]");if(!c)return;const id=c.dataset.examprog,s=new Set(examProgs());if(c.checked)s.add(id);else s.delete(id);
  PROG.data={...(PROG.data||emptyData()),perfil:{...perfil(),examProgs:((EXAMS&&EXAMS.programas)||[]).map(p=>p.id).filter(x=>s.has(x))}};renderExamen();scheduleSave();
  {const el=viewRoot().querySelector(`input[data-examprog="${CSS.escape(id)}"]`);if(el)el.focus({preventScroll:true})}announce(`${c.checked?"Elegido":"Sacado"}: ${progT(id)}.`)});
// The hours of a destination (materias, in any of their ways, and pieces `ks`, those asked outside the block's materias):
// from scratch and, once you marked something, with it.
function horasDe(ms,have,skip,ks,base){const R=[...ms.map(m=>"m:"+m),...(ks||[])],z=desdeCero(R,null,null,base&&base.cero.mn);return{cero:z,ya:progOnNow()&&have.size?desdeCero(R,have,skip,base&&(base.ya||base.cero).mn):null}}
const hTd=c=>`<td><span class="hh">unas ${nf(c.horas)} h</span><span class="small mute">${nf(c.paginas)} pág.</span></td>`;
// The overview: what it is, the choice, one card per block with what the chosen programs ask in common and its hours.
function examenesHTML(B){const sel=examProgs(),cov=coverage(),have=haveDe(cov,(PROG.data&&PROG.data.cubiertas)||{}),skip=pg=>cov.has(pg);
  const card=b=>{const d=destinoDe(b.materias||[],sel,examMarca),F=fueraDe(b.materias||[],d.evalua,examFuera),h=d.comun.length||F.comun.length?horasDe(d.comun,have,skip,F.comun):null,mt=xs=>listY(xs.map(m=>esc((MAT[m]||{}).t||m))),nz=F.piezas.reduce((a,x)=>a+x.temas.length,0)+F.sin.length;
    return `<a class="rc ex-c" href="#examen/${esc(b.id)}"><span class="rc-t">${esc(b.t)}</span><span class="rc-g">${!d.evalua.length?"Ninguno de los programas que elegiste evalúa este bloque.":d.comun.length?`En común: ${mt(d.comun)}.`:"Ninguna materia la piden todos."}${d.algunos.length?` Solo algunos: ${d.algunos.length} ${d.algunos.length===1?"materia":"materias"} más.`:""}${nz?` Fuera de sus materias: ${nz} ${nz===1?"tema":"temas"}.`:""}</span>${h?`<span class="rc-m">Lo común, desde cero: unas ${nf(h.cero.minimo.horas)} h${h.cero.aconsejado.horas>h.cero.minimo.horas?` (aconsejado, ${nf(h.cero.aconsejado.horas)} h)`:""}${h.ya?` · con lo que marcaste, ${nf(h.ya.minimo.horas)} h`:""}</span>`:""}</a>`};
  const P=(EXAMS.programas||[]).filter(p=>sel.includes(p.id));
  return `<div class="rhero" style="--ac:var(--acc)"><div><div class="rh-area"><i></i>Exámenes de calificación</div><h2>El examen como destino</h2><p class="lede" style="margin-top:4px">Elegí los programas que te interesan y después un bloque: vas a ver lo que piden todos y lo que piden solo algunos, cuántas horas lleva desde cero y con lo que ya marcaste, y exámenes reales para simular.</p><p class="small" style="margin:6px 0 0"><a href="#glosario/examen">Qué es un examen de calificación</a> · <a href="#materias">Todas las materias</a></p></div></div>
    ${progSel()}
    ${sel.length?`<div class="rcs ex-bl">${B.map(card).join("")}</div>${planIdx("examen")?`<div class="mp-exam"><p class="small" style="margin:0 0 6px;max-width:72ch">El plan del examen lee los bloques de a dos, en paralelo, cada uno hasta lo que piden todos los programas que elegiste. <a href="#plan/examen">Ver el plan</a>.</p>${mpCopiaHTML("examen").replace(">Copiar a Mi plan<",">Copiar el plan del examen a Mi plan<")}</div>`:""}`:'<p class="small mute">Elegí al menos un programa.</p>'}
    ${P.length?`<details class="more" data-key="ex-como"${OPEN["ex-como"]?" open":""}><summary>Cómo se rinde cada uno</summary><ul class="tl small">${P.map(p=>`<li><b>${esc(p.t)}</b>${p.examen?` (${esc(p.examen)})`:""}: ${esc(p.como_se_rinde||"")} ${httpsA(p.url,"Su página")}</li>`).join("")}</ul></details>`:""}`}
// One block: who evaluates it, its hours, what all the chosen programs ask and what only some ask (each materia with its
// level, who asks it, how far you are and its hours), what they take as known, and the mock exams.
function bloqueHTML(b,B){const sel=examProgs(),on=progOnNow(),cov=coverage(),cub=(PROG.data&&PROG.data.cubiertas)||{},have=haveDe(cov,cub),skip=pg=>cov.has(pg),d=destinoDe(b.materias||[],sel,examMarca),P=EXAMS.programas||[];
  // what they ask outside the block's materias: its pieces add to «todo» and, those that all ask, to «lo común»
  const F=fueraDe(b.materias||[],d.evalua,examFuera),fk=F.piezas.map(x=>x.k);
  const todo=[...d.comun,...d.algunos.map(x=>x.m)],hc=d.comun.length||F.comun.length?horasDe(d.comun,have,skip,F.comun):null,ht=d.algunos.length||fk.length>F.comun.length?horasDe(todo,have,skip,fk,hc):null;
  const st=m=>{const x=MAT[m];if(!x)return"";if(cub[m])return' <span class="st sup">la cubrió tu carrera</span>';const s=baseStats(x,cov);return on&&s.n&&s.d===s.n?' <span class="st ok">hecha</span>':on&&s.d?` <span class="ch">${s.d} de ${s.n}</span>`:""};
  const li=m=>{const x=MAT[m];return x?`<li class="exm"><a href="#materia/${esc(m)}">${esc(x.t)}</a> <span class="ch niv">${esc(NIVEL_DE[x.nivel]||"")}</span>${st(m)}<span class="exm-q small mute">${quienesTxt(m,d.evalua,examMarca,P)} · su camino, unas ${nf(x.costo.horas)} h</span></li>`:""};
  const tr=(t,c)=>c?`<tr><th scope="row">${t}</th>${hTd(c.minimo)}${hTd(c.aconsejado)}</tr>`:"";
  const tabla=hc||ht?`<table class="hx"><thead><tr><th></th><th scope="col">Mínimo</th><th scope="col">Aconsejado</th></tr></thead><tbody>${hc?tr("Lo común, desde cero",hc.cero)+tr("Lo común, con lo que marcaste",hc.ya):""}${ht?tr("Todo lo que piden, desde cero",ht.cero)+tr("Todo, con lo que marcaste",ht.ya):""}</tbody></table><p class="small mute" style="max-width:72ch">Con lo que cada materia pide antes, de cualquier bloque, y cada página una vez.${fk.length?" Suman también las piezas de «Fuera de las materias del bloque», con lo que piden; a lo común, solo las que piden todos.":""} El mínimo sigue lo que los libros usan; el aconsejado suma lo que conviene leer antes.</p>`:"";
  const done=k=>on&&have.has(k),S=simulacrosDe(EXAMS.simulacro,B,b.id,sel,done);
  // a piece asked outside the block's materias: the topics, who asks them, where the piece lives and its hours
  const lf=x=>`<li class="exm">${pieceA(x.k,null)}${done(x.k)?' <span class="st ok">hecha</span>':""}<span class="exm-q small mute">${md(x.temas.join("; "))}: ${esc(listY(x.por.map(progT)))} · ${[dondeEsta(x.k),`unas ${nf(Math.round(pieceHours(x.k)))} h`].filter(Boolean).join(", ")}</span></li>`;
  const fuera=fk.length||F.sin.length?`<h3 class="sub-h">Fuera de las materias del bloque</h3><p class="small mute" style="margin:0 0 6px;max-width:72ch">Temas que piden los programas que elegiste y que el camino de sus materias no trae, con la pieza del sitio que los enseña: suman a las horas de arriba. Los que todavía no tienen pieza no suman.</p>${fk.length?`<ul class="tl exl">${F.piezas.map(lf).join("")}</ul>`:""}${F.sin.length?`<h4 class="gsub">Sin pieza en el sitio todavía</h4><ul class="tl small">${F.sin.map(x=>`<li>${md(x.t)} <span class="mute">· ${esc(listY(x.por.map(progT)))}</span></li>`).join("")}</ul>`:""}`:"";
  const sim=x=>{const s=x.s,key="sim:"+s.t;return `<details class="more simu" data-key="${esc(key)}"${OPEN[key]?" open":""}><summary><b>${esc(s.t)}</b> <span class="ch">${on?`${x.listos} de ${x.n} problemas en lo que marcaste`:`${x.n} problemas`}</span></summary><p class="small" style="margin:6px 0 2px">${httpsA(s.url,"El examen completo")}</p><ol class="tl small">${s.p.map(([lab,ks,u])=>`<li>${httpsA(u||s.url,esc(lab))}: ${listY(ks.map(k=>pieceA(k,null)+(done(k)?' <span class="st ok">hecha</span>':"")))}</li>`).join("")}</ol></details>`};
  return `<a class="back" href="#examen">← Exámenes de calificación</a><div class="rhero" style="--ac:var(--acc)"><div><div class="rh-area"><i></i>Examen de calificación · bloque</div><h2>${esc(b.t)}</h2><p class="lede" style="margin-top:4px">Lo que piden de este bloque los programas que elegiste: lo común a todos, lo que piden solo algunos y cuánto lleva.</p>
    ${sel.length?`<p class="rh-meta">${d.evalua.length?`Lo evalúan: ${esc(listY(d.evalua.map(progT)))}`:"Ninguno de los programas que elegiste lo evalúa"}${d.no.length?` · no lo ${d.no.length===1?"evalúa":"evalúan"}: ${esc(listY(d.no.map(progT)))}`:""}</p>`:""}</div></div>
    ${progSel()}
    ${!sel.length?'<p class="small mute">Elegí al menos un programa.</p>':`${tabla}
    ${d.evalua.length?`<div class="mp-adds">${mpAddHTML(`examen:${b.id}:comun`,"+ a mi plan: lo común")}${ht?mpAddHTML(`examen:${b.id}:todo`,"+ a mi plan: todo lo que piden"):""}</div>`:""}
    <h3 class="sub-h">Lo que piden todos</h3>${d.comun.length?`<ul class="tl exl">${d.comun.map(li).join("")}</ul>`:'<p class="small mute">Ninguna materia de este bloque la piden todos los programas que elegiste.</p>'}
    ${d.algunos.length?`<h3 class="sub-h">Lo que piden solo algunos</h3><ul class="tl exl">${d.algunos.map(x=>li(x.m)).join("")}</ul>`:""}
    ${fuera}
    ${d.supone.length?`<h3 class="sub-h">Lo dan por sabido</h3><p class="small">${listY(d.supone.map(m=>MAT[m]?`<a href="#materia/${esc(m)}">${esc(MAT[m].t)}</a>`:esc(m)))}: ninguno lo evalúa, pero sus temarios lo suponen.</p>`:""}
    <h3 class="sub-h">Simulacro</h3><p class="small mute" style="margin:0 0 8px;max-width:72ch">Exámenes reales, uno por fecha, con los problemas que «Comprobá» enlaza en las lecturas y los tramos: cuántos caen en lo que ya marcaste y dónde se estudia cada uno. Rendilo con reloj y sin el libro, y corregí después.</p>
    ${S.propios.length?S.propios.slice(0,SIM_N).map(sim).join("")+(S.propios.length>SIM_N?`<details class="more" data-key="sim-mas:${esc(b.id)}"${OPEN["sim-mas:"+b.id]?" open":""}><summary>Ver ${S.propios.length-SIM_N} más</summary>${S.propios.slice(SIM_N).map(sim).join("")}</details>`:""):'<p class="small mute">Todavía no hay exámenes de estos programas con dos o más problemas en los pasos de este bloque.</p>'}
    ${S.otros.length?`<details class="more" data-key="sim-otros:${esc(b.id)}"${OPEN["sim-otros:"+b.id]?" open":""}><summary>Exámenes generales de otros programas (${S.otros.length})</summary>${S.otros.map(sim).join("")}</details>`:""}`}`}
