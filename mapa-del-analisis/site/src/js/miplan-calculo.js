// «Mi plan» (modelo v4, etapa D), lo puro: los planes guardados del perfil (perfil.planes), copiar un plan sugerido como
// copia plana con su origen y una huella por paso, avisar lo que cambió en el sugerido y aplicarlo, cada edición (sacar,
// agregar, mover, la parada de un libro, la opción de «uno de», juntar en paralelo y separar, las primeras vueltas), las
// cuentas (cadenaDe, las del generador: cada paso después de los anteriores), el recorrido por libros enteros y los
// turnos, cortados en las paradas. Lo que toca el DOM está en plan.js.
//
// The profile: perfil.planes = {activo, guardados: [plan]}. A plan: {id, nombre, pasos, vueltas, origen, costo ("minimo"
// or "aconsejado"), recorrido ("sin-repeticiones" or "libros-enteros"), modo ("secuencial" or "turnos")}.
// A step has the shape of a step of data/planes/<id>.json: {uid (its own key in the plan), de (the suggested plan it came
// from, or null), id (its id there, or null), t, tipo ("d", "en_paralelo", "uno_de" or "etapa_e"), d, desde, hasta, R,
// prefer, partes, opciones, elegido, libro, parada}. Its pieces (R) and preferred forms are copied: a change of the
// suggested plan never changes it silently. A part or an option: {t, d, desde, hasta, R, prefer} or {t, etapa_e, libro};
// a part that was a step keeps its `de` and `id`, so «Separar» gives it back. A first pass: {uid, de, t, piezas, antes:
// the uid of the step it goes before}. `origen`: one entry per copy, {plan, huella, pasos: {"<plan>|<id>": hash}}.

const MP_COSTOS=["minimo","aconsejado"],MP_RECORRIDOS=["sin-repeticiones","libros-enteros"],MP_MODOS=["secuencial","turnos"];
const mpArr=x=>Array.isArray(x)?x:[];
const mpStrs=x=>mpArr(x).filter(k=>typeof k==="string");
const mpClon=x=>JSON.parse(JSON.stringify(x));
// A stable fingerprint: the same data gives the same text whatever the order of its keys.
const mpJSON=x=>JSON.stringify(x===undefined?null:x,(k,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.keys(v).sort().map(j=>[j,v[j]])):v);
const mpHash=x=>{const t=mpJSON(x);let a=0x811c9dc5,b=0x01000193;for(let i=0;i<t.length;i++){const c=t.charCodeAt(i);a=Math.imul(a^c,0x01000193);b=Math.imul(b^c,0x5bd1e995)^(b>>>15)}return (a>>>0).toString(36)+(b>>>0).toString(36).slice(0,3)};

// ---------- the saved plans ----------

// The fields of a part, an option or a plain step, as data/planes/<id>.json has them.
function mpCampos(o){const z={};if(!o||typeof o!=="object")return z;
  for(const k of ["t","d","desde","hasta","libro","de","id"])if(typeof o[k]==="string")z[k]=o[k];
  if(o.etapa_e)z.etapa_e=true;if(Array.isArray(o.R))z.R=mpStrs(o.R);if(Array.isArray(o.prefer))z.prefer=mpStrs(o.prefer);return z}
function mpPasoNorm(s){if(!s||typeof s!=="object"||typeof s.uid!=="string")return null;
  const tipo=["d","en_paralelo","uno_de","etapa_e"].includes(s.tipo)?s.tipo:"d",z={uid:s.uid,tipo,...mpCampos(s)};
  z.de=typeof s.de==="string"?s.de:null;z.id=typeof s.id==="string"?s.id:null;z.t=typeof s.t==="string"?s.t:"";
  if(tipo==="en_paralelo")z.partes=mpArr(s.partes).map(mpCampos).filter(p=>p.R||p.etapa_e);
  if(tipo==="uno_de"){z.opciones=mpArr(s.opciones).map(mpCampos).filter(p=>p.R||p.etapa_e);z.elegido=Number.isInteger(s.elegido)&&s.elegido>=0&&s.elegido<z.opciones.length?s.elegido:0}
  if(s.parada)z.parada=true;return z}
function mpVueltaNorm(v){if(!v||typeof v!=="object"||typeof v.uid!=="string")return null;const piezas=mpStrs(v.piezas);if(!piezas.length)return null;
  return{uid:v.uid,de:typeof v.de==="string"?v.de:null,t:typeof v.t==="string"?v.t:"",piezas,antes:typeof v.antes==="string"?v.antes:null}}
