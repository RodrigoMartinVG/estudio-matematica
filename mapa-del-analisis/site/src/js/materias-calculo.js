// Lo puro del catálogo de materias (#materias), de la ficha de cada una (#materia/<id>) y del examen como destino
// (#examen/<bloque>): los grupos del catálogo (catalogoGrupos), lo que abre una materia (abreDe) y las rutas que pasan
// por ella (pasanPor), las horas de un destino desde cero y con lo que marcaste (costoDe, desdeCero, haveDe), lo que piden
// de un bloque los programas elegidos (destinoDe) y fuera de sus materias (fueraDe), los simulacros (simulacrosDe), en
// su orden (ordenSim), y lo que falta del núcleo con lo que piden antes (coreLeft, con el contador de páginas pageMeter).
// Archivo puro: lo cargan las pruebas.

// The catalog shows the levels in the order one studies them (degree, qualifying exams, area exams), each by area in the
// routes' order; the specialty goes apart, folded by goal book (base.js).
const NIVELES_CAT=["grado","calificacion","area"];
function catalogoGrupos(ms,areas){const ord=a=>{const i=(areas||[]).indexOf(a);return i<0?1e3:i};
  return NIVELES_CAT.map(n=>{const xs=ms.filter(m=>m.nivel===n),as=[...new Set(xs.map(m=>m.area))].sort((a,b)=>ord(a)-ord(b)||(a<b?-1:a>b?1:0));
    return{n,areas:as.map(a=>({a,ms:xs.filter(m=>m.area===a)}))}}).filter(g=>g.areas.length)}
// What a materia opens: the materias whose path asks for it directly, as the graph says: those that need it (`pide`, a
// requirement of type `usa`, the previous tramo of a book included) and, apart, those that only advise it (`aconseja`,
// `madurez`). Each says how: whole (a requirement to the materia, met by any of its ways), in part (to some of its
// pieces, or to the beginning of its path, {"m", "hasta"}) or as one of the forms of an equivalence (`eq`: a form in
// another materia meets it too). In catalog order.
function abreDe(mid){const m=MAT[mid];if(!m)return{pide:[],aconseja:[]};
  const mine=new Set([...(m.camino||[]),...(m.alternativas||[]).flatMap(a=>a.piezas||[]),...(m.primera_vuelta||[]),...(m.opcionales||[]),...(m.repaso||[])]),P=new Map(),A=new Map(),R={entera:0,parte:1,eq:2};
  for(const y of MATS){if(y.id===mid)continue;
    for(const k of y.camino||[])for(const [z,w,t] of reqOf(k)){if(w!=="fuerte")continue;const M=usaT(t)?P:t==="madurez"?A:null;
      const hit=z==="m:"+mid?"entera":isE(z)?(mOpts(z).some(f=>f.length&&f.every(x=>mine.has(x)))?"eq":null):hastaDe(z)?(matIdDe(z)===mid?"parte":null):!isM(z)&&mine.has(z)?"parte":null;
      if(hit&&M&&!(M.has(y.id)&&R[M.get(y.id)]<=R[hit]))M.set(y.id,hit)}}
  for(const id of P.keys())A.delete(id);
  const out=M=>[...M].map(([id,c])=>({m:id,como:c}));return{pide:out(P),aconseja:out(A)}}
// The suggested plans that pass through a materia: those whose own steps read pieces of its path in the minimum
// (`materias` of each plan in data/planes.json, from progtool/planes.py), with how many, the ones that read most first and
// otherwise in the plans' order. Until stage D these were the routes that read its pieces as their own (`pasanPor`).
// Empty until the plans' index loads.
function planesPorMateria(mid){return ((PLANS&&PLANS.planes)||[]).filter(p=>(p.materias||{})[mid]).map(p=>({p,n:p.materias[mid]})).sort((a,b)=>b.n-a.n)}

