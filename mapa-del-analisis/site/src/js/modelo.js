// El modelo v3 (DISENO-MODELO-V3.md): las rutas, las lecturas, las materias y el grafo de requisitos que trae
// data/indice.json (setModel), y lo que se calcula de ellos: el cierre de una pieza (closureOf) con el requisito a una
// materia (pickOpt), dónde vive cada pieza (matOf, homeRoute, pieceGo), sus páginas (piecePages, indexPages, coverage),
// su estado (pieceStatus), las áreas y las respuestas de «Por dónde empezar» (perfil). El progreso vive en PROG; guardarlo
// es de progreso.js. Archivo puro: no toca el DOM y lo cargan las pruebas.
// Las rutas de data/indice.json (y su detalle, de data/rutas/), la que está abierta y la base.

let PROGS=[],progOn=0,BASE=null;
// A piece is a reading («l:<lectura>») or a goal tramo («t:<tramo>»). data/indice.json brings every reading's index fields
// (LEC), the materias (MATS), the equivalences (EQ: two or more readings of one topic at one level, model v4) and what
// each piece requires (GR: [[piece, weight]], of type `usa`; [piece, "fuerte", "libro"], the tramo before it in its book,
// also `usa`; or [piece, weight, "madurez"|"consulta"], the other two types). A route's units are numbered by their
// position; nothing refers to that number.
let LEC={},LECD=null,MATS=[],MAT={},EQ={},GR={},USED={},USES={},MAPA=null,CERO_K="l:lenguaje-y-demostracion",MAT_OF={},REPASO=new Set(),TRAMO_OF=new Map(),NOCUBRE=new Map();
const isL=k=>k[0]==="l";
const reqOf=k=>GR[k]||[];
const lecOf=k=>LEC[k.slice(2)];
const tramoOf=k=>TRAMO_OF.get(k);  // {p, r, i}
// «Lenguaje y demostración» counts only if the answer to «¿Ya escribiste demostraciones?» is «no» or «algunas» (one rule)
const needProofs=()=>["no","algo"].includes(perfil().demostraciones);
// Everything a piece rests on, following fuerte requirements (the same graph as the cost), without the piece itself.
// A requirement can name a materia («m:<id>»): it is met by its path or by any of its alternatives («vale igual»); or an
// equivalence («e:<id>»): it is met by any of its forms. `pickOpt` is the generator's rule: nothing if a way is complete
// (gathered, or `have`); the way that `prefer` (a route's own pieces) completes; the path if no way is started; else the
// way that adds fewest pages (against the pages gathered and, if given, those of `haveSet`). The pieces of review
// (`excl`, the generator's `pick_option`) are never there: a way with one of them is taken only if every way has one,
// and they are not brought.
const isM=k=>k.startsWith("m:")||k.startsWith("e:");
const isE=k=>k.startsWith("e:");
const mOpts=k=>{if(isE(k)){const e=EQ[k.slice(2)];return e?e.formas.map(f=>f.piezas||[]):[]}const m=MAT[k.slice(2)];return m?[m.camino||[],...(m.alternativas||[]).map(a=>a.piezas||[])]:[]};
function pickOpt(m,seen,have,prefer,haveSet,excl){const os0=mOpts(m),hv=have||(()=>false),pf=prefer||new Set(),in_=z=>seen.has(z)||hv(z);
  if(!os0.length||os0.some(o=>o.every(in_)))return[];
  const xo=o=>!!excl&&o.some(z=>excl.has(z)),os=os0.some(o=>!xo(o))?os0.filter(o=>!xo(o)):os0,out=o=>o.filter(z=>!in_(z)&&!(excl&&excl.has(z)));
  for(const o of os)if(o.every(z=>in_(z)||pf.has(z)))return out(o);
  if(!os.some(o=>o.some(in_)))return out(os[0]);
  const hp=new Set();for(const x of seen)for(const pg of piecePages(x))hp.add(pg);if(haveSet)for(const x of haveSet)for(const pg of piecePages(x))hp.add(pg);
  const nw=o=>{const n=new Set();for(const z of o)if(!in_(z))for(const pg of piecePages(z))if(!hp.has(pg))n.add(pg);return n.size};
  let b=0;os.forEach((o,i)=>{if(nw(o)<nw(os[b]))b=i});return out(os[b])}
