// El catálogo de materias (#materias, renderBase) y la página de cada materia (#materia/<id>, renderMateria) con su ficha
// (fichaHTML), la tarjeta de una pieza (pieceCard), lo que pide (reqAny) con «¿Qué me falta para llegar acá?» (faltaHTML)
// y los recorridos sugeridos (recHTML).
// The catalog of materias (DISENO-MODELO-V3.md, section 4.2; «Base de posgrado» until stage C of model v4): the materias
// (progtool/materias/<id>.json), the only container of the pieces. A materia names its pieces (readings and goal tramos)
// by their keys, so its progress is the routes' progress; «cubiertas» marks the materias your degree covered. The
// catalog shows the degree, the qualifying exams and the area exams, each by area with the routes' colours
// (catalogoGrupos), and the specialty folded by goal book; each materia has its page, #materia/<id>, with its ficha.

let BASE_ON=null;
const NIVEL={calificacion:["De calificación","Las que toman al menos la mitad de las cinco calificaciones generales (Harvard, Stanford, UCLA, Princeton y la UNAM): el núcleo de la base."],area:["De área","Las que toman una o dos calificaciones generales, un examen de área o el primer año de posgrado."],grado:["De grado","Materias de la licenciatura, las que toman el prelim de Berkeley o el Basic de UCLA, o las que los exámenes de calificación dan por sabidas."],especialidad:["De especialidad","Lo que se lee después de los exámenes, en el camino a un libro destino: no entra en ningún temario general."]};
// Where a piece is shown on its materia's page, the key of its card: its path («bp:»), first pass («bv:»), optionals
// («bo:»), review («br:») or the i-th alternative («ba<i>:»). A link #materia/<materia>/<piece> opens that card.
const matCardKey=(m,k)=>{if((m.camino||[]).includes(k))return "bp:"+k;if((m.primera_vuelta||[]).includes(k))return "bv:"+k;if((m.opcionales||[]).includes(k))return "bo:"+k;if((m.repaso||[]).includes(k))return "br:"+k;
  const i=(m.alternativas||[]).findIndex(a=>(a.piezas||[]).includes(k));return i>=0?`ba${i}:${k}`:"bp:"+k};
// How far a materia is: its path done (marked, or covered by what is marked), or one of its alternatives done whole.
function baseStats(m,cov){cov=cov||coverage();const on=progOnNow(),ks=m.camino||[];let d=0,left=0;
  for(const a of m.alternativas||[])if(on&&a.piezas.length&&a.piezas.every(k=>pieceStatus(k,cov).state!=="none"))return{d:ks.length,n:ks.length,left:0,alt:true};
  for(const k of ks){if(on&&pieceStatus(k,cov).state!=="none")d++;else left+=pieceHours(k)}return{d,n:ks.length,left}}
const baseDoneK=(k,cov)=>progOnNow()&&pieceStatus(k,cov||coverage()).state!=="none";
// The destination a tramo is of (its book's, or the materia it is read as). A reading lists the suggested plans whose own
// steps read it (`lecturas` of data/planes.json): until stage D it listed the routes that read it as a unit.
const whereRead=k=>{if(isL(k)){const ps=PLANS&&PLANS.lecturas&&PLANS.lecturas[k.slice(2)]||[],T=new Map(((PLANS||{}).planes||[]).map(p=>[p.id,p.t]));
    return ps.filter(([id])=>T.has(id)).map(([id,c])=>`<a href="#plan/${esc(id)}">${esc(T.get(id))}</a>${c===0?" (aconsejada)":c===2?" (primera vuelta)":""}`)}
  const t=tramoOf(k),b=libroDe(k),e=DESTS&&destinoDeLibro(b);return t?[`<a href="#${esc(pieceHash(k))}">${e&&e.d?md(DESTS.libros[e.d].t):e&&e.m&&MAT[e.m]?esc(MAT[e.m].t):md(String(t.r.bname||b))}</a>`]:[]};
// What a piece requires: the base by materia, the tramos of other books by their destination, and one line for what it
// only consults.
// Since stage A (model v4): what it is advised to read before (`madurez`) goes on its own line, with why, and an
// equivalence (`e:`) on its own item, met by any of its forms.
function reqAny(k,cov){const on=progOnNow(),B=new Map(),R=new Map(),E=[],weak=[],adv=[];let libro=null;
  for(const [z,w,lib,por] of reqOf(k)){if(z===CERO_K&&!needProofs())continue;if(lib==="libro"){libro=z;continue}if(lib==="madurez"){adv.push([z,por]);continue}if(w!=="fuerte"){weak.push(z);continue}
    if(isE(z)){E.push(z);continue}if(isM(z)){const id=matIdDe(z);(B.get(id)||B.set(id,[]).get(id)).push(z);continue}const m=matOf(z);
    if(m)(B.get(m.id)||B.set(m.id,[]).get(m.id)).push(z);else{const id=libroDe(z)||"";(R.get(id)||R.set(id,[]).get(id)).push(z)}}
  const st=z=>on&&(isM(z)?mOpts(z).some(o=>o.length&&o.every(x=>pieceStatus(x,cov).state!=="none")):pieceStatus(z,cov).state!=="none"),li=z=>`${isM(z)?mReqA(z,null):pieceA(z,null)}${st(z)?` <span class="st ok">${isM(z)?"cumplida":"hecha"}</span>`:""}`,ok=zs=>on&&zs.every(st);
  const items=[...[...B].sort((a,b)=>MATS.indexOf(MAT[a[0]])-MATS.indexOf(MAT[b[0]])).map(([m,zs])=>`<li${ok(zs)?' class="ok"':""}><a href="#materia/${esc(m)}">${esc(MAT[m].t)}</a>: ${zs.map(li).join(", ")}</li>`),
    ...[...R].map(([id,zs])=>`<li${ok(zs)?' class="ok"':""}>${id?libroA(id,zs[0]):"Otras"}: ${zs.map(li).join(", ")}</li>`),
    ...E.map(z=>`<li${ok([z])?' class="ok"':""}>${li(z)}</li>`)];
  if(libro){const x=tramoOf(libro);if(x)items.push(`<li${st(libro)?' class="ok"':""}>Lo anterior de ${esc(bookShort(x.r))}, hasta ${pieceA(libro,null,esc(x.r.num))}</li>`)}
  if(!items.length&&!weak.length&&!adv.length)return `<p class="small rq-none">No pide nada antes: se puede empezar por acá.</p>`;
  return `<div class="rq">${items.length?`<ul class="tl small rq-l">${items.join("")}</ul>`:""}${adv.length?`<p class="small mute rq-w">Aconsejado antes, no imprescindible: ${adv.map(([z,por])=>`${isM(z)?mReqA(z,null):pieceA(z,null)}${por?` (${md(por).replace(/\.$/,"")})`:""}`).join("; ")}.</p>`:""}${weak.length?`<p class="small mute rq-w">Se consulta de pasada: ${weak.map(z=>isM(z)?mReqA(z,null):pieceA(z,null)).join(", ")}.</p>`:""}${sinAnt(k)}<div class="small">${faltaBtn(k,"¿Qué me falta para llegar acá?")}</div></div>`}