// The hours of some pieces as the generator counts them (`cost`): each page once, at its book's pace (2,5 pages an hour
// in a guided book, 1,5 in a standard one, 1 in a dense one); the pages `skip` says are read already do not count.
const PPH={guiada:2.5,estandar:1.5,densa:1};
function pageHrs(k){const o=new Map(),h=e=>1/(PPH[e]||1.5);
  if(isL(k)){for(const r of (lecOf(k)||{}).main||[])if(r.a)for(let i=r.a;i<=r.b;i++)o.set(r.book+"|"+i,h(r.exigencia))}
  else{const x=tramoOf(k);if(x&&x.r.a)for(let i=x.r.a;i<=x.r.b;i++)o.set((x.r.bname||x.r.book)+"|"+i,h(x.r.exigencia))}
  return o}
function costoDe(keys,skip){const pg=new Map();for(const k of keys)for(const [p,h] of pageHrs(k))if(!(skip&&skip(p)))pg.set(p,h);
  const by=new Map();for(const h of pg.values())by.set(h,(by.get(h)||0)+1);let s=0;for(const [h,c] of by)s+=h*c;
  return{paginas:pg.size,horas:Math.round(s)}}
// The generator's `desde_cero`: the minimum and the advised cost of a destination R (pieces, or «m:<id>» for a materia in
// any of its ways), with `have` what is there already (it is not walked) and `skip` the pages already read. Lenguaje y
// demostración stays out, unless it is the destination itself. Also the two sets and their review. `prefer`: pieces whose
// forms win a choice (the exam's «todo» prefers what «lo común» chose, so it never costs less).
function desdeCero(R,have,skip,prefer){have=have||new Set();const a=aconsejadoDe(R,have,prefer||new Set(),new Map()),mn=new Set(a.mn),ac=new Set(a.ac);
  if(!have.has(CERO_K)&&R.some(r=>r===CERO_K||(isM(r)&&mOpts(r).some(f=>f.includes(CERO_K))))){mn.add(CERO_K);ac.add(CERO_K)}
  return{minimo:costoDe(mn,skip),aconsejado:costoDe(ac,skip),mn,ac,rm:a.rm,ra:a.ra}}
// What counts as there for «con lo que marcaste»: every piece done, or covered by what is done, and the path of each
// materia your degree covered (`cub`, the «cubiertas» of the progress).
function haveDe(cov,cub){const s=new Set();if(!progOnNow())return s;for(const k of [...UP.keys(),...TRAMO_OF.keys()])if(PROG.done[k]||pieceStatus(k,cov).state!=="none")s.add(k);
  for(const id of Object.keys(cub||{}))for(const k of (MAT[id]||{}).camino||[])s.add(k);return s}

// What the chosen programs ask of a block of the exam (its materias, `ms`): the programs that evaluate it (a numeric mark
// in one of its materias) and the ones that do not; what all those ask (`comun`, in the block's order); what only some
// ask (`algunos`, with who, the most asked first); and what they take as known and none of them asks (`supone`).
// `marca(p, m)`: 1, 0.5 or 0.25, "supone" or nothing.
// «Lo que piden todos», two rules: every list and figure of #examen comes from this one (all the chosen programs that
// evaluate the block, «en parte» counting as asking). The generator's `comun` of each block (data/examenes.json: at least
// 3 of the 5 general exams, the level's border) is not shown: only the tests read it, to check the hours, and
// bloqueDeSim, to break a tie with a core that does not change with the chosen programs.
function destinoDe(ms,progs,marca){const num=(p,m)=>typeof marca(p,m)==="number",ev=progs.filter(p=>ms.some(m=>num(p,m))),comun=[],algunos=[],supone=[];
  for(const m of ms){const por=ev.filter(p=>num(p,m));if(ev.length&&por.length===ev.length)comun.push(m);else if(por.length)algunos.push({m,por});else if(progs.some(p=>marca(p,m)==="supone"))supone.push(m)}
  algunos.sort((a,b)=>b.por.length-a.por.length||ms.indexOf(a.m)-ms.indexOf(b.m));
  return{evalua:ev,no:progs.filter(p=>!ev.includes(p)),comun,algunos,supone}}
