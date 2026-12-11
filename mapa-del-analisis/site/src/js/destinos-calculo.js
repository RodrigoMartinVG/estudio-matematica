// Los destinos y los planes sugeridos (modelo v4, etapa D), lo puro: adónde llevan los enlaces viejos a una ruta
// (#ruta/<id>), lo que cada paso de un plan suma después de los anteriores (cadenaDe, la `cadena` de progtool/planes.py),
// los pasos del plan del examen para los programas que elegiste, la lista de un destino en orden y los textos que las
// rutas les dejaron a los destinos y a los planes (progtool/rutas_destino.json). Lo que toca el DOM está en destinos.js.
//
// The data: data/destinos.json and data/planes.json are small indexes, loaded after the first paint; each destination
// (data/destinos/<libro>.json) and each plan (data/planes/<id>.json) loads whole when its page opens. A step of a plan
// carries its pieces (`R`) and the forms it prefers, so the page computes it again with what is there before: from
// nothing it gives the generator's figures (the tests check every plan), and with your progress, what is left.

let DESTS=null,PLANS=null;  // the two indexes, once loaded
const DEST_FULL={},PLAN_FULL={};  // destinations and plans, whole, as they load
// The book a tramo is of: its id starts with the book's («t:hatcher:1.3»).
const libroDe=k=>k&&k[0]==="t"?k.slice(2).split(":")[0]:null;
// Where a book is read as a destination: its own page, the page of the book it is a part of (Bump, in Hall's), or the
// page of the materia it is read as (Munkres, Davey–Priestley, Leinster and Stein–Shakarchi II): {d} or {m}.
function destinoDeLibro(b){if(!DESTS||!b)return null;if(DESTS.libros[b])return{d:b};
  for(const [x,e] of Object.entries(DESTS.libros))if((e.partes||[]).includes(b))return{d:x};
  for(const [m,e] of Object.entries(DESTS.materias||{}))if(e.libro===b)return{m};return null}
// The address of a piece (without «#»): a reading, in its materia; a tramo, in its book's destination (before the index
// loads, the book's own address, which the page sends on once it knows).
function pieceHash(k){if(isL(k)){const m=matOf(k);return m?`materia/${m.id}/${k.slice(2)}`:"materias"}
  const b=libroDe(k),d=destinoDeLibro(b);return d&&d.m?`materia/${d.m}/${k}`:`destino/${d?d.d:b}/${k}`}
// The plans some routes lead to (`rutas` of data/planes.json), each once, in the order of the routes.
const planesDeRutas=rids=>{const out=[];for(const r of rids){const l=(((PLANS&&PLANS.rutas)||{})[r]||{}).lleva_a||"";if(l.startsWith("plan:")&&!out.includes(l.slice(5)))out.push(l.slice(5))}return out};
// Where an old link to a route goes (#ruta/<id>[/<sub>]): the plan, destination or materia its route leads to (`rutas` of
// data/planes.json, from progtool/rutas_destino.json). `sub` is what followed the route's id: a reading's id or a unit's
// number (the piece, opened there), a tramo's id or «meta:<num>», the route view's key for a tramo (the tramo, in its
// book's destination). Null while the index has not loaded, or for a route it does not know.
function rutaHash(rid,sub){const x=PLANS&&PLANS.rutas&&PLANS.rutas[rid];if(!x)return null;
  const i=x.lleva_a.indexOf(":"),kind=x.lleva_a.slice(0,i),id=x.lleva_a.slice(i+1),base=(kind==="plan"?"plan/":kind==="destino"?"destino/":"materia/")+id;
  if(!sub)return base;const q=PROGS.find(p=>p.id===rid);if(!q)return base;
  const u=q.units.find(x=>x.lectura===sub||String(x.n)===String(sub)),rows=(q.next&&q.next.rows)||q.tramos||[];
  const r=!u&&rows.find(x=>x.id===sub||metaKey(q,x)===q.id+":"+sub);
  if(r)return pieceHash("t:"+r.id);if(!u)return base;
  return kind==="materia"?`materia/${id}/${u.lectura}`:`${base}/l:${u.lectura}`}