// Some pieces as links: each reading by its short name, and the tramos of a book together, after the book's name
// («Hatcher, *Algebraic Topology*: 1.1, 1.2 y 1.3»).
const piezasA=ks=>{const out=[],T=new Map();
  for(const k of ks){const b=!isL(k)&&tramoOf(k)&&libroDe(k);if(b)(T.get(b)||T.set(b,[]).get(b)).push(k);else out.push(pieceA(k,null))}
  for(const [b,xs] of T)out.push(`${libroA(b,xs[0])}: ${listY(xs.sort((a,c)=>tramoOf(a).i-tramoOf(c).i).map(x=>pieceA(x,null,esc(tramoOf(x).r.num))))}`);
  return listY(out)};
// A requirement to a materia, as links: its path, and what is worth the same («o Hatcher 1.1–1.3, que vale igual»).
// An equivalence: its name and each form by its title («Topología general básica: Lee … o Munkres …»).
const mReqA=(k,p)=>{if(isE(k)){const e=EQ[k.slice(2)];return e?`${esc(e.t)}: ${e.formas.map(f=>f.piezas.length?pieceA(f.piezas[0],p,md(f.t)):md(f.t)).join(" o ")}`:esc(k)}const os=mOpts(k);if(!os.length)return esc(k);const alt=os.slice(1).map(o=>piezasA(o)).filter(Boolean);
  return `${listY(os[0].map(z=>pieceA(z,p)))}${alt.length?` <span class="mute">(o ${alt.join(" u ")}, que vale igual)</span>`:""}`};
// A book as a link to where it is read as a destination (its page, the book it is part of, or its materia).
const libroA=(b,k)=>{const e=DESTS&&destinoDeLibro(b),x=tramoOf(k);return e&&e.d?`<a href="#destino/${esc(e.d)}">${md(DESTS.libros[e.d].t)}</a>`:e&&e.m&&MAT[e.m]?`<a href="#materia/${esc(e.m)}">${esc(MAT[e.m].t)}</a>`:`<a href="#destino/${esc(b)}">${md(x?String(x.r.bname||b):b)}</a>`};
// «¿Qué me falta para llegar acá?»: everything a piece rests on (its closure, following fuerte requirements, as the cost
// does), without what is done or covered by what is done, what is in a materia your degree covered, and «Lenguaje y
// demostración» unless you said you do not write proofs yet. What is missing goes by where it is read: the readings by
// materia, in its order; the tramos by book, in the book's order.
function faltaHTML(k){const on=progOnNow(),cov=coverage(),cub=new Set();if(PROG.data&&PROG.data.cubiertas)for(const m of MATS)if(PROG.data.cubiertas[m.id])for(const x of matKeys(m))cub.add(x);
  const done=x=>cub.has(x)||(on&&pieceStatus(x,cov).state!=="none"),all=[...closureOf(k,{have:done})],left=all.filter(x=>!done(x));
  if(!all.length)return `<p class="small">No pide nada antes: se puede empezar por acá.</p>`;
  if(!left.length)return `<p class="small">Ya tenés todo lo que pide antes (${all.length} ${all.length===1?"pieza":"piezas"}).</p>`;
  const B=new Map(),L=new Map(),O=[];for(const x of left){const m=matOf(x),b=!m&&libroDe(x);if(m)(B.get(m.id)||B.set(m.id,[]).get(m.id)).push(x);else if(b)(L.get(b)||L.set(b,[]).get(b)).push(x);else O.push(x)}
  const hh=xs=>xs.reduce((a,x)=>a+pieceHours(x),0),h=hh(left),many=B.size+L.size+(O.length?1:0)>1,hs=xs=>many?` <span class="mute">· unas ${nf(Math.round(hh(xs)))} h</span>`:"";
  const bl=[...B].sort((a,b)=>MATS.indexOf(MAT[a[0]])-MATS.indexOf(MAT[b[0]])).map(([m,xs])=>{const c=MAT[m].camino||[],rk=x=>{const i=c.indexOf(x);return i<0?1e9:i};return `<li><a href="#materia/${esc(m)}"><b>${esc(MAT[m].t)}</b></a>: ${xs.sort((a,b)=>rk(a)-rk(b)).map(x=>pieceA(x,null)).join("; ")}${hs(xs)}</li>`});
  const ll=[...L].map(([b,xs])=>`<li><b>${libroA(b,xs[0])}</b>: ${xs.sort((a,b)=>tramoOf(a).i-tramoOf(b).i).map(x=>pieceA(x,null,esc(tramoOf(x).r.num))).join(", ")}${hs(xs)}</li>`);
  const ol=O.length?[`<li><b>Otras</b>: ${O.map(x=>pieceA(x,null)).join("; ")}${hs(O)}</li>`]:[];
  return `<p class="small" style="margin:0">${all.length===left.length?`Pide ${all.length} ${all.length===1?"pieza":"piezas"} antes`:`Pide ${all.length} piezas antes y ya tenés ${all.length-left.length}`}; ${all.length===left.length?"son":"te faltan"} unas ${nf(Math.round(h))} h:</p><ul class="tl small falta-l">${bl.join("")}${ll.join("")}${ol.join("")}</ul>`}
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-falta]");if(!b)return;const k=b.dataset.falta,ok="falta:"+k;OPEN[ok]=!OPEN[ok];b.setAttribute("aria-expanded",OPEN[ok]);
  const box=document.querySelector(`[data-falta-box="${CSS.escape(k)}"]`);if(box)box.innerHTML=OPEN[ok]?faltaHTML(k):""});