// The mark of program p for materia m, from its ficha (`piden`).
const marcaDe=(F,p,m)=>{const x=((F&&F[m]&&F[m].piden)||[]).find(y=>y.p===p);return x?x.marca:undefined};
// What program p asks under materia m that its path does not bring (`fuera` of its mark, from progtool/examenes.json):
// [{t, en: the piece of the site that teaches it, of any materia and role, or nothing if none yet, nota}]. Only under a
// numeric mark: a materia it takes as known asks nothing.
const fueraMarca=(F,p,m)=>{const x=((F&&F[m]&&F[m].piden)||[]).find(y=>y.p===p);return x&&typeof x.marca==="number"?x.fuera||[]:[]};
// What the programs that evaluate a block (`ev`, as destinoDe gives them) ask under its materias (`ms`) that their paths
// do not bring (`fueraOf(p, m)`, as fueraMarca): the pieces that teach it (`piezas`: {k, temas, por}, the most asked
// first, then as they come), which go into the destination as a group of their own, «Fuera de las materias del bloque»,
// and add up to its minimum and advised cost with what they need; and apart, the topics no piece teaches yet (`sin`:
// {t, por}), with no hours. A piece is common (`comun`) when every program that evaluates the block asks it, the rule of
// destinoDe. `por` goes in the order of `ev`. The generator does the same (fuera_de, in build_programs.py).
function fueraDe(ms,ev,fueraOf){const P=new Map(),S=new Map(),ix=p=>ev.indexOf(p);
  const add=(M,key,o,p,t)=>{const x=M.get(key)||M.set(key,{...o,por:[]}).get(key);if(!x.por.includes(p))x.por.push(p);if(x.temas&&t&&!x.temas.includes(t))x.temas.push(t)};
  for(const m of ms)for(const p of ev)for(const x of fueraOf(p,m)||[]){if(!x||!x.t)continue;if(x.en)add(P,x.en,{k:x.en,temas:[]},p,x.t);else add(S,x.t,{t:x.t},p)}
  const fin=xs=>xs.map(x=>({...x,por:[...x.por].sort((a,b)=>ix(a)-ix(b))}));
  const piezas=fin([...P.values()]).map((x,i)=>[x,i]).sort((a,b)=>b[0].por.length-a[0].por.length||a[1]-b[1]).map(a=>a[0]);
  return{piezas,comun:piezas.filter(x=>ev.length&&x.por.length===ev.length).map(x=>x.k),sin:fin([...S.values()])}}
// The mock exams (`simulacro` of data/examenes.json: one real exam, one date, with its problems and their pieces). Each
// goes to the block with most of its problems (a problem is of a block when one of its pieces is of a materia of the
// block; on a tie, the one with more of them in its core, the generator's `comun`, 3 of the 5 general exams, fixed so
// that an exam does not change blocks with the chosen programs, as the geometry and topology of UCLA, whose Lie groups
// problem is in algebra but whose manifolds one is in the core of topology; then, the first block). A block shows those
// of the chosen programs (`propios`) and, apart, the general qualifying exams of other programs (`otros`), each with how
// many of its problems fall in pieces you did (`listos`: all its pieces done), in the order of ordenSim.
function bloqueDeSim(s,bloques){let best=null,bn=0,bc=0;
  for(const b of bloques){const cuenta=ids=>{const set=new Set(ids||[]);return s.p.filter(x=>x[1].some(k=>{const m=matOf(k);return!!m&&set.has(m.id)})).length},n=cuenta(b.materias),c=n?cuenta(b.comun):0;
    if(n>bn||(n&&n===bn&&c>bc)){bn=n;bc=c;best=b.id}}
  return best}
