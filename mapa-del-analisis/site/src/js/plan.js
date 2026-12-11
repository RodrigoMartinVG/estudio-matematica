// La vista de «Mi plan» (#mi-plan, renderPlan; modelo v4, etapa D): los planes guardados, el activo como lista de
// destinos con lo que agrega cada paso, su repaso aparte y lo hecho, las primeras vueltas aparte, las paradas, el
// recorrido por bloques, cuánto agregaría cada libro, el ritmo, lo último marcado y el perfil para exportar o importar.
// También lo que agrega a «Mi plan» desde otras páginas: copiar un plan sugerido o el del examen, y «+ a mi plan» en un
// destino, una materia o un bloque del examen. Las cuentas están en miplan-calculo.js.

let MP_UI={};  // what is open in the view: renaming, the confirmation to delete, the choice when copying
let MPK=null;  // the last computation of the active plan (it changes with the plan, not with the progress)
const mpPlanes=()=>mpNorm(perfil().planes);
const mpPlan=()=>mpActivo(mpPlanes());
const mpRO=()=>PROG.mode==="ro";
// A step's title: the parts of a step in parallel, joined in words (inside, a step keeps them as «A ∥ B», like the data).
const mpT=t=>cadenaT(t||""),mpTP=t=>plainT(listY(String(t||"").split(" ∥ ")));
// Save the saved plans and redraw what shows them; `msg` is announced to screen readers.
function mpGuardar(P,msg){PROG.data={...(PROG.data||emptyData()),perfil:{...perfil(),planes:P}};scheduleSave();redrawProgress();if(msg)announce(msg)}
const mpEditar=(f,msg)=>{const P=mpPlanes(),p=mpActivo(P);if(!p||mpRO())return;mpGuardar(mpConPlan(P,f(p)),msg)};
// The plan's figures and turns, computed once per plan and pace (what you mark only ticks them).
function mpCuenta(plan){const hs=+(perfil().horas||10),target=Math.max(80,hs*12),key=mpJSON(plan)+"|"+target+"|"+(DESTS?1:0);if(MPK&&MPK.key===key)return MPK;
  const K=mpCalculo(plan);return MPK={key,K,T:mpTurnos(plan,K,target),target,cada:null}}
// What is done: the pieces done in any way (marked, covered by what you marked, an equivalence, your degree) and the
// pages you read.
function mpHechos(){const cov=coverage(),have=haveDe(cov,(PROG.data&&PROG.data.cubiertas)||{}),pg=pagesOfSet(have);return{cov,have,leido:p=>cov.has(p)||pg.has(p)}}
// Where a destination is read: its own page.
const mpHref=o=>{const d=o&&o.d;if(!d)return null;return d.startsWith("materia:")?"#materia/"+d.slice(8):d.startsWith("examen:")?"#examen/"+d.slice(7):"#destino/"+d};
const mpLink=o=>{const h=mpHref(o);return h?`<a href="${esc(h)}">${mpT(o.t)}</a>`:mpT(o.t)};
// «hasta los caps. 1–21» of a book with a stop; nothing for the whole book.
const mpHastaTxt=o=>{const b=mpLibro(o);if(!b||!o.hasta)return"";const p=((DESTS&&DESTS.libros[b]||{}).paradas||[]).find(x=>x.hasta===o.hasta);return p?lowF(p.t):pieceShort(o.hasta)};
// A step whose title already names chapters («Vakil, caps. 22–29»): «entero» next to it would contradict it.
const mpNombraCaps=o=>/\bcaps?\.\s/.test(plainT(o.t||""));
// The same, to show next to a step's title: nothing when the title already says it («Vakil, caps. 1–21»).
const mpHastaVer=o=>{const h=mpHastaTxt(o);return h&&!plainT(o.t||"").toLowerCase().includes(plainT(h).toLowerCase())?h:""};
const mpRep=(mn,ac)=>!mn&&!ac?"":mn===ac?`unas ${nf(mn)} h`:`${mn?`mínimo, unas ${nf(mn)} h · `:""}aconsejado, unas ${nf(ac)} h`;
const mpOrigenT=id=>id==="examen"?"el plan del examen":`el plan «${plainT(planT(id))}»`;
// The plans a copy needs to compare with its suggested plan, and the books whose stops and notes it shows: loaded once.
const MP_PIDIO=new Set();
function mpCargar(plan){const ps=[];const want=(k,f)=>{if(MP_PIDIO.has(k))return;MP_PIDIO.add(k);ps.push(f().catch(()=>{MP_PIDIO.delete(k)}))};
  for(const o of plan.origen){if(o.plan==="examen"){if(!FICHAS)want("fichas",loadFichas);want("plan:examen",()=>loadPlanFull("examen"));continue}
    want("plan:"+o.plan,()=>loadPlanFull(o.plan).then(x=>Promise.all(mpDuenos(x).map(loadPlanFull))))}
  for(const s of plan.pasos)for(const o of [s,...(s.partes||[]),...(s.opciones||[])]){const b=mpLibro(o);if(b&&DESTS&&DESTS.libros[b]&&!DEST_FULL[b])want("dest:"+b,()=>loadDest(b))}
  if(ps.length)Promise.all(ps).then(()=>{if(onScreen("mi-plan"))renderPlan()})}
// The suggested plan's steps now (to compare with the copy), or null while it has not loaded.
function mpFuente(id){if(id==="examen")return FICHAS&&EXAMS&&PLAN_FULL.examen?mpDeExamen(examRows()):null;const x=PLAN_FULL[id];if(!x||mpDuenos(x).some(p=>!PLAN_FULL[p]))return null;return mpPasosDe(id,PLAN_FULL)}
// The first passes that fit before a step: a suggested plan's (Pinter, in Fundamentos de álgebra) or a materia's, when
// they are the first pass of a materia the step brings; not one that is part of the step itself, nor one whose pieces
// are all before it already or in a first pass of the plan.
function mpVueltasPara(plan,K,i){const x=K.pasos[i];if(!x||x.z.e)return[];const own=new Set([...x.z.nuevos.minimo,...x.z.nuevos.aconsejado]),ms=new Set([...own].map(k=>MAT_OF[k]).filter(Boolean)),out=[],seen=new Set(plan.vueltas.map(v=>v.piezas.join())),inV=new Set(plan.vueltas.flatMap(v=>v.piezas));
  const add=v=>{const k=v.piezas.join();if(seen.has(k)||v.piezas.some(p=>own.has(p))||v.piezas.every(p=>x.Ub.has(p)||inV.has(p)))return;seen.add(k);out.push(v)};
  for(const p of Object.values(PLAN_FULL))for(const v of p.vueltas||[])if(v.piezas.some(k=>ms.has(MAT_OF[k])))add({de:p.id,t:v.t,piezas:v.piezas});
  for(const m of MATS)if(ms.has(m.id)&&(m.primera_vuelta||[]).length)add({de:null,t:`Primera vuelta de ${lowF(m.t)}: ${listY(m.primera_vuelta.map(k=>plainT(pieceShort(k))))}`,piezas:m.primera_vuelta});
  return out}
// A progress key as a link to its piece: «Topología de ℝ» (a reading, in its materia) or «Axler 1–5» (a tramo, in its
// book's destination).
function keyLink(k){if(isL(k)){const l=lecOf(k);return l?`<a href="#${esc(pieceHash(k))}">${mpT(l.t)}</a>`:""}const x=tramoOf(k);return x?`<a href="#${esc(pieceHash(k))}">${esc(bookShort(x.r))} ${esc(x.r.num)}</a>`:""}
// What you marked lately, with dates (one line per piece and state), and all your notes.
function historyHTML(){const D=PROG.data||{},ev=[],lab={marcas:"hecho",practicada:"ejercicios hechos",comprobada:"control pasado"};
  for(const map of ["marcas","practicada","comprobada"])for(const [k,d] of Object.entries(D[map]||{})){if(!fechaTxt(d))continue;ev.push({k,d,map})}
  ev.sort((a,b)=>b.d.localeCompare(a.d));const last=ev.slice(0,8).map(e=>({...e,l:keyLink(e.k)})).filter(e=>e.l);
  const notes=Object.entries(D.notas||{}).filter(([,v])=>v&&v.trim()).map(([k,v])=>({l:keyLink(k),v})).filter(x=>x.l);
  return `${last.length?`<h4 class="list-sep">Lo último que marcaste</h4><ul class="tl small">${last.map(e=>`<li><span class="mute">${esc(fechaTxt(e.d))}</span> · ${e.l} · ${lab[e.map]}</li>`).join("")}</ul>`:""}${notes.length?`<details class="more" data-key="plan-notas"${OPEN["plan-notas"]?" open":""}><summary>Tus notas (${notes.length})</summary><ul class="tl small">${notes.map(x=>`<li>${x.l}<div class="mute" style="white-space:pre-wrap">${esc(x.v)}</div></li>`).join("")}</ul></details>`:""}`}