function mpPlanNorm(p){if(!p||typeof p!=="object"||typeof p.id!=="string")return null;
  const pasos=mpArr(p.pasos).map(mpPasoNorm).filter(Boolean),uids=new Set(),ok=[];for(const s of pasos)if(!uids.has(s.uid)){uids.add(s.uid);ok.push(s)}
  const vueltas=mpArr(p.vueltas).map(mpVueltaNorm).filter(v=>v&&!uids.has(v.uid)).map(v=>({...v,antes:uids.has(v.antes)?v.antes:(ok[0]||{}).uid||null}));
  const origen=mpArr(p.origen).filter(o=>o&&typeof o.plan==="string").map(o=>({plan:o.plan,huella:typeof o.huella==="string"?o.huella:"",pasos:o.pasos&&typeof o.pasos==="object"?Object.fromEntries(Object.entries(o.pasos).filter(([,h])=>typeof h==="string")):{}}));
  return{id:p.id,nombre:typeof p.nombre==="string"&&p.nombre.trim()?p.nombre.trim().slice(0,80):"Mi plan",pasos:ok,vueltas,origen,
    costo:MP_COSTOS.includes(p.costo)?p.costo:"minimo",recorrido:MP_RECORRIDOS.includes(p.recorrido)?p.recorrido:"sin-repeticiones",modo:MP_MODOS.includes(p.modo)?p.modo:"secuencial"}}
// The saved plans as the page uses them: every plan well formed, ids not repeated, the active one among them (or none).
function mpNorm(x){const g=[],seen=new Set();for(const p of mpArr(x&&x.guardados).map(mpPlanNorm))if(p&&!seen.has(p.id)){seen.add(p.id);g.push(p)}
  return{activo:x&&seen.has(x.activo)?x.activo:(g[0]||{}).id||null,guardados:g}}
const mpActivo=P=>(P&&P.guardados.find(p=>p.id===P.activo))||null;
const mpNuevoId=(used,pre)=>{let i=1;while(used.has(pre+i))i++;return pre+i};
const mpUid=plan=>mpNuevoId(new Set([...plan.pasos.map(s=>s.uid),...plan.vueltas.map(v=>v.uid)]),"s");
const mpVacio=(id,nombre)=>({id,nombre:nombre||"Mi plan",pasos:[],vueltas:[],origen:[],costo:"minimo",recorrido:"sin-repeticiones",modo:"secuencial"});
// A name not taken: «Mi plan», «Mi plan 2»…
function mpNombreLibre(P,base){const ns=new Set(P.guardados.map(p=>p.nombre));if(!ns.has(base))return base;let i=2;while(ns.has(`${base} ${i}`))i++;return `${base} ${i}`}
// Create (active), rename, duplicate (the copy becomes active), delete (another becomes active) and choose the active one.
function mpCrear(P,nombre){const Q=mpClon(P),id=mpNuevoId(new Set(Q.guardados.map(p=>p.id)),"p");Q.guardados.push(mpVacio(id,mpNombreLibre(Q,nombre||"Mi plan")));Q.activo=id;return Q}
function mpRenombrar(P,id,nombre){const Q=mpClon(P),p=Q.guardados.find(x=>x.id===id),n=String(nombre||"").trim().slice(0,80);if(p&&n)p.nombre=n;return Q}
function mpDuplicar(P,id){const Q=mpClon(P),p=Q.guardados.find(x=>x.id===id);if(!p)return Q;const nid=mpNuevoId(new Set(Q.guardados.map(x=>x.id)),"p");
  Q.guardados.splice(Q.guardados.indexOf(p)+1,0,{...mpClon(p),id:nid,nombre:mpNombreLibre(Q,`${p.nombre} (copia)`)});Q.activo=nid;return Q}
function mpBorrar(P,id){const Q=mpClon(P),i=Q.guardados.findIndex(x=>x.id===id);if(i<0)return Q;Q.guardados.splice(i,1);if(Q.activo===id)Q.activo=(Q.guardados[Math.min(i,Q.guardados.length-1)]||{}).id||null;return Q}
const mpActivar=(P,id)=>P.guardados.some(p=>p.id===id)?{...mpClon(P),activo:id}:P;
// Replace the active plan by `plan` (an edit), or add it when there is none.
function mpConPlan(P,plan){const Q=mpClon(P),i=Q.guardados.findIndex(p=>p.id===plan.id);if(i>=0)Q.guardados[i]=mpClon(plan);else{Q.guardados.push(mpClon(plan));Q.activo=plan.id}return Q}

// ---------- a step: its pieces ----------