const faltaBtn=(k,label)=>`<button class="goto" type="button" data-falta="${esc(k)}" aria-expanded="${!!OPEN["falta:"+k]}">${label}</button><div class="falta-box" data-falta-box="${esc(k)}" aria-live="polite">${OPEN["falta:"+k]?faltaHTML(k):""}</div>`;
// «Reportar un error»: a GitHub issue with the piece and its link already written (no personal data).
const issueURL=(what,k)=>"https://github.com/RodrigoMartinVG/estudio-matematica/issues/new?title="+encodeURIComponent("Error en "+what)+"&body="+encodeURIComponent(["Pieza: "+what,"Enlace: "+SITE_URL+"#"+pieceHash(k),"","Qué está mal:","","","Qué debería decir, con la fuente si se puede:",""].join("\n"));
// A tramo read without the chapters before it (`sin_anterior`, DISENO-MODELO-V3.md, section 2): the reason, from its route's detail.
const sinAnt=k=>{const x=!isL(k)&&tramoOf(k);return x&&x.r.sin_anterior?`<p class="small mute rq-w">No hace falta lo anterior de ${esc(bookShort(x.r))}. ${md(x.r.sin_anterior)}</p>`:""};
// One view of a piece, for the base and for «el camino desde cero» of a route (DISENO-MODELO-V3.md, section 4.2): its
// readings, the three states, «Comprobá», the readings at the side, the notes, what it requires and who reads it, and its
// direct link. It opens right here; its body is built when it opens. `pre` keeps apart the same piece shown twice.
function pieceCard(k,o={}){const on=progOnNow(),cov=o.cov||coverage(),st=pieceStatus(k,cov),key=(o.pre||"bp:")+k,open=OPEN[key]??false,D=PROG.data||{};
  const L=isL(k),id=k.slice(2),t=L?null:tramoOf(k);if(!L&&!t)return"";const l=L?lecFull(id):null;
  const full=L?!!LECD:t.p._full,done=st.state!=="none",m=matOf(k);
  const title=L?md(l.t):`${md(bookShort(t.r))} ${esc(t.r.num)} · ${md(t.r.name)}`;
  const sub=L?(()=>{const g=new Map();for(const r of l.main||[]){const x=(r.ubic&&r.ubic.t)||String(r.label||"").split(":")[0];(g.get(r.book)||g.set(r.book,[]).get(r.book)).push(x)}return [...g].map(([b,ts])=>`${md(b)} · ${esc(listY(ts))}`).join("; ")})():`${md(String(t.r.bname||"").split(",")[0])} · ${locPages(t.r,t.r.num)}`;
  // seen from a route (`o.p`): how its costs count the piece (tipoOf: aconsejada, repaso, para consultar, which adds no hours)
  const tp=o.p?tipoOf(o.p,k):"";
  const pages=tp==="consulta"?"":L?(l.paginas?`${nf(l.paginas)} pág.`:"para conseguir"):rpg(t.r);
  const badge=st.state==="done"?`<span class="st ok">${L?"hecha":"leído"}</span>`:st.state==="auto"?`<span class="st auto">cubierta por ${st.eq?md(st.form.t):esc(srcLabel(st.src))}</span>`:"";
  const chips=`${o.chip||""}${badge}${(D.practicada||{})[k]?`<span class="st auto">${L?"practicada":"practicado"}</span>`:""}${(D.comprobada||{})[k]?`<span class="st auto">${L?"comprobada":"comprobado"}</span>`:""}${notaChip(k)}`;
  const st3=f=>`<label class="chk st3"><input type="checkbox" data-state="${f}" data-key="${esc(k)}"${(D[f]||{})[k]?" checked":""}${PROG.mode==="ro"?" disabled":""}> <span>${f==="practicada"?"Hice los ejercicios":"Pasé el control"}${dateTag(k,f)}</span></label>`;
  const prog=on?`<div class="ul"><span class="k">Progreso</span><div class="rds"><div class="rd"><label class="chk"><input type="checkbox" data-done="${esc(k)}"${st.state==="done"?" checked":""}${PROG.mode==="ro"?" disabled":""}> <span>Marcar como ${L?"hecha":"leído"}${st.state==="done"?dateTag(k):""}</span></label>${st3("practicada")}${st3("comprobada")}${st.state==="auto"?`<div class="small mute" style="margin-top:4px">${eqCubre(st)||`Ya la cubre lo que marcaste en ${esc(srcLabel(st.src))}.`}</div>`:""}</div></div></div>${notaRow(k)}`:"";
  const link=L?(m?`#materia/${m.id}/${id}`:(x=>x?`#ruta/${x.id}/${id}`:"#materias")(homeRoute(k))):"#"+pieceHash(k);
  const body=()=>{if(!full)return '<p class="small mute">Cargando…</p>';
    const where=whereRead(k),x=L?l:t.r,forComp=L?l:{clave:x.clave,aprender:x.aprender,control:x.control,main:[{book:x.bname,soluciones:x.soluciones,soluciones_url:x.soluciones_url}],comp:x.lado||[]};
    return `${encararHTML(L)}${prog}${o.p?tipoRowHTML(o.p,k)+porQueHTML(o.p,k):""}<div class="ul"><span class="k">Antes de empezar</span><div class="rds">${reqAny(k,cov)}</div></div>${L?`${rowHTML("Lectura principal",l.main).replace('class="ul"','class="ul main"')}${rowHTML("Complemento",l.comp)}${rowHTML("Opcional",l.optr)}${rowHTML("Alternativas",l.alt)}${textRow("Ejercicios",l.ej)}`:`${rowHTML("Para leer al lado",x.lado)}`}${textRow("De qué se trata",x.trata)}${listRow("Temas",L?l.temas_lista:x.temas,"","cols")}${checkRow("Resultados clave",x.clave,k,"c","","cols","Marcá los que reescribiste sin el libro.")}${checkRow("Al terminar deberías poder",x.aprender,k,"a","obj")}${!L?textRow("Ejercicios",x.ej):""}${comprobaRow(k,forComp,L?"esta lectura":"este tramo")}${!L?textRow("Qué usa, en detalle",x.needs)+textRow(x.lado&&x.lado.length?(/^Ejercicios/.test(x.side||"")?"Ejercicios y más para leer al lado":"Más para leer al lado"):"Para leer al lado",x.side)+textRow("Para organizarte",x.note):""}${where.length?`<div class="ul"><span class="k">${L?"La leen":"Su destino"}</span><div class="rds"><div class="rd">${where.join(" · ")}</div></div></div>`:""}<div class="ul"><span class="k">Enlace</span><div class="rds"><div class="rd"><a class="perma" href="${esc(link)}">Enlace directo</a>${L?"":` · <a href="${esc(issueURL(`${plainT(t.r.bname||"")} ${t.r.num}: ${plainT(t.r.name)}`,k))}" target="_blank" rel="noopener">Reportar un error</a>`}</div></div></div>`};
  LAZY.set(key,body);
  const html=`<details class="unit bpc${done?" done":""}" data-key="${esc(key)}" data-route="${esc(t?t.p.id:"")}"${open?" open":""}><summary><span class="sn${done?" ok":""}">${done?IC.ok:L?esc(o.n||"·"):IC.book}</span><span class="ut"><b>${title}</b>${o.opt?' <span class="tag">opcional</span>':""}${o.p?tipoChipHTML(o.p,k):""}<span class="sline">${sub}</span>${chips?`<span class="chs">${chips}</span>`:""}</span><span class="upg">${pages}</span></summary><div class="ub"${open?"":` data-lazy="${esc(key)}"`}>${open?body():""}</div></details>`;
  return o.cb&&on?`<div class="srow"><input class="scb" type="checkbox" data-done="${esc(k)}"${st.state==="done"?" checked":""}${PROG.mode==="ro"?" disabled":""} aria-label="${esc("Marcar como hecha: "+plainT(pieceName(k)))}">${html}</div>`:html}
