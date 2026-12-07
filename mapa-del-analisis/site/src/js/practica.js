// La práctica con problemas de examen (los `control` de cada pieza): cuáles muestra «¿Ya la tenés?» en la página de una
// materia (spreadProbs). Puro: recibe los problemas, no los busca.

// «¿Ya la tenés?»: n problems spread along a materia's path, one per stretch (the path cut in n parts by position), each
// the first of its stretch with a solution (`sol`) or, if none has one, the first. A stretch without problems leaves its
// place to the ones left over, those with a solution first. `groups` is the path in order: per piece, its problems. The
// result keeps the order of the path.
function spreadProbs(groups,n=3){
  const all=[];groups.forEach((ps,i)=>(ps||[]).forEach(p=>{if(p&&typeof p==="object")all.push({p,i})}));
  if(all.length<=n)return all.map(x=>x.p);
  const P=groups.length,used=new Set(),pick=c=>{const f=c.find(x=>!used.has(x)&&x.p.sol)||c.find(x=>!used.has(x));if(f)used.add(f);return f};
  const slots=[];for(let j=0;j<n;j++)slots.push(pick(all.filter(x=>Math.floor(x.i*n/P)===j)));
  for(let j=0;j<n;j++)if(!slots[j])slots[j]=pick(all);
  return slots.filter(Boolean).sort((a,b)=>all.indexOf(a)-all.indexOf(b)).map(x=>x.p)}