const anioDe=t=>{const m=String(t).match(/\b\d{4}\b/g);return m?+m[m.length-1]:0};
// The institution of a mock exam: its program, or the start of its title for a general exam of another program
// («Purdue» from «Purdue, examen de calificación de álgebra, 2004»).
const instDe=s=>s.prog||String(s.t).split(",")[0];
// The order of the mock exams: the readiest first (the share of their problems in what you marked); among the ones that
// tie, the institutions take turns, each with its most recent first, so that the first in sight are varied (with the
// five general exams, the many general exams of the UNAM no longer fill them). The institution whose most recent exam is
// the most recent goes first; then, by title. Deterministic: the same exams give the same order.
function ordenSim(xs){const vs=(a,b)=>b.listos*a.n-a.listos*b.n,rec=(a,b)=>anioDe(b.s.t)-anioDe(a.s.t)||(a.s.t<b.s.t?-1:a.s.t>b.s.t?1:0);
  const s=[...xs].sort((a,b)=>vs(a,b)||rec(a,b)),out=[];
  for(let i=0;i<s.length;){let j=i;while(j<s.length&&!vs(s[i],s[j]))j++;
    const by=new Map();for(const x of s.slice(i,j)){const k=instDe(x.s);(by.get(k)||by.set(k,[]).get(k)).push(x)}
    const qs=[...by.values()];for(let r=0;out.length<j;r++)for(const q of qs)if(r<q.length)out.push(q[r]);
    i=j}
  return out}
function simulacrosDe(sims,bloques,bid,progs,done){const out={propios:[],otros:[]};
  for(const s of sims||[]){const mine=!!s.prog&&progs.includes(s.prog),otro=!s.prog&&s.clase==="G";if((!mine&&!otro)||bloqueDeSim(s,bloques)!==bid)continue;
    (mine?out.propios:out.otros).push({s,n:s.p.length,listos:s.p.filter(x=>x[1].length&&x[1].every(done)).length})}
  return{propios:ordenSim(out.propios),otros:ordenSim(out.otros)}}

// ---------- what is left of the core ----------

// A page counter: `take` says which share of a step's pages is new (all of it when its pages are unknown), which share
// of those new pages the marks already cover, and which earlier steps had the rest. A step that shares one or two pages
// with earlier ones (a section starting on the page another ends) is shown as new (`f`), but the totals add only its new
// pages (`x`), as the cost of a route does: each page once.
const pageMeter=cov=>{const seen=new Map();return{take:(s,owner)=>{if(!s||!s.size)return{f:1,x:1,d:0,by:[]};let nw=0,rd=0;const by=new Set();
  for(const pg of s){if(seen.has(pg)){by.add(seen.get(pg));continue}seen.set(pg,owner);nw++;if(cov&&cov.has(pg))rd++}
  if(nw&&s.size-nw<=2)return{f:1,x:nw/s.size,d:rd/s.size,by:[]};  // one or two pages shared: where a section starts on the page another ends
  return{f:nw/s.size,x:nw/s.size,d:rd/s.size,by:[...by]}},
  has:pg=>seen.has(pg)}};
// What is left of some materias of the base, each with what its pieces need first (their real cost, for the catalog of
// the base): for each one, in the given order, the pieces of its path that are not there (`left`), and what those need,
// following fuerte requirements (a requirement to a materia as the generator meets it, preferring `prefer`), that is not
// there, not in the path of one of `ms` (that materia counts it) and not brought by an earlier one (`pre`, requirements
// first; «Lenguaje y demostración» goes apart, as everywhere). Hours count each page once, against the pages of the
// pieces in `seed` (what is there): `h` of its path, `hp` of what it needs.
function coreLeft(ms,there,seed,prefer){const M=pageMeter(null);for(const k of seed||[])M.take(piecePages(k),k);
  const inPath=new Set(ms.flatMap(m=>m.camino||[])),seen=new Set(),ctx={have:there,prefer:prefer||new Set()};
  const hrs=ks=>ks.reduce((a,k)=>a+pieceHours(k)*M.take(piecePages(k),k).x,0);
  return ms.map(m=>{const left=(m.camino||[]).filter(k=>!there(k)),pre=[];
    for(const k of left)for(const z of closureOf(k,ctx))if(z!==CERO_K&&!there(z)&&!inPath.has(z)&&!seen.has(z)){seen.add(z);pre.push(z)}
    pre.sort((a,b)=>closureOf(a).size-closureOf(b).size);
    return{m,left,pre,h:hrs(left),hp:hrs(pre)}})}