// A piece card that opens loads what it needs: every reading's long texts, or the goal tramo's route.
function loadForPiece(q){const need=[];if(!LECD)need.push(loadLecD());if(q&&!q._full)need.push(loadDetail(q));if(need.length)Promise.all(need).then(()=>{const c=document.body.dataset.cur;if(c==="materias")renderBase();else if(c==="destino")renderDestino();else if(c==="sugerido")renderPlanSug();else redrawProgress()},()=>netFail("No se pudo cargar el detalle de este paso.",()=>loadForPiece(q)))}
document.addEventListener("toggle",e=>{const d=e.target;if(!(d&&d.matches&&d.matches("details.bpc"))||!d.open)return;loadForPiece(PROGS.find(x=>x.id===d.dataset.route))},true);
function renderBase(){const el=$("#baseView");if(!el)return;if(!MATS.length||!PROGS.length){el.innerHTML='<p class="mute">Cargando las materias…</p>';return}
  if(BASE_ON&&MAT[BASE_ON])return renderMateria(MAT[BASE_ON]);
  const on=progOnNow(),cub=(PROG.data&&PROG.data.cubiertas)||{},cov=coverage(),pb=mpMaterias();
  // a card: its name (the link to its page; with `area`, its area above, as in the specialty, which goes by goal book), what it is, its progress, its level (with the border mark), its
  // path's hours and the ones from scratch (horasCard, as the row «Horas» of its ficha) and, with progress, «La cubrió mi carrera»
  const ro=PROG.mode==="ro"?" disabled":"";
  const card=(m,area)=>{const s=baseStats(m,cov),covered=!!cub[m.id],done=s.n&&s.d===s.n,pbx=pb[m.id],nr=planesPorMateria(m.id).length;
    const status=covered?'<span class="st sup">la cubrió tu carrera</span>':on&&done?`<span class="st ok">${s.alt?"hecha por otro camino":"hecha"}</span>`:on&&s.d?`<span class="ch">${s.d} de ${s.n}</span>`:"";
    const nivel=`<span class="ch niv"${m.borde?' title="Entre 2,5 y 3 de las 5 calificaciones generales: algunos programas no la piden"':""}>${esc(NIVEL_DE[m.nivel]||"")}${m.borde?", en el borde":""}</span>`;
    return `<div class="rc mat-c${covered||done?" done":""}" style="--ac:${ACOL[m.area]||"var(--mute)"}">${area?`<span class="rc-area"><i></i>${esc(m.area)}</span>`:""}<a class="rc-t" href="#materia/${esc(m.id)}">${esc(m.t)}</a><span class="rc-g">${md(m.nota||"")}</span><span class="bar"><i style="width:${s.n?Math.round(100*s.d/s.n):0}%"></i></span><span class="rc-s">${status}${pbx&&pbx.plan?' <span class="ch">en tu plan</span>':pbx&&pbx.some?' <span class="ch">en parte en tu plan</span>':""} ${nivel}${m.varia?' <span class="ch" title="Unas licenciaturas la tienen y otras no">varía entre carreras</span>':""}</span><span class="rc-m">${(m.camino||[]).length} ${(m.camino||[]).length===1?"paso":"pasos"} · ${nf(m.costo.paginas)} pág., ${horasCard(m.costo)}${nr?` · en ${nr} ${nr===1?"plan":"planes"}`:""}</span>${on?`<label class="chk rc-cub"><input type="checkbox" data-cubre="${esc(m.id)}"${covered?" checked":""}${ro}> La cubrió mi carrera</label>`:""}</div>`};
  const nuc=MATS.filter(m=>m.nivel==="calificacion"),pend=nuc.filter(m=>!cub[m.id]&&(s=>!(s.n&&s.d===s.n))(baseStats(m,cov)));
  // what is left of the core, with what its pieces need first (coreLeft): done, covered by what is done, or in a materia
  // your degree covered, counts as there
  const cubK=new Set(MATS.filter(m=>cub[m.id]).flatMap(m=>m.camino||[])),CL=on?coreLeft(pend,k=>cubK.has(k)||baseDoneK(k,cov),Object.keys(PROG.done)):[];
  const left=CL.reduce((a,x)=>a+x.h+x.hp,0),before=CL.some(x=>x.pre.length),tot=nuc.reduce((a,m)=>a+m.costo.paginas,0);
  // the levels in the order one studies them, each by area (catalogoGrupos); the specialty, folded by goal book
  const lv=n=>`<h3 class="sub-h">${esc(NIVEL[n][0])}</h3><p class="small mute" style="margin:0 0 8px">${esc(NIVEL[n][1])}</p>`,esp=MATS.filter(m=>m.nivel==="especialidad");
  const groups=catalogoGrupos(MATS,AREAS.map(a=>a[0])).map(g=>`${lv(g.n)}${g.areas.map(x=>`<h4 class="gsub cat-a" style="--ac:${ACOL[x.a]||"var(--mute)"}"><i></i>${esc(x.a)}</h4><div class="rcs">${x.ms.map(m=>card(m)).join("")}</div>`).join("")}`).join("")+(esp.length?`${lv("especialidad")}${espHTML(esp,card)}`:"");
  el.innerHTML=`<div class="rhero" style="--ac:var(--acc)"><div><div class="rh-area"><i></i>Base de posgrado</div><h2>Materias</h2><p class="lede" style="margin-top:4px">${md(BASE.intro)} <a class="small" href="#glosario/base">Glosario</a></p>${(BASE.explica||[]).length?`<details class="more expl" data-key="base-explica"${OPEN["base-explica"]?" open":""}><summary>Cómo funcionan los doctorados y de dónde sale la base</summary>${BASE.explica.map(b=>`<h4 class="gsub">${esc(b.t)}</h4>${(Array.isArray(b.x)?b.x:[b.x]).map(x=>`<p class="small">${md(x)}</p>`).join("")}`).join("")}${(BASE.fuentes||[]).length?`<p class="small mute">Fuentes: los informes del proyecto sobre las áreas de la matemática pura y sobre las rutas frente a programas universitarios; ${listY(BASE.fuentes.filter(f=>/^https:\/\//.test(f.url)).map(f=>`<a href="${esc(f.url)}" target="_blank" rel="noopener">${esc(f.t)}</a>`))}.</p>`:""}</details>`:""}
    <p class="rh-meta">De calificación: ${nuc.length} materias, ${nf(tot)} pág.${on?` · te ${pend.length===1?"falta":"faltan"} ${pend.length} ${pend.length===1?"materia":"materias"}${left?`, unas ${nf(Math.round(left))} h${before?" con lo que piden antes":""}`:""}`:""}</p>
    <p class="small cat-ex">¿Vas a rendir un examen de calificación? <a href="#examen">Elegí los programas y un bloque</a>: lo que piden todos y lo que piden solo algunos, las horas y exámenes reales para simular.</p></div></div>
    ${baseSwitch()}
    ${mezclaHTML(cov)}
    ${baseVista()==="materias"?groups:recHTML(cub,on,cov)}`}