// The row cadenaDe computes for a step: its pieces and preferred forms; a step of stage E (or «uno de» on a stage-E
// option) adds nothing. In parallel, the union of its parts; «uno de», the option chosen.
function mpFila(s){const b={plan:s.de,id:s.uid,t:s.t};
  if(s.tipo==="etapa_e")return{...b,etapa_e:true};
  if(s.tipo==="uno_de"){const o=(s.opciones||[])[s.elegido||0];return !o||o.etapa_e||!o.R?{...b,etapa_e:true}:{...b,R:o.R,prefer:o.prefer||[]}}
  if(s.tipo==="en_paralelo"){const ps=(s.partes||[]).filter(p=>!p.etapa_e&&p.R);if(!ps.length)return{...b,etapa_e:true};
    return s.R?{...b,R:s.R,prefer:s.prefer||[]}:{...b,R:[...new Set(ps.flatMap(p=>p.R))],prefer:[...new Set(ps.flatMap(p=>p.prefer||[]))]}}
  return s.R?{...b,R:s.R,prefer:s.prefer||[]}:{...b,etapa_e:true}}
// The parts a step is read in, each a lane of the turns: the parts in parallel, the option chosen, or the step itself.
const mpPartes=s=>s.tipo==="en_paralelo"?(s.partes||[]):s.tipo==="uno_de"?[(s.opciones||[])[s.elegido||0]].filter(Boolean):[s];
// The book a step or a part reads as a destination (not a materia nor an exam block), if any.
const mpLibro=o=>o&&typeof o.d==="string"&&!o.d.includes(":")?o.d:null;
// A book's pieces from `desde` to `hasta` (the generator's `Planes.ref`: the whole book without them).
function mpLibroR(piezas,desde,hasta){const a=desde&&piezas.includes(desde)?piezas.indexOf(desde):0,z=hasta&&piezas.includes(hasta)?piezas.indexOf(hasta):piezas.length-1;return piezas.slice(a,z+1)}
// A book's name with its stop, as the generator writes it: «Vakil, *The Rising Sea*, caps. 1–21».
function mpTituloLibro(b,hasta){const x=DESTS&&DESTS.libros&&DESTS.libros[b];if(!x)return b;const p=hasta&&(x.paradas||[]).find(q=>q.hasta===hasta);return p?`${x.t}, ${lowF(p.t)}`:x.t}

// ---------- copying a suggested plan ----------

// A step of data/planes/<id>.json as a step of «Mi plan» (without its uid): `owner` is the plan that has it.
function mpDeSugerido(p,owner){const tipo=p.tipo||(p.etapa_e?"etapa_e":"d"),s={de:owner,id:p.id,tipo,...mpCampos(p)};s.de=owner;s.id=p.id;
  if(tipo==="en_paralelo")s.partes=(p.partes||[]).map(mpCampos);
  if(tipo==="uno_de"){s.opciones=(p.opciones||[]).map(mpCampos);s.elegido=p.elegido||0}
  return s}
// The flat copy of a suggested plan: its chain (what it extends and its own steps), each step whole from the plan that
// has it. `plans`: the plans loaded (PLAN_FULL). Null if one of them has not loaded.
function mpPasosDe(id,plans){const x=plans[id];if(!x||!x.cadena)return null;const out=[];
  for(const r of x.cadena){const o=plans[r.plan],p=o&&(o.pasos||[]).find(q=>q.id===r.id);if(!p)return null;out.push(mpDeSugerido(p,r.plan))}return out}
// The plans a suggested plan's chain takes its steps from (to load them before copying).
const mpDuenos=x=>[...new Set(((x&&x.cadena)||[]).map(r=>r.plan))];
// The exam plan for the chosen programs (examenFilas): each group of blocks, «lo común» of each.
function mpDeExamen(rows){return rows.map(r=>{const ps=r.bloques.map(b=>({t:`${b.t}, lo común`,d:"examen:"+b.id,hasta:"comun",R:[...b.R],prefer:[]}));
  return ps.length>1?{de:"examen",id:r.id,tipo:"en_paralelo",t:r.t,R:[...r.R],prefer:[],partes:ps}:{de:"examen",id:r.id,tipo:"d",...ps[0]}})}
// Where a copy stops: the suggested plan's own stops and its last step («<plan>|<id>»).
function mpParadasDe(id,plans){const x=plans[id],out=new Set();if(!x)return out;for(const p of x.paradas||[])out.add(id+"|"+p.paso);
  const last=(x.cadena||[])[(x.cadena||[]).length-1];if(last)out.add(last.plan+"|"+last.id);return out}