// Real pace, from the dates of the marks: estimated hours finished per week in the last 8 weeks, counted from the first
// day with marks in that window (what was marked that day was done before it). A day on which three pieces or more were
// marked is catching up on what was already known and is left out, and so are the marks without a date. It needs two
// weeks since that first day and at least one more day with marks.
function ritmoReal(){const m=(PROG.data&&PROG.data.marcas)||{},H={};
  for(const [id,l] of Object.entries(LEC))H["l:"+id]=l.horas||0;for(const [k,x] of TRAMO_OF)H[k]=x.r.horas||0;
  const day=d=>Math.round(new Date(d+"T12:00")/864e5),now=day(today()),days={};
  for(const [k,d] of Object.entries(m)){if(!(k in H)||!/^\d{4}-\d\d-\d\d$/.test(d||"")||now-day(d)>56)continue;(days[d]=days[d]||{})[k]=(days[d][k]||0)+H[k]}
  let skip=0;const ok=Object.entries(days).filter(([,x])=>Object.keys(x).length>=3?(skip++,false):true).map(([d,x])=>[day(d),Object.values(x).reduce((a,b)=>a+b,0)]).sort((a,b)=>a[0]-b[0]);
  if(ok.length<2||now-ok[0][0]<14)return{ok:false,skip};
  const weeks=(now-ok[0][0])/7;return{ok:true,h:ok.slice(1).reduce((a,x)=>a+x[1],0)/weeks,weeks,skip}}
const durTxt=w=>{const n=Math.max(1,Math.round(w));return w<10?`${n} semana${n===1?"":"s"}`:w<104?`${Math.round(w/4.35)} meses`:`${(w/52).toFixed(1).replace(".",",")} años`};
// The colour of a step, by its place in the plan (the blocks of the turns take it).
const MP_PAL=["--pm","--pt","--pg","--pc","--pl","--pk","--pp","--pd"],mpCol=i=>`var(${MP_PAL[i%MP_PAL.length]})`;

// ---------- the view ----------

function renderPlan(){const el=$("#planView");if(!el)return;if(!PROGS.length){el.innerHTML='<p class="mute">Cargando el plan…</p>';return}
  if(!PLANS||!DESTS){el.innerHTML='<p class="mute">Cargando el plan…</p>';needData([loadIdx()],"mi-plan",renderPlan,"No se pudo cargar el plan.");return}
  const P=mpPlanes(),plan=mpActivo(P),ro=mpRO(),dis=ro?" disabled":"";
  const head=`<div class="rhero" style="--ac:var(--acc)"><div><div class="rh-area"><i></i>Largo plazo</div><h2>Mi plan</h2>
    <p class="lede" style="margin-top:4px">Una lista de destinos en orden: libros hasta una parada, bloques del examen o materias. Cada paso cuenta solo lo que agrega después de los anteriores, así que lo compartido se cuenta una vez y el total es mucho menor que la suma de los destinos.</p></div></div>`;
  const perfilSec=perfilHTML(P);
  if(!plan||!plan.pasos.length){el.innerHTML=`${head}${guardadosHTML(P,plan)}<section class="pl-sec"><h3 class="pl-h3">${plan?"Tu plan está vacío":"Todavía no tenés un plan"}</h3><ul class="pl-ways">
      <li><b>Copiar un plan sugerido.</b> En <a href="#planes">Planes</a>, cada uno tiene «Copiar a Mi plan»: trae su cadena entera, con lo que extiende, y después la cambiás acá.</li>
      <li><b>Armarlo destino por destino.</b> En <a href="#destinos">Destinos</a>, cada libro tiene «+ a mi plan», con la parada que elijas; también cada materia y cada bloque del examen.</li>
      <li><b>Traer un archivo.</b> Si exportaste tu perfil en otro navegador, importalo abajo, en «Tu perfil».</li></ul>
      ${plan?"":`<p class="small"><button type="button" class="tab" data-mp="crear"${dis}>Empezar un plan vacío</button></p>`}</section>${perfilSec}${(h=>h?`<section class="pl-sec">${h}</section>`:"")(historyHTML())}`;return}
  mpCargar(plan);
  const pf=perfil(),hs=+(pf.horas||10),{K,T,target}=mpCuenta(plan),H=mpHechos(),Y=mpHecho(K,plan.costo,H.leido),m=plan.costo;
  const ac=m==="aconsejado",tot=ac?K.aconsejado:K.minimo,vh=ac?K.vueltasH.aconsejado:K.vueltasH.minimo,vDone=Y.vueltas.reduce((a,x)=>a+x.hecho,0);
  const left=Math.max(0,tot-Y.hecho)+Math.max(0,vh-vDone),R=ritmoReal(),rr=R.ok?Math.max(1,Math.round(R.h)):0,dur=durTxt(left/hs),[dN,...dU]=(left?dur:"").split(" ");
  const fig=(n,l,sub)=>`<div><div class="fig-num">${n}</div><span>${l}</span>${sub?`<small class="pl-sub">${sub}</small>`:""}</div>`;
  const nE=plan.pasos.filter((s,i)=>K.pasos[i].z.e).length,nP=plan.pasos.length;
  const aparte=[K.repaso.minimo||K.repaso.aconsejado?`aparte, el repaso: ${mpRep(K.repaso.minimo,K.repaso.aconsejado)}, que no suma`:"",vh?`y las primeras vueltas: unas ${nf(vh)} h`:""].filter(Boolean).join("; ");
  const stats=`<div class="figs pl-figs">${fig(nf(nP),nP===1?"paso en tu plan":"pasos en tu plan",nE?`${nE===1?"uno":nE} de la etapa E, todavía sin horas`:"")}${fig(nf(tot),`horas de estudio, ${ac?"el aconsejado":"el mínimo"}`,[K.aconsejado!==K.minimo?(ac?`mínimo, unas ${nf(K.minimo)} h`:`aconsejado, unas ${nf(K.aconsejado)} h`):"",aparte].filter(Boolean).join("; "))}${fig(`${Y.pct} %`,"hecho",Y.hecho?`llevás unas ${nf(Y.hecho)} h de ${nf(tot)}`:"todavía nada marcado")}${left?fig(esc(dN),`${esc(dU.join(" "))} a ${hs} h por semana`,`lo que te queda${vh?", con las primeras vueltas":""}`):fig("✓","está terminado")}</div>
    ${Y.hecho?`<div class="pl-prog"><span class="bar"><i style="width:${Y.pct}%"></i></span><span class="small">Llevás <b>${nf(Y.hecho)} h</b> de ${nf(tot)} (${Y.pct} %)</span></div>`:""}
    ${plan.recorrido==="libros-enteros"?`<p class="small mp-entero">Leyendo cada libro entero: ${dosCifras(K.entero.minimo,K.entero.aconsejado)}. Sin repeticiones: ${dosCifras(K.minimo,K.aconsejado)}. ${K.entero.minimo===K.minimo&&K.entero.aconsejado===K.aconsejado?"En este plan ningún libro repite capítulos de otro, así que las dos cifras coinciden.":"La diferencia son los capítulos que repiten lo que otro libro del plan ya trae: van marcados como repaso."}</p>`:""}
    <div class="aq pl-hs"><span class="k">Horas por semana</span><div class="aopts">${[...new Set([5,10,15,20,30,hs])].sort((a,b)=>a-b).map(h=>`<button type="button" class="tab" data-pf="horas=${h}" aria-pressed="${hs===h}">${h} h</button>`).join("")}</div></div>
    <p class="small" style="margin:8px 0 0">${R.ok?`<b>Tu ritmo real:</b> unas ${rr} h por semana de lo estimado, según lo que marcaste en las últimas ${Math.round(R.weeks)} semanas${left?`; a ese ritmo te quedan unos ${durTxt(left/rr)}`:""}. Si estudiaste más horas que esas, los libros te llevan más de lo estimado. ${rr!==hs?`<button class="goto" type="button" data-pf="horas=${rr}">Calcular con ${rr} h por semana</button>`:""}`:"Cuando lleves dos semanas marcando lo que terminás, acá aparece tu ritmo real, para corregir la estimación."}${R.skip?` No cuento ${R.skip===1?"un día":`${R.skip} días`} en que marcaste tres piezas o más: suelen ser cosas que ya sabías.`:""}</p>`;
  const seg=(k,label,ops,hint)=>`<div class="aq"><span class="k">${label}</span><div class="aopts" role="group" aria-label="${esc(label)}">${ops.map(([v,l])=>`<button type="button" class="tab" data-mp-cfg="${k}=${v}" aria-pressed="${plan[k]===v}"${dis}>${l}</button>`).join("")}</div>${hint?`<p class="small mute" style="margin:4px 0 0;max-width:60ch">${hint}</p>`:""}</div>`;
  const ajustes=`<div class="mp-aj">${seg("costo","Qué contar",[["minimo","El mínimo"],["aconsejado","El aconsejado"]],ac?"El aconsejado suma lo que conviene leer antes aunque no sea imprescindible.":"El mínimo es lo imprescindible; el aconsejado suma lo que conviene leer antes.")}${seg("recorrido","Cómo leer los libros",[["sin-repeticiones","Sin repeticiones"],["libros-enteros","Libros enteros"]],plan.recorrido==="libros-enteros"?"Cada libro completo y en orden; lo que repite otro libro del plan va marcado como repaso.":"Cada capítulo una vez: lo que otro paso ya trae no se vuelve a contar.")}${seg("modo","Cómo avanzan los pasos",[["secuencial","Uno por vez"],["turnos","Se turnan"]],plan.modo==="turnos"?"Entre parada y parada, los pasos se turnan por bloques; cada parada se termina antes de seguir.":"Cada paso hasta el final antes del siguiente; las partes en paralelo se turnan.")}</div>`;
  const basado=plan.origen.length?`<p class="small mp-base">Basado en ${plan.origen.map(o=>o.plan==="examen"?`<a href="#plan/examen">el plan del examen</a>`:`<a href="#plan/${esc(o.plan)}">${md(planT(o.plan))}</a>`).join(" · ")}.</p>`:"";
  el.innerHTML=`${head}${guardadosHTML(P,plan)}${cambiosHTML(plan)}${stats}${ajustes}${basado}${pasosHTML(plan,K,Y,H)}${turnosHTML(plan,K,T,target,H)}${agregarHTML(plan)}${perfilSec}${(h=>h?`<section class="pl-sec">${h}</section>`:"")(historyHTML())}`}