// Everything a piece rests on, following fuerte requirements (the same graph as the cost), without the piece itself.
// `ctx` ({have, prefer, usa}): what already counts as there (a test), the pieces to prefer, for requirements to a materia
// or an equivalence, and, with `usa`, only the requirements of type `usa` (the minimum); without it, also `madurez`.
const CLC={};
const usaT=t=>!t||t==="libro";
function closureOf(k,ctx){const usa=!!(ctx&&ctx.usa),ck=ctx&&(ctx.have||ctx.prefer)?null:k+(needProofs()?"|p":"")+(usa?"|u":"");if(ck&&CLC[ck])return CLC[ck];const seen=new Set(),todo=[k],mreq=[];
  for(;;){while(todo.length){const x=todo.pop();if(seen.has(x))continue;seen.add(x);for(const [z,w,t] of reqOf(x))if(w==="fuerte"&&(!usa||usaT(t))){if(isM(z)){if(!mreq.includes(z))mreq.push(z)}else todo.push(z)}}
    for(const m of mreq)todo.push(...pickOpt(m,seen,ctx&&ctx.have,ctx&&ctx.prefer));if(!todo.length)break}
  seen.delete(k);if(!needProofs())seen.delete(CERO_K);if(ck)CLC[ck]=seen;return seen}
// The two costs of model v4 (stage A), as the generator computes them (progtool/build_programs.py, section 3b): the
// minimum follows the fuerte requirements of type `usa`; the advised cost, `usa` and `madurez`. A piece of another form of
// an equivalence or of a materia already there is review: apart, not added, it brings nothing and it meets nothing. `closureSet` is the
// generator's `closure` with a set `have` that is not walked (`skip`): the starts included, unit 0 out. Without `usa` (the
// advised cost) it does not follow `madurez` to a piece its materia lists as review (REPASO, stage C). A start can be a
// requirement to a materia or an equivalence (a destination: a materia, a block of the exam), met by the way pickOpt chooses.
// `excl`, the pieces of review: not walked, and they meet no requirement (pickOpt). A requirement to one of them is met
// by what it repeats: a form complete in `have`, or else the form pickOpt chooses of its equivalence, which is walked.
const eqsOf=x=>Object.keys(EQ).filter(id=>EQ[id].formas.some(f=>(f.piezas||[]).includes(x))).map(id=>"e:"+id);
const cubiertaEn=(x,have)=>optKeys().some(z=>{const fs=mOpts(z);return fs.some(f=>f.includes(x))&&fs.some(g=>g.length&&!g.includes(x)&&g.every(k=>have.has(k)))});
function closureSet(starts,have,prefer,usa,skip,excl){const seen=new Set(),todo=starts.filter(x=>!isM(x)),mreq=[...new Set(starts.filter(isM))],hv=x=>have.has(x);
  for(;;){while(todo.length){const x=todo.pop();if(seen.has(x)||(skip&&have.has(x)))continue;
      if(excl&&excl.has(x)){if(!cubiertaEn(x,have))for(const e of eqsOf(x))if(!mreq.includes(e))mreq.push(e);continue}
      seen.add(x);
      for(const [z,w,t] of reqOf(x))if(w==="fuerte"&&(usa?usaT(t):usaT(t)||!REPASO.has(z))){if(isM(z)){if(!mreq.includes(z))mreq.push(z)}else todo.push(z)}}
    for(const m of mreq)todo.push(...pickOpt(m,seen,hv,prefer,have,excl));if(!todo.length)break}
  seen.delete(CERO_K);return seen}
