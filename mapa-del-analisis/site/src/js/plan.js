// La vista de «Mi plan» (#plan, renderPlan): las rutas elegidas, el total, los bloques, el núcleo de la base, el ritmo
// real y lo marcado últimamente. Las cuentas están en plan-calculo.js.

const planBtn=id=>planIds().includes(id)?`<a href="#plan">en tu plan</a>`:`<button class="goto" type="button" data-plan="add:${esc(id)}">agregar a mi plan</button>`;
// A step of a block as a link to where it is read, with its name.
const stepLink=(x,b)=>{const k=x.keys[0],g=pieceGo(k,b&&b.q&&b.q.next?b.q:null);const label=x.kind==="u"?(x.u.n&&x.q&&b.q&&x.q.id===b.q.id?`Unidad ${esc(x.u.n)}: ${md(x.u.t)}`:md(x.u.t)):`${esc(bookShort(x.r))} ${esc(x.r.num)}${b.q&&x.q&&x.q.id!==b.q.id?` <span class="mute">(${esc(tagOf(x.q.id))})</span>`:""}`;
  return g.goto?`<button class="goto" type="button" data-goto="${esc(g.goto)}">${label}</button>`:`<a href="${esc(g.href)}">${label}</a>`};
// The base and «Mi plan»: for each materia, whether the routes of the plan read it (all its path, or one of its
// alternatives), part of it or none of it, and what is still missing: not read by the plan, not done, in a materia the
// degree did not cover. For the materias of the core still missing, also what their pieces need first and the plan does
// not bring (`pre`, coreLeft), with its hours (`hp`): `h + hp` is what each one really adds.
function planBaseInfo(ignoreDone){if(!MATS.length||!PROGS.length)return null;const ids=planIds();if(!ids.length)return null;const C=planCalc(ids),cub=(PROG.data&&PROG.data.cubiertas)||{},cov=coverage(),inPlan=k=>C.U.has(k);
  const I=MATS.map(m=>{const it=m.camino||[],plan=it.every(inPlan)||(m.alternativas||[]).some(a=>a.piezas.length&&a.piezas.every(inPlan));
    const left=plan||(!needProofs()&&m.id==="demostraciones")?[]:it.filter(k=>!inPlan(k)&&(ignoreDone||!baseDoneK(k,cov)));return{m,plan,some:!plan&&it.some(inPlan),career:!!cub[m.id],left,h:left.reduce((a,k)=>a+pieceHours(k),0),pre:[],hp:0}});
  const out=I.filter(x=>x.m.nivel==="calificacion"&&!x.plan&&!x.career&&x.left.length),cubK=new Set(I.filter(x=>x.career).flatMap(x=>x.m.camino||[]));
  const there=k=>inPlan(k)||cubK.has(k)||(!ignoreDone&&baseDoneK(k,cov)),seed=[...C.U,...(ignoreDone?[]:Object.keys(PROG.done))];
  coreLeft(out.map(x=>x.m),there,seed,new Set(ids.flatMap(id=>[...(OWN.get(id)||[])]))).forEach((r,i)=>Object.assign(out[i],{h:r.h,pre:r.pre,hp:r.hp}));
  return I}
// What is missing of a materia: each reading by name, and the tramos of a goal together («Lee, 1–3, 4–6 y 7–8»).
const baseLeftHTML=left=>{const out=[],T=new Map();
  for(const k of left){if(isL(k))out.push(pieceA(k,null,md(pieceShort(k))));else{const x=tramoOf(k);if(x)(T.get(x.p.id)||T.set(x.p.id,[]).get(x.p.id)).push(x.r)}}
  for(const [pid,rs] of T)out.push(`<a href="#ruta/${esc(pid)}/${esc(rs[0].id)}">${esc(refsText(rs.map(r=>({p:pid,meta:r.num})),null))}</a>`);
  return listY(out)};
// What the plan lacks of the core of the base, as steps for the blocks, in the order of the suggested way chosen in the
// base. Built without looking at the progress, like the blocks; materias the degree covered stay out.
function baseSteps(){const I=planBaseInfo(true);if(!I)return[];const out=[],fuera=new Set(perfil().baseFuera||[]);
  for(const x of I)if(x.m.nivel==="calificacion"&&!x.plan&&!x.career&&!fuera.has(x.m.id))for(const k of x.left){const st=stepOf(k,{mat:x.m.t,base:true});if(st)out.push(st)}
  const rec=((BASE&&BASE.recorridos)||[]).find(r=>r.id===baseRecId()),ix=rec?new Map(rec.pasos.map((k,i)=>[k,i])):null,at=st=>ix.has(st.keys[0])?ix.get(st.keys[0]):1e9;
  if(ix)out.sort((a,b)=>at(a)-at(b));
  return out}
// A progress key as a link to its home: «Topología de ℝ» (a reading) or «Axler 1–5» (a goal tramo, with its route).
function keyLink(k){if(isL(k)){const l=lecOf(k);if(!l)return"";const g=pieceGo(k,null);return g.goto?`<button class="goto" type="button" data-goto="${esc(g.goto)}">${md(l.t)}</button>`:`<a href="${esc(g.href)}">${md(l.t)}</a>`}
  const x=tramoOf(k);if(!x)return"";return `<a href="#ruta/${esc(x.p.id)}/${esc(x.r.id)}">${esc(bookShort(x.r))} ${esc(x.r.num)}</a> <span class="mute">(${esc(tagOf(x.p.id))})</span>`}
