// Las cuentas de «Mi plan»: las rutas del plan (planIds), el contador de páginas (pageMeter: cada página una vez), el
// total (planCalc), el orden según las dependencias (planOrder), los bloques del recorrido (planBlocks), con su resumen
// (blockSummary), y lo que falta de materias de la base con lo que piden antes (coreLeft), que usa también la base. La
// vista es plan.js. Archivo puro: lo cargan las pruebas.
// «Mi plan»: an ordered list of routes for the long run (perfil.plan). Each route is a step (planStep, modelo.js): what
// it adds to the earlier ones, in its minimum (`usa`) and in its advised cost (`usa` and `madurez`), each mode with what
// it placed so far; a piece several routes need counts once, in the first route that asks for it, and pages two pieces
// read count once. What repeats another form of something already there is review: its hours go apart, once, and do not
// add up; it does not count as done, so a later route that uses it brings it as new. Hours come from the books' demand.
// «Lenguaje y demostración» counts only if the answer about proofs is «no» or «algunas», as everywhere.

const planIds=()=>(perfil().plan||[]).filter(id=>PROGS.some(q=>q.id===id));
// The pages of a step, with the keys of `coverage`.
const stepPages=st=>piecePages(st.keys[0]);
// A page counter: `take` says which share of a step's pages is new (all of it when its pages are unknown), which share
// of those new pages the marks already cover, and which earlier steps had the rest. A step that shares one or two pages
// with earlier ones (a section starting on the page another ends) is shown as new (`f`), but the totals add only its new
// pages (`x`), as the cost of a route does: each page once.
const pageMeter=cov=>{const seen=new Map();return{take:(s,owner)=>{if(!s||!s.size)return{f:1,x:1,d:0,by:[]};let nw=0,rd=0;const by=new Set();
  for(const pg of s){if(seen.has(pg)){by.add(seen.get(pg));continue}seen.set(pg,owner);nw++;if(cov&&cov.has(pg))rd++}
  if(nw&&s.size-nw<=2)return{f:1,x:nw/s.size,d:rd/s.size,by:[]};  // one or two pages shared: where a section starts on the page another ends
  return{f:nw/s.size,x:nw/s.size,d:rd/s.size,by:[...by]}},
  has:pg=>seen.has(pg)}};
// The optional units added to the plan (perfil.planOpc, by reading) and the guided first passes they name, with what they
// rest on: the pieces a route of the plan adds besides its closure.
const optPieces=(q,O)=>{const out=[];for(const u of q.units){const v=u.primera_vuelta,vk=v&&"l:"+v.lectura;
    if(vk&&O.has(v.lectura)&&(!u.opt||O.has(u.lectura)))out.push(vk,...closureOf(vk));if(u.opt&&O.has(u.lectura))out.push(pkU(q,u),...closureOf(pkU(q,u)))}return out};