const optKeys=()=>[...MATS.map(m=>"m:"+m.id),...Object.keys(EQ).map(id=>"e:"+id)];
const cmpArr=(a,b)=>{for(let i=0;i<a.length;i++)if(a[i]!==b[i])return a[i]<b[i]?-1:1;return 0};
// The generator's `repaso_de`: the pieces of `cl` that repeat a form already complete in `have`; inside one step, only for
// an equivalence, the form that is the step's own (in `prefer`) or completes first (by `pos`) stays, and the other is review.
// A piece of a materia in a complete way, or that something else uses (type `usa`) from outside its form, is not review.
function repasoDe(cl,have,pos,prefer){const allp=new Set([...have,...cl]),rep=new Set(),pf=prefer||new Set(),P=k=>pos.has(k)?pos.get(k):1<<20;
  for(const z of optKeys()){const forms=mOpts(z).filter(f=>f.length);let done=forms.filter(f=>f.every(k=>have.has(k)));
    if(!done.length){if(!isE(z))continue;const inside=forms.filter(f=>f.every(k=>allp.has(k)));if(!inside.length)continue;
      const key=f=>[f.every(k=>pf.has(k)||have.has(k))?0:1,Math.max(...f.filter(k=>!have.has(k)).map(P)),forms.indexOf(f)];
      done=[inside.reduce((a,b)=>cmpArr(key(b),key(a))<0?b:a)]}
    for(const f of forms){if(done.includes(f)||f.some(k=>have.has(k)))continue;
      for(const k of f){if(!cl.has(k))continue;
        if(!isE(z)){if(done.some(g=>g.includes(k)))continue;let used=false;for(const x of allp)if(!f.includes(x)&&(USES[x]||[]).includes(k)){used=true;break}if(used)continue}
        rep.add(k)}}}
  return rep}
// The generator's `otra_forma`: the materias and equivalences of which k is in a form while another form, one without k,
// is complete in H, apart from what the two share (Aluffi IV is in both ways through Grupos y anillos).
const otraForma=(k,H)=>{const out=[];for(const z of optKeys()){const fs=mOpts(z).filter(f=>f.length);
  for(const f of fs){if(!f.includes(k))continue;if(fs.some(g=>{if(g===f||g.includes(k))return false;const d=g.filter(x=>!f.includes(x));return d.length&&d.every(x=>H.has(x))})){out.push(z);break}}}return out};
// The generator's `repaso_trae` (stage C): a piece of review brings what its form needs. Its requirements (`usa`) that
// are not in the closure `cl` nor in `have`, and are another form of something complete in the minimum `mn` (or in
// `have`), are review too, and theirs by the same rule; they walk nothing and add to no cost.
function repasoTrae(rep,cl,have,mn){const H=new Set([...have,...mn]),out=new Set(),todo=[...rep];
  while(todo.length){const x=todo.pop();for(const z of USES[x]||[]){if(cl.has(z)||have.has(z)||rep.has(z)||out.has(z)||z===CERO_K)continue;if(otraForma(z,H).length){out.add(z);todo.push(z)}}}return out}
// The review found in one pass (`rep`) is excluded from the next (closureSet's `excl`): it walks nothing and meets nothing,
// so that the form that stays is walked and the minimum is closed.
function minimo0(R,have,prefer,pos){const rep=new Set();
  for(;;){const cm=closureSet(R,have,prefer,true,true,rep);for(const x of [...have,...rep])cm.delete(x);
    const nw=[...repasoDe(cm,have,pos,prefer)].filter(x=>!rep.has(x));if(!nw.length)return{mn:cm,rm:rep};nw.forEach(x=>rep.add(x))}}
const conTrae=(rep,cl,have,mn)=>new Set([...rep,...repasoTrae(rep,cl,have,mn)]);
function minimoDe(R,have,prefer,pos){const {mn,rm}=minimo0(R,have,prefer,pos);return{mn,rm:conTrae(rm,mn,have,mn)}}
// The generator's `repaso_rol`: the pieces of review of their materia that something of S advises for maturity.
const repasoRol=(S,have)=>{const out=new Set();for(const x of S)for(const [z,w,t] of reqOf(x))if(w==="fuerte"&&t==="madurez"&&REPASO.has(z)&&!S.has(z)&&!have.has(z))out.add(z);return out};
function aconsejadoDe(R,have,prefer,pos){const {mn,rm}=minimo0(R,have,prefer,pos),rep=new Set(rm);
  for(;;){const S=closureSet([...R,...[...mn].sort()],have,prefer,false,true,rep);for(const x of [...have,...rep])S.delete(x);
    const nw=[...repasoDe(new Set([...S].filter(x=>!mn.has(x))),new Set([...have,...mn]),pos,prefer),...repasoRol(S,have)].filter(x=>!rep.has(x));
    if(!nw.length)return{mn,rm:conTrae(rm,mn,have,mn),ac:S,ra:conTrae(rep,S,have,mn)};nw.forEach(x=>rep.add(x))}}