const mpClave=s=>s.de&&s.id?s.de+"|"+s.id:null;
const mpHuellaPaso=s=>{const z=mpClon(s);delete z.uid;delete z.parada;return mpHash(z)};
const mpHuellas=pasos=>Object.fromEntries(pasos.map(s=>[mpClave(s),mpHuellaPaso(s)]));
const mpHuellaPlan=H=>mpHash(Object.keys(H).map(k=>[k,H[k]]));
// Copy `pasos` (mpPasosDe or mpDeExamen) of plan `id` into `plan`: «reemplazar» empties it first, «agregar» puts them at
// the end. A step already there (the same plan and id) is not copied again, nor one that adds nothing after what comes
// before it (every piece already there, in both modes: Álgebra lineal after Espacios métricos ∥ Álgebra lineal). The
// stops of the suggested plan come along. The copy is recorded in `origen` with a fingerprint of each step.
function mpCopiar(plan,id,pasos,paradas,modo){const q=mpClon(plan);
  if(modo==="reemplazar"){q.pasos=[];q.vueltas=[];q.origen=[]}
  const have=new Set(q.pasos.flatMap(s=>[mpClave(s),...(s.partes||[]).map(p=>p.de&&p.id?p.de+"|"+p.id:null)]).filter(Boolean)),nuevos=[];
  for(const s of pasos){const k=mpClave(s);if(have.has(k))continue;have.add(k);const z={...mpClon(s),uid:mpUid(q)};if(paradas&&paradas.has(k))z.parada=true;q.pasos.push(z);nuevos.push(z.uid)}
  // a step copied that adds nothing goes away (only the new ones: a step of yours stays as you left it)
  const C=cadenaDe(q.pasos.map(mpFila)),vacios=new Set();
  C.pasos.forEach((z,i)=>{const s=q.pasos[i];if(!z.e&&nuevos.includes(s.uid)&&!z.nuevos.minimo.size&&!z.nuevos.aconsejado.size&&!z.rm.size&&!z.ra.size)vacios.add(s.uid)});
  // a stop on a step that goes away passes to the step before it
  q.pasos.forEach((s,i)=>{if(vacios.has(s.uid)&&s.parada){const j=q.pasos.slice(0,i).map(x=>x.uid).filter(u=>!vacios.has(u)).pop();const t=q.pasos.find(x=>x.uid===j);if(t)t.parada=true}});
  q.pasos=q.pasos.filter(s=>!vacios.has(s.uid));
  const H=mpHuellas(pasos);q.origen=q.origen.filter(o=>o.plan!==id).concat([{plan:id,huella:mpHuellaPlan(H),pasos:H}]);
  return q}

// ---------- what changed in a suggested plan ----------

// For each copy whose suggested plan is loaded (`fuente(id)`: its steps now, or null), the steps it adds, takes out and
// changes since the copy, by plan and id. Your own steps and choices do not count: only the suggested plan's.
function mpCambios(plan,fuente){const out=[];
  for(const o of plan.origen){const now=fuente(o.plan);if(!now)continue;const H=mpHuellas(now);if(mpHuellaPlan(H)===o.huella)continue;
    const agrega=now.filter(s=>!(mpClave(s) in o.pasos)),saca=Object.keys(o.pasos).filter(k=>!(k in H)),cambia=now.filter(s=>mpClave(s) in o.pasos&&o.pasos[mpClave(s)]!==H[mpClave(s)]);
    if(agrega.length||saca.length||cambia.length)out.push({plan:o.plan,agrega,saca:saca.map(k=>{const s=plan.pasos.find(x=>mpClave(x)===k);return{clave:k,t:s?s.t:k.split("|")[1]}}),cambia})}
  return out}
// Apply the changes of one copy: insert the steps it adds (after the one before them in the suggested plan, if it is in
// yours), take out the ones it removed, and replace the ones it changed, keeping their place, their stop and the option
// you chose (if it is still there). Steps of yours, and of other copies, stay as they are.
function mpAplicar(plan,id,now){const q=mpClon(plan),o=q.origen.find(x=>x.plan===id);if(!o||!now)return q;const H=mpHuellas(now),antes=q.pasos.map(s=>s.uid);
  const gone=new Set(Object.keys(o.pasos).filter(k=>!(k in H)));
  q.pasos=q.pasos.filter(s=>!gone.has(mpClave(s))).map(s=>s.tipo==="en_paralelo"?{...s,partes:s.partes.filter(p=>!gone.has(p.de&&p.id?p.de+"|"+p.id:""))}:s);
  for(const s of now){const k=mpClave(s);if(!(k in o.pasos)||o.pasos[k]===H[k])continue;
    const i=q.pasos.findIndex(x=>mpClave(x)===k);
    if(i>=0){const old=q.pasos[i],z={...mpClon(s),uid:old.uid};if(old.parada)z.parada=true;if(z.tipo==="uno_de"&&old.tipo==="uno_de"&&old.elegido<z.opciones.length)z.elegido=old.elegido;q.pasos[i]=z;continue}
    for(const p of q.pasos)if(p.tipo==="en_paralelo")p.partes=p.partes.map(x=>x.de&&x.id&&x.de+"|"+x.id===k?{...mpCampos(s),de:s.de,id:s.id}:x)}
  now.forEach((s,j)=>{const k=mpClave(s);if(k in o.pasos)return;let at=q.pasos.length;
    for(let i=j-1;i>=0;i--){const n=q.pasos.findIndex(x=>mpClave(x)===mpClave(now[i]));if(n>=0){at=n+1;break}}
    q.pasos.splice(at,0,{...mpClon(s),uid:mpUid(q)})});
  for(const p of q.pasos)if(p.tipo==="en_paralelo")mpUnion(p);
  q.pasos=q.pasos.filter(s=>s.tipo!=="en_paralelo"||s.partes.length);
  o.pasos=H;o.huella=mpHuellaPlan(H);return mpVueltasOk(q,antes)}
