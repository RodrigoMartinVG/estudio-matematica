// Las cifras de «Acerca de», que salen de data/indice.json y, cuando llegan, de los índices de los destinos y los planes;
// nunca se escriben a mano. cifrasSitio cuenta los libros de destino, los planes sugeridos, las lecturas, los tramos y las
// materias de la base, y toma de `problemas` lo que el generador cuenta de los problemas de examen de «Comprobá»
// (progtool/build_programs.py, problemas_out). Hasta la etapa D contaba las rutas.
// cifrasTextos arma las frases que las llevan: un dato que falta deja su frase vacía, nunca un «undefined». Archivo puro:
// lo cargan las pruebas.

// What the figures are, from the index as it is loaded and, once they are there, the indexes of the destinations and of
// the plans (`idx`: {destinos, planes}, data/destinos.json and data/planes.json). The tramos are still counted from the
// routes of the index, which hold every tramo of every book. A figure of `problemas`, or of a destination index that is
// not there, that is missing or is not a whole number is null.
function cifrasSitio(pr,idx){
  pr=pr&&typeof pr==="object"?pr:{};idx=idx&&typeof idx==="object"?idx:{};
  const rutas=Array.isArray(pr.rutas)?pr.rutas.filter(r=>r&&typeof r==="object"):[];
  const libros=idx.destinos&&idx.destinos.libros&&typeof idx.destinos.libros==="object"?Object.keys(idx.destinos.libros).length:null;
  const planes=idx.planes&&Array.isArray(idx.planes.planes)?idx.planes.planes.length:null;
  const P=pr.problemas&&typeof pr.problemas==="object"?pr.problemas:{},num=k=>Number.isInteger(P[k])&&P[k]>=0?P[k]:null;
  return {libros,planes,
    lecturas:pr.lecturas&&typeof pr.lecturas==="object"?Object.keys(pr.lecturas).length:0,
    tramos:rutas.reduce((a,r)=>a+(Array.isArray(r.tramos)?r.tramos.length:0),0),
    materias:Array.isArray(pr.materias)?pr.materias.length:0,
    problemas:num("distintos"),lugares:num("lugares"),conSol:num("con_sol"),conRef:num("con_ref"),
    lecturasCon:num("lecturas"),tramosCon:num("tramos"),maxLectura:num("max_lectura"),maxTramo:num("max_tramo")}}

// «1 lectura», «102 lecturas».
const cuantos=(n,uno,varios)=>`${nf(n)} ${n===1?uno:varios}`;

// The sentences of «Acerca de» that carry the figures, by the name of their place in the page (data-cifra):
// - tamano: how big the site is, at the head of «Cómo se armó» (the books and the plans once their indexes are there);
// - comprueba: how many exam problems «Comprobá» links, after the universities the syllabi were compared with;
// - problemas: the same, with how many places list them, at the head of «Cómo se eligen los problemas»;
// - pocos: the most one tramo and one reading have, and how many tramos have none;
// - sol, ref: how many link an official solution, and how many of the rest say where they are proved.
function cifrasTextos(c){
  c=c||{};const ok=x=>Number.isInteger(x)&&x>=0,t={tamano:"",comprueba:"",problemas:"",pocos:"",sol:"",ref:""};
  const hay=[ok(c.libros)&&c.libros?cuantos(c.libros,"libro de destino","libros de destino"):"",ok(c.planes)&&c.planes?cuantos(c.planes,"plan sugerido","planes sugeridos"):""].filter(Boolean);
  const piezas=[ok(c.lecturas)&&c.lecturas?cuantos(c.lecturas,"lectura","lecturas"):"",ok(c.tramos)&&c.tramos?cuantos(c.tramos,hay.length?"tramo":"tramo de los libros de destino",hay.length?"tramos":"tramos de los libros de destino"):""].filter(Boolean);
  const mats=ok(c.materias)&&c.materias?`, y la base de posgrado junta ${cuantos(c.materias,"materia","materias")}`:"";
  if(hay.length)t.tamano=`Hoy hay ${listY(hay)}${piezas.length?`, con ${listY(piezas)}`:""}${mats}.`;
  else if(piezas.length)t.tamano=`Hoy hay ${listY(piezas)}${mats}.`;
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