// What you marked lately, with dates (one line per step and state), and all your notes: for «Mi plan».
function historyHTML(){const D=PROG.data||{},ev=[],lab={marcas:"hecho",practicada:"ejercicios hechos",comprobada:"control pasado"};
  for(const map of ["marcas","practicada","comprobada"])for(const [k,d] of Object.entries(D[map]||{})){if(!fechaTxt(d))continue;ev.push({k,d,map})}
  ev.sort((a,b)=>b.d.localeCompare(a.d));const last=ev.slice(0,8).map(e=>({...e,l:keyLink(e.k)})).filter(e=>e.l);
  const notes=Object.entries(D.notas||{}).filter(([,v])=>v&&v.trim()).map(([k,v])=>({l:keyLink(k),v})).filter(x=>x.l);
  return `${last.length?`<h4 class="list-sep">Lo último que marcaste</h4><ul class="tl small">${last.map(e=>`<li><span class="mute">${esc(fechaTxt(e.d))}</span> · ${e.l} · ${lab[e.map]}</li>`).join("")}</ul>`:""}${notes.length?`<details class="more" data-key="plan-notas"${OPEN["plan-notas"]?" open":""}><summary>Tus notas (${notes.length})</summary><ul class="tl small">${notes.map(x=>`<li>${x.l}<div class="mute" style="white-space:pre-wrap">${esc(x.v)}</div></li>`).join("")}</ul></details>`:""}`}
// Real pace, from the dates of the marks: estimated hours finished per week in the last 8 weeks, counted from the first
// day with marks in that window (what was marked that day was done before it). A day on which three steps or more were
// marked is catching up on what was already known and is left out, and so are the marks without a date (from the first
// version). It needs two weeks since that first day and at least one more day with marks.
function ritmoReal(){const m=(PROG.data&&PROG.data.marcas)||{},H={};
  for(const [id,l] of Object.entries(LEC))H["l:"+id]=l.horas||0;for(const [k,x] of TRAMO_OF)H[k]=x.r.horas||0;
  const day=d=>Math.round(new Date(d+"T12:00")/864e5),now=day(today()),days={};
  for(const [k,d] of Object.entries(m)){if(!(k in H)||!/^\d{4}-\d\d-\d\d$/.test(d||"")||now-day(d)>56)continue;(days[d]=days[d]||{})[k]=(days[d][k]||0)+H[k]}
  let skip=0;const ok=Object.entries(days).filter(([,x])=>Object.keys(x).length>=3?(skip++,false):true).map(([d,x])=>[day(d),Object.values(x).reduce((a,b)=>a+b,0)]).sort((a,b)=>a[0]-b[0]);
  if(ok.length<2||now-ok[0][0]<14)return{ok:false,skip};
  const weeks=(now-ok[0][0])/7;return{ok:true,h:ok.slice(1).reduce((a,x)=>a+x[1],0)/weeks,weeks,skip}}