// Leave the copy as it is: the notice goes away until the suggested plan changes again.
function mpIgnorar(plan,id,now){const q=mpClon(plan),o=q.origen.find(x=>x.plan===id);if(o&&now){o.pasos=mpHuellas(now);o.huella=mpHuellaPlan(o.pasos)}return q}

// ---------- editing ----------

// A step in parallel takes the union of its parts' pieces (the generator's `en_paralelo`).
function mpUnion(s){const ps=(s.partes||[]).filter(p=>!p.etapa_e&&p.R);s.R=[...new Set(ps.flatMap(p=>p.R))];s.prefer=[...new Set(ps.flatMap(p=>p.prefer||[]))];return s}
// A first pass whose step went away goes before the step that came after it (`antes`: the uids before the change), or
// the last one; with no steps left, it goes too.
function mpVueltasOk(q,antes){const us=new Set(q.pasos.map(s=>s.uid)),last=(q.pasos[q.pasos.length-1]||{}).uid;
  q.vueltas=q.vueltas.filter(()=>us.size).map(v=>us.has(v.antes)?v:{...v,antes:antes.slice(antes.indexOf(v.antes)+1).find(u=>us.has(u))||last});return q}
function mpAgregar(plan,paso,i){const q=mpClon(plan),z={...mpClon(paso),uid:mpUid(q)};if(i==null||i>q.pasos.length)q.pasos.push(z);else q.pasos.splice(i,0,z);return q}
function mpSacar(plan,uid){const q=mpClon(plan),antes=q.pasos.map(s=>s.uid);q.pasos=q.pasos.filter(s=>s.uid!==uid);return mpVueltasOk(q,antes)}
function mpMover(plan,uid,delta){const q=mpClon(plan),i=q.pasos.findIndex(s=>s.uid===uid),j=i+delta;if(i<0||j<0||j>=q.pasos.length)return q;const [s]=q.pasos.splice(i,1);q.pasos.splice(j,0,s);return q}
// Move a step to just after another (or to the start, with null).
function mpMoverA(plan,uid,despues){const q=mpClon(plan),i=q.pasos.findIndex(s=>s.uid===uid);if(i<0)return q;const [s]=q.pasos.splice(i,1);const j=despues?q.pasos.findIndex(x=>x.uid===despues)+1:0;q.pasos.splice(j,0,s);return q}
// The stop of a book (a step, or part `parte` of a step in parallel): its pieces up to `hasta` (null: the whole book).
function mpCambiarParada(plan,uid,parte,hasta,piezas){const q=mpClon(plan),s=q.pasos.find(x=>x.uid===uid);if(!s)return q;
  const o=s.tipo==="en_paralelo"?(s.partes||[])[parte]:s.tipo==="d"?s:null,b=mpLibro(o);if(!b)return q;
  if(hasta)o.hasta=hasta;else delete o.hasta;o.R=mpLibroR(piezas,o.desde,hasta);o.t=o.desde?o.t:mpTituloLibro(b,hasta);
  if(s.tipo==="en_paralelo"){mpUnion(s);s.t=s.partes.map(p=>p.t).join(" ∥ ")}return q}
function mpElegir(plan,uid,i){const q=mpClon(plan),s=q.pasos.find(x=>x.uid===uid);if(s&&s.tipo==="uno_de"&&i>=0&&i<s.opciones.length)s.elegido=i;return q}
// «Dejar solo esta opción»: the step becomes a plain one (or of stage E).
function mpSoloOpcion(plan,uid){const q=mpClon(plan),i=q.pasos.findIndex(x=>x.uid===uid),s=q.pasos[i];if(!s||s.tipo!=="uno_de")return q;
  const z={...mpCampos(s.opciones[s.elegido||0]),uid:s.uid,de:s.de,id:s.id,tipo:"d"};if(z.etapa_e){z.tipo="etapa_e";delete z.etapa_e}if(s.parada)z.parada=true;q.pasos[i]=z;return q}