// The materias of specialty, folded: almost all are parts of a book read as a destination, so inside they go by that book
// (the books of the tramos of their path), each with its cards. Until stage D they went by the route whose goal it was.
function espHTML(ms,card){const by=new Map();for(const m of ms){const bs=[...new Set((m.camino||[]).map(libroDe).filter(Boolean))],id=bs.join("+");(by.get(id)||by.set(id,{bs,k:(m.camino||[]).filter(libroDe),ms:[]}).get(id)).ms.push(m)}
  const name=(b,ks)=>{const t=tramoOf(ks.find(k=>libroDe(k)===b));return md(String(t&&t.r.bname||b))};
  return `<details class="more esp" data-key="base-esp"${OPEN["base-esp"]?" open":""}><summary>Ver las ${ms.length} de especialidad, por libro destino</summary>${[...by.values()].map(({bs,k,ms})=>`<h4 class="gsub">${bs.length?listY(bs.map(b=>name(b,k))):"Otras"}</h4><div class="rcs">${ms.map(m=>card(m,true)).join("")}</div>`).join("")}</details>`}
// «Práctica mezclada»: per block of the exams, a set of problems of the pieces of the base you have done (mixedSet, the
// same all day), without the topic or the piece until «Ver de dónde viene». Only the blocks with pieces done; with no
// progress, or nothing done, nothing. It folds (on a phone it is long) and stays as you left it.
function mezclaHTML(cov){if(!progOnNow())return"";const done=k=>baseDoneK(k,cov);
  const ks=[...new Set(MATS.flatMap(m=>[...(m.camino||[]),...(m.primera_vuelta||[]),...(m.opcionales||[]),...(m.alternativas||[]).flatMap(a=>a.piezas||[])]))].filter(done);
  if(!ks.length)return"";
  if(!needTexts(ks,()=>{if(document.body.dataset.cur==="materias"&&!BASE_ON)renderBase()}))return'<p class="small mute">Cargando la práctica mezclada…</p>';
  const pools=tandaPools(MATS,probsOf,done);if(!pools.length)return"";
  const day=today(),sol=p=>p.sol&&/^https:\/\//.test(p.sol)?`<a href="${esc(p.sol)}" target="_blank" rel="noopener">solución</a>`:"",refB=p=>p.ref&&p.ref.book&&p.ref.label?`<p class="small" style="margin:4px 0 2px">Dónde se prueba:</p>${readingHTML(p.ref)}`:"";
  return `<details class="mezcla"${OPEN["base-mezcla"]===false?"":" open"}><summary><h3 class="sub-h">Práctica mezclada</h3></summary><p class="small mute" style="margin:0 0 10px;max-width:72ch">Problemas de examen de los pasos que ya hiciste, mezclados y sin decir de qué tema son: en un examen, darse cuenta de qué herramienta usar es parte del problema. Cambian cada día.</p>
    <div class="mz-g">${pools.map(([a,pool])=>`<div class="mz"><h4 class="gsub">${esc(a)}</h4><ol class="tl small">${mixedSet(pool,5,day+"|"+a).map(x=>`<li>${probA(x.p)}<details class="more px"><summary>Ver de dónde viene</summary><p class="small">${[x.p.x?md(x.p.x):"",pieceA(x.k,null),sol(x.p)].filter(Boolean).join(" · ")}</p>${refB(x.p)}</details></li>`).join("")}</ol></div>`).join("")}</div></details>`}
document.addEventListener("toggle",e=>{const d=e.target;if(d&&d.matches&&d.matches("details.mezcla"))OPEN["base-mezcla"]=d.open},true);  // open unless you closed it
// Where a piece lives, with its role, for a list that names pieces of any materia («Fuera de las materias del bloque»,
// in the exam): «opcional en <a>Álgebra conmutativa</a>», «en el camino de <a>Medida</a>».
const ROL_EN={bv:"primera vuelta de",bo:"opcional en",br:"repaso de",ba:"otro camino de",bp:"en el camino de"},ROL_SUYO={bv:"su primera vuelta",bo:"opcional",br:"repaso",ba:"otro camino"};
const dondeEsta=k=>{const o=matOf(k);return o?`${ROL_EN[matCardKey(o,k).slice(0,2)]} <a href="#materia/${esc(o.id)}">${esc(o.t)}</a>`:""};
// The page of a materia (#materia/<id>), in the order of the design (DISENO v4, section 7.4): what it is and the top of its
// ficha (level, goal book, syllabus, «al terminar», texts, what it asks and its hours); then its pieces, which are what one
// studies: the first pass, the path with each piece's state (they open right here), the optionals, the review and «Vale
// igual» (its alternatives, with their cost); and at the end the rest of its ficha (the exams, what it opens, the routes,
// the verification, «¿Ya la tenés?» and what to check yourself with).
// The problems of a piece: a reading's come with every reading's long texts (LECD), a tramo's with its route's detail.
// A problem's name, linked to its exam when the link is https.
const probA=x=>/^https:\/\//.test(x.url||"")?`<a href="${esc(x.url)}" target="_blank" rel="noopener">${md(x.t||"")}</a>`:md(x.t||"");
const probsOf=k=>((isL(k)?lecFull(k.slice(2)):(tramoOf(k)||{}).r||{}).control||[]).filter(c=>c&&typeof c==="object");
// What some pieces need loaded to show their texts and problems: the readings' texts and the routes of their tramos.
// Says whether everything is there; if not, loads what is missing and then calls `then` (a failure says so: netFail).
function needTexts(ks,then){const need=[];if(!LECD)need.push(loadLecD());for(const q of new Set(ks.filter(k=>!isL(k)).map(k=>(tramoOf(k)||{}).p).filter(q=>q&&!q._full)))need.push(loadDetail(q));
  if(!need.length)return true;Promise.all(need).then(then,()=>netFail("No se pudieron cargar los textos de los pasos.",then));return false}