// One route as a step of a plan, given what the earlier steps placed in each mode (`haveM` for the minimum, `haveA` for
// the advised cost): {mn, rm} (the minimum and its review) and {ac, ra} (the advised cost and its review). With nothing
// placed, it is the route from scratch, the generator's figures. Its own pieces (`OWNR`, the required ones) are the way
// to take, and its order (`secuencia`) breaks a tie between two forms of an equivalence.
const POS=new Map();
function planStep(q,haveM,haveA){const pr=OWNR.get(q.id)||new Set(),pos=POS.get(q.id)||new Map(),R=q.objetivo||[];
  const m=minimoDe(R,haveM||new Set(),pr,pos),a=aconsejadoDe(R,haveA||new Set(),pr,pos);return{mn:m.mn,rm:m.rm,ac:a.ac,ra:a.ra}}
// Where a piece lives: its materia, the only container since stage C (every piece is in exactly one, as its path, an
// alternative, its first pass, an optional or review), and, for a goal tramo, its route.
const matOf=k=>{const m=MAT_OF[k];return m?MAT[m]||null:null};
const homeRoute=k=>{if(isL(k))return null;const x=tramoOf(k);return x?x.p:null};
const matKeys=m=>[...(m.camino||[])];
const pieceShort=k=>{if(isE(k))return (EQ[k.slice(2)]||{}).t||k;if(isM(k))return (MAT[k.slice(2)]||{}).t||k;if(isL(k)){const l=lecOf(k);return l?(l.corto?l.corto[0].toUpperCase()+l.corto.slice(1):l.t.split(":")[0]):k}const x=tramoOf(k);return x?`${bookShort(x.r)} ${x.r.num}`:k};
const pieceName=k=>{if(isL(k)){const l=lecOf(k);return l?l.t:k}const x=tramoOf(k);return x?`${bookShort(x.r)} ${x.r.num}: ${x.r.name}`:k};
const pieceHours=k=>{if(isL(k))return (lecOf(k)||{}).horas||0;const x=tramoOf(k);return x?x.r.horas||0:0};
const piecePages=k=>isL(k)?(UP.get(k)||new Set()):(x=>x?rowPages(x.r):new Set())(tramoOf(k));
// Whose a piece is, seen from route p (the generator's rule): the route's own (one of its units or tramos) or the base's,
// with its materia.
function markOf(p,k){const o=OWN.get(p.id)||new Set();if(o.has(k))return{de:"ruta"};const m=matOf(k);if(m)return{de:"base",m};return{de:"otra",q:homeRoute(k)}}
// Where a link to a piece goes, from route p (or from anywhere): to its card in that route if the route reads it, else to
// its home: a reading, the materia's page; a tramo, its book's destination (pieceHash).
function pieceGo(k,p){if(isL(k)){const id=k.slice(2);if(p){const u=p.units.find(x=>x.lectura===id);if(u)return{goto:p.id+"|"+u.n}}
    const m=matOf(k);if(m)return{href:"#materia/"+m.id+"/"+id};const q=homeRoute(k),u=q&&q.units.find(x=>x.lectura===id);return u?{goto:q.id+"|"+u.n}:{href:"#materias"}}
  return tramoOf(k)?{href:"#"+pieceHash(k)}:{href:"#destinos"}}  // a tramo, in its book's destination (stage D)