// The saved plans: which is active, and create, rename, duplicate and delete (with a confirmation in the page).
function guardadosHTML(P,plan){if(!P.guardados.length)return"";const ro=mpRO(),dis=ro?" disabled":"";
  const sel=`<label class="mp-sel"><span class="k">Plan</span> <select data-mp-activo${dis}>${P.guardados.map(p=>`<option value="${esc(p.id)}"${p.id===P.activo?" selected":""}>${esc(p.nombre)}${p.pasos.length?` (${p.pasos.length} ${p.pasos.length===1?"paso":"pasos"})`:" (vacío)"}</option>`).join("")}</select></label>`;
  const btn=(a,l)=>`<button type="button" class="tab" data-mp="${a}"${dis}>${l}</button>`;
  const ren=MP_UI.renombrar&&plan?`<form class="mp-form" data-mp-form="renombrar"><label>Nombre del plan <input type="text" name="n" value="${esc(plan.nombre)}" maxlength="80" required></label> <button type="submit" class="tab">Guardar</button> <button type="button" class="tab" data-mp="cancelar">Cancelar</button></form>`:"";
  const del=MP_UI.borrar&&plan?`<div class="mp-conf" role="alert"><p><b>¿Borrar «${esc(plan.nombre)}»?</b> Se pierden sus pasos y no se puede deshacer. Lo que marcaste como hecho no se pierde: el progreso es por pieza.</p><button type="button" class="tab mp-peligro" data-mp="borrar-si">Borrar el plan</button> <button type="button" class="tab" data-mp="cancelar">Cancelar</button></div>`:"";
  return `<div class="mp-guard" role="group" aria-label="Tus planes guardados">${sel}${btn("crear","Nuevo plan")}${plan?btn("renombrar","Renombrar")+btn("duplicar","Duplicar")+btn("borrar","Borrar"):""}</div>${ren}${del}${P.guardados.length>1?`<p class="small mute" style="margin:4px 0 0">Tenés ${P.guardados.length} planes guardados; las horas, el ritmo y «Seguí donde quedaste» miran el que está elegido.</p>`:""}`}
// The notice of a suggested plan that changed since it was copied, with what it adds, takes out and changes.
function cambiosHTML(plan){const ch=mpCambios(plan,mpFuente);if(!ch.length)return"";const ro=mpRO(),dis=ro?" disabled":"";
  const ts=xs=>listY(xs.map(s=>`«${mpT(s.t)}»`));
  return ch.map(c=>{const key="mpc:"+c.plan;return `<div class="mp-aviso" role="status"><p><b>${md(mpOrigenT(c.plan)).replace(/^el/,"El")} cambió desde que lo copiaste:</b> ${[c.agrega.length?`agrega ${ts(c.agrega)}`:"",c.saca.length?`saca ${ts(c.saca)}`:"",c.cambia.length?`cambia ${ts(c.cambia)}`:""].filter(Boolean).join("; ")}.</p>
    <details class="more" data-key="${esc(key)}"${OPEN[key]?" open":""}><summary>Ver los cambios</summary><ul class="tl small">${c.agrega.map(s=>`<li>Agrega «${mpT(s.t)}»${s.R?`: ${dosCifras(...(z=>[z.minimo.horas,z.aconsejado.horas])(pasoDe(mpFila(s).R||[],mpFila(s).prefer||[])))} desde cero`:""}.</li>`).join("")}${c.saca.map(s=>`<li>Saca «${mpT(s.t)}»${plan.pasos.some(x=>mpClave(x)===s.clave)?"; en tu plan está, y se va":"; en tu plan ya no estaba"}.</li>`).join("")}${c.cambia.map(s=>`<li>Cambia «${mpT(s.t)}»: sus piezas o sus opciones ya no son las de cuando lo copiaste.</li>`).join("")}</ul><p class="small mute">«Aplicarlos» toca solo los pasos que vienen ${md(mpOrigenT(c.plan)).replace(/^el /,"del ")}: tus pasos propios y lo que elegiste en «uno de» quedan como están.</p></details>
    <p class="mp-aviso-a"><button type="button" class="tab" data-mp-cambios="aplicar:${esc(c.plan)}"${dis}>Aplicarlos</button> <button type="button" class="tab" data-mp-cambios="ignorar:${esc(c.plan)}"${dis}>Dejar mi plan como está</button></p></div>`}).join("")}