// The families of the plans (`familia` of progtool/planes.json), in the order of the tree: their name, and the area of
// the site whose colour they take (data/indice.json, `areas`).
const FAMILIAS=[["analisis","Análisis","analisis"],["geometria-topologia","Geometría y topología","topologia"],["algebra","Álgebra","algebra"],["numeros","Teoría de números","numeros"],["logica","Lógica","fundamentos"],["combinatoria","Combinatoria","combinatoria"]];
const famDe=f=>FAMILIAS.find(x=>x[0]===f)||null;

// ---------- the cost of a step and of a chain ----------

const conCero=R=>R.some(r=>r===CERO_K||(isM(r)&&mOpts(r).some(f=>f.includes(CERO_K))));
const pagesOfSet=S=>{const s=new Set();for(const k of S)for(const p of pageHrs(k).keys())s.add(p);return s};
const sameSet=(a,b)=>a===b||(a.size===b.size&&[...a].every(x=>b.has(x)));
// What goal R adds after what is there (the generator's `Planes.desde`): `U` in the minimum and `UA` in the advised cost,
// each page once; `skip`, pages already read besides. The two sets (mn and ac include what was there already, as the
// generator's do), the review of each mode (rm, ra: only what is new), and the pages and hours each mode adds.
function pasoDe(R,prefer,U,UA,skip){U=U||new Set();UA=UA||U;const pf=new Set(prefer||[]);
  const a=aconsejadoDe(R,U,pf,new Map());let ac=a.ac,ra=a.ra;
  if(!sameSet(U,UA)){const b=aconsejadoDe(R,UA,pf,new Map());ac=b.ac;ra=b.ra}
  const mn=new Set(a.mn);ac=new Set(ac);
  if(conCero(R)){if(!U.has(CERO_K))mn.add(CERO_K);if(!UA.has(CERO_K))ac.add(CERO_K)}
  const rm=new Set([...a.rm].filter(k=>!U.has(k))),rv=new Set([...ra].filter(k=>!UA.has(k)&&!ac.has(k)));
  const sk=S=>{const pg=pagesOfSet(S);return p=>pg.has(p)||!!(skip&&skip(p))};
  return{mn,ac,rm,ra:rv,minimo:costoDe(mn,sk(U)),aconsejado:costoDe(ac,sk(UA)),
    repaso:{minimo:costoDe(rm,sk(new Set([...U,...mn]))).horas,aconsejado:costoDe(rv,sk(new Set([...UA,...ac]))).horas}}}
// A chain of steps (the generator's `Planes.cadena`), as data/planes/<id>.json gives them (`cadena`: what the plan
// extends and its own steps), each after the earlier ones: what it adds in each mode (`nuevos`), its review, the running
// totals. A step of stage E adds nothing. `have`: what is there before (nothing, or your progress); `skip`: pages read.
function cadenaDe(rows,have,skip){let U=new Set(have||[]),UA=new Set(have||[]),cm=0,ca=0;const pasos=[];
  for(const r of rows){if(r.etapa_e||!r.R){pasos.push({r,e:true});continue}
    const z=pasoDe(r.R,r.prefer,U,UA,skip);cm+=z.minimo.horas;ca+=z.aconsejado.horas;
    pasos.push({r,...z,nuevos:{minimo:new Set([...z.mn].filter(k=>!U.has(k))),aconsejado:new Set([...z.ac].filter(k=>!UA.has(k)))},acumulado:{minimo:cm,aconsejado:ca}});
    U=new Set([...U,...z.mn]);UA=new Set([...UA,...z.ac])}
  return{pasos,minimo:cm,aconsejado:ca,U,UA}}
