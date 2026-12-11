// La práctica con problemas de examen (los `control` de cada pieza): cuáles muestra «¿Ya la tenés?» en la página de una
// materia (yaProbs) y las tandas mezcladas de la base (tandaPools, mixedSet). Puro: recibe los problemas y la
// fecha, no los busca.

// «¿Ya la tenés?» (in a materia's ficha): n problems of its path from different exams (examId, the
// generator's rule for a mock exam), those of a general qualifying exam (class G) first, then the other classes in the
// order given; inside a class, spread along the path: the first is the earliest, each next the farthest from the ones
// chosen (on a tie, one with a solution, then one with «where it is proved», then the earliest). `groups` is the path in
// order (per piece, its problems) and `cl(p, i)` the class of problem p of the i-th piece. The result keeps the path's order.
const examId=t=>String(t||"").replace(/,\s*(problema|ejercicio|pregunta|question|paper|parte)\b.*$/i,"").trim();
function yaProbs(groups,cl,n=3,orden=["G","A","GB","P3","C"]){
  const all=[];groups.forEach((ps,i)=>(ps||[]).forEach(p=>{if(p&&typeof p==="object")all.push({p,i,c:cl(p,i),ex:examId(p.t)})}));
  const rank=c=>{const j=orden.indexOf(c);return j<0?orden.length:j},good=x=>x.p.sol?0:x.p.ref?1:2,out=[],exs=new Set();
  for(let r=0;r<=orden.length&&out.length<n;r++)for(;out.length<n;){
    const left=all.filter(x=>rank(x.c)===r&&!exs.has(x.ex));if(!left.length)break;
    const d=x=>out.length?Math.min(...out.map(y=>Math.abs(y.i-x.i))):-x.i;
    const best=left.reduce((a,b)=>d(b)>d(a)||(d(b)===d(a)&&(good(b)<good(a)||(good(b)===good(a)&&b.i<a.i)))?b:a);
    out.push(best);exs.add(best.ex)}
  return out.sort((a,b)=>a.i-b.i||all.indexOf(a)-all.indexOf(b)).map(x=>x.p)}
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