function renderMateria(m){const el=$("#baseView"),on=progOnNow(),cov=coverage(),cub=(PROG.data&&PROG.data.cubiertas)||{},covered=!!cub[m.id],s=baseStats(m,cov),done=s.n&&s.d===s.n;
  const ready=needTexts(m.camino||[],()=>{if(document.body.dataset.cur==="materias"&&BASE_ON===m.id)renderBase()});
  const status=covered?'<span class="st sup">la cubrió tu carrera</span>':on&&done?`<span class="st ok">${s.alt?"hecha por otro camino":"hecha"}</span>`:on&&s.d?`<span class="ch">${s.d} de ${s.n} pasos</span>`:"";
  const list=(ks,o)=>`<div class="units">${ks.map((k,i)=>pieceCard(k,{cov,n:String(i+1),cb:true,...o})).join("")}</div>`;
  const fi=fichaHTML(m,{on,cov,cub,covered,ready});
  const alts=(m.alternativas||[]).map((a,i)=>{const homes=[...new Set(a.piezas.map(k=>{const q=homeRoute(k);return q?q.tag:(matOf(k)||{}).t||""}).filter(Boolean))];
    return `<div class="alt-b"><p class="small" style="margin:8px 0 4px"><b>${a.nota?md(a.nota):`Otro camino${(m.alternativas||[]).length>1?" "+(i+1):""}`}</b> <span class="mute">· ${nf(a.costo.paginas)} pág., unas ${nf(a.costo.horas)} h${homes.length?` · ${esc(listY(homes))}`:""}</span></p>${list(a.piezas,{pre:"ba"+i+":"})}</div>`}).join("");
  el.innerHTML=`<a class="back" href="#materias">← Materias</a><div class="rhero" style="--ac:${ACOL[m.area]||"var(--mute)"}"><div><div class="rh-area"><i></i>${esc(m.area)} · ${esc(NIVEL[m.nivel]?NIVEL[m.nivel][0]:"")}</div><h2>${esc(m.t)}</h2><p class="lede" style="margin-top:4px">${md(m.nota||"")}</p>
    <p class="rh-meta">${status?status+" · ":""}${esc(ETAPA_C[m.etapa]||"")}${m.varia?" · varía entre carreras":""} · ${(m.camino||[]).length} ${(m.camino||[]).length===1?"paso":"pasos"}, ${nf(m.costo.paginas)} pág., unas ${nf(m.costo.horas)} h</p></div></div>
    ${mpAddHTML("materia:"+m.id)}
    ${fi.arriba}
    ${(m.primera_vuelta||[]).length?`<h3 class="sub-h">Primera vuelta guiada</h3><p class="small mute" style="margin:0 0 6px">Opcional, antes del camino: un libro guiado para entrar de a poco.</p>${list(m.primera_vuelta,{pre:"bv:",opt:true})}`:""}
    <h3 class="sub-h">El camino</h3><p class="small mute" style="margin:0 0 6px">En orden. Cada paso se abre acá mismo; marcarlo lo marca en todos los destinos y planes que lo leen.</p>${list(m.camino||[],{})}
    ${(m.opcionales||[]).length?`<h3 class="sub-h">Opcionales</h3>${list(m.opcionales,{pre:"bo:",opt:true})}`:""}
    ${(m.repaso||[]).length?`<h3 class="sub-h">Repaso</h3><p class="small mute" style="margin:0 0 6px">Repite algo que el camino supone. No entra por madurez en el aconsejado de ningún destino ni plan: si algo la usa, está en su mínimo como cualquier paso.</p>${list(m.repaso,{pre:"br:",opt:true})}`:""}
    ${alts?`<h3 class="sub-h">Vale igual</h3><p class="small mute" style="margin:0">Otros caminos por la misma materia: si hacés uno entero, la materia cuenta como hecha y cumple lo que los destinos y los planes le piden.</p>${alts}`:""}
    ${fi.abajo}${comoLibroHTML(m)}`}
// The four books read as a materia (Munkres, Davey–Priestley, Leinster, Stein–Shakarchi II: `materias` of
// data/destinos.json): what the book takes as known, and the texts of the routes that led to it (data/destinos/materias.json).
function comoLibroHTML(m){if(!DESTS||!DESTS.materias||!DESTS.materias[m.id])return"";
  if(!DMAT){loadDestMaterias().then(()=>{if(document.body.dataset.cur==="materias"&&BASE_ON===m.id)renderBase()},()=>netFail("No se pudo cargar lo que supone el libro de esta materia.",()=>renderBase()));return'<p class="small mute">Cargando…</p>'}
  const x=DMAT[m.id];if(!x)return"";return `<h3 class="sub-h">Qué supone el libro</h3><div class="ficha dcontrato">${contratoHTML(x.contrato)}</div>${(x.textos||[]).length?`<h3 class="sub-h">Sobre esta materia, como destino</h3>${textosRutaHTML(x.textos,{open:OPEN})}`:""}`}