// The steps: destination, stop, what it adds, its review apart, what is done, and its actions.
function pasosHTML(plan,K,Y,H){const ro=mpRO(),dis=ro?" disabled":"",m=plan.costo,entero=plan.recorrido==="libros-enteros",n=plan.pasos.length;let num=0,acc={minimo:0,aconsejado:0};
  const rows=[];
  K.pasos.forEach((x,i)=>{const s=x.s,y=Y.pasos[i];
    K.vueltas.forEach((v,j)=>{if(v.i!==i)return;const yv=Y.vueltas[j];
      rows.push(`<li class="mp-r mp-v${yv.fin?" done":""}"><span class="mp-n" aria-hidden="true">·</span><div class="mp-d"><span class="tag">primera vuelta</span> ${mpT(v.v.t)}<div class="small mute">Antes del paso siguiente. No cumple requisitos: lo que sigue cuenta como si no estuviera.${v.v.de?` Sugerida en <a href="#plan/${esc(v.v.de)}">${md(planT(v.v.de))}</a>.`:""}</div></div>
        <div class="mp-c"><span class="mp-k">Agrega, aparte</span>${dosCifras(v.minimo,v.aconsejado)}</div><div class="mp-c mp-rv"><span class="mp-k">Repaso</span><span class="mute">—</span></div>
        <div class="mp-c"><span class="mp-k">Hecho</span>${yv.fin?`<span class="st ok">hecha</span>`:`<span class="bar mp-bar"><i style="width:${yv.h?Math.round(100*yv.hecho/yv.h):0}%"></i></span> ${yv.h?Math.round(100*yv.hecho/yv.h):0} %`}</div>
        <div class="mp-a"><button type="button" class="tab" data-mp-vuelta="sacar:${esc(v.v.uid)}"${dis} aria-label="Sacar la primera vuelta: ${esc(mpTP(v.v.t))}">Sacar</button></div></li>`)});
    num++;const ps=mpPartes(s),e=x.z.e,b=mpLibro(s.tipo==="d"?s:null);if(!e)acc=x.z.acumulado;
    const title=s.tipo==="en_paralelo"?s.partes.map(p=>`<b>${mpLink(p)}</b>${mpHastaVer(p)?` <span class="mute">hasta ${esc(mpHastaVer(p))}</span>`:""}`).join(' <span class="mp-par">en paralelo con</span> ')
      :s.tipo==="uno_de"?`<b>${mpLink(ps[0]||s)}</b> <span class="ch">uno de ${s.opciones.length}</span>${ps[0]&&mpHastaVer(ps[0])?` <span class="mute">hasta ${esc(mpHastaVer(ps[0]))}</span>`:""}`
      :`<b>${mpLink(s)}</b>${mpHastaVer(s)?` <span class="mute">hasta ${esc(mpHastaVer(s))}</span>`:b&&!s.hasta&&!mpNombraCaps(s)?` <span class="mute">entero</span>`:""}`;
    const src=s.de?`de ${s.de==="examen"?`<a href="#plan/examen">el plan del examen</a>`:`<a href="#plan/${esc(s.de)}">${md(planT(s.de))}</a>`}`:"agregado por vos";
    const rv=e?0:(m==="aconsejado"?x.z.repaso.aconsejado:x.z.repaso.minimo),rvAny=!e&&(x.z.repaso.minimo||x.z.repaso.aconsejado);
    const fin=!e&&y&&y.fin&&y.h>0,key="mp:"+s.uid,open=!!OPEN[key];
    const orden=entero?ps.map(o=>{const bb=mpLibro(o),c=bb&&DEST_FULL[bb]&&DEST_FULL[bb].contrato,eo=c&&c.en_orden;return eo&&eo.valor!==true&&eo.nota?`<div class="small mp-orden"><b>${mpT(DESTS.libros[bb].t)}, en orden:</b> no está pensado para leerse entero y de corrido. ${md(eo.nota)}</div>`:""}).join(""):"";
    rows.push(`<li class="mp-r${fin?" done":""}${e?" mp-e":""}" data-uid="${esc(s.uid)}" style="--rc:${mpCol(i)}"><span class="mp-n" aria-hidden="true">${fin?IC.ok:num}</span>
      <div class="mp-d">${title}${e?' <span class="ch">próximamente</span>':""}<div class="small mute">${src}${s.parada?' · <span class="mp-pchip">parada</span>':""}</div>${orden}</div>
      <div class="mp-c"><span class="mp-k">Agrega</span>${e?'<span class="mute">sin horas todavía</span>':x.z.minimo.horas||x.z.aconsejado.horas?dosCifras(x.z.minimo.horas,x.z.aconsejado.horas):'<span class="mute">nada nuevo: ya está en los pasos anteriores</span>'}</div>
      <div class="mp-c mp-rv"><span class="mp-k">Repaso, aparte</span>${rvAny?mpRep(x.z.repaso.minimo,x.z.repaso.aconsejado):'<span class="mute">—</span>'}</div>
      <div class="mp-c"><span class="mp-k">Hecho</span>${e?'<span class="mute">—</span>':fin?'<span class="st ok">hecho</span>':y.h?`<span class="bar mp-bar"><i style="width:${y.pct}%"></i></span> ${y.pct} %`:'<span class="mute">—</span>'}</div>
      <div class="mp-a"><button type="button" class="tab" data-mp-paso="up:${esc(s.uid)}"${i&&!ro?"":" disabled"} aria-label="Subir: ${esc(mpTP(s.t))}">↑</button><button type="button" class="tab" data-mp-paso="down:${esc(s.uid)}"${i<n-1&&!ro?"":" disabled"} aria-label="Bajar: ${esc(mpTP(s.t))}">↓</button><button type="button" class="tab" data-mp-paso="sacar:${esc(s.uid)}"${dis} aria-label="Sacar del plan: ${esc(mpTP(s.t))}">Sacar</button></div>
      <details class="more mp-mas" data-key="${esc(key)}"${open?" open":""}><summary>Cambiar este paso${rv||x.propio[m].size?", ver su repaso":""} y sus piezas</summary><div${open?"":` data-lazy="${esc(key)}"`}>${open?pasoMasHTML(plan,K,i,H):""}</div></details></li>`);
    LAZY.set(key,()=>pasoMasHTML(plan,K,i,H));
    if(s.parada&&i<n-1)rows.push(`<li class="mp-stop"><span>Parada</span> hasta acá, ${dosCifras(acc.minimo,acc.aconsejado)}</li>`)});
  return `<section class="pl-sec"><h3 class="pl-h3">Los pasos, en orden</h3>
    <div class="mp-h" aria-hidden="true"><span></span><span>Destino y parada</span><span>Agrega</span><span>Repaso, aparte</span><span>Hecho</span><span></span></div>
    <ol class="mp-l">${rows.join("")}</ol>
    <p class="small ptot"><b>En total:</b> ${dosCifras(K.minimo,K.aconsejado)}${K.repaso.minimo||K.repaso.aconsejado?`; aparte, el repaso: ${mpRep(K.repaso.minimo,K.repaso.aconsejado)}, que no suma`:""}${K.vueltasH.minimo||K.vueltasH.aconsejado?`; y las primeras vueltas, aparte: ${dosCifras(K.vueltasH.minimo,K.vueltasH.aconsejado)}`:""}.</p>
    <p class="small mute" style="max-width:72ch">Cada paso cuenta lo que agrega después de los anteriores. Cambiar el orden puede cambiar cuánto agrega cada uno; el total cambia solo si un paso deja de pedir lo que otro trae. Los pasos de la etapa E se muestran con su nombre y todavía no suman horas.</p></section>`}