// A step as the parts it adds to a group in parallel: its own parts, or itself (a «uno de», its option chosen).
const mpComoPartes=s=>s.tipo==="en_paralelo"?s.partes.map(mpClon):s.tipo==="uno_de"?[{...mpCampos(s.opciones[s.elegido||0]),de:s.de,id:s.id}]:s.tipo==="etapa_e"?[{t:s.t,etapa_e:true,...(s.libro?{libro:s.libro}:{}),de:s.de,id:s.id}]:[{...mpCampos(s),de:s.de,id:s.id}];
// «Leer en paralelo con el siguiente»: the step and the next one become one step in parallel. The total does not change.
function mpUnir(plan,uid){const q=mpClon(plan),i=q.pasos.findIndex(s=>s.uid===uid),a=q.pasos[i],b=q.pasos[i+1];if(!a||!b)return q;
  const partes=[...mpComoPartes(a),...mpComoPartes(b)].map(p=>{const z={...p};if(!z.de)delete z.de;if(!z.id)delete z.id;return z});
  const s=mpUnion({uid:a.uid,de:null,id:null,tipo:"en_paralelo",t:partes.map(p=>p.t).join(" ∥ "),partes});if(a.parada||b.parada)s.parada=true;
  q.pasos.splice(i,2,s);q.vueltas=q.vueltas.map(v=>v.antes===b.uid?{...v,antes:a.uid}:v);return q}
// «Separar»: each part becomes a step, in its order; a part that was a step of a suggested plan gets back its plan and id.
function mpSeparar(plan,uid){const q=mpClon(plan),i=q.pasos.findIndex(s=>s.uid===uid),s=q.pasos[i];if(!s||s.tipo!=="en_paralelo")return q;
  const out=s.partes.map((p,j)=>{const z={...mpCampos(p),uid:j?null:s.uid,tipo:p.etapa_e?"etapa_e":"d"};z.de=p.de||null;z.id=p.id||null;delete z.etapa_e;return z});
  q.pasos.splice(i,1,...out);for(const z of out)if(!z.uid)z.uid=mpUid(q);if(s.parada)out[out.length-1].parada=true;return q}
const mpParadaSwitch=(plan,uid)=>{const q=mpClon(plan),s=q.pasos.find(x=>x.uid===uid);if(s){if(s.parada)delete s.parada;else s.parada=true}return q};
function mpAgregarVuelta(plan,v,antes){const q=mpClon(plan);if(!q.pasos.some(s=>s.uid===antes))return q;
  if(q.vueltas.some(x=>x.piezas.join()===v.piezas.join()))return q;q.vueltas.push({uid:mpUid(q),de:v.de||null,t:v.t,piezas:[...v.piezas],antes});return q}
const mpSacarVuelta=(plan,uid)=>({...mpClon(plan),vueltas:plan.vueltas.filter(v=>v.uid!==uid).map(mpClon)});
const mpConfig=(plan,k,v)=>({costo:MP_COSTOS,recorrido:MP_RECORRIDOS,modo:MP_MODOS}[k]||[]).includes(v)?{...mpClon(plan),[k]:v}:plan;
// The steps of a destination already in the plan: a book (with any stop), a materia or an exam block.
const mpTiene=(plan,d)=>plan.pasos.some(s=>[s,...(s.partes||[]),...(s.tipo==="uno_de"?[(s.opciones||[])[s.elegido||0]]:[])].some(o=>o&&o.d===d));

// ---------- the figures ----------