// The steps of the exam plan for the chosen programs (the generator's `examen_out`): the blocks in the order of its rule
// (`orden`: groups read in parallel), each up to what all the programs that evaluate it ask («lo común», destinoDe and
// fueraDe, as #examen shows it); a block none of them evaluates is left out. `B`: the blocks of data/examenes.json;
// `marca(p, m)` and `fuera(p, m)`, as examen.js has them.
function examenFilas(regla,B,sel,marca,fuera){const rows=[];
  (regla.orden||[]).forEach((g,i)=>{const ps=g.map(id=>B.find(x=>x.id===id)).filter(Boolean).map(b=>{const d=destinoDe(b.materias||[],sel,marca);if(!d.evalua.length)return null;
      const F=fueraDe(b.materias||[],d.evalua,fuera);return{b,d,F,R:[...d.comun.map(m=>"m:"+m),...F.comun]}}).filter(Boolean);
    if(!ps.length)return;
    rows.push({plan:"examen",id:`bloques-${i+1}`,t:ps.map(x=>x.b.t).join(" ∥ "),tipo:ps.length>1?"en_paralelo":"d",R:[...new Set(ps.flatMap(x=>x.R))],prefer:[],
      bloques:ps.map(x=>({id:x.b.id,t:x.b.t,R:x.R,comun:x.d.comun,algunos:x.d.algunos.map(a=>a.m),fuera:x.F.piezas.map(f=>f.k),evalua:x.d.evalua}))})});
  return rows}
// «Todo» lo que piden, after «lo común»: every block's materias and the pieces asked outside them, preferring the forms
// «lo común» took (so it never costs less), from nothing (the generator's `todo`). Since stage E (A6) it carries apart
// the materias alone (`materias`) and what the pieces asked outside them add to that (`fuera`), in hours: both add up
// to «todo».
function examenTodo(rows,U){const R=[...new Set(rows.flatMap(r=>r.bloques.flatMap(b=>[...b.comun,...b.algunos].map(m=>"m:"+m).concat(b.fuera))))];
  const T=pasoDe(R,[...U],new Set(),new Set()),M=pasoDe(R.filter(k=>k.startsWith("m:")),[...U],new Set(),new Set());
  T.materias={minimo:M.minimo.horas,aconsejado:M.aconsejado.horas};T.fuera={minimo:T.minimo.horas-M.minimo.horas,aconsejado:T.aconsejado.horas-M.aconsejado.horas};return T}

// ---------- a destination ----------

// The pieces of a set in an order to read them: each after what it requires (usa and madurez, fuerte; a requirement to a
// materia or an equivalence, through the forms that are in the set), starting from `first` in its order (a book's own
// tramos, in the book's order) and then the rest. Lenguaje y demostración, when it is there, first.
function ordenPiezas(S,first){const out=[],seen=new Set();
  const visit=k=>{if(seen.has(k)||!S.has(k))return;seen.add(k);
    for(const [z,w,t] of reqOf(k)){if(w!=="fuerte"||t==="consulta")continue;for(const y of isM(z)?mOpts(z).flat():[z])visit(y)}out.push(k)};
  visit(CERO_K);(first||[]).forEach(visit);[...S].sort().forEach(visit);return out}
// A destination's list in one mode, from nothing: the minimum or the advised cost, in order, with its stops (each after
// the piece where it ends) and its review apart. Your progress shows on each piece, not by leaving it out. `x`:
// data/destinos/<libro>.json. Since stage E, also apart, its optional tramos (`opcionales`: optional in their materia,
// and no piece of the book uses them), which do not count, as in a materia; one that the list brings anyway stays there.
function destinoLista(x,modo){const z=pasoDe(x.piezas,[]),S=modo==="aconsejado"?z.ac:z.mn,rv=modo==="aconsejado"?z.ra:z.rm,lista=ordenPiezas(S,x.piezas),repaso=ordenPiezas(rv,[]);
  return{z,lista,repaso,opcionales:(x.opcionales||[]).filter(k=>!S.has(k)&&!rv.has(k)),paradas:(x.paradas||[]).filter(p=>lista.includes(p.hasta))}}