// Inside a step: its stop, its options or parts with what each adds, in parallel with the next, a stop after it, a first
// pass before it, moving it, and its pieces and its review (each can be marked).
function pasoMasHTML(plan,K,i,H){const x=K.pasos[i],s=x.s,ro=mpRO(),dis=ro?" disabled":"",m=plan.costo,out=[],uid=esc(s.uid);
  const paradaSel=(o,j)=>{const b=mpLibro(o);if(!b)return"";const ps=(DESTS.libros[b]||{}).paradas||[];if(!ps.length)return"";
    return `<label class="mp-f">Parada de ${mpT(DESTS.libros[b].t)}: <select data-mp-parada="${uid}|${j}"${dis}>${ps.map(p=>`<option value="${esc(p.hasta)}"${o.hasta===p.hasta?" selected":""}>${esc(p.t)} (${esc(plainT(dosCifras(p.minimo,p.aconsejado)))} desde cero)</option>`).join("")}<option value=""${o.hasta?"":" selected"}>El libro entero</option></select></label>`};
  const fig=o=>{if(o.etapa_e||!o.R)return '<span class="ch">próximamente</span>';const z=pasoDe(o.R,o.prefer||[],x.Ub,x.UAb);return esc(dosCifras(z.minimo.horas,z.aconsejado.horas))};
  if(s.tipo==="d")out.push(paradaSel(s,-1));
  if(s.tipo==="uno_de")out.push(`<fieldset class="mp-uno"><legend>Uno de estos caminos (cada uno, con lo que agrega en este lugar del plan)</legend>${s.opciones.map((o,j)=>`<label class="chk"><input type="radio" name="mpu-${uid}" data-mp-elegir="${uid}" value="${j}"${(s.elegido||0)===j?" checked":""}${dis}> <span>${mpT(o.t)} · <span class="mute">${fig(o)}</span></span></label>`).join("")}</fieldset><p class="small"><button type="button" class="goto" data-mp-paso="solo:${uid}"${dis}>Dejar solo la opción elegida</button></p>`);
  if(s.tipo==="en_paralelo")out.push(`<div class="mp-partes"><p class="small" style="margin:0 0 4px">Las partes, cada una sola en este lugar del plan (juntas suman menos, porque comparten lo que piden antes):</p><ul class="tl small">${s.partes.map((o,j)=>`<li>${mpLink(o)} · <span class="mute">${fig(o)}</span>${paradaSel(o,j)?`<div>${paradaSel(o,j)}</div>`:""}</li>`).join("")}</ul><p class="small"><button type="button" class="goto" data-mp-paso="separar:${uid}"${dis}>Separar en pasos seguidos</button> <span class="mute">· el total no cambia; cambia qué tenés hecho en cada parada</span></p></div>`);
  const acts=[];
  if(i<plan.pasos.length-1)acts.push(`<button type="button" class="goto" data-mp-paso="unir:${uid}"${dis}>Leer en paralelo con el siguiente</button>`);
  out.push(`<div class="mp-fila">${acts.join(" · ")}${acts.length?" · ":""}<label class="chk"><input type="checkbox" data-mp-stop="${uid}"${s.parada?" checked":""}${dis}> <span>Parada después de este paso</span></label></div>`);
  out.push(`<label class="mp-f">Mover después de: <select data-mp-mover="${uid}"${dis}><option value="-">—</option><option value="">Al principio</option>${plan.pasos.map((p,j)=>j===i||j===i-1?"":`<option value="${esc(p.uid)}">${j+1}. ${esc(plainT(mpPartes(p)[0]?mpPartes(p)[0].t||p.t:p.t))}</option>`).join("")}</select></label>`);
  const vs=mpVueltasPara(plan,K,i);
  if(vs.length)out.push(`<div class="mp-vs"><p class="small" style="margin:6px 0 2px"><b>Primeras vueltas que se pueden leer antes:</b> suman horas aparte y no cumplen requisitos.</p><ul class="tl small">${vs.map((v,j)=>{const z=pasoDe(v.piezas,[],x.Ub,x.UAb);return `<li>${mpT(v.t)} · <span class="mute">${esc(dosCifras(z.minimo.horas,z.aconsejado.horas))}</span> <button type="button" class="goto" data-mp-vuelta="add:${uid}:${j}"${dis}>Agregar antes de este paso</button></li>`}).join("")}</ul></div>`);
  if(!x.z.e){const S=[...x.z.nuevos[m]],rv=[...(m==="aconsejado"?x.z.ra:x.z.rm)],own=x.propio[m],lista=ordenPiezas(new Set(S),mpPartes(s).flatMap(o=>o&&o.R||[]));
    const card=k=>pieceCard(k,{pre:`mpp:${s.uid}:`,cov:H.cov,cb:true});
    out.push(`<details class="more" data-key="mpz:${uid}"${OPEN["mpz:"+s.uid]?" open":""}><summary>Las piezas que agrega: ${S.length}</summary><div class="units">${lista.map(card).join("")}</div></details>`);
    if(rv.length)out.push(`<details class="more" data-key="mpr:${uid}"${OPEN["mpr:"+s.uid]?" open":""}><summary>Su repaso: ${rv.length} ${rv.length===1?"pieza":"piezas"}, que no suman</summary><p class="small mute">Lo que conviene repasar antes, porque ya lo cubre otra forma de su materia. Se puede marcar como hecho; no cambia el total.</p><div class="units">${ordenPiezas(new Set(rv),[]).map(k=>{const w=own.has(k)&&mpVistoEn(K,i,k);return `${own.has(k)?`<p class="small mp-visto">Esto ya lo viste${w?` en «${mpT(mpPartes(w)[0]?mpPartes(w)[0].t:w.t)}»`:" en otro libro del plan"}; podés leerlo rápido o ir directo a sus ejercicios.</p>`:""}${card(k)}`}).join("")}</div></details>`)}
  return out.join("")}

// The turns: the plan in blocks, cut at its stops.
function turnosHTML(plan,K,T,target,H){const hs=+(perfil().horas||10),B=T.bloques;if(!B.length)return"";
  const done=k=>H.have.has(k),bDone=b=>b.piezas.every(p=>done(p.k)),cur=B.findIndex(b=>!bDone(b)),idx=new Map(K.pasos.map((x,i)=>[x.s.uid,i]));
  const col=b=>b.item.tipo==="vuelta"?"var(--mute)":mpCol(idx.get(b.item.x.s.uid)||0);
  const totH=T.horas||1,yH=hs*52,nY=Math.ceil(totH/yH);
  const lab=b=>`${b.item.tipo==="vuelta"?"Primera vuelta: ":""}${mpTP(b.t)}`;
  const strip=`<div class="tl-strip" role="img" aria-label="${esc(`El recorrido: ${B.length} bloques, unas ${nf(Math.round(totH))} h${cur>=0?`; estás en el bloque ${cur+1}`:""}`)}">${B.map((b,i)=>`<a href="#mi-plan" data-mp-blk="${i}" class="tl-seg${bDone(b)?" ok":""}${i===cur?" now":""}" style="flex-grow:${Math.max(1,Math.round(b.h))};--rc:${col(b)}" title="${esc(`Bloque ${i+1}: ${lab(b)}, unas ${nf(Math.round(b.h))} h`)}" tabindex="-1"></a>`).join("")}</div>
    <div class="tl-years" aria-hidden="true">${Array.from({length:nY},(_,k)=>`<span style="left:${(100*k*yH/totH).toFixed(2)}%;width:${(100*Math.min(yH,totH-k*yH)/totH).toFixed(2)}%">${nY>12&&k%2?"":`año ${k+1}`}</span>`).join("")}</div>`;
  const curB=B[cur];
  const all=!!OPEN.mpBlkAll,lo=Math.max(0,cur-1),hi=all?B.length:Math.min(B.length,Math.max(0,cur)+6);
  const blk=(b,i)=>{const fin=bDone(b),open=OPEN["mpb:"+i]??(i===cur),prev=B[i-1],segHead=!prev||prev.seg!==b.seg?(sg=>sg&&sg.hasta?`<h4 class="list-sep">Hasta la parada: ${mpT(mpPartes(sg.hasta)[0]?mpPartes(sg.hasta)[0].t:sg.hasta.t)}</h4>`:"")(T.segmentos[b.seg]):"";
    return `${segHead}<details class="unit${fin?" done":""}${i===cur?" now":""}" data-key="mpb:${i}"${open?" open":""} style="--rc:${col(b)}"><summary><span class="sn${fin?" ok":""}${i===cur?" now":""}">${fin?IC.ok:i+1}</span><span class="ut"><b><i class="tl-dot"></i>${mpT(b.t)}</b>${b.item.tipo==="vuelta"?' <span class="tag">primera vuelta</span>':""}<span class="tm2">${b.piezas.length} ${b.piezas.length===1?"pieza":"piezas"}${b.piezas.some(p=>p.repaso)?`, ${b.piezas.filter(p=>p.repaso).length} de repaso`:""}</span>${i===cur?'<span class="chs"><span class="st nowst">estás acá</span></span>':""}</span><span class="upg">${nf(Math.round(b.h))} h</span></summary><div class="ub"><ul class="tl small" style="margin:0">${b.piezas.map(p=>`<li>${done(p.k)?"✓ ":""}${pieceA(p.k,null)} <span class="mute">${p.repaso?"repaso, no suma":`${nf(Math.round(p.h))} h`}</span></li>`).join("")}</ul></div></details>`};
  return `<section class="pl-sec"><h3 class="pl-h3">El recorrido, por bloques</h3>
    <p class="small mute" style="margin:0 0 12px;max-width:72ch">${plan.modo==="turnos"?"Entre parada y parada los pasos se turnan":"Los pasos van uno por vez, y las partes en paralelo se turnan,"} en bloques de unas ${nf(target)} h, unos tres meses a ${hs} h por semana. Un bloque termina antes si llega al final de su paso o a una parada de su libro, y cada parada del plan se termina antes de seguir. Cada barra es un bloque; tocala para verlo.</p>
    ${strip}
    ${curB?`<p class="small tl-now"><b>Ahora:</b> <a href="#mi-plan" data-mp-blk="${cur}">bloque ${cur+1} de ${B.length}</a>, ${mpT(curB.t)}, unas ${nf(Math.round(curB.h))} h.</p>`:`<p class="small tl-now"><b>Terminaste todos los bloques.</b></p>`}
    <div class="units">${B.map((b,i)=>i>=lo&&i<hi?blk(b,i):"").join("")}</div>
    ${B.length>hi-lo||all?`<p class="small" style="margin:10px 0 0"><button class="goto" type="button" data-mp-blkall>${all?"Ver solo los bloques cercanos":`Ver los ${B.length} bloques`}</button>${all?"":` <span class="mute">· se muestran ${hi-lo}, alrededor de donde estás</span>`}</p>`:""}</section>`}