// Each step after the ones before it (cadenaDe, from nothing: the generator's figures), with what was there before it
// (`Ub`, `UAb`, to compute its options and parts alone); the first passes, each with what was there before its step,
// apart (they satisfy nothing: they do not enter what comes after); the review, once; and the figure of reading each
// book whole («libros enteros»): the chapters of a book that repeat what another book of the plan already had (its
// review) are read too, and add.
function mpCalculo(plan){const rows=plan.pasos.map(mpFila),C=cadenaDe(rows);let U=new Set(),UA=new Set();
  const pasos=C.pasos.map((z,i)=>{const x={s:plan.pasos[i],z,Ub:U,UAb:UA};if(!z.e){U=new Set([...U,...z.mn]);UA=new Set([...UA,...z.ac])}return x});
  const at=uid=>Math.max(0,pasos.findIndex(x=>x.s.uid===uid));
  const vueltas=plan.vueltas.map(v=>{const i=at(v.antes),b=pasos[i]||{Ub:new Set(),UAb:new Set()},z=pasoDe(v.piezas,[],b.Ub,b.UAb);
    return{v,i,z,Ub:b.Ub,UAb:b.UAb,nuevos:{minimo:new Set([...z.mn].filter(k=>!b.Ub.has(k))),aconsejado:new Set([...z.ac].filter(k=>!b.UAb.has(k)))},minimo:z.minimo.horas,aconsejado:z.aconsejado.horas}});
  // the review: each piece once, the ones no later step brought
  const RM=new Set(),RA=new Set();for(const x of pasos)if(!x.z.e){x.z.rm.forEach(k=>RM.add(k));x.z.ra.forEach(k=>RA.add(k))}
  for(const k of [...RM])if(C.U.has(k))RM.delete(k);for(const k of [...RA])if(C.UA.has(k))RA.delete(k);
  const pg=S=>{const s=pagesOfSet(S);return p=>s.has(p)};
  const repaso={minimo:costoDe(RM,pg(C.U)).horas,aconsejado:costoDe(RA,pg(C.UA)).horas};
  // a book's own chapters that are review in a step (in each mode)
  for(const x of pasos){x.propio={minimo:new Set(),aconsejado:new Set()};if(x.z.e)continue;
    for(const o of mpPartes(x.s)){if(!mpLibro(o)||!o.R)continue;for(const k of o.R){if(x.z.rm.has(k))x.propio.minimo.add(k);if(x.z.ra.has(k))x.propio.aconsejado.add(k)}}}
  const PM=new Set(pasos.flatMap(x=>[...x.propio.minimo])),PA=new Set(pasos.flatMap(x=>[...x.propio.aconsejado]));
  const entero={minimo:C.minimo+costoDe(PM,pg(C.U)).horas,aconsejado:C.aconsejado+costoDe(PA,pg(C.UA)).horas};
  return{pasos,vueltas,minimo:C.minimo,aconsejado:C.aconsejado,repaso,entero,U:C.U,UA:C.UA,
    vueltasH:{minimo:vueltas.reduce((a,x)=>a+x.minimo,0),aconsejado:vueltas.reduce((a,x)=>a+x.aconsejado,0)}}}
// What each step has done, in the plan's cost: its hours minus what is left once the pages you read (`leido(page)`) are
// skipped, with the pages of the steps before it. A step of stage E has nothing to do. Also the plan's hours done.
function mpHecho(K,costo,leido){const m=costo==="aconsejado"?"aconsejado":"minimo";let tot=0,done=0;
  const out=K.pasos.map(x=>{if(x.z.e)return null;const S=x.z.nuevos[m],before=pagesOfSet(m==="minimo"?x.Ub:x.UAb),h=x.z[m].horas;
    const left=costoDe(S,p=>before.has(p)||leido(p)).horas,d=Math.max(0,h-left);tot+=h;done+=d;return{h,hecho:d,pct:h?Math.round(100*d/h):100,fin:left===0}});
  const vs=K.vueltas.map(x=>{const before=pagesOfSet(m==="minimo"?x.Ub:x.UAb),h=x[m],left=costoDe(x.nuevos[m],p=>before.has(p)||leido(p)).horas;return{h,hecho:Math.max(0,h-left),fin:left===0}});
  return{pasos:out,vueltas:vs,total:tot,hecho:done,pct:tot?Math.round(100*done/tot):0}}
// Where a review piece of a step was already seen: the earlier step that brought a piece of its materia.
function mpVistoEn(K,i,k){const m=MAT_OF[k];if(!m)return null;for(let j=i-1;j>=0;j--){const x=K.pasos[j];if(x.z.e)continue;for(const y of [...x.z.mn,...x.z.ac])if(MAT_OF[y]===m)return x.s}return null}

// ---------- the turns ----------