const durTxt=w=>{const n=Math.max(1,Math.round(w));return w<10?`${n} semana${n===1?"":"s"}`:w<104?`${Math.round(w/4.35)} meses`:`${(w/52).toFixed(1).replace(".",",")} años`};
let PK_OPEN=null;  // is the routes panel of Mi plan open? (null: not decided yet; see renderPlan)
function renderPlan(){const el=$("#planView");if(!el)return;if(!PROGS.length||!MATS.length){el.innerHTML='<p class="mute">Cargando el plan…</p>';return}
  const ids=planIds(),pf=perfil(),hs=+(pf.horas||10),cov=coverage(),C=planCalc(ids,null,cov),ord=planOrder(ids),sorted=ord.join()===ids.join();
  // A step is done when it is marked or when the marks cover all its pages (read in another route).
  const covAll=x=>{const s=stepPages(x);if(!s.size)return false;for(const pg of s)if(!cov.has(pg))return false;return true},sd=x=>x.keys.every(k=>PROG.done[k])||covAll(x);
  // What the core of the base adds to the plan: the blocks with it minus the blocks without it, so that what its readings
  // need first (bridges from routes outside the plan) counts too. bTot is all of it; bLeft, what is not done yet.
  const seqM=pf.planModo==="secuencial",bOn=pf.planBase!=="no",target=Math.max(80,hs*12),B0=planBlocks(ids,target,[],undefined,seqM),B1=planBlocks(ids,target,baseSteps(),pf.basePos,seqM),B=bOn?B1:B0;
  const bsum=(BB,all)=>BB.reduce((a,b)=>a+b.steps.reduce((c,x)=>c+(all||!sd(x)?x.h:0),0),0),bTot=Math.max(0,bsum(B1,true)-bsum(B0,true)),bLeft=Math.max(0,bsum(B1,false)-bsum(B0,false)),bAdd=bOn?bLeft:0;
  const left=Math.max(0,C.tot.h-C.tot.dh)+bAdd,dur=durTxt(left/hs),R=ritmoReal(),rr=R.ok?Math.max(1,Math.round(R.h)):0;
  const ex="mira,topologia-algebraica,analisis-funcional,geometria-algebraica,aritmetica";
  // Colours by place in the plan, so that two routes of one area tell apart in the timeline; the core of the base and
  // bridges from routes outside the plan have their own.
  const PAL=["--pm","--pt","--pg","--pc","--pl","--pk","--pp","--pd"],rcol=id=>id==="__base"?"var(--h2)":ids.includes(id)?`var(${PAL[ids.indexOf(id)%PAL.length]})`:"var(--mute)";
  const cur=B.findIndex(b=>b.steps.some(x=>!sd(x)));
  // Choosing the routes is the main thing here: on wide screens a panel at the side, always in view; on narrow ones the
  // same list right after the plan. Each route not in the plan says how many hours it adds to it, without what is
  // already there; the ones in the plan show their place in it (they are taken out and reordered in the list).
  const gainOf=id=>Math.max(0,Math.round(planCalc([...ids,id],null,cov).tot.h-C.tot.h)),nAll=PROGS.filter(q=>q.next).length;
  // Once the routes are chosen the panel folds away to give the plan the width: at the side it leaves a narrow tab that
  // stays in view («Editar rutas del plan»), on a phone a bar after the list. The choice is remembered in this
  // browser; with nothing chosen yet it starts open.
  if(PK_OPEN===null){let v=null;try{v=localStorage.getItem("panel-rutas-v1")}catch(_){}PK_OPEN=v===null?!ids.length:v==="1"}
  const PEN='<svg viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M11.2 2.3l2.5 2.5-8 8H3.2v-2.5z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>';
  const pick=ctx=>`<div class="pk-top"><div><h3 class="pk-h">Rutas</h3><span class="small mute">${ids.length} de ${nAll} en tu plan</span></div><button type="button" class="tab pk-done" data-pk-toggle data-ctx="${ctx}" aria-expanded="true" title="Plegar el panel">Listo</button></div>
    <p class="small mute pk-lede">Tocá una para sumarla. Al lado, las horas que le agrega a tu plan, sin contar lo que ya tiene.</p>
    ${progsByArea().map(([a,ps])=>{const qs=ps.filter(q=>q.next);return qs.length?`<div class="pk-area"><div class="pk-ah"><i style="background:${ACOL[a]||"var(--mute)"}"></i>${esc(a)}</div><div class="pk-rs">${qs.map(q=>{const k=ids.indexOf(q.id);if(k>=0)return `<div class="pk-r on" style="--rc:${rcol(q.id)}"><span class="pk-n" aria-hidden="true">${k+1}</span><a class="pk-t" href="#ruta/${esc(q.id)}">${esc(q.tag)}</a><span class="pk-s">en tu plan</span></div>`;const g=gainOf(q.id);
      return `<button type="button" class="pk-r" data-plan="add:${esc(q.id)}" data-pk="${ctx}"><span class="pk-n" aria-hidden="true">+</span><span class="pk-t">${esc(q.tag)}${isDeep(q)?' <span class="tag">opcional</span>':""}<span class="sr">: sumar a tu plan</span></span><span class="pk-s">${g?`+${nf(g)} h`:"nada nuevo"}</span></button>`}).join("")}</div></div>`:""}).join("")}`;
  const closedSide=`<button type="button" class="pk-rail" data-pk-toggle data-ctx="side" aria-expanded="false" title="Abrir el panel para sumar rutas"><span class="pk-rail-i">${PEN}</span><span class="pk-rail-t">${ids.length?"Editar rutas del plan":"Elegir rutas"}</span></button>`;
  const closedInline=`<button type="button" class="pk-bar" data-pk-toggle data-ctx="inline" aria-expanded="false"><span class="pk-bar-i">${PEN}</span><span class="pk-bar-t"><b>${ids.length?"Editar las rutas de tu plan":"Elegir las rutas de tu plan"}</b><span>Sumá rutas y mirá cuántas horas agrega cada una</span></span><span class="pk-bar-c" aria-hidden="true">›</span></button>`;
  const side=`<aside class="pside pk pk-side${PK_OPEN?"":" is-closed"}" aria-label="Rutas de tu plan">${PK_OPEN?pick("side"):closedSide}</aside>`,inl=`<div class="pk pk-inline${PK_OPEN?"":" is-closed"}">${PK_OPEN?pick("inline"):closedInline}</div>`;
  const head=`<div class="rhero" style="--ac:var(--acc)"><div><div class="rh-area"><i></i>Largo plazo</div><h2>Mi plan</h2>
    <p class="lede" style="margin-top:4px">Una secuencia de rutas para varios años, no para hacer de una. Lo que varias rutas comparten se cuenta una sola vez, en la primera que lo pide, aunque lo lean lecturas o tramos distintos, así que el total es mucho menor que la suma de las rutas.</p></div></div>`;
  // The optional units of the plan's routes, and the guided first passes their units name in other routes
  // (`primera_vuelta`, right before the unit), to add one by one; unit 0 follows the question about proofs. Each says
  // how many hours it adds, with the optional units of its route it rests on and without what the plan already has.
  const opcs=[],seenL=new Set(),pushO=(q,u,antes)=>{if(!u||!u.opt||u.lectura==="lenguaje-y-demostracion"||seenL.has(u.lectura))return;seenL.add(u.lectura);opcs.push({q,u,antes})};
  for(const id of ids){const q=PROGS.find(x=>x.id===id);for(const st of q.route||[]){if(st.t!=="unit")continue;const u=q.units.find(x=>x.n===st.n),v=u&&u.primera_vuelta;
    if(v){const vk="l:"+v.lectura,w=(UNITS_OF.get(vk)||[]).find(x=>x.u.opt),l=lecOf(vk);if(w)pushO(w.p,w.u,{q,u});else if(l)pushO(null,{lectura:v.lectura,t:l.t,opt:true},{q,u})}pushO(q,u)}}
  const withPre=(q,u)=>[...new Set([...(pf.planOpc||[]),u.lectura])];  // planCalc adds what it rests on
  const nIn=opcs.filter(x=>optIn(x.u)).length;
  const opc=opcs.length?`<details class="more pl-opc" data-key="pl-opc"${OPEN["pl-opc"]?" open":""}><summary>Unidades opcionales de tus rutas${nIn?` (${nIn} en tu plan)`:""}</summary><p class="small mute" style="margin:4px 0 6px;max-width:72ch">No entran en las horas ni en el recorrido salvo que las sumes. Al lado, lo que le agregan a tu plan, sin contar lo que ya tiene.</p><ul class="tl small">${opcs.map(({q,u,antes})=>{const on=optIn(u),g=on?0:Math.max(0,Math.round(planCalc(ids,withPre(q,u),cov).tot.h-C.tot.h));
      return `<li><label class="chk"><input type="checkbox" data-opc="${esc(u.lectura)}"${on?" checked":""}${PROG.mode==="ro"?" disabled":""}> <span>${q?`<a href="#ruta/${esc(q.id)}/${esc(u.lectura)}">${esc(q.tag)}, unidad ${esc(u.n)}</a>: ${md(u.t)}`:pieceA("l:"+u.lectura,null,md(u.t))}${antes?`, antes de ${esc(antes.q.tag)}, unidad ${esc(antes.u.n)}`:""} <span class="mute">· ${on?"en tu plan":g?`+${nf(g)} h`:"nada nuevo"}</span></span></label></li>`}).join("")}</ul></details>`:"";
  if(!ids.length){const empty=`${head}<section class="pl-sec"><h3 class="pl-h3">Todavía no elegiste rutas</h3><ul class="pl-ways">
      <li><b>Que te sugiera algunas.</b> <a href="#empezar">Empezar</a> te hace unas preguntas y propone rutas, cada una con «agregar a mi plan».</li>
      <li><b>Partir de un ejemplo.</b> <button class="goto" type="button" data-plan="load:${ex}">Cargar un ejemplo</button>: Medida, Topología algebraica, Funcional, Geometría algebraica y Aritmética, de lo básico a la geometría algebraica y los números.</li>
      <li><b>Elegirlas vos.</b> En la lista de rutas, por área, o desde la cabecera de cada ruta («agregar a mi plan»).</li></ul>${inl}</section>`;el.innerHTML=`<div class="pgrid pl-grid${PK_OPEN?"":" pk-closed"}"><div class="pmain">${empty}</div>${side}</div>`;return}
  const [dN,...dU]=(left?dur:"").split(" "),pctDone=C.tot.h?Math.round(100*C.tot.dh/C.tot.h):0;
  const fig=(n,l,sub)=>`<div><div class="fig-num">${n}</div><span>${l}</span>${sub?`<small class="pl-sub">${sub}</small>`:""}</div>`;
  const stats=`<div class="figs pl-figs">${fig(nf(ids.length),ids.length===1?"ruta en tu plan":"rutas en tu plan")}${fig(nf(Math.round(C.tot.p)),"páginas, sin repetir lo compartido")}${fig(nf(Math.round(C.tot.h)),"horas de estudio, el mínimo",[C.tot.ha>C.tot.h+0.5?`aconsejado, unas ${nf(Math.round(C.tot.ha))} h`:"",planRepH(C)?`repaso aparte, unas ${nf(planRepH(C))} h, que no suman`:"",bOn&&bTot?`y unas ${nf(Math.round(bTot))} h más para completar el núcleo de la base, con lo que sus lecturas piden antes`:""].filter(Boolean).join("; "))}${left?fig(esc(dN),`${esc(dU.join(" "))} a ${hs} h por semana`,"lo que te queda"):fig("✓","está terminado")}</div>
    ${C.tot.dh?`<div class="pl-prog"><span class="bar"><i style="width:${pctDone}%"></i></span><span class="small">Llevás <b>${nf(Math.round(C.tot.dh))} h</b> de ${nf(Math.round(C.tot.h))} (${pctDone} %)</span></div>`:""}
    <div class="aq pl-hs"><span class="k">Horas por semana</span><div class="aopts">${[...new Set([5,10,15,20,30,hs])].sort((a,b)=>a-b).map(h=>`<button type="button" class="tab" data-pf="horas=${h}" aria-pressed="${hs===h}">${h} h</button>`).join("")}</div></div>
    <p class="small" style="margin:8px 0 0">${R.ok?`<b>Tu ritmo real:</b> unas ${rr} h por semana de lo estimado, según lo que marcaste en las últimas ${Math.round(R.weeks)} semanas${left?`; a ese ritmo te quedan unos ${durTxt(left/rr)}`:""}. Si estudiaste más horas que esas, los libros te llevan más de lo estimado. ${rr!==hs?`<button class="goto" type="button" data-pf="horas=${rr}">Calcular con ${rr} h por semana</button>`:""}`:"Cuando lleves dos semanas marcando lo que terminás, acá aparece tu ritmo real, para corregir la estimación."}${R.skip?` No cuento ${R.skip===1?"un día":`${R.skip} días`} en que marcaste tres pasos o más: suelen ser cosas que ya sabías.`:""}</p>`;
  const rutas=`<section class="pl-sec"><h3 class="pl-h3">Tus rutas, en orden</h3>
    ${ord.cycle?`<p class="small" style="margin:0 0 8px"><b>Hay rutas de tu plan que se apoyan una en otra,</b> así que ningún orden respeta todo lo que piden: el recorrido sigue el orden de tu lista.</p>`:sorted?"":`<p class="small" style="margin:0 0 8px">Hay rutas antes de otras en las que se apoyan. <button class="goto" type="button" data-plan="sort:">Ordenar según las dependencias</button></p>`}
    <ol class="plist">${C.rows.map((r,i)=>`<li class="pl-r" style="--rc:${rcol(r.q.id)}"><span class="pl-n" aria-hidden="true">${i+1}</span><div class="pl-m"><a href="#ruta/${esc(r.q.id)}"><b>${esc(r.q.tag)}</b>: ${md(r.q.goal_short||"")}</a> <span class="small mute">${esc(etapaTxt(r.q.etapa,true))}</span>
      <div class="small mute">${r.p?`${nf(Math.round(r.p))} pág. nuevas, unas ${nf(Math.round(r.h))} h${Math.round(r.ha)>Math.round(r.h)?` (aconsejado, unas ${nf(Math.round(r.ha))} h)`:""}${r.dh?`; ya hiciste ${nf(Math.round(r.dh))} h`:""}`:"Todo lo que pide ya está en las rutas anteriores"}${(ks=>ks.length?`; repasa ${listY(ks.map(k=>pieceA(k,r.q)))}, unas ${nf(Math.round(Math.max(r.hr,r.hra)))} h aparte`:"")([...new Set([...r.rep,...r.repA])])}${(()=>{const ap=usedRoutes(r.q).filter(x=>ids.includes(x.id));return ap.length?` · se apoya en ${esc(listY(ap.map(x=>x.tag)))}`:""})()}</div></div>
      <div class="pl-a"><button type="button" class="tab" data-plan="up:${esc(r.q.id)}"${i?"":" disabled"} aria-label="Subir ${esc(r.q.tag)}">↑</button><button type="button" class="tab" data-plan="down:${esc(r.q.id)}"${i<C.rows.length-1?"":" disabled"} aria-label="Bajar ${esc(r.q.tag)}">↓</button><button type="button" class="tab" data-plan="del:${esc(r.q.id)}" aria-label="Sacar ${esc(r.q.tag)} del plan">Sacar</button></div></li>`).join("")}</ol>
    ${opc}
    <button type="button" class="pl-addbtn" data-pk-open><span aria-hidden="true">+</span> Agregar ruta</button>
    ${inl}</section>`;
  // The timeline: one segment per block, as wide as its hours, with the years at the chosen hours per week. Clicking a
  // segment opens that block in the list below.
  const totH=B.reduce((a,b)=>a+b.h,0)||1,yH=hs*52,nY=Math.ceil(totH/yH);
  const curB=B[cur];
  const strip=`<div class="tl-strip" role="img" aria-label="${esc(`El recorrido: ${B.length} bloques, unas ${nf(Math.round(totH))} h${cur>=0?`; estás en el bloque ${cur+1}`:""}`)}">${B.map((b,i)=>`<a href="#plan" data-blk="${i}" class="tl-seg${b.steps.every(sd)?" ok":""}${i===cur?" now":""}" style="flex-grow:${Math.max(1,Math.round(b.h))};--rc:${rcol(b.q.id)}" title="${esc(`Bloque ${i+1}: ${b.q.tag}${b.puente?" (puente)":""}, unas ${nf(Math.round(b.h))} h`)}" tabindex="-1"></a>`).join("")}</div>
    <div class="tl-years" aria-hidden="true">${Array.from({length:nY},(_,k)=>`<span style="left:${(100*k*yH/totH).toFixed(2)}%;width:${(100*Math.min(yH,totH-k*yH)/totH).toFixed(2)}%">${nY>12&&k%2?"":`año ${k+1}`}</span>`).join("")}</div>
    <div class="tl-leg">${ids.map(id=>`<span><i style="background:${rcol(id)}"></i>${esc(tagOf(id))}</span>`).join("")}${B.some(b=>b.base)?`<span><i style="background:var(--h2)"></i>Núcleo de la base</span>`:""}${B.some(b=>!b.base&&!ids.includes(b.q.id))?`<span><i style="background:var(--mute)"></i>Puentes: de la base, por materia, y de otras rutas</span>`:""}</div>
    ${curB?`<p class="small tl-now"><b>Ahora:</b> <a href="#plan" data-blk="${cur}">bloque ${cur+1} de ${B.length}</a>, ${esc(curB.q.tag)}${curB.puente?" (puente)":""}: ${esc(curB.base?listY([...new Set(curB.steps.map(x=>x.mat))]):blockSummary(curB))}, unas ${nf(Math.round(curB.h))} h.</p>`:`<p class="small tl-now"><b>Terminaste todos los bloques.</b></p>`}`;
  const all=!!OPEN.blkAll,lo=Math.max(0,cur-1),hi=all?B.length:Math.min(B.length,Math.max(0,cur)+6);
  // where earlier steps already read the pages of this one: «Medida, unidad 9», «Topología algebraica, unidades 5 y 6»
  // or «Hatcher 1.1, 1.2»
  const byTxt=by=>{const ls=[],g=new Map();for(const s of by){if(s.kind==="u")ls.push(plainT(s.u.corto||String(s.u.t).split(":")[0]));else{const k=bookShort(s.r);(g.get(k)||g.set(k,[]).get(k)).push(s.r.num)}}
    return esc(listY([...new Set(ls),...[...g].map(([k,ns])=>`${k} ${[...new Set(ns)].join(", ")}`)]))};
  const stH=x=>x.cov===0?`ya está en ${byTxt(x.by)}: no suma horas`:`${nf(Math.round(x.h))} h${x.cov!=null?` · lo demás ya está en ${byTxt(x.by)}`:""}`;
  const blk=(b,i)=>{const fin=b.steps.every(sd),open=OPEN["blk:"+i]??(i===cur);
    return `<details class="unit${fin?" done":""}${i===cur?" now":""}" data-key="blk:${i}"${open?" open":""} style="--rc:${rcol(b.q.id)}"><summary><span class="sn${fin?" ok":""}${i===cur?" now":""}">${fin?IC.ok:i+1}</span><span class="ut"><b><i class="tl-dot"></i>${esc(b.q.tag)}</b>${b.puente?' <span class="tag">puente</span>':""}<span class="tm2">${esc(b.base?listY([...new Set(b.steps.map(x=>x.mat))]):blockSummary(b))}</span>${i===cur?'<span class="chs"><span class="st nowst">estás acá</span></span>':""}</span><span class="upg">${nf(Math.round(b.h))} h</span></summary><div class="ub"><ul class="tl small" style="margin:0">${b.steps.map(x=>`<li>${sd(x)?"✓ ":""}${stepLink(x,b)} <span class="mute">${stH(x)}</span></li>`).join("")}</ul></div></details>`};
  // in «una ruta por vez» the core of the base goes first or last (intercalated means last)
  const bpos=seqM&&pf.basePos==="final"?"":(pf.basePos||""),posTxt=seqM?{inicio:"Todo el núcleo primero, con lo que pide antes; después, tus rutas.","":"Primero tus rutas; el núcleo, cuando terminan."}:{inicio:"Todo el núcleo primero, con lo que pide antes; después, tus rutas.",final:"Primero tus rutas; el núcleo, cuando terminan.","":"Un turno del núcleo en cada vuelta, después de tus rutas."};
  const modo=`<div class="aq pl-modo" style="margin:0 0 12px"><span class="k small">Cómo avanzan</span><div class="aopts">${[["","Se turnan"],["secuencial","Una ruta por vez"]].map(([v,l])=>`<button type="button" class="tab" data-pf="planModo=${v}" aria-pressed="${(pf.planModo||"")===v}">${l}</button>`).join("")}</div></div>`;
  const recorrido=`<section class="pl-sec"><h3 class="pl-h3">El recorrido, por bloques</h3>
    <p class="small mute" style="margin:0 0 12px;max-width:72ch">${seqM?"Las rutas van una por vez, en el orden del plan,":"Las rutas se turnan"} en bloques de unas ${nf(target)} h, unos tres meses a ${hs} h por semana. Cada barra es un bloque; tocala para verlo.</p>
    ${modo}
    ${strip}
    ${bTot?`<div class="pl-set"><label class="chk small"><input type="checkbox" data-planbase${bOn?" checked":""}${PROG.mode==="ro"?" disabled":""}> Sumar lo que falta del núcleo de la base (unas ${nf(Math.round(bTot))} h, con lo que piden antes)</label>${bOn?`<div class="aq"><span class="k small">Dónde va</span><div class="aopts">${(seqM?[["inicio","Al principio"],["","Al final"]]:[["inicio","Al principio"],["","Intercalado con tus rutas"],["final","Al final"]]).map(([v,l])=>`<button type="button" class="tab" data-pf="basePos=${v}" aria-pressed="${bpos===v}">${l}</button>`).join("")}</div><p class="small mute" style="margin:4px 0 0">${posTxt[bpos]||""}${(BASE.recorridos||[]).length?` En el orden del recorrido «${esc((BASE.recorridos.find(r=>r.id===baseRecId())||{}).t||"")}», que se elige en la <a href="#materias">base</a>.`:""}</p></div>`:""}</div>`:""}
    <details class="more" data-key="pl-como"${OPEN["pl-como"]?" open":""}><summary>Cómo se arma el recorrido</summary><p class="small mute" style="margin:4px 0 8px;max-width:72ch">${seqM?`Las rutas van una por vez, en el orden del plan: cada una hasta el final antes de la siguiente, en bloques de unas ${nf(target)} h, unos tres meses a ${hs} h por semana. Si un paso necesita algo de una ruta que todavía no empezó, eso va antes, en un bloque «<a href="#glosario/puente">puente</a>» con lo justo.`:`Las rutas se turnan: cada bloque son unas ${nf(target)} h, unos tres meses a ${hs} h por semana, y termina antes si lo que sigue necesita algo de otra ruta; eso va en un bloque «<a href="#glosario/puente">puente</a>» con lo justo.`} Lo que comparten las rutas aparece una sola vez, y un paso cuyas páginas ya leíste en otro no suma horas (si leíste una parte, suma solo lo que falta).${bOn&&bTot?` Lo que falta del núcleo de la base entra como un turno más, «Núcleo de la base»${bpos==="inicio"?", empezando por ella":bpos==="final"||seqM?", cuando terminan tus rutas":", después de una vuelta por tus rutas"}; Lenguaje y demostración, si falta, va primero.`:""} Los bloques quedan fijos aunque avances: marcar lo que terminás solo los va tildando.</p></details>
    <div class="units">${B.map((b,i)=>i>=lo&&i<hi?blk(b,i):"").join("")}</div>
    ${B.length>hi-lo||all?`<p class="small" style="margin:10px 0 0"><button class="goto" type="button" data-blkall>${all?"Ver solo los bloques cercanos":`Ver los ${B.length} bloques`}</button>${all?"":` <span class="mute">· se muestran ${hi-lo}, alrededor de donde estás</span>`}</p>`:""}</section>`;
  const hist=historyHTML();
  const scr=(el.querySelector(".pk-side")||{}).scrollTop||0;
  el.innerHTML=`<div class="pgrid pl-grid${PK_OPEN?"":" pk-closed"}"><div class="pmain">${head}${stats}${rutas}${recorrido}${(()=>{const I=planBaseInfo();if(!I)return"";const N=I.filter(x=>x.m.nivel==="calificacion"),A=I.filter(x=>x.m.nivel!=="calificacion"),out=N.filter(x=>!x.plan&&!x.career&&x.left.length),done=N.filter(x=>!x.plan&&!x.career&&!x.left.length);
        const H=out.reduce((a,x)=>a+x.h+x.hp,0),before=out.some(x=>x.pre.length),aIn=A.filter(x=>x.plan);
        return `<section class="pl-sec"><h3 class="pl-h3">La base de posgrado y tu plan</h3><p class="small">De las ${N.length} materias de calificación, el núcleo de la base, tu plan cubre ${N.filter(x=>x.plan).length}${N.some(x=>x.career&&!x.plan)?`, tu carrera ${N.filter(x=>x.career&&!x.plan).length}`:""}${done.length?` y ya hiciste ${done.length} más`:""}. ${out.length?`Para completar el núcleo te faltan ${out.length===1?"una materia":`${out.length} materias`}, unas ${nf(Math.round(H))} h además del plan${before?", contando lo que piden antes (en el recorrido por bloques, eso va como puentes)":""}:`:"Con eso tenés todo el núcleo."}</p>
          ${out.length?`<p class="small" style="margin:4px 0">${bOn?"Van en el recorrido por bloques, como «Núcleo de la base»; cada una dice en qué bloque cae y se puede sacar.":`No están en el recorrido por bloques. <button class="goto" type="button" data-planbase-on>Sumarlas</button>`}</p><ul class="tl small">${out.map(x=>{const fu=(perfil().baseFuera||[]).includes(x.m.id),bi=B.findIndex(b=>b.base&&b.steps.some(y=>y.mat===x.m.t));return `<li><a href="#materia/${esc(x.m.id)}"><b>${esc(x.m.t)}</b></a>${x.some?' <span class="ch">en parte en tu plan</span>':""}: ${baseLeftHTML(x.left)} <span class="mute">· unas ${nf(Math.round(x.h))} h</span>${x.pre.length?`; antes pide ${baseLeftHTML(x.pre)} <span class="mute">· unas ${nf(Math.round(x.hp))} h más</span>`:""}${x.m.id==="demostraciones"?' <span class="small mute">(si ya escribís demostraciones con soltura, contestalo en «<a href="#empezar">Por dónde empezar</a>» y sale de la lista)</span>':""}${bOn?`<div class="bkline">${!fu&&bi>=0?`<a href="#plan" data-blk="${bi}">bloque ${bi+1}</a> · `:""}<label class="chk small"><input type="checkbox" data-basefuera="${esc(x.m.id)}"${fu?"":" checked"}${PROG.mode==="ro"?" disabled":""}> <span>en los bloques</span></label></div>`:""}</li>`}).join("")}</ul><p class="small mute">Si tu carrera ya cubrió alguna, marcala en la <a href="#materias">base</a> y sale de esta lista.</p>`:""}
          <p class="small">${aIn.length?`De las ${A.length} materias que dependen del área, tu plan cubre ${esc(listY(aIn.map(x=>lowF(x.m.t))))}.`:`Las ${A.length} materias que dependen del área no las cubre tu plan.`} <a href="#glosario/base">¿Qué es la base?</a></p></section>`})()}${hist?`<section class="pl-sec">${hist}</section>`:""}</div>${side}</div>`;
  {const ps=el.querySelector(".pk-side");if(ps&&scr)ps.scrollTop=scr}}
