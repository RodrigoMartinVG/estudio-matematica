// Las cifras de «Acerca de», que salen de data/indice.json y nunca se escriben a mano. cifrasSitio cuenta las rutas
// (principales y para profundizar), las lecturas, los tramos de las metas y las materias de la base, y toma de `problemas`
// lo que el generador cuenta de los problemas de examen de «Comprobá» (progtool/build_programs.py, problemas_out).
// cifrasTextos arma las frases que las llevan: un dato que falta deja su frase vacía, nunca un «undefined». Archivo puro:
// lo cargan las pruebas.

// What the figures are, from the index as it is loaded (before setModel touches it). A figure of `problemas` that is
// missing or is not a whole number is null.
function cifrasSitio(pr){
  pr=pr&&typeof pr==="object"?pr:{};
  const rutas=Array.isArray(pr.rutas)?pr.rutas.filter(r=>r&&typeof r==="object"):[],deep=rutas.filter(r=>r.kind==="profundizacion").length;
  const P=pr.problemas&&typeof pr.problemas==="object"?pr.problemas:{},num=k=>Number.isInteger(P[k])&&P[k]>=0?P[k]:null;
  return {rutas:rutas.length,principales:rutas.length-deep,profundizar:deep,
    lecturas:pr.lecturas&&typeof pr.lecturas==="object"?Object.keys(pr.lecturas).length:0,
    tramos:rutas.reduce((a,r)=>a+(Array.isArray(r.tramos)?r.tramos.length:0),0),
    materias:Array.isArray(pr.materias)?pr.materias.length:0,
    problemas:num("distintos"),lugares:num("lugares"),conSol:num("con_sol"),conRef:num("con_ref"),
    lecturasCon:num("lecturas"),tramosCon:num("tramos"),maxLectura:num("max_lectura"),maxTramo:num("max_tramo")}}

// «1 ruta», «36 rutas».
const cuantos=(n,uno,varios)=>`${nf(n)} ${n===1?uno:varios}`;

// The sentences of «Acerca de» that carry the figures, by the name of their place in the page (data-cifra):
// - tamano: how big the site is, at the head of «Cómo se armó»;
// - comprueba: how many exam problems «Comprobá» links, after the universities the syllabi were compared with;
// - problemas: the same, with how many places list them, at the head of «Cómo se eligen los problemas»;
// - pocos: the most one tramo and one reading have, and how many tramos have none;
// - sol, ref: how many link an official solution, and how many of the rest say where they are proved.
function cifrasTextos(c){
  c=c||{};const ok=x=>Number.isInteger(x)&&x>=0,t={tamano:"",comprueba:"",problemas:"",pocos:"",sol:"",ref:""};
  if(ok(c.rutas)&&c.rutas>0){
    const extra=[ok(c.lecturas)&&c.lecturas?cuantos(c.lecturas,"lectura","lecturas"):"",ok(c.tramos)&&c.tramos?cuantos(c.tramos,"tramo de los libros meta","tramos de los libros meta"):""].filter(Boolean);
    t.tamano=`Hoy hay ${cuantos(c.rutas,"ruta","rutas")}${ok(c.profundizar)&&c.profundizar?` (${nf(c.principales)} ${c.principales===1?"principal":"principales"} y ${nf(c.profundizar)} para profundizar)`:""}${extra.length?`, con ${listY(extra)}`:""}${ok(c.materias)&&c.materias?`, y la base de posgrado junta ${cuantos(c.materias,"materia","materias")}`:""}.`}
  if(ok(c.problemas)&&c.problemas>0){
    t.comprueba=`«Comprobá» enlaza ${cuantos(c.problemas,"problema de examen","problemas de examen distintos")}, ${c.problemas===1?"clasificado":"clasificados uno por uno"} según la lectura o el tramo que evalúa${c.problemas===1?"":"n"}.`;
    const where=[ok(c.lecturasCon)&&c.lecturasCon?cuantos(c.lecturasCon,"lectura","lecturas"):"",ok(c.tramosCon)&&c.tramosCon?cuantos(c.tramosCon,"tramo","tramos"):""].filter(Boolean);
    const veces=ok(c.lugares)&&c.lugares>c.problemas;
    t.problemas=`${c.problemas===1?"Hoy hay 1 problema":`Hoy son ${nf(c.problemas)} problemas distintos`}.${veces?` Algunos sirven para más de una lectura o tramo: en total aparecen ${nf(c.lugares)} veces`:""}${where.length?`${veces?",":c.problemas===1?" Está":" Están"} en ${listY(where)}`:""}${veces||where.length?".":""}`}
  if(ok(c.maxTramo)||ok(c.maxLectura)){
    const most=[ok(c.maxTramo)?`${nf(c.maxTramo)} por tramo`:"",ok(c.maxLectura)?`${nf(c.maxLectura)} por lectura`:""].filter(Boolean);
    const sin=ok(c.tramos)&&ok(c.tramosCon)&&c.tramos>=c.tramosCon?c.tramos-c.tramosCon:null;
    t.pocos=`A lo sumo ${listY(most)}. Si ningún problema le corresponde de verdad a una pieza, no lleva ninguno${sin?`: hoy ${nf(sin)} de los ${nf(c.tramos)} tramos no tienen`:""}.`}
  if(ok(c.conSol))t.sol=c.conSol===1?"Uno enlaza la solución que publicó el departamento o la cátedra.":`Son ${nf(c.conSol)} los que enlazan la solución que publicó el departamento o la cátedra.`;
  if(ok(c.conRef))t.ref=c.conRef===1?"De los que no la tienen, uno dice dónde se prueba el resultado en un libro del sitio.":`De los que no la tienen, ${nf(c.conRef)} dicen dónde se prueba el resultado en un libro del sitio.`;
  return t}