const pieceA=(k,p,label)=>{const g=pieceGo(k,p),t=label!=null?label:md(pieceShort(k));return g.goto?`<button class="goto" type="button" data-goto="${esc(g.goto)}">${t}</button>`:`<a href="${esc(g.href)}">${t}</a>`};
// A piece is done when it is marked or when all its pages are in pieces done; a reading that reads only the statements of
// a tramo (`lee_tramos.cubre: false`) does not cover it.
// A piece of an equivalence whose other form is done (cov.EQV, from coverage) is covered by that form: «cubierta por …».
function pieceStatus(k,cov){if(PROG.done[k])return{state:"done"};const q=cov&&cov.EQV&&cov.EQV.get(k);if(q)return{state:"auto",src:q.f.piezas,eq:q.e,form:q.f};const s=piecePages(k);if(!s||!s.size)return{state:"none"};const src=new Set(),no=NOCUBRE.get(k);
  for(const pg of s){const ks=(cov.get(pg)||[]).filter(x=>x!==k&&!(no&&no.has(x)));if(!ks.length)return{state:"none"};ks.forEach(x=>src.add(x))}return{state:"auto",src:[...src]}}
// The routes of data/indice.json as the page draws them: units numbered by position, with their reading's index fields;
// the goal's tramos as next.rows, each with `upto` (the numbers of the units in its closure); the steps (`pasos`) as
// `route`. Also the materias, the graph and, for each piece, who requires it (USED).
function setModel(pr){LEC=pr.lecturas||{};MATS=pr.materias||[];MAT=Object.fromEntries(MATS.map(m=>[m.id,m]));EQ=Object.fromEntries((pr.equivalencias||[]).map(e=>[e.id,e]));GR=pr.grafo||{};MAPA=pr.mapa||null;if(pr.cero)CERO_K=pr.cero.k;
  MAT_OF={};REPASO=new Set();for(const m of MATS){for(const k of [...(m.camino||[]),...(m.alternativas||[]).flatMap(a=>a.piezas||[]),...(m.primera_vuelta||[]),...(m.opcionales||[]),...(m.repaso||[])])if(!MAT_OF[k])MAT_OF[k]=m.id;for(const k of m.repaso||[])REPASO.add(k)}
  for(const k in CLC)delete CLC[k];
  PROGS=(pr.rutas||[]).map(p=>{const pos={},ri={};
    p.units=(p.units||[]).map((u,i)=>{const l=LEC[u.lectura]||{};pos[u.lectura]=String(i+1);return {n:String(i+1),t:l.t||u.lectura,corto:l.corto,temas:l.temas,main:l.main||[],pages:l.paginas||0,horas:l.horas||0,...u}});
    const rows=p.tramos||[];rows.forEach((r,i)=>{ri[r.id]=i;r.upto=(r.hasta||[]).map(L=>pos[L]).filter(Boolean)});
    p.next=rows.length?{title:(p.next||{}).title,book:(p.next||{}).book,rows}:null;
    p.route=(p.pasos||[]).map(s=>s.k[0]==="l"?{t:"unit",n:pos[s.k.slice(2)],opt:!!s.opt}:{t:"goal",i:ri[s.k.slice(2)]}).filter(s=>s.n||s.i!=null);
    p.required_pages=p.units.filter(u=>!u.opt).reduce((a,u)=>a+(u.pages||0),0);
    return p});
  TRAMO_OF=new Map();for(const p of PROGS)((p.next&&p.next.rows)||[]).forEach((r,i)=>TRAMO_OF.set("t:"+r.id,{p,r,i}));
  const ownOf=new Map(PROGS.map(p=>[p.id,new Set([...p.units.map(u=>"l:"+u.lectura),...((p.next&&p.next.rows)||[]).map(r=>"t:"+r.id)])]));
  POS.clear();for(const p of PROGS)POS.set(p.id,new Map((p.secuencia||[]).map((k,i)=>[k,i])));
  USES={};for(const [k,es] of Object.entries(GR))USES[k]=es.filter(([z,w,t])=>w==="fuerte"&&usaT(t)&&!isM(z)).map(([z])=>z);
  USED={};for(const [k,es] of Object.entries(GR))for(const [z,w,lib] of es){if(lib==="libro")continue;
    if(isM(z)){const t=TRAMO_OF.get(k),os=mOpts(z);if(t&&os.some(o=>o.every(x=>ownOf.get(t.p.id).has(x))))continue;for(const x of (isE(z)?os.flat():os[0]||[]))(USED[x]=USED[x]||[]).push([k,w])}  // an equivalence uses any of its forms
    else (USED[z]=USED[z]||[]).push([k,w])}
  NOCUBRE=new Map();for(const [id,l] of Object.entries(LEC))if(l.lee_tramos&&l.lee_tramos.cubre===false)for(const t of l.lee_tramos.tramos||[])(NOCUBRE.get("t:"+t)||NOCUBRE.set("t:"+t,new Set()).get("t:"+t)).add("l:"+id)}