// The ficha of a materia (FICHAS, loaded with the first materia page; DECISIONES-V3.md, section 16), in rows, in two
// parts that go above and below its pieces (`arriba`, `abajo`). Above: its level and why; the route whose goal it is part
// of; its syllabus, each topic with the programs that take it; «al terminar podés»; its texts with their labels; «Pide»
// (what it needs of other materias, whole or in part, with what you marked); and its hours, from scratch and from where
// you are. Below: «La piden» (the exams, with their mark and source, and what each also asks that the path does not
// bring); «Abre» (the materias and routes that ask for it); the routes that pass through it; its exam problems by class;
// «¿Ya la tenés?» (three problems of different exams, of a general qualifying exam first, and its key results, before
// marking that your degree covered it); and «con qué corregirte». `o`: the progress on or not, the coverage, the covered
// materias and whether the texts of its path are loaded.
function fichaHTML(m,o){const again=()=>{if(document.body.dataset.cur==="materias"&&BASE_ON===m.id)renderBase()};
  if(!FICHAS){loadFichas().then(again,()=>netFail("No se pudo cargar la ficha de la materia.",again));return{arriba:'<p class="small mute">Cargando la ficha…</p>',abajo:""}}
  const f=FICHAS[m.id];if(!f)return{arriba:"",abajo:""};const {on,cov,cub,covered,ready}=o,progs=EXAMS&&EXAMS.programas,cam=m.camino||[];
  const row=(k,h,c)=>h?`<div class="ul${c?" "+c:""}"><span class="k">${k}</span><div class="rds">${h}</div></div>`:"",p=x=>`<p class="small" style="margin:0">${x}</p>`;
  const mlink=id=>MAT[id]?`<a href="#materia/${esc(id)}">${esc(MAT[id].t)}</a>`:esc(id);
  // what is there: what you marked, what it covers and the paths of the materias your degree covered
  const have=on?haveDe(cov,cub):new Set(),hv=k=>have.has(k),hecha=k=>on&&hv(k)?' <span class="st ok">hecha</span>':"",skip=pg=>cov.has(pg);
  // each materia it asks for, whole or in part; last, its own pieces outside its path that the path needs, with their role
  const rol=k=>{const r=ROL_SUYO[matCardKey(m,k).slice(0,2)];return r?` <span class="mute">(${r})</span>`:""};
  const reqLi=x=>{const os=mOpts("m:"+x.m),ks=x.entera?[...(os[x.forma||0]||[]),...(x.ademas||[])]:(x.piezas||[]),d=ks.filter(hv).length,ok=on&&ks.length&&d===ks.length;
    return `<li${ok?' class="ok"':""}>${x.m===m.id?`Esta misma materia, fuera de su camino: ${listY(x.piezas.map(k=>pieceA(k,null)+rol(k)+hecha(k)))}`:`${mlink(x.m)}: ${x.entera?(x.forma?"entera, por otro camino":"entera"):`en parte, ${listY(x.piezas.map(k=>pieceA(k,null)+hecha(k)))}`}${x.ademas?`, y además ${listY(x.ademas.map(k=>pieceA(k,null)+hecha(k)))}`:""}`}${on?(ok?' <span class="st ok">cumplida</span>':d?` <span class="ch">${d} de ${ks.length}</span>`:""):""}</li>`};
  const req=xs=>`<ul class="tl small">${xs.map(reqLi).join("")}</ul>`,pide=f.pide||[],acon=f.aconseja||[];
  const book=r=>`<li>${md(r.t)}${r.papel?` <span class="mute">(${esc(PAPEL_T[r.papel]||r.papel)})</span>`:""} ${bookTags(r)}</li>`;
  // the books its tramos are of, when it is part of a book read as a destination (`meta`: until stage D, the routes whose
  // goal it was part of): each to its destination's page
  const libros=f.meta&&f.meta.length?[...new Set(cam.map(libroDe).filter(Boolean))].map(b=>{const d=destinoDeLibro(b),t=tramoOf(cam.find(k=>libroDe(k)===b));return d&&d.d?`<a href="#destino/${esc(d.d)}">${md(DESTS.libros[d.d].t)}</a>`:t?md(String(t.r.bname||b)):esc(b)}):[];
  // the hours from where you are: the materia with what is there (desdeCero), and how much of it is what it asks before
  let falta="";if(on&&have.size){const dz=desdeCero(cam,have,skip),own=new Set(cam),pre=ks=>costoDe([...ks].filter(k=>!own.has(k)),skip).horas;falta=faltaTxt(dz,pre(dz.mn),pre(dz.ac))}
  // what it opens: the materias that need it or advise it (until stage D, also the routes that asked for it or consulted
  // it; the plans that pass through it have their own row)
  const ab=abreDe(m.id),mats=xs=>listY(xs.map(x=>`${mlink(x.m)}${x.como==="entera"?"":` <span class="mute">(${x.como==="eq"?"o lo que vale igual":"en parte"})</span>`}`));
  const abre=[ab.pide.length?p(`La necesitan: ${mats(ab.pide)}.`):"",ab.aconseja.length?p(`La aconsejan antes: ${mats(ab.aconseja)}.`):""].join("");
  const pas=planesPorMateria(m.id);
  // «¿Ya la tenés?»: three problems of its path from different exams, of a general qualifying exam first (yaProbs, with
  // the class of each from the ficha), with their topic and solution behind a click; and its key results
  const CL=new Map();for(const [c,xs] of Object.entries(f.problemas||{}))for(const [k,j] of xs)CL.set(k+"|"+j,c);
  const groups=ready?cam.map(probsOf):[],clOf=new Map();groups.forEach((ps,i)=>ps.forEach((x,j)=>clOf.set(x,CL.get(cam[i]+"|"+j))));
  const probs=ready?yaProbs(groups,x=>clOf.get(x)):[],ct=c=>(((EXAMS&&EXAMS.clases)||{})[c]||{}).t;
  const claves=[];for(const k of cam){const x=isL(k)?lecFull(k.slice(2)):(tramoOf(k)||{}).r||{};if((x.clave||[]).length&&claves.length<4)claves.push([k,x.clave[0]])}
  const ya=`<p class="small" style="margin:0">Antes de marcar que la cubrió tu carrera, probá ${probs.length?"algún problema de examen de sus pasos":"reescribir sin el libro algún resultado clave"}: si sale, queda como repaso.</p>${probs.length?`<ul class="tl small ya-p">${probs.map(x=>`<li>${probA(x)}${ct(clOf.get(x))?` <span class="mute">· ${esc(claseT(ct(clOf.get(x))))}</span>`:""}${x.x||x.sol?`<details class="more px"><summary>Ver el tema${x.sol?" y la solución":""}</summary><p class="small">${x.x?md(x.x):""}${x.sol&&/^https:\/\//.test(x.sol)?`${x.x?" · ":""}<a href="${esc(x.sol)}" target="_blank" rel="noopener">solución</a>`:""}</p></details>`:""}</li>`).join("")}</ul>`:ready?"":'<p class="small mute">Cargando…</p>'}${claves.length?`<p class="small" style="margin:6px 0 2px">Resultados clave:</p><ul class="tl small">${claves.map(([k,c])=>`<li>${md(c)} <span class="mute">(${md(pieceShort(k))})</span></li>`).join("")}</ul>`:LECD?"":'<p class="small mute">Cargando…</p>'}${on?`<label class="chk"><input type="checkbox" data-cubre="${esc(m.id)}"${covered?" checked":""}${PROG.mode==="ro"?" disabled":""}> La cubrió mi carrera: queda como repaso</label>`:""}`;
  return{arriba:`<div class="ficha">${row("Nivel",p(`${esc(NIVEL_DE[m.nivel]||"")}: ${md(f.nivel_por)}.${f.borde?" Está en el borde, entre 2,5 y 3 de 5: algunos programas no la piden.":""}`))}
    ${libros.length?row("Libro destino",p(`Sus tramos son de ${listY(libros)}.`)):""}
    ${(f.temario||[]).length?row("Temario",`<ul class="tl small">${f.temario.map(x=>`<li>${temaHTML(x,progs)}</li>`).join("")}</ul>`):""}
    ${(f.al_terminar||[]).length?row("Al terminar podés",`<ul class="tl small">${f.al_terminar.map(x=>`<li>${md(x)}</li>`).join("")}</ul>`):""}
    ${row("Textos",`${f.canon?`<p class="small" style="margin:0 0 4px">Texto canónico: ${md(f.canon)}.</p>`:""}<ul class="tl small">${(f.textos||[]).map(book).join("")}</ul>`)}
    ${row("Pide",pide.length||acon.length?`${pide.length?`<p class="small" style="margin:0 0 2px">Imprescindible:</p>${req(pide)}`:""}${acon.length?`<p class="small mute" style="margin:4px 0 2px">Aconsejado antes, no imprescindible:</p>${req(acon)}`:""}`:p("Nada de otras materias: se puede empezar por acá."))}
    ${row("Horas",`${p(horasTxt(f))}${falta?`<p class="small" style="margin:4px 0 0">${falta}</p>`:""}`)}</div>`,
    abajo:`<h3 class="sub-h">Exámenes, correlativas y verificación</h3><div class="ficha">${row("La piden",`<p class="small mute" style="margin:0 0 4px">${examenesTxt(f,progs)}</p>${pidenHTML(f,progs,hecha)}`)}
    ${row("Abre",abre||p("Todavía no la pide ninguna otra materia."))}
    ${pas.length?row("Planes que pasan por acá",p(`Leen sus pasos: ${listY(pas.map(x=>`${planA(x.p.id)}${x.n===cam.length?"":` <span class="mute">(${x.n} de ${cam.length} ${cam.length===1?"paso":"pasos"})</span>`}`))}.`)):""}
    ${row("Verificación",p(verifTxt(f,EXAMS&&EXAMS.clases)))}
    ${row("¿Ya la tenés?",ya)}
    ${row("Con qué corregirte",(f.corregir||[]).length?`<ul class="tl small">${f.corregir.map(book).join("")}</ul>`:'<p class="small mute" style="margin:0">Ninguno de sus libros trae soluciones: conviene un grupo de estudio o alguien que lea tus pruebas.</p>')}</div>`}}
// How to see the base: by materia, or in the order of one of the suggested ways through the core (BASE.recorridos, from
// the generator), in blocks of about twelve weeks at the hours per week of «Mi plan».
function baseRecId(){const R=(BASE&&BASE.recorridos)||[],id=perfil().baseRec;return R.some(r=>r.id===id)?id:(R[0]&&R[0].id)}
const baseVista=()=>perfil().baseVista==="recorrido"&&((BASE&&BASE.recorridos)||[]).length?"recorrido":"materias";
function baseSwitch(){const R=(BASE&&BASE.recorridos)||[];if(!R.length)return"";const v=baseVista(),rid=baseRecId();
  return `<div class="bview"><p class="small mute">Ver la base por materias, o en el orden de un recorrido sugerido por el núcleo: cada uno respeta lo que pide cada paso antes y, dentro de cada materia, su orden.</p>
    <div class="aopts" role="group" aria-label="Cómo ver la base"><button type="button" class="tab" data-basevista="materias" aria-pressed="${v==="materias"}">Por materias</button>${R.map(r=>`<button type="button" class="tab" data-baserec="${esc(r.id)}" aria-pressed="${v==="recorrido"&&r.id===rid}">${esc(r.t)}</button>`).join("")}</div></div>`}
function recHTML(cub,on,cov){const R=(BASE&&BASE.recorridos)||[];if(!R.length)return"";const rid=baseRecId(),rec=R.find(r=>r.id===rid),hs=+(perfil().horas||10),target=Math.max(80,hs*12);
  const mat=k=>matOf(k)||(MAT_OF[k]?MAT[MAT_OF[k]]:null);
  const tandas=[];let cur=null;
  for(const k of rec.pasos){const h=pieceHours(k);if(!cur||(cur.h+h>target*1.15&&cur.h>=target*0.6)){cur={h:0,ks:[]};tandas.push(cur)}cur.ks.push([k,h]);cur.h+=h}
  const st=k=>{const m=mat(k);return m&&cub[m.id]?"cub":baseDoneK(k,cov)?"ok":""},now=on?tandas.findIndex(t=>t.ks.some(([k])=>!st(k))):-1;
  const li=([k,h])=>{const s=st(k),m=mat(k);return `<li class="rec-i${s?" done":""}"><span class="rec-m small mute">${m?`<a href="#materia/${esc(m.id)}">${esc(m.t)}</a>`:""} · unas ${nf(Math.round(h))} h${s==="cub"?" · la cubrió tu carrera":""}</span>${pieceCard(k,{pre:"rec:",cov})}</li>`};
  const tanda=(t,j)=>{const ms=[];for(const [k,h] of t.ks){const m=mat(k);if(!m)continue;let x=ms.find(y=>y.m===m);if(!x){x={m,n:0,h:0};ms.push(x)}x.n++;x.h+=h}
    const names=ms.map((x,i)=>i?lowF(x.m.t):x.m.t),nm=names.length>3?`${names.slice(0,3).join(", ")} y ${names.length-3} más`:listY(names);
    const et=[...new Set(ms.map(x=>x.m.etapa))].map(e=>ETAPA_C[e]).filter(Boolean),dn=t.ks.filter(([k])=>st(k)).length,full=on&&dn===t.ks.length,key="rec:"+rid+":"+j,open=OPEN[key]??(j===Math.max(now,0));
    return `<details class="unit tanda${full?" done":""}" data-key="${esc(key)}"${open?" open":""}><summary><span class="sn${full?" ok":""}">${full?IC.ok:j+1}</span><span class="ut"><b>Tanda ${j+1}: ${md(nm)}</b><span class="tm2">${ms.map(x=>`${esc(x.m.t)}, ${x.n} ${x.n===1?"paso":"pasos"} (unas ${nf(Math.round(x.h))} h)`).join(" · ")}</span><span class="chs">${j===now?'<span class="ch now">te toca</span>':""}${on&&dn&&!full?`<span class="ch">${dn} de ${t.ks.length} hechos</span>`:""}${et.map(e=>`<span class="ch">${esc(e)}</span>`).join("")}</span></span><span class="upg">unas ${nf(Math.round(t.h))} h</span></summary><div class="ub"><ul class="rec-l">${t.ks.map(li).join("")}</ul></div></details>`};
  return `<div class="rec"><p class="small" style="margin:10px 0 2px;max-width:72ch">${md(rec.x)}</p>
    <p class="small mute" style="max-width:72ch;margin:0 0 12px">${tandas.length} tandas de unas ${nf(target)} h, unos tres meses cada una a ${hs} h por semana (las horas se cambian en <a href="#mi-plan">Mi plan</a>). Para estudiarlo así, cada materia tiene «+ a mi plan».</p>
    <div class="units">${tandas.map(tanda).join("")}</div></div>`}
document.addEventListener("click",e=>{const b=e.target.closest("[data-baserec],[data-basevista]");if(!b)return;const r=b.dataset.baserec,p=r?{baseRec:r,baseVista:"recorrido"}:{baseVista:"materias"};
  PROG.data={...(PROG.data||emptyData()),perfil:{...perfil(),...p}};renderBase();scheduleSave();const again=document.querySelector(r?`[data-baserec="${CSS.escape(r)}"]`:"[data-basevista]");if(again)again.focus({preventScroll:true})});