// «Del plan a cada libro»: what each book not in the plan would add after it (the books load when it opens).
function agregarHTML(plan){const key="mp-cada",open=!!OPEN[key];
  return `<section class="pl-sec"><h3 class="pl-h3">Agregar destinos</h3><p class="small" style="max-width:72ch">Desde <a href="#destinos">Destinos</a> («+ a mi plan», con la parada que elijas), desde una <a href="#materias">materia</a>, desde un bloque del <a href="#examen">examen</a> o copiando un <a href="#planes">plan sugerido</a>.</p>
    <details class="more" data-key="${key}"${open?" open":""}><summary>Del plan a cada libro: cuánto agregaría cada uno después de tu plan</summary><div data-mp-cada>${open?cadaHTML(plan):""}</div></details></section>`}
function cadaHTML(plan){const bs=Object.keys(DESTS.libros).filter(b=>!mpTiene(plan,b));const falta=bs.filter(b=>!DEST_FULL[b]);
  if(falta.length){Promise.all(falta.map(loadDest)).then(()=>{if(onScreen("mi-plan")){const box=$("#planView [data-mp-cada]");if(box&&OPEN["mp-cada"])box.innerHTML=cadaHTML(mpPlan()||plan)}},()=>netFail("No se pudieron cargar los libros.",()=>{const box=$("#planView [data-mp-cada]");if(box)box.innerHTML=cadaHTML(plan)}));return '<p class="small mute">Cargando los libros…</p>'}
  const C=mpCuenta(plan);if(!C.cada){C.cada=bs.map(b=>{const z=pasoDe(DEST_FULL[b].piezas,[],C.K.U,C.K.UA);return{b,mn:z.minimo.horas,ac:z.aconsejado.horas,dz:DESTS.libros[b].minimo.horas}}).sort((a,b)=>a.mn-b.mn||a.ac-b.ac)}
  const ro=mpRO(),dis=ro?" disabled":"";
  return `<p class="small mute" style="max-width:72ch">Cada libro entero, después de todo lo que tiene tu plan, de lo que menos agrega a lo que más. Los que ya están en tu plan no aparecen.</p><div class="reft mp-cada"><table><thead><tr><th scope="col">Libro</th><th scope="col">Agregaría</th><th scope="col">Desde cero</th><th scope="col"><span class="sr">Agregar</span></th></tr></thead><tbody>${C.cada.map(r=>`<tr><th scope="row"><a href="#destino/${esc(r.b)}">${md(DESTS.libros[r.b].t)}</a></th><td data-l="Agregaría">${esc(dosCifras(r.mn,r.ac))}</td><td data-l="Desde cero">unas ${nf(r.dz)} h</td><td class="mp-acc"><button type="button" class="goto" data-mp-add="libro:${esc(r.b)}"${dis}>+ a mi plan</button></td></tr>`).join("")}</tbody></table></div>`}
document.addEventListener("toggle",e=>{const d=e.target;if(!(d&&d.open&&d.matches&&d.matches('details[data-key="mp-cada"]')))return;const box=d.querySelector("[data-mp-cada]"),p=mpPlan();if(box&&p&&!box.innerHTML.trim())box.innerHTML=cadaHTML(p)},true);

// «Tu perfil»: where it is saved, export and import (all the saved plans and the progress).
function perfilHTML(P){const on=progOnNow(),ro=mpRO();
  const imp=PENDING_IMPORT?(()=>{const n=Object.keys(PENDING_IMPORT.marcas).length,ps=mpNorm(PENDING_IMPORT.perfil&&PENDING_IMPORT.perfil.planes).guardados;
    return `<div class="mp-conf" role="alert"><p><b>El archivo tiene ${nf(n)} ${n===1?"marca":"marcas"} y ${ps.length?`${ps.length===1?"un plan guardado":`${ps.length} planes guardados`} (${esc(listY(ps.map(p=>`«${p.nombre}»`)))})`:"ningún plan"}.</b> «Reemplazar todo» cambia tu progreso y tus planes por los del archivo.${ps.length?" «Sumar solo sus planes» agrega sus planes a los tuyos y no toca tu progreso.":""}</p><button type="button" class="tab" data-import-ok>Reemplazar todo</button> ${ps.length?`<button type="button" class="tab" data-import-planes>Sumar solo sus planes</button> `:""}<button type="button" class="tab" data-import-cancel>Cancelar</button></div>`})()
    :`<p class="small"><button type="button" class="goto" data-export>Exportar el perfil</button> · <label class="goto">Importar un archivo<input type="file" class="sr" accept="application/json,.json" data-import></label></p>`;
  return `<section class="pl-sec"><h3 class="pl-h3">Tu perfil</h3><p class="small" style="max-width:72ch">${on?(PROG.mode==="local"?"Tus planes y tu progreso se guardan en este navegador.":"Tus planes y tu progreso se guardan en esta página, con tu cuenta; cada persona ve solo los suyos."):"Todavía no se puede guardar."} El archivo exportado lleva todos tus planes guardados (${P.guardados.length}) y todo lo que marcaste; sirve para pasarlo a otro navegador o para guardarlo aparte.${PROG.note?` <b>${esc(PROG.note)}</b>`:""}</p>${on&&!ro?imp:""}</section>`}

// ---------- the actions ----------

// After a redraw the focus goes back to the control that was used (or the nearest one that is still there).
const mpFoco=(...sels)=>{for(const s of sels){const el=s&&viewRoot().querySelector(s);if(el){el.focus({preventScroll:true});return}}};
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-mp]");if(!b)return;const a=b.dataset.mp,P=mpPlanes(),p=mpActivo(P);if(mpRO())return;
  if(a==="crear"){MP_UI={};mpGuardar(mpCrear(P,"Mi plan"),"Plan nuevo, vacío.");mpFoco("[data-mp-activo]");return}
  if(a==="renombrar"){MP_UI={renombrar:true};renderPlan();mpFoco('[data-mp-form] input');return}
  if(a==="duplicar"&&p){MP_UI={};mpGuardar(mpDuplicar(P,p.id),`Duplicado: «${p.nombre}».`);mpFoco("[data-mp-activo]");return}
  if(a==="borrar"&&p){MP_UI={borrar:true};renderPlan();mpFoco('[data-mp="borrar-si"]');return}
  if(a==="borrar-si"&&p){MP_UI={};mpGuardar(mpBorrar(P,p.id),`Borrado: «${p.nombre}».`);mpFoco("[data-mp-activo]",'[data-mp="crear"]');return}
  if(a==="cancelar"){const was=MP_UI.renombrar?"renombrar":"borrar";MP_UI={};renderPlan();mpFoco(`[data-mp="${was}"]`)}});