// Each row: the route (`q`), the pages and hours it adds in its minimum (`p`, `h`) and how much of that is done (`dp`,
// `dh`); the pages and hours of its advised cost (`pa`, `ha`); its review in each mode, shown once in the plan (`rep`,
// `repA`, with their hours `hr`, `hra`). `U` and `UA` are what the plan needs in each mode.
function planCalc(ids,opc,cov){const O=new Set(opc||perfil().planOpc||[]),C=cov||coverage(),M=pageMeter(C),MA=pageMeter(C),U=new Set(),UA=new Set(),rows=[],tot={p:0,h:0,dp:0,dh:0,pa:0,ha:0,hr:0,hra:0};
  const seenR=new Set(),seenRA=new Set(),RP=new Set(),RPA=new Set();
  // the hours of a piece of review: its pages that neither the plan nor earlier review counted, each once
  const repH=(k,Mt,P)=>{const s=piecePages(k),h=pieceHours(k);if(!s.size)return h;let nw=0;for(const pg of s)if(!Mt.has(pg)&&!P.has(pg)){nw++;P.add(pg)}return h*nw/s.size};
  const add=(r0,k,S,Mt,a)=>{if(S.has(k))return;S.add(k);if(k===CERO_K&&!needProofs())return;const s=piecePages(k),{x:f,d}=Mt.take(s,k),pg=s.size,h=pieceHours(k);
    if(a){r0.pa+=pg*f;r0.ha+=h*f;return}const dn=PROG.done[k]?f:d;r0.p+=pg*f;r0.h+=h*f;r0.dp+=pg*dn;r0.dh+=h*dn};
  const ord=q=>{const pos=POS.get(q.id)||new Map();return ks=>[...ks].sort((a,b)=>(pos.has(a)?pos.get(a):1e9)-(pos.has(b)?pos.get(b):1e9)||(a<b?-1:a>b?1:0))};
  for(const id of ids){const q=PROGS.find(x=>x.id===id);if(!q)continue;const r0={q,p:0,h:0,dp:0,dh:0,pa:0,ha:0,hr:0,hra:0,rep:[],repA:[]},o=ord(q);
    const st=planStep(q,U,UA),extra=[...(needProofs()?[CERO_K]:[]),...optPieces(q,O)];
    for(const k of [...extra,...o(st.mn)])add(r0,k,U,M,false);
    for(const k of [...extra,...o(st.ac)])add(r0,k,UA,MA,true);
    for(const k of o(st.rm))if(!seenR.has(k)&&!U.has(k)){seenR.add(k);r0.rep.push(k);r0.hr+=repH(k,M,RP)}
    for(const k of o(st.ra))if(!seenRA.has(k)&&!UA.has(k)){seenRA.add(k);r0.repA.push(k);r0.hra+=repH(k,MA,RPA)}
    rows.push(r0);for(const k of ["p","h","dp","dh","pa","ha","hr","hra"])tot[k]+=r0[k]}
  return{rows,tot,U,UA}}
// The hours of review of a plan, apart from its total: the larger of its two modes, rounded.
const planRepH=C=>Math.round(Math.max(C.tot.hr,C.tot.hra));
// Routes before the ones that rest on them (fuerte only), keeping the given order otherwise. If two routes of the plan
// rested on each other (the check «ciclos» forbids it), the order says so instead of breaking the cycle in silence.
function planOrder(ids){const set=new Set(ids),out=[],left=[...ids];out.cycle=false;
  while(left.length){const i=left.findIndex(id=>{const q=PROGS.find(x=>x.id===id);return !usedRoutes(q).some(r=>set.has(r.id)&&left.includes(r.id)&&r.id!==id)});if(i<0)out.cycle=true;const k=i<0?0:i;out.push(left[k]);left.splice(k,1)}return out}
// A step of the plan: a piece, with the route it is read in when it has one (`q`, for its labels) and its hours. A reading
// listed by a route is that route's unit; any other reading is shown by its name.
const stepOf=(k,extra)=>{if(isL(k)){const l=lecOf(k)||{},q=homeRoute(k),u=q&&q.units.find(x=>x.lectura===k.slice(2));return{kind:"u",q:q||null,u:u||{lectura:k.slice(2),t:l.t||k,corto:l.corto,horas:l.horas||0},keys:[k],h:l.horas||0,...extra}}
  const x=tramoOf(k);return x?{kind:"t",q:x.p,r:x.r,keys:[k],h:x.r.horas||0,...extra}:null};