// Add an optional reading to the plan (from «Mi plan» or from its unit in a route): what it rests on comes with it in the
// hours and the blocks; taking one out also takes out the optional ones that rest on it.
document.addEventListener("change",e=>{const c=e.target.closest&&e.target.closest("input[data-opc]");if(!c)return;const L=c.dataset.opc;
  const s=new Set(perfil().planOpc||[]);
  if(c.checked)s.add(L);else{s.delete(L);for(const x of [...s])if(closureOf("l:"+x).has("l:"+L))s.delete(x)}
  const pf={...perfil()};if(s.size)pf.planOpc=[...s];else delete pf.planOpc;PROG.data={...(PROG.data||emptyData()),perfil:pf};renderPrograms();if(document.body.dataset.cur==="plan")renderPlan();scheduleSave();
  const x=document.querySelector(`input[data-opc="${CSS.escape(c.dataset.opc)}"]`);if(x)x.focus()});
document.addEventListener("change",e=>{const c=e.target.closest&&e.target.closest("input[data-basefuera]");if(!c)return;const pf={...perfil()},f=new Set(pf.baseFuera||[]);if(c.checked)f.delete(c.dataset.basefuera);else f.add(c.dataset.basefuera);if(f.size)pf.baseFuera=[...f];else delete pf.baseFuera;PROG.data={...(PROG.data||emptyData()),perfil:pf};renderPlan();scheduleSave();const n=document.querySelector(`input[data-basefuera="${CSS.escape(c.dataset.basefuera)}"]`);if(n)n.focus()});
document.addEventListener("click",e=>{const a=e.target.closest&&e.target.closest("a[data-blk]");if(!a)return;e.preventDefault();OPEN["blk:"+a.dataset.blk]=true;if(!document.querySelector(`#planView details[data-key="blk:${a.dataset.blk}"]`))OPEN.blkAll=true;renderPlan();const d=document.querySelector(`#planView details[data-key="blk:${a.dataset.blk}"]`);if(d)d.scrollIntoView({block:"start"})});
// «Sumarlas», under the materias of the core left out of the blocks, does what checking the box above does.
document.addEventListener("click",e=>{if(!(e.target.closest&&e.target.closest("[data-planbase-on]")))return;const pf={...perfil()};delete pf.planBase;PROG.data={...(PROG.data||emptyData()),perfil:pf};renderPlan();scheduleSave();const c=document.querySelector("#planView input[data-planbase]");if(c)c.focus({preventScroll:true})});
document.addEventListener("change",e=>{const c=e.target.closest&&e.target.closest("input[data-planbase]");if(!c)return;const pf={...perfil()};if(c.checked)delete pf.planBase;else pf.planBase="no";PROG.data={...(PROG.data||emptyData()),perfil:pf};renderPlan();scheduleSave()});
document.addEventListener("click",e=>{if(!(e.target.closest&&e.target.closest("[data-blkall]")))return;OPEN.blkAll=!OPEN.blkAll;renderPlan()});
// Fold and unfold the routes panel; «+ Agregar ruta» opens it and takes you to it. The focus follows to the visible one.
const pkSave=()=>{try{localStorage.setItem("panel-rutas-v1",PK_OPEN?"1":"0")}catch(_){}};
const pkVisible=()=>{const s=document.querySelector("#planView .pk-side");return s&&getComputedStyle(s).display!=="none"?"side":"inline"};
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-pk-toggle]");if(!b)return;PK_OPEN=!PK_OPEN;pkSave();renderPlan();const t=document.querySelector(`#planView [data-pk-toggle][data-ctx="${b.dataset.ctx}"]`);if(t)t.focus({preventScroll:true})});
document.addEventListener("click",e=>{if(!(e.target.closest&&e.target.closest("[data-pk-open]")))return;PK_OPEN=true;pkSave();renderPlan();const c=pkVisible(),box=document.querySelector(`#planView .pk-${c}`),f=box&&box.querySelector("button.pk-r");if(c==="inline"&&box)box.scrollIntoView({block:"start",behavior:"smooth"});if(f)f.focus({preventScroll:true});if(box){box.classList.add("pk-flash");setTimeout(()=>box.classList.remove("pk-flash"),1200)}});
document.addEventListener("click",e=>{const b=e.target.closest("[data-plan]");if(!b)return;const [act,arg]=b.dataset.plan.split(":");let ids=planIds();
  if(act==="add"&&!ids.includes(arg))ids.push(arg);else if(act==="del")ids=ids.filter(x=>x!==arg);else if(act==="load")ids=arg.split(",");else if(act==="sort")ids=planOrder(ids);
  else if(act==="up"||act==="down"){const i=ids.indexOf(arg),j=act==="up"?i-1:i+1;if(i>=0&&j>=0&&j<ids.length)[ids[i],ids[j]]=[ids[j],ids[i]]}
  PROG.data={...(PROG.data||emptyData()),perfil:{...perfil(),plan:ids}};renderPrograms();if(document.body.dataset.cur==="plan")renderPlan();scheduleSave();
  if(act==="add"&&b.dataset.pk){const a=document.querySelector(`#planView .pk-${b.dataset.pk==="side"?"side":"inline"} a[href="#ruta/${CSS.escape(arg)}"]`);if(a){a.focus({preventScroll:true});if(b.dataset.pk==="inline")a.scrollIntoView({block:"nearest",inline:"center"})}}});  // stay on the route just added (keyboard, and the sideways rows on a phone)
