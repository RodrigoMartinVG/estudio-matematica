// La práctica con problemas de examen (los `control` de cada pieza): cuáles muestra «¿Ya la tenés?» en la página de una
// materia (spreadProbs) y las tandas mezcladas de la base (tandaPools, mixedSet). Puro: recibe los problemas y la
// fecha, no los busca.

// «¿Ya la tenés?»: n problems spread along a materia's path, one per stretch (the path cut in n parts by position), each
// the first of its stretch with a solution (`sol`), else the first with a «where it is proved» (`ref`), else the first.
// A stretch without problems leaves its place to the ones left over, in the same order of preference. `groups` is the
// path in order: per piece, its problems. The result keeps the order of the path.
function spreadProbs(groups,n=3){
  const all=[];groups.forEach((ps,i)=>(ps||[]).forEach(p=>{if(p&&typeof p==="object")all.push({p,i})}));
  if(all.length<=n)return all.map(x=>x.p);
  const P=groups.length,used=new Set(),pick=c=>{const f=c.find(x=>!used.has(x)&&x.p.sol)||c.find(x=>!used.has(x)&&x.p.ref)||c.find(x=>!used.has(x));if(f)used.add(f);return f};
  const slots=[];for(let j=0;j<n;j++)slots.push(pick(all.filter(x=>Math.floor(x.i*n/P)===j)));
  for(let j=0;j<n;j++)if(!slots[j])slots[j]=pick(all);
  return slots.filter(Boolean).sort((a,b)=>all.indexOf(a)-all.indexOf(b)).map(x=>x.p)}

// Random, but the same for the same seed: the mixed sets change once a day (the date is the seed), not when the page is
// redrawn, and the test in the browser always sees the same set. seedOf hashes a text (FNV-1a), rng is mulberry32.
const seedOf=s=>{let h=2166136261;for(const ch of String(s)){h^=ch.codePointAt(0);h=Math.imul(h,16777619)}return h>>>0};
const rng=seed=>{let a=seed>>>0;return()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
const shuffled=(xs,r)=>{const a=[...xs];for(let i=a.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
// A mixed set: up to n problems of the pieces done (`pool`, items {p: the problem, k: its piece}), those with a solution
// (`sol`) first, then those with a «where it is proved» (`ref`), each from a different piece while there are pieces enough, and in an
// order that does not say where each one comes from. The same seed gives the same set.
function mixedSet(pool,n,seed){const r=rng(seedOf(seed)),key=x=>x.p.sol?0:x.p.ref?1:2;
  const cand=shuffled(pool.filter(x=>x&&x.p&&typeof x.p==="object"),r).sort((a,b)=>key(a)-key(b));  // sort is stable: still shuffled within each group
  const out=[],pieces=new Set();
  for(const x of cand)if(out.length<n&&!pieces.has(x.k)){out.push(x);pieces.add(x.k)}
  for(const x of cand)if(out.length<n&&!out.includes(x))out.push(x);
  return shuffled(out,r)}
// The blocks of the qualifying exams: analysis, algebra, and topology with geometry; the other areas of the base keep
// their name, and go after those three.
const TANDA_AREA={"Álgebra y geometría algebraica":"Álgebra","Topología":"Topología y geometría","Geometría diferencial y compleja":"Topología y geometría"},TANDA_ORDEN=["Análisis","Álgebra","Topología y geometría"];
const tandaArea=a=>TANDA_AREA[a]||a;
// The pool of each block: the problems of every piece of the base that is done (its path, first pass, optional readings
// and other ways), by the area of its materia; a piece in two materias counts once, in the first. `probsOf(k)` gives a
// piece's problems and `done(k)` says whether it is done. Only the blocks with problems, in TANDA_ORDEN.
function tandaPools(mats,probsOf,done){const seen=new Set(),pools=new Map();
  for(const m of mats){const A=tandaArea(m.area);
    for(const k of [...(m.camino||[]),...(m.primera_vuelta||[]),...(m.opcionales||[]),...(m.alternativas||[]).flatMap(a=>a.piezas||[])]){
      if(seen.has(k))continue;seen.add(k);if(!done(k))continue;
      const ps=(probsOf(k)||[]).filter(p=>p&&typeof p==="object");if(!ps.length)continue;
      if(!pools.has(A))pools.set(A,[]);for(const p of ps)pools.get(A).push({p,k})}}
  const rank=a=>{const i=TANDA_ORDEN.indexOf(a);return i<0?TANDA_ORDEN.length:i};
  return [...pools].map((x,i)=>[x,i]).sort((a,b)=>rank(a[0][0])-rank(b[0][0])||a[1]-b[1]).map(x=>x[0])}