document.addEventListener("submit",e=>{const f=e.target.closest&&e.target.closest("[data-mp-form]");if(!f)return;e.preventDefault();const P=mpPlanes(),p=mpActivo(P),n=(f.querySelector("input")||{}).value||"";if(!p||!n.trim())return;
  MP_UI={};mpGuardar(mpRenombrar(P,p.id,n),`Ahora se llama «${n.trim()}».`);mpFoco('[data-mp="renombrar"]')});
document.addEventListener("change",e=>{const t=e.target;if(!t.closest)return;
  if(t.matches("select[data-mp-activo]")){MP_UI={};const P=mpPlanes();mpGuardar(mpActivar(P,t.value),`Elegido: «${(P.guardados.find(p=>p.id===t.value)||{}).nombre}».`);mpFoco("[data-mp-activo]");return}
  if(t.matches("input[data-mp-elegir]")){const u=t.dataset.mpElegir;mpEditar(p=>mpElegir(p,u,+t.value),"Cambió el camino de ese paso; los siguientes se recalculan.");OPEN["mp:"+u]=true;renderPlan();mpFoco(`input[data-mp-elegir="${CSS.escape(u)}"][value="${t.value}"]`);return}
  if(t.matches("input[data-mp-stop]")){const u=t.dataset.mpStop;mpEditar(p=>mpParadaSwitch(p,u),t.checked?"Parada agregada.":"Parada sacada.");mpFoco(`input[data-mp-stop="${CSS.escape(u)}"]`);return}
  if(t.matches("select[data-mp-mover]")){const u=t.dataset.mpMover,v=t.value;if(v==="-")return;mpEditar(p=>mpMoverA(p,u,v||null),"Paso movido.");OPEN["mp:"+u]=true;renderPlan();mpFoco(`select[data-mp-mover="${CSS.escape(u)}"]`);return}
  if(t.matches("select[data-mp-parada]")){const [u,j]=t.dataset.mpParada.split("|"),p=mpPlan(),s=p&&p.pasos.find(x=>x.uid===u),o=s&&(+j<0?s:(s.partes||[])[+j]),b=mpLibro(o);if(!b)return;
    loadDest(b).then(x=>{mpEditar(q=>mpCambiarParada(q,u,+j,t.value||null,x.piezas),`Parada de ${plainT(DESTS.libros[b].t)}: ${t.value?lowF(((DESTS.libros[b].paradas||[]).find(y=>y.hasta===t.value)||{}).t||""):"el libro entero"}.`);OPEN["mp:"+u]=true;renderPlan();mpFoco(`select[data-mp-parada="${CSS.escape(t.dataset.mpParada)}"]`)},()=>netFail("No se pudo cargar el libro.",null))}});
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-mp-cfg]");if(!b)return;const [k,v]=b.dataset.mpCfg.split("=");mpEditar(p=>mpConfig(p,k,v));mpFoco(`[data-mp-cfg="${CSS.escape(b.dataset.mpCfg)}"]`)});
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-mp-paso]");if(!b)return;const [a,u]=b.dataset.mpPaso.split(":"),p=mpPlan();if(!p)return;const i=p.pasos.findIndex(s=>s.uid===u);
  if(a==="up"||a==="down"){mpEditar(q=>mpMover(q,u,a==="up"?-1:1),`Paso ${a==="up"?"subido":"bajado"} al lugar ${i+(a==="up"?0:2)}.`);mpFoco(`[data-mp-paso="${a}:${CSS.escape(u)}"]:not([disabled])`,`[data-mp-paso="${a==="up"?"down":"up"}:${CSS.escape(u)}"]`);return}
  if(a==="sacar"){const nx=(p.pasos[i+1]||p.pasos[i-1]||{}).uid;mpEditar(q=>mpSacar(q,u),"Paso sacado del plan.");mpFoco(nx?`[data-mp-paso="sacar:${CSS.escape(nx)}"]`:null,'[data-mp="renombrar"]');return}
  if(a==="unir"){mpEditar(q=>mpUnir(q,u),"Juntado en paralelo con el siguiente.");OPEN["mp:"+u]=true;renderPlan();mpFoco(`[data-mp-paso="separar:${CSS.escape(u)}"]`);return}
  if(a==="separar"){mpEditar(q=>mpSeparar(q,u),"Separado en pasos seguidos.");mpFoco(`[data-mp-paso="sacar:${CSS.escape(u)}"]`);return}
  if(a==="solo"){mpEditar(q=>mpSoloOpcion(q,u),"Quedó solo la opción elegida.");mpFoco(`[data-mp-paso="sacar:${CSS.escape(u)}"]`)}});
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-mp-vuelta]");if(!b)return;const [a,u,j]=b.dataset.mpVuelta.split(":"),p=mpPlan();if(!p)return;
  if(a==="sacar"){mpEditar(q=>mpSacarVuelta(q,u),"Primera vuelta sacada.");return}
  const i=p.pasos.findIndex(s=>s.uid===u),v=mpVueltasPara(p,mpCuenta(p).K,i)[+j];if(v){mpEditar(q=>mpAgregarVuelta(q,v,u),"Primera vuelta agregada, aparte.");mpFoco(`[data-mp-vuelta^="sacar:"]`)}});
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-mp-cambios]");if(!b)return;const [a,id]=b.dataset.mpCambios.split(":"),now=mpFuente(id);if(!now)return;
  mpEditar(q=>a==="aplicar"?mpAplicar(q,id,now):mpIgnorar(q,id,now),a==="aplicar"?"Cambios aplicados.":"Tu plan queda como está.")});
document.addEventListener("click",e=>{const a=e.target.closest&&e.target.closest("a[data-mp-blk]");if(!a)return;e.preventDefault();OPEN["mpb:"+a.dataset.mpBlk]=true;renderPlan();const d=document.querySelector(`#planView details[data-key="mpb:${a.dataset.mpBlk}"]`);if(d){d.scrollIntoView({block:"center"});const s=d.querySelector("summary");if(s)s.focus({preventScroll:true})}});
document.addEventListener("click",e=>{if(!(e.target.closest&&e.target.closest("[data-mp-blkall]")))return;OPEN.mpBlkAll=!OPEN.mpBlkAll;renderPlan();mpFoco("[data-mp-blkall]")});

// ---------- adding from other pages ----------

// The plan that gets what is added: the active one, or a new «Mi plan».
function mpConDestino(){let P=mpPlanes();if(!mpActivo(P))P=mpCrear(P,"Mi plan");return P}
// «+ a mi plan» on a book (with its stop), a materia, or an exam block (lo común or todo). `d` is «libro:<b>»,
// «materia:<id>» or «examen:<bloque>:comun|todo»; the book's stop comes from its select, if there is one.
function mpPasoPara(d,hasta){const [k,a,c]=d.split(":");
  if(k==="libro"){const x=DEST_FULL[a];if(!x)return null;return{de:null,id:null,tipo:"d",d:a,...(hasta?{hasta}:{}),t:mpTituloLibro(a,hasta||null),R:mpLibroR(x.piezas,null,hasta||null),prefer:[]}}
  if(k==="materia"){const m=MAT[a];return m?{de:null,id:null,tipo:"d",d:"materia:"+a,t:m.t,R:["m:"+a],prefer:[]}:null}
  if(k==="examen"){const b=((EXAMS&&EXAMS.bloques)||[]).find(x=>x.id===a);if(!b)return null;const rows=examenFilas({orden:[[a]]},EXAMS.bloques,examProgs(),examMarca,examFuera),r=rows[0];if(!r)return null;const bl=r.bloques[0];
    const R=c==="todo"?[...new Set([...bl.comun,...bl.algunos].map(m=>"m:"+m).concat(bl.fuera))]:bl.R;return{de:null,id:null,tipo:"d",d:"examen:"+a,hasta:c==="todo"?"todo":"comun",t:`${b.t}, ${c==="todo"?"todo":"lo común"}`,R,prefer:[]}}
  return null}