// The context its pieces are shown in, like a route's (tipoRowHTML, porQueHTML, tipoChipHTML): how each mode marks them
// and why each is there.
const destinoCtx=(b,x,z,modo)=>({id:"destino:"+b,units:[],next:null,tipos:(x.tipos||{})[modo]||{},por_que:x.por_que||{},cierre:[...z.mn],cierre_aconsejado:modo==="aconsejado"?[...z.ac].filter(k=>!z.mn.has(k)):[]});

// ---------- texts ----------

// Figures: «unas N h» when the two modes coincide, «mínimo, unas N h · aconsejado, unas M h» when not.
const dosCifras=(mn,ac)=>ac>mn?`mínimo, unas ${nf(mn)} h · aconsejado, unas ${nf(ac)} h`:`unas ${nf(mn)} h`;
// What one step adds: the two figures also when the advised one is the smaller (part of what the step asks for came
// earlier, advised), so that the step's figures add up to the totals so far.
const sumaCifras=(mn,ac)=>ac!==mn?`mínimo, unas ${nf(mn)} h · aconsejado, unas ${nf(ac)} h`:`unas ${nf(mn)} h`;
// The texts a route left to a destination or a plan (`textos`: {ruta, campo, x, lectura?, i?}), each where the route's
// page had it, grouped by route: its title and goal, lede, «Qué estudia esta matemática», the notes, the grid by phases,
// the notes on its readings, the exams to practise, «Después de…», other paths, books in the same style, what to get and
// the footnote. `skip`: fields shown elsewhere on the page (the first route's lede, in the header). Nothing is dropped.
function textosRutaHTML(textos,o={}){const by=new Map();for(const t of textos||[])(by.get(t.ruta)||by.set(t.ruta,[]).get(t.ruta)).push(t);
  return [...by].map(([rid,ts],gi)=>{const one=c=>ts.find(t=>t.campo===c),all=c=>ts.filter(t=>t.campo===c),v=c=>(one(c)||{}).x;
    const g=v("goal_short")||"el libro",skip=gi===0?new Set(o.skip||[]):new Set();
    const units=all("units"),after=all("after"),nx=v("next"),ph=v("phases");
    const uRow=t=>{const u=t.x||{};return `<li><b>${pieceA("l:"+t.lectura,null)}</b>${u.opt?' <span class="tag">opcional</span>':""}${u.primera_vuelta?' <span class="tag">primera vuelta</span>':""}${textRow(`Para ${g}`,u.uses)}${textRow("Al terminar deberías poder",u.obj,"obj")}${textRow("Para organizarte",u.nota)}${textRow("De qué se trata",u.trata)}${textRow("En la carrera",u.carrera)}</li>`};
    const cell=c=>{const k=(c.l||[])[0],inner=`<b>${md(c.t)}</b>${c.m?`<span>${md(c.m)}</span>`:""}${c.s?`<small>${md(c.s)}</small>`:""}`;return k?`<a class="ph ${esc(c.k||"a1")}" href="#${esc(pieceHash("l:"+k))}">${inner}</a>`:`<div class="ph ${esc(c.k||"a1")}">${inner}</div>`};
    const phases=ph?`<details class="phd" data-key="ph:${esc(rid)}"${o.open&&o.open["ph:"+rid]?" open":""}><summary class="sub-h">El plan por fases</summary><div class="phases" role="table" aria-label="Plan por fases" style="--cols:${ph.cols.length}"><div class="ph-h"></div>${ph.cols.map(c=>`<div class="ph-h">${md(c)}</div>`).join("")}${ph.lanes.map(l=>`<div class="ph-l">${md(l.name)}</div>${l.cells.map(c=>c?cell(c):'<div class="ph empty"></div>').join("")}`).join("")}</div><div class="phm">${ph.cols.map((col,ci)=>{const cs=ph.lanes.map(l=>[l,l.cells[ci]]).filter(x=>x[1]);return cs.length?`<div class="phm-c"><div class="ph-h">${md(col)}</div>${cs.map(([l,c])=>cell({...c,s:[c.s,l.name].filter(Boolean).join(" · ")})).join("")}</div>`:""}).join("")}</div></details>`:"";
    const head=v("title")?`<h3 class="sub-h dtx-t">${md(v("title"))}</h3>${v("goal")?`<p class="small mute dtx-g">Meta: ${md(v("goal"))}${v("goal_short")&&!String(v("goal")).includes(v("goal_short"))?` (${md(v("goal_short"))})`:""}</p>`:""}`:"";
    const body=[
      !skip.has("lede")&&v("lede")?`<p class="lede">${md(v("lede"))}</p>`:"",
      (v("divulga")||[]).length?`<details class="more divulga" data-key="dv:${esc(rid)}"${o.open&&o.open["dv:"+rid]?" open":""}><summary>Qué estudia esta matemática, contado para empezar</summary>${v("divulga").map(x=>`<p>${md(x)}</p>`).join("")}</details>`:"",
      v("note")?`<details class="more" data-key="nt:${esc(rid)}"${o.open&&o.open["nt:"+rid]?" open":""}><summary>Más sobre este recorrido</summary><p class="small mute">${md(v("note"))}</p></details>`:"",
      v("carrera")?`<p class="small mute">Las notas de cada lectura dicen qué materia de la carrera la acompaña (${md(v("carrera"))}).</p>`:"",
      nx?`<p class="small dtx-nx"><b>${md(nx.title||"")}</b>${(nx.tramos||[]).length?`: ${nx.tramos.length} ${nx.tramos.length===1?"tramo":"tramos"}, cada uno en la lista de su destino.`:""}</p>`:"",
      phases,
      units.length?`<details class="more" data-key="un:${esc(rid)}"${o.open&&o.open["un:"+rid]?" open":""}><summary>Notas sobre sus lecturas (${units.length})</summary><ul class="tl dtx-u">${units.map(uRow).join("")}</ul></details>`:"",
      (v("examenes")||[]).length?`<h4 class="dtx-h">Para practicar: exámenes y temarios de posgrado</h4><div class="after">${v("examenes").map(e=>`<div class="bk2"><b>${/^https:\/\//.test(e.url||"")?`<a href="${esc(e.url)}" target="_blank" rel="noopener">${md(e.t)}</a>`:md(e.t)}</b><p>${md(e.x)}</p></div>`).join("")}</div>`:"",
      after.length?`<h4 class="dtx-h">Después de ${md(g)}</h4><div class="after">${after.map(t=>`<div class="bk2"><b>${md(t.x.t)}</b><p>${md(t.x.x)}</p></div>`).join("")}</div>`:"",
      (v("alternatives")||[]).length?`<h4 class="dtx-h">Otros caminos</h4><div class="two">${v("alternatives").map(a=>`<div class="panel"><h3>${md(a.t)}</h3><p>${md(a.x)}</p></div>`).join("")}</div>`:"",
      (v("similar")||[]).length?`<h4 class="dtx-h">${md(v("similar_title")||"Libros del mismo estilo")}</h4><div class="lv3">${v("similar").map(c=>`<div><h4>${md(c.t)}</h4><ul>${c.items.map(x=>`<li>${md(x)}</li>`).join("")}</ul></div>`).join("")}</div>`:"",
      v("buy")?`<p class="alt" style="margin-top:10px"><b>Para conseguir:</b> ${md(v("buy"))}</p>`:"",
      v("footnote")?`<p class="small mute" style="margin-top:14px">${md(v("footnote"))}</p>`:""].join("");
    return head||body?`<section class="dtx">${head}${body}</section>`:""}).join("")}