const lecFull=id=>({...(LEC[id]||{}),...((LECD||{})[id]||{})});  // a reading with its long texts
// The progress (data, the marks, and where it is saved: «db», «local», «ro» or «off»); progreso.js loads and saves it.
const PROG={done:{},mode:"off",note:""};
let UP=new Map(),META=new Set();
const unitKey=(p,u)=>p.id+":"+u.n; // interface key (open cards, internal links); progress uses pkU/pkT
const pkU=(p,u)=>"l:"+u.lectura; // progress key of a unit: its reading, the same in every route that reads it
const pkT=r=>"t:"+r.id; // progress key of a goal tramo
const pkS=(p,st)=>pkT(p.next.rows[st.i]); // progress key of a goal step: each one is a tramo, `i` its index in next.rows
let OWN=new Map(),OWNR=new Map(),UNITS_OF=new Map();
const tagOf=id=>{const q=PROGS.find(x=>x.id===id);return q?(q.tag||q.short):id};
const metaKey=(p,r)=>p.id+":meta:"+String(r.num).replace(/[^0-9A-Za-z.]+/g,"_");
// the pages of a tramo, as «book|page» keys (the same keys as a unit's readings)
const rowPages=r=>{const s=new Set();if(r&&r.a)for(let j=r.a;j<=r.b;j++)s.add((r.bname||r.book)+"|"+j);return s};
// UP: the pages of every reading of the catalog (its main reading), as «book|page»; a tramo's are rowPages. OWN: a route's
// own pieces (its units and its tramos); UNITS_OF: the routes that list a reading as a unit.
function indexPages(){META=new Set();OWN=new Map();OWNR=new Map();UNITS_OF=new Map();
  for(const p of PROGS){const own=new Set(),req=new Set();OWN.set(p.id,own);OWNR.set(p.id,req);  // OWNR: without its optional units, as the generator's own()
    for(const r of (p.next&&p.next.rows)||[]){META.add(pkT(r));own.add(pkT(r));req.add(pkT(r))}
    for(const u of p.units){const k=pkU(p,u);own.add(k);if(!u.opt)req.add(k);(UNITS_OF.get(k)||UNITS_OF.set(k,[]).get(k)).push({p,u})}}
  UP=new Map();for(const [id,l] of Object.entries(LEC)){const s=new Set();for(const r of l.main||[])if(r.a)for(let i=r.a;i<=r.b;i++)s.add(r.book+"|"+i);UP.set("l:"+id,s)}}
function cleanDone(marcas){const o={};if(marcas&&typeof marcas==="object")for(const k of Object.keys(marcas))if(UP.has(k)||META.has(k))o[k]=true;return o} // only what is shown: unknown marks stay saved
function coverage(extra){const c=new Map(),add=(pg,k)=>{const a=c.get(pg);a?a.includes(k)||a.push(k):c.set(pg,[k])};for(const [k,s] of UP){if(!PROG.done[k]&&!(extra&&extra.has(k)))continue;for(const pg of s)add(pg,k)}
  // a goal tramo marked as read covers the same pages wherever a reading reads them
  for(const [k,x] of TRAMO_OF){if(!PROG.done[k])continue;for(const pg of rowPages(x.r))add(pg,k)}
  // An equivalence (model v4, stage A): a form whose pieces are all done covers the other forms. They count for
  // requirements and costs and show «cubierta por …», but are not ticked (`EQV`: piece → the equivalence and the form).
  c.EQV=new Map();
  for(const e of Object.values(EQ))for(const f of e.formas){const ps=f.piezas||[];if(!ps.length||!ps.every(k=>PROG.done[k]||(extra&&extra.has(k))||pieceStatus(k,c).state!=="none"))continue;
    for(const g of e.formas)if(g!==f)for(const k of g.piezas||[]){if(PROG.done[k]||c.EQV.has(k)||ps.includes(k))continue;c.EQV.set(k,{e,f});for(const pg of piecePages(k))for(const x of ps)add(pg,x)}}
  return c}