// The block a bridge step goes in: a piece of the base goes by its materia («Puente: grupos y anillos»), any other by its
// home route (DISENO-MODELO-V3.md, section 4.3).
const bridgeOwner=k=>{const m=matOf(k);if(m)return{id:"m:"+m.id,tag:m.t,mat:m};const q=homeRoute(k);return q||{id:"otras",tag:"Otras rutas"}};
// The plan as blocks: the routes take turns, in plan order; each turn advances one route by about `target` hours, and
// stops early when the next step needs something that is not there yet. That need becomes a «puente» block with just
// what is missing and what it rests on, from the base or any route. A piece several routes share appears once. Blocks are
// built without looking at the progress, so they stay put; the page only marks what is done and where you are.
// With `seq` (perfil.planModo "secuencial") the routes go one at a time, in plan order. A step whose pages an earlier
// step already read adds no hours (or only those of what is new), and says which steps had them (`cov`, `by`).
function planBlocks(ids,target,extra,pos,seq){const R=Object.fromEntries(PROGS.map(q=>[q.id,q])),done=new Set(),blocks=[],ptr={},S={},M=pageMeter(null),plan0=[...ids];
  // a piece a route of the plan reads as its own goes with that route; anything else, by materia or by its home route
  const owner=k=>{for(const id of plan0)if((OWN.get(id)||new Set()).has(k))return R[id];return bridgeOwner(k)};
  const uStep=(q,u)=>({q,kind:"u",u,keys:["l:"+u.lectura],h:u.horas||0});
  // the guided first pass a unit names (`primera_vuelta`, a reading), once added to the plan, goes right before it
  const vuelta=u=>{const v=u.primera_vuelta;return v&&optIn({opt:true,lectura:v.lectura})?[stepOf("l:"+v.lectura)].filter(Boolean):[]};
  const steps=q=>(q.route||[]).flatMap(st=>{if(st.t==="unit"){const u=q.units.find(x=>x.n===st.n);return stepReq(u)?[...vuelta(u),uStep(q,u)]:[]}
    const r=q.next.rows[st.i];return[{q,kind:"t",r,keys:["t:"+r.id],h:r.horas||0}]});
  const ext=st=>reqOf(st.keys[0]).filter(([z,w])=>w==="fuerte"&&(z!==CERO_K||needProofs())).map(([z])=>z);
  const isDone=st=>st.keys.every(k=>done.has(k));
  // what a requirement brings: the piece and everything it rests on that is not there yet, requirements first (a piece
  // rests on fewer pieces than what rests on it)
  const PLANOWN=new Set(plan0.flatMap(id=>[...(OWN.get(id)||[])]));  // a way through a materia that a route of the plan reads as its own
  const need=(z,acc,seen)=>{if(z===CERO_K&&!needProofs())return;
    if(isM(z)){for(const k of pickOpt(z,done,x=>seen.has(x),PLANOWN))need(k,acc,seen);return}
    const ks=[z,...closureOf(z,{have:x=>done.has(x)||seen.has(x),prefer:PLANOWN})].filter(k=>!done.has(k)&&!seen.has(k)).sort((a,b)=>closureOf(a).size-closureOf(b).size);
    for(const k of ks){seen.add(k);const ow=owner(k),u=ow&&ow.units&&ow.units.find(x=>pkU(ow,x)===k),st=u?uStep(ow,u):stepOf(k);if(st)acc.push(st)}};
  for(const id of ids)if(R[id])S[id]=steps(R[id]);
  if(extra&&extra.length){R.__base={id:"__base",tag:"Núcleo de la base"};S.__base=extra;
    // writing proofs, if it is missing, opens the plan: everything else rests on it
    const pr=extra.findIndex(st=>st.keys[0]===CERO_K);
    if(pr>=0){const st=extra[pr];S.__base=extra.filter((_,i)=>i!==pr);blocks.push({q:R.__base,steps:[st],h:st.h,base:true});st.keys.forEach(k=>done.add(k))}
    ids=pos==="inicio"?["__base",...ids]:[...ids,"__base"]}
  if(needProofs()&&!done.has(CERO_K)&&!(extra||[]).some(st=>st.keys[0]===CERO_K)){const st=stepOf(CERO_K);if(st){blocks.push({q:bridgeOwner(CERO_K),steps:[st],h:st.h,puente:true});done.add(CERO_K)}}
  // The steps a turn is missing come in dependency order, mixing homes; reorder them so the steps of one materia or route
  // stay together whenever their requirements allow it (fewer, longer bridges).
  const bridgeOrder=miss=>{const key=st=>st.keys[0],inM=new Set(miss.map(key)),deps=new Map(miss.map(st=>[key(st),new Set([...closureOf(key(st))].filter(x=>inM.has(x)))]));
    const out=[],taken=new Set();let last=null;
    while(out.length<miss.length){const ready=miss.filter(st=>!taken.has(key(st))&&[...deps.get(key(st))].every(k=>taken.has(k)));
      if(!ready.length){miss.filter(st=>!taken.has(key(st))).forEach(st=>{out.push(st);taken.add(key(st))});break}
      const st=ready.find(x=>last&&owner(key(x)).id===last)||ready[0];out.push(st);taken.add(key(st));last=owner(key(st)).id}
    return out};
  const left=id=>{const a=S[id];let i=ptr[id]||0;while(i<a.length&&isDone(a[i]))i++;ptr[id]=i;return i<a.length};
  const take=(blk,st)=>{const {f,by}=M.take(stepPages(st),st),x=f<1?{...st,h:st.h*f,cov:f,by}:st;blk.steps.push(x);blk.h+=x.h;st.keys.forEach(k=>done.add(k))};
  let turn=0,guard=0;
  while(ids.some(id=>S[id]&&left(id))&&guard++<400){const id=seq?ids.find(x=>S[x]&&left(x)):ids[turn++%ids.length];if(!S[id]||!left(id))continue;if(pos==="final"&&id==="__base"&&ids.some(x=>x!=="__base"&&S[x]&&left(x)))continue;if(pos==="inicio"&&id!=="__base"&&S.__base&&left("__base"))continue;const blk={q:R[id],steps:[],h:0,base:id==="__base"};
    while(left(id)){const st=S[id][ptr[id]],miss=[],seen=new Set();ext(st).forEach(z=>need(z,miss,seen));
      if(miss.length){if(blk.steps.length)break;let cur=null;for(const m of bridgeOrder(miss)){if(isDone(m))continue;const ow=owner(m.keys[0]);if(!cur||cur.q.id!==ow.id){cur={q:ow,steps:[],h:0,puente:true};blocks.push(cur)}take(cur,m)}continue}
      take(blk,st);ptr[id]++;if(blk.h>=target)break}
    if(blk.steps.length)blocks.push(blk)}
  const out=[];for(const b of blocks){const last=out[out.length-1];if(last&&last.q.id===b.q.id&&(last.puente||b.puente)){last.steps.push(...b.steps);last.h+=b.h;last.puente=last.puente&&b.puente}else out.push(b)}  // a bridge right before its route's own turn joins it
  // a block left with only steps already read elsewhere joins the previous block of its route
  const fin=[];for(const b of out){const prev=b.h<0.5&&b.steps.every(x=>x.cov===0)&&[...fin].reverse().find(y=>y.q.id===b.q.id);if(prev)prev.steps.push(...b.steps);else fin.push(b)}
  return fin}