// Raw hours of a piece's pages not yet counted (each page once, wherever it falls first), counting them.
function mpHoras(k,seen){let h=0;for(const [p,x] of pageHrs(k))if(!seen.has(p)){seen.add(p);h+=x}return h}
// The plan in blocks of about `target` hours (DISENO: «por turnos»). The plan is cut in segments at its stops: what
// comes before a stop is finished before what comes after. Inside a segment each step is a lane (a step in parallel, a
// lane per part; a first pass, a lane of its own right before its step). «secuencial»: the lanes one after the other, the
// parts of a step in parallel taking turns; «turnos»: every lane of the segment takes turns, each block from the next
// lane whose next piece has what it requires already placed (the first lane not finished always does). A block ends at
// about `target` hours, at the end of its lane, or at a stop of its book. Each page counts once. Nothing is added for
// the core of the base: what the plan has is what it reads. `recorrido` «libros-enteros» puts back, in each book's lane,
// its chapters of review, marked and without hours.
function mpTurnos(plan,K,target){const m=plan.costo==="aconsejado"?"aconsejado":"minimo",mm=m==="minimo"?"mn":"ac",entero=plan.recorrido==="libros-enteros";
  const segs=[];let cur=[];
  K.pasos.forEach((x,i)=>{for(const v of K.vueltas.filter(y=>y.i===i))cur.push({tipo:"vuelta",v,i,partes:[{t:v.v.t,piezas:ordenPiezas(v.nuevos[m],v.v.piezas),repaso:new Set()}]});
    if(!x.z.e){const S=x.z.nuevos[m],ps=mpPartes(x.s).filter(o=>o&&!o.etapa_e&&o.R),own=[],taken=new Set();
      // each piece in the first part whose own pieces (alone, after what was there) have it; the rest, in the first part
      const sets=ps.map(o=>ps.length>1?new Set([...pasoDe(o.R,o.prefer,x.Ub,x.UAb)[mm]]):S);
      ps.forEach((o,j)=>{const mine=new Set([...S].filter(k=>!taken.has(k)&&sets[j].has(k)));mine.forEach(k=>taken.add(k));own.push({o,mine})});
      if(own.length)[...S].filter(k=>!taken.has(k)).forEach(k=>own[0].mine.add(k));
      const rv=x.propio[m];
      cur.push({tipo:"paso",x,i,partes:own.map(({o,mine})=>{const extra=entero&&mpLibro(o)?o.R.filter(k=>rv.has(k)):[];
        return{t:o.t,d:o.d,piezas:ordenPiezas(new Set([...mine,...extra]),o.R),repaso:new Set(extra)}})})}
    if(x.s.parada||i===K.pasos.length-1){if(cur.length)segs.push({hasta:x.s,items:cur});cur=[]}});
  if(cur.length)segs.push({hasta:null,items:cur});
  const stops=new Set();if(DESTS&&DESTS.libros)for(const x of Object.values(DESTS.libros))for(const p of x.paradas||[])stops.add(p.hasta);
  const seen=new Set(),placed=new Set(),blocks=[];
  const ready=k=>reqOf(k).every(([z,w,t])=>w!=="fuerte"||t==="consulta"||(isM(z)?true:placed.has(z)||!inSeg.has(z)));
  let inSeg=new Set();
  segs.forEach((g,si)=>{
    // the lanes: in «secuencial» each item is a group whose parts take turns; in «turnos» every part of the segment
    const lanes=[];g.items.forEach((it,ii)=>it.partes.forEach((p,pi)=>{if(p.piezas.length)lanes.push({it,ii,pi,p,q:[...p.piezas]})}));
    inSeg=new Set(lanes.flatMap(l=>l.q));
    const take=l=>{const b={seg:si,item:l.it,parte:l.pi,t:l.p.t,d:l.p.d||null,piezas:[],h:0};
      while(l.q.length){const k=l.q[0];if(placed.has(k)){l.q.shift();continue}if(b.piezas.length&&!ready(k))break;const sc=new Set(seen),h=l.p.repaso.has(k)?0:mpHoras(k,sc);
        if(b.piezas.length&&b.h+h>target*1.15&&b.h>=target*0.6)break;
        l.q.shift();if(!l.p.repaso.has(k))mpHoras(k,seen);placed.add(k);b.piezas.push({k,h,repaso:l.p.repaso.has(k)});b.h+=h;
        if(stops.has(k)&&b.h>=target*0.3&&l.q.length)break}
      if(b.piezas.length)blocks.push(b);return b.piezas.length>0};
    // the first lane not finished always takes a block (its first piece goes in even if not ready), so each round moves
    const rounds=ls=>{while(ls.some(l=>l.q.length))for(const l of ls){if(!l.q.length)continue;if(ls.find(y=>y.q.length)!==l&&!ready(l.q[0]))continue;take(l)}};
    if(plan.modo==="turnos")rounds(lanes);
    else{const groups=[];for(const l of lanes){const gr=groups.find(x=>x.ii===l.ii);if(gr)gr.ls.push(l);else groups.push({ii:l.ii,ls:[l]})}groups.forEach(gr=>rounds(gr.ls))}});
  return{segmentos:segs.map(g=>({hasta:g.hasta})),bloques:blocks,horas:blocks.reduce((a,b)=>a+b.h,0)}}