function mpAgregarDestino(d,hasta,btn){if(mpRO())return;const go=()=>{const s=mpPasoPara(d,hasta);if(!s)return;const P=mpConDestino(),p=mpActivo(P);
    mpGuardar(mpConPlan(P,mpAgregar(p,s)),`Agregado a «${p.nombre}»: ${mpTP(s.t)}.`);const sel=btn&&btn.dataset.mpAdd;if(sel)mpFoco(`[data-mp-add="${CSS.escape(sel)}"]`,'[data-mp-ver]')};
  const [k,a]=d.split(":");if(k==="libro"&&!DEST_FULL[a])loadDest(a).then(go,()=>netFail("No se pudo cargar el libro.",null));else go()}
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-mp-add]");if(!b)return;const d=b.dataset.mpAdd,[k,a]=d.split(":");
  const sel=k==="libro"?document.querySelector(`select[data-mp-hasta="${CSS.escape(a)}"]`):null;mpAgregarDestino(d,sel?sel.value:null,b)});
// What «+ a mi plan» shows on a destination's page: the stop to choose and the button, or that it is in the plan.
function mpAddHTML(d,label){const p=mpPlan(),[k,a]=d.split(":"),dd=k==="libro"?a:k==="materia"?"materia:"+a:"examen:"+a,ro=mpRO();
  const en=p&&mpTiene(p,dd)?` <span class="small mute">Ya está en <a href="#mi-plan" data-mp-ver>tu plan</a>${k==="examen"?"; podés sumarlo igual hasta otro punto":""}.</span>`:"";
  if(k==="libro"){const x=DESTS&&DESTS.libros[a];if(!x)return"";const ps=x.paradas||[];
    return `<div class="mp-add">${ps.length?`<label class="mp-f">Hasta <select data-mp-hasta="${esc(a)}"${ro?" disabled":""}>${ps.map(q=>`<option value="${esc(q.hasta)}">${esc(q.t)}</option>`).join("")}<option value="" selected>El libro entero</option></select></label> `:""}<button type="button" class="tab" data-mp-add="${esc(d)}"${ro?" disabled":""}>+ a mi plan</button>${en}</div>`}
  return `<div class="mp-add"><button type="button" class="tab" data-mp-add="${esc(d)}"${ro?" disabled":""}>${label||"+ a mi plan"}</button>${en}</div>`}

// «Copiar a Mi plan» on a suggested plan (and the exam's, with the programs you chose). With a plan that already has
// steps, it asks first: a new plan (the current one stays saved), at the end of the current one, or nothing.
function mpCopiaHTML(id){const p=mpPlan(),ro=mpRO(),c=MP_UI.copia&&MP_UI.copia.id===id?MP_UI.copia:null;
  if(c&&c.hecho)return `<div class="pcopiar mp-ok" role="status"><span class="small">${esc(c.hecho)} <a href="#mi-plan" data-mp-ver>Ver Mi plan</a></span></div>`;
  if(c&&p&&p.pasos.length)return `<div class="pcopiar mp-conf" role="alert"><p class="small"><b>Tu plan «${esc(p.nombre)}» ya tiene ${p.pasos.length} ${p.pasos.length===1?"paso":"pasos"}.</b> ¿Qué hago con este?</p><button type="button" class="tab" data-mp-copia="nuevo:${esc(id)}">Copiarlo como plan nuevo</button> <button type="button" class="tab" data-mp-copia="agregar:${esc(id)}">Agregarlo al final del actual</button> <button type="button" class="tab" data-mp-copia="cancelar:${esc(id)}">Cancelar</button><p class="small mute">Como plan nuevo, «${esc(p.nombre)}» queda guardado y lo podés volver a elegir. Al final, los pasos que ya tenés no se repiten.</p></div>`;
  return `<div class="pcopiar"><button type="button" class="tab" data-copiar-plan="${esc(id)}"${ro?" disabled":""}>Copiar a Mi plan</button> <span class="small mute">Trae su cadena entera, con lo que extiende; en Mi plan lo cambiás paso por paso, y si este plan cambia, te avisa.</span></div>`}
function mpCopiarPlan(id,modo){if(mpRO())return;const x=PLAN_FULL[id];
  if(!x||(id==="examen"&&!FICHAS)){const retry=()=>mpCopiarPlan(id,modo);Promise.all([loadPlanFull(id),...(id==="examen"?[loadFichas()]:[])]).then(retry,()=>netFail("No se pudo cargar el plan para copiarlo.",retry));return}
  const done=()=>{let P=mpPlanes();const pasos=id==="examen"?mpDeExamen(examRows()):mpPasosDe(id,PLAN_FULL);if(!pasos)return;
    if(modo==="nuevo"||!mpActivo(P))P=mpCrear(P,modo==="nuevo"?mpTP(x.t):"Mi plan");const p=mpActivo(P),q=mpCopiar(p,id,pasos,id==="examen"?new Set():mpParadasDe(id,PLAN_FULL),"agregar");
    const n=q.pasos.length-p.pasos.length;MP_UI={copia:{id,hecho:`Copiado a «${p.nombre}»: ${n} ${n===1?"paso":"pasos"}${pasos.length>n?` (${pasos.length-n} ya estaban o no agregaban nada)`:""}.`}};mpGuardar(mpConPlan(P,q),MP_UI.copia.hecho);mpFoco("[data-mp-ver]")};
  if(id==="examen"){done();return}
  Promise.all(mpDuenos(x).map(loadPlanFull)).then(done,()=>netFail("No se pudo cargar el plan para copiarlo.",()=>mpCopiarPlan(id,modo)))}
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-copiar-plan]");if(!b)return;const id=b.dataset.copiarPlan,p=mpPlan();
  if(p&&p.pasos.length){MP_UI={copia:{id}};redrawProgress();mpFoco(`[data-mp-copia="nuevo:${CSS.escape(id)}"]`);return}mpCopiarPlan(id,"agregar")});
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-mp-copia]");if(!b)return;const [a,id]=b.dataset.mpCopia.split(":");
  if(a==="cancelar"){MP_UI={};redrawProgress();mpFoco(`[data-copiar-plan="${CSS.escape(id)}"]`);return}mpCopiarPlan(id,a)});

// «Seguí donde quedaste», on the home page: the active plan's first piece not done, in the order of its blocks, with
// the plan's progress. Null without a plan with steps.
function mpSeguir(){const p=mpPlan();if(!p||!p.pasos.length||!PLANS||!DESTS)return null;const {K,T}=mpCuenta(p),H=mpHechos(),Y=mpHecho(K,p.costo,H.leido);
  const bi=T.bloques.findIndex(b=>b.piezas.some(x=>!x.repaso&&!H.have.has(x.k)));const b=T.bloques[bi];const k=b&&b.piezas.find(x=>!x.repaso&&!H.have.has(x.k));
  return{plan:p,Y,K,bloque:b,bi,n:T.bloques.length,k:k&&k.k,empezado:Y.hecho>0}}
// For the catalog of materias: which ones the active plan reads whole (`plan`) or in part (`some`), in its cost.
function mpMaterias(){const p=mpPlan();if(!p||!p.pasos.length||!PLANS||!DESTS)return{};const {K}=mpCuenta(p),U=p.costo==="aconsejado"?K.UA:K.U,out={};
  for(const m of MATS){const c=m.camino||[];if(!c.length)continue;const n=c.filter(k=>U.has(k)).length;if(n)out[m.id]={plan:n===c.length,some:n<c.length}}return out}