function unitStatus(p,u,cov){return pieceStatus(pkU(p,u),cov)}
function progStats(p,cov){const req=new Set();for(const u of p.units){if(u.opt)continue;for(const pg of UP.get(pkU(p,u))||[])req.add(pg)}const own=OWN.get(p.id)||new Set();let done=0,others=0;for(const pg of req){const ks=cov.get(pg);if(!ks)continue;done++;if(!ks.some(k=>own.has(k)))others++}return{total:req.size,done,others}}
const srcLabel=keys=>{const ls=[],tr=new Map();for(const k of keys){if(k.startsWith("t:")){const x=TRAMO_OF.get(k);if(x)(tr.get(x.p.id)||tr.set(x.p.id,[]).get(x.p.id)).push(x.r.num)}else if(lecOf(k))ls.push(plainT(pieceShort(k)))}
  return listY(ls.concat([...tr].map(([pid,ns])=>tagOf(pid)+(ns.length>1?", tramos ":", tramo ")+listY(ns))))};
// Areas group the routes on the home page, in the route selector and in the map's colours; they come from
// progtool/areas.json (with each area's card: what it studies, subareas, what is missing, where to go next).
let AREAS=[],AREAD=[],ALSO={},ACOL={"Otras":"var(--mute)"};
function setAreas(d){if(!d||!d.areas)return;AREAD=d.areas;AREAS=d.areas.map(a=>[a.t,a.rutas]);ACOL={"Otras":"var(--mute)"};for(const a of d.areas)ACOL[a.t]=`var(--${a.color})`;
  const name=Object.fromEntries(d.areas.map(a=>[a.id,a.t]));ALSO={};for(const [r,xs] of Object.entries(d.tambien||{}))ALSO[r]=xs.map(x=>name[x]).filter(Boolean)}