// What is left of some materias of the base, each with what its pieces need first (their real cost, for the base and
// «Mi plan»): for each one, in the given order, the pieces of its path that are not there (`left`), and what those need,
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
// What a block brings, in one line: its route's units by number, other readings by name, and each goal book with its
// tramos («Lee 1–8 · Hatcher 0–1.3»), never two books mixed (DISENO-MODELO-V3.md, section 4.3).
function blockSummary(b){const mine=x=>x.kind==="u"&&x.u.n&&x.q&&b.q&&x.q.id===b.q.id;
  const us=b.steps.filter(mine).map(x=>x.u.n),ls=b.steps.filter(x=>x.kind==="u"&&!mine(x)).map(x=>plainT(x.u.corto||lowF(String(x.u.t).split(":")[0])));
  const byB=new Map();for(const x of b.steps.filter(x=>x.kind==="t")){const k=bookShort(x.r);(byB.get(k)||byB.set(k,[]).get(k)).push(x.r)}
  const g=[...byB].map(([bk,rs])=>{const a=String(rs[0].num).split("–")[0],z=String(rs[rs.length-1].num).split("–").pop();return `${bk} ${a===z?a:a+"–"+z}`});
  return [us.length?`${us.length>1?"unidades":"unidad"} ${ranges(us)}`:"",ls.length>3?`${ls.slice(0,3).join(", ")} y ${ls.length-3} más`:listY(ls),...g].filter(Boolean).join(" · ")}