const areaId=t=>(AREAD.find(a=>a.t===t)||{}).id;
// Answers to «¿Qué te atrae más?» saved with the areas before the regrouping of 4 December; «Geometría y topología» was split in two and is asked again.
const AREA_OLD={"Álgebra":"Álgebra y geometría algebraica"};
// Other areas a route crosses into, shown on its card and page (the route is listed under its main area only).
const alsoHTML=(id,cls)=>{const a=ALSO[id];return a&&a.length?`<span class="${cls}">también ${listY(a.map(x=>`<i style="background:${ACOL[x]||"var(--mute)"}"></i>${esc(x)}`))}</span>`:""};
const areaOf=id=>{for(const [a,ids] of AREAS)if(ids.includes(id))return a;return "Otras"};
const ARANK={libre:0,carrera:1,examen:2},arank=p=>ARANK[(p.arranque||{}).nivel]??3;
function progsByArea(){const known=new Set(AREAS.flatMap(x=>x[1]));const out=AREAS.map(([a,ids])=>[a,ids.map(id=>PROGS.find(p=>p.id===id)).filter(Boolean).sort((x,y)=>arank(x)-arank(y)||!x.entrada-!y.entrada)]);const rest=PROGS.filter(p=>!known.has(p.id));if(rest.length)out.push(["Otras",rest]);return out.filter(x=>x[1].length)}
const progOnNow=()=>PROG.mode==="db"||PROG.mode==="local"||PROG.mode==="ro";
const gotoOf=(p,k)=>p.id+"|"+k.slice(p.id.length+1);
// A goal tramo, named the same way everywhere: its book by the author part («Lee» from «Lee, *Introduction to Smooth
// Manifolds*»), then its `num`. `tramoRef` finds the tramo a reference {p, meta} of another route points to (null if it
// is not there); `tramoGo`, where its card is on the route page.
const bookShort=r=>String(r.bname||"").split(",")[0].replace(/\*/g,"");
const tramoRef=e=>{const q=e.meta!=null&&PROGS.find(x=>x.id===e.p),i=q&&q.next?q.next.rows.findIndex(r=>r.num===e.meta):-1;return i<0?null:{q,i,r:q.next.rows[i]}};
const tramoGo=(q,r)=>gotoOf(q,metaKey(q,r));
// Pages of the goal book(s): every tramo, or only the ones marked as read.
function goalPageSet(p,onlyDone){const s=new Set();if(!p.next)return s;for(const st of p.route||[]){if(st.t!=="goal")continue;if(onlyDone&&!PROG.done[pkS(p,st)])continue;for(const pg of rowPages(p.next.rows[st.i]))s.add(pg)}return s}
const isDeep=p=>p.kind==="profundizacion";
// The answers of «Por dónde empezar» (saved with the progress): whether you write proofs, and the route chooser.
const perfil=()=>(PROG.data&&PROG.data.perfil)||{};
const recU=u=>!!(u&&u.opt&&u.lectura==="lenguaje-y-demostracion"&&["no","algo"].includes(perfil().demostraciones));
// An optional unit you added to «Mi plan» (perfil.planOpc, by reading): it counts as a step, in the route and in the plan.
const optIn=u=>!!(u&&u.opt&&(perfil().planOpc||[]).includes(u.lectura));
const stepReq=u=>!!u&&(!u.opt||recU(u)||optIn(u));
// What a route asks for (its summary, `resumen`, from the generator): the materias of the base whose pieces it needs
// (fuerte) and the ones its own pieces only consult (puntual); apart, the routes whose goal tramos it needs (fuerte, the
// order of the routes in «Mi plan») or consults (puntual).
const baseNeeds=(p,w="fuerte")=>((p.resumen&&p.resumen.base[w])||[]).map(x=>MAT[x.m]).filter(Boolean);
function usedRoutes(p){const s=new Set((p.resumen&&p.resumen.rutas.fuerte)||[]);return PROGS.filter(q=>s.has(q.id))}
// Its hours from scratch in two parts that add up to them, each page once (from the generator): its own and the base's
// (since stage C every piece that is not the route's own is of a materia, also the goal tramos of other routes).
const hoursSplit=p=>{const c=p.costo||{},a=c.aconsejado||{};return{total:c.horas_desde_cero||0,propias:c.horas_propias||0,base:(p.resumen&&p.resumen.base&&p.resumen.base.horas)||0,
  aconsejado:a.horas_desde_cero??c.horas_desde_cero??0,repaso:(c.repaso||{}).horas||0,repasoA:(c.repaso_aconsejado||{}).horas||0}};
// Where a route completes a materia of the base (`completa`, from the generator), in one of its three lists ("pasos",
// "unidades", with the units before the goal, or "camino", from scratch): the step after which it happens, with the
// materias and the hours of the list up to there ({m, h}).
const compMarks=(p,lista)=>{const out=new Map();for(const x of ((p.completa||{})[lista])||[]){const m=MAT[x.m];if(m)(out.get(x.k)||out.set(x.k,[]).get(x.k)).push({m,h:x.h,ha:x.ha??x.h})}return out};
// How a route marks a piece of its lists (model v4): «aconsejada» (only in the advised cost), «repaso» (another form of
// something already there: apart, not added) or «consulta» (only consulted, in no cost); nothing for the minimum.
const tipoOf=(p,k)=>{const t=p&&p.tipos&&p.tipos[k];if(t)return t.t;for(const e of [...((p&&p.camino)||[]),...((p&&p.pasos)||[])])if(e.k===k&&e.tipo)return e.tipo;return""};
function consultRoutes(p){const s=new Set((p.resumen&&p.resumen.rutas.puntual)||[]);return PROGS.filter(q=>s.has(q.id))}
