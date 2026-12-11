// Cómo se escriben los textos: negrita, cursiva y enlaces simbólicos ([[l:…]], [[t:…]], [[m:…]], [[r:…]]) en md; la
// ubicación de una lectura (locCanon, locSays y rloc, que tienen que coincidir con loc_canon y loc_says de
// check/ubicaciones.py), sus páginas y su edición; etapas, exigencia y soluciones de los libros, y las filas de lecturas
// de cada tarjeta. Archivo puro: lo cargan las pruebas.
// *italics* and **bold**; a star opens only after a space or an opening sign and closes only before a space or punctuation,
// so mathematical stars (K*, T*, V*, §2.5*, ⊩*) are left alone

const md=s=>esc(s||"").replace(TOKRE,tokHTML).replace(/\*\*(\S(?:.*?\S)?)\*\*(?!\*)/g,"<b>$1</b>").replace(/(^|[\s(«“\[—–\/>])\*([^\s*](?:.*?[^\s*])?)\*(?=$|[\s.,;:)»”!?—–\/<])/g,"$1<i>$2</i>");
// Symbolic links in the texts (DISENO-MODELO-V3.md, section 2.4): [[l:<lectura>]], [[t:<tramo>]], [[m:<materia>]] and
// [[r:<ruta>]], optionally [[…|visible text]]. Each shows the piece's current name and links to its home: a reading to
// its materia's page, a tramo to its goal, a materia to the base, a route to it.
const TOKRE=/\[\[([lmtr]):([^\]|]+)(?:\|([^\]]*))?\]\]/g;
function tokHTML(all,kind,id,label,off,str){let name="",href="#";
  if(kind==="l"){const l=LEC[id];if(!l)return label||id;name=l.corto||l.t.split(":")[0];const m=MAT_OF["l:"+id];href=m?`#materia/${m}/${id}`:"#materias"}
  else if(kind==="t"){const x=TRAMO_OF.get("t:"+id);if(!x)return label||id;name=`${bookShort(x.r)} ${x.r.num}`;href=`#ruta/${x.p.id}/${id}`}
  else if(kind==="m"){const m=MAT[id];if(!m)return label||id;name=lowF(m.t);href=`#materia/${id}`}
  else{const q=PROGS.find(x=>x.id===id);if(!q)return label||id;name=q.tag||q.short;href=`#ruta/${id}`}
  if(!label&&(kind==="l"||kind==="m")&&(off===0||/[.!?»]\s*$/.test(str.slice(Math.max(0,off-3),off))))name=name[0].toUpperCase()+name.slice(1);  // a sentence starts with it
  return `<a class="lk" href="${href}">${label||esc(name).replace(/\*([^*]+)\*/g,"<i>$1</i>")}</a>`}
// Stages, book demand and solutions (progtool/libros, DISENO-MODELO-DE-DATOS.md, section 6), and the later edition of a
// book, when there is one (`ed_posterior`): the pages are always those of the edition next to its name.
const ETAPA={G:"grado avanzado",P1:"nivel de examen de calificación",P2:"especialidad"},ETAPA_C={G:"grado avanzado",P1:"examen de calificación",P2:"especialidad"};
const etapaTxt=(e,c)=>{if(!e)return"";const N=c?ETAPA_C:ETAPA;return e.desde===e.hasta?N[e.desde]:`${N[e.desde]} → ${N[e.hasta]}`};
const EXIG={guiada:["libro guiado","Pruebas completas paso a paso, muchos ejemplos y motivación, ritmo lento"],estandar:["libro estándar","Pruebas completas sin repetir lo rutinario; algunos pasos quedan como ejercicio"],densa:["libro denso","Muchos pasos dejados al lector, pocos ejemplos y mucho contenido por página"]};
const SOLN={completas:["con soluciones","Trae las soluciones de todos o casi todos los ejercicios"],seleccionadas:["soluciones de algunos ejercicios","Trae respuestas, soluciones o pistas para una parte de los ejercicios"]};
const edPost=r=>typeof r.ed_posterior==="string"&&r.ed_posterior?{t:`hay una posterior: ${r.ed_posterior}`,title:`Las páginas son de la edición que figura junto al nombre. Hay una posterior: ${r.ed_posterior}.${r.ed_posterior_nota?" "+r.ed_posterior_nota:""}`}:null;
// Solutions that the authors or the publisher publish online (`soluciones_url`, {url, nota}) count as solutions: the tag
// links to that page and says «en línea».
const solUrl=r=>r&&r.soluciones_url&&SOLN[r.soluciones]&&/^https:\/\//.test(r.soluciones_url.url||"")?r.soluciones_url:null;
const solTag=r=>{if(!SOLN[r.soluciones])return"";const u=solUrl(r),[t,h]=SOLN[r.soluciones];
  return u?`<a class="tag sol" href="${esc(u.url)}" target="_blank" rel="noopener" title="${esc(h+". "+(u.nota||""))}">${t}, en línea</a>`:`<span class="tag" title="${h}">${t}</span>`};
const bookTags=r=>`${r.libre&&/^https:\/\//.test(r.libre.url||"")?`<a class="tag libre" href="${esc(r.libre.url)}" target="_blank" rel="noopener" title="${esc(r.libre.nota||"")}">libre y legal</a>`:""}${EXIG[r.exigencia]?`<span class="tag ex-${r.exigencia}" title="${EXIG[r.exigencia][1]}">${EXIG[r.exigencia][0]}</span>`:""}${solTag(r)}${(e=>e?`<span class="tag" title="${esc(e.title)}">${esc(e.t)}</span>`:"")(edPost(r))}`;
// The books of a unit (or of a tramo: its goal and its readings at the side) that bring solutions, for «Comprobá»: each
// with its tag, and a link when they are online.
const solsHTML=(u,w="esta unidad")=>{const seen=new Set(),rs=[...(u.main||[]),...(u.comp||[]),...(u.alt||[])].filter(r=>SOLN[r.soluciones]&&!seen.has(r.book)&&seen.add(r.book));
  return `<p class="small" style="margin:6px 0 0">${rs.length?`En ${w} traen soluciones: ${listY(rs.map(r=>{const x=solUrl(r);return `${md(r.book)} (${SOLN[r.soluciones][0]}${x?`, <a href="${esc(x.url)}" target="_blank" rel="noopener">en línea</a>`:""})`}))}.`:`Ninguno de los libros de ${w} trae soluciones: para corregirte, apoyate en los otros caminos.`}</p>`};
// The reference bibliography in «Acerca de» (progtool/referencia.json, `referencia` in data/indice.json): a table on wide
// screens and a block per materia on narrow ones (estilos.css, .reft). The four book cells are lists of books ({t, libro},
// with the fields of its registry entry that the generator copies), one per line, each with its tags: free, solutions and
// a later edition, not the demand, which would fill the table. An empty cell is «—». A row's note goes in a row of its own,
// right below it.
const REF_COLS=[["referencia","Referencia"],["siguiente","Nivel siguiente"],["alternativas","Alternativas"],["castellano","En castellano"],["programas","En muchos programas"]];
const refTags=r=>bookTags({...r,exigencia:null});
const refCell=(v,h)=>{const xs=typeof v==="string"?(v==="—"?[]:[{t:v}]):v||[];
  return xs.length?`<td data-l="${h}">${xs.map(x=>`<span class="ri">${md(x.t)}${refTags(x)}</span>`).join("")}</td>`:`<td class="none" data-l="${h}">—</td>`};
const refTablaHTML=rows=>rows&&rows.length?`<div class="reft"><table><thead><tr><th scope="col">Materia</th>${REF_COLS.map(([,h])=>`<th scope="col">${h}</th>`).join("")}</tr></thead><tbody>${rows.map(f=>`<tr${f.nota?' class="cn"':""}><th scope="row">${md(f.materia)}</th>${REF_COLS.map(([k,h])=>refCell(f[k],h)).join("")}</tr>${f.nota?`<tr class="rnota"><td colspan="${REF_COLS.length+1}"><span class="rnota-k">Nota.</span> ${md(f.nota)}</td></tr>`:""}`).join("")}</tbody></table></div>`:"";
// The most demanding book of a route's goal (Neukirch's «denso» weighs more than Silverman's «estándar»).
const goalExig=p=>{const o=["guiada","estandar","densa"];let m=-1;for(const r of (p.next&&p.next.rows)||[])m=Math.max(m,o.indexOf(r.exigencia));return m>=0?o[m]:""};
// Two-level jumps of exigencia, from the generator (`saltos`): dense tramos reached only through units read in guided books.
const jumpNotes=p=>p.saltos||[];
// A route's minimum from scratch, split (hoursSplit), with a link: «El mínimo por partes, en horas: 311 propias y 1.501 de
// la base»; its total is in the line above it (costHead). Nothing when it needs nothing beyond its own pieces.
const hoursLine=p=>{const s=hoursSplit(p);if(!s.total||s.total<=s.propias)return"";
  return `El mínimo por partes, en horas: ${listY([`${nf(s.propias)} propias`,...(s.base?[`${nf(s.base)} de la <a href="#materias">base</a>`]:[])])}.`};
// The two costs of a route (model v4, stage A), in its header: the minimum first and the advised cost beside it, or one
// figure when they coincide (most routes), and the review apart, with what each one means a click away.
const costHead=p=>{const s=hoursSplit(p);if(!s.total)return"";const r=Math.max(s.repaso,s.repasoA);
  return `${s.aconsejado>s.total?`<b>Mínimo</b>, unas ${nf(s.total)} h desde cero · <b>aconsejado</b>, unas ${nf(s.aconsejado)} h`:`Unas ${nf(s.total)} h desde cero: el <b>mínimo</b> y el <b>aconsejado</b> coinciden`}${r?` · repaso aparte, unas ${nf(r)} h`:""}`};
const COSTO_EXPL="El mínimo es lo que la ruta usa de verdad: lo que sus libros necesitan para seguir las pruebas. El aconsejado suma lo que conviene leer antes aunque el libro lo desarrolle por su cuenta, como una primera pasada. Las dos cifras cuentan cada página una vez. Lo que repite otra forma de un tema que la ruta ya trae es repaso: se muestra con sus horas aparte y no suma. Lo que solo se consulta no suma horas.";
// How a route marks a piece of its lists (tipoOf, model v4): the chip, its explanation and the row that says why.
const TIPO_TAG={aconsejada:["aconsejada","Conviene antes, pero el libro desarrolla lo que usa: está en el aconsejado, no en el mínimo"],
  repaso:["repaso","Otra forma de algo que la ruta ya trae, o el repaso de una materia: va con sus horas aparte y no suma"],
  consulta:["para consultar","Se tiene a mano mientras se lee: no suma horas"]};
const tipoChipHTML=(p,k)=>{const t=tipoOf(p,k);return t&&TIPO_TAG[t]?`<span class="tag tipo-${t}" title="${esc(TIPO_TAG[t][1])}">${TIPO_TAG[t][0]}</span>`:""};
// The other form a piece of review repeats: the form of the equivalence that the route already has, or the materia.
const repasoDe_=(p,k,z)=>{const have=new Set([...(p.cierre||[]),...(p.cierre_aconsejado||[])]);
  if(isE(z)){const e=EQ[z.slice(2)];if(!e)return"";const f=e.formas.find(f=>!f.piezas.includes(k)&&f.piezas.every(x=>have.has(x)));return `«${esc(e.t)}»${f?`, que esta ruta ya trae con ${md(f.t)}`:""}`}
  const m=MAT[z.slice(2)];return m?`la materia <a href="#materia/${esc(m.id)}">${esc(m.t)}</a>, que esta ruta ya trae completa`:""};
// Of the reasons the requirements give (`por`, one per requirement), the first: they tend to say the same.
const tipoRowHTML=(p,k)=>{const t=tipoOf(p,k),x=(p.tipos||{})[k]||{};if(!t)return"";
  const rm=x.rol&&MAT[x.rol];
  const de=z=>{if(isE(z)){const e=EQ[z.slice(2)];return e?`«${esc(e.t)}»`:""}const m=MAT[z.slice(2)];return m?`la materia <a href="#materia/${esc(m.id)}">${esc(m.t)}</a>`:""};
  const txt=t==="repaso"&&(x.para||[]).length?`Es repaso porque la usa ${listY(x.para.map(z=>pieceA(z,p)))}, que también es repaso, y repite lo que esta ruta ya trae de ${listY((x.de||[]).map(de).filter(Boolean))||"otra forma"}. Va con sus horas aparte y no suma.`
    :t==="repaso"&&rm?`Es el repaso de la materia <a href="#materia/${esc(rm.id)}">${esc(rm.t)}</a>: repite algo que su camino supone, y lo que la ruta lee después lo desarrolla. ${(x.por||[]).slice(0,1).map(md).join(" ")} Por eso no está en el aconsejado: va con sus horas aparte y no suma.`
    :t==="repaso"?`Es otra forma de ${listY((x.de||[]).map(z=>repasoDe_(p,k,z)).filter(Boolean))||"algo que la ruta ya trae"}. Va con sus horas aparte y no suma.`
    :t==="consulta"?`${(x.por||[]).slice(0,1).map(md).join(" ")} Se tiene a mano mientras se lee: no suma horas.`
    :`${(x.por||[]).length?`${(c=>c&&c.length>1&&c[c.length-1][1]==="madurez"?`Conviene leer esto antes de ${pieceA(c[c.length-2][0],p)}, aunque no es imprescindible: `:"")((p.por_que||{})[k])}${(x.por||[]).slice(0,1).map(md).join(" ")}`:x.via?`La usa ${pieceA(x.via,p)}, que conviene leer antes.`:""} Por eso está en el aconsejado y no en el mínimo.`;
  return `<div class="ul tipo"><span class="k">${t==="repaso"?"Repaso":t==="consulta"?"Para consultar":"Aconsejada"}</span><div class="rds"><div class="rd">${txt.trim()}</div></div></div>`};
// A piece covered by the other form of an equivalence: why it counts as done, though it stays unticked.
const eqCubre=st=>st&&st.eq?`Cuenta como hecha porque marcaste ${md(st.form.t)}, que vale igual: las dos son formas de «${esc(st.eq.t)}». No queda tildada.`:"";
// «¿Por qué está esto en mi camino?»: the chain of requirements from the route's goal to the piece (`por_que`, from the
// generator), each link with its type: «Hatcher 3.2 usa Atiyah–Macdonald 2», «… aconseja leer antes …», «… consulta …».
const VERBO={usa:"usa",madurez:"aconseja leer antes",consulta:"consulta"};
const porQueHTML=(p,k)=>{const c=(p.por_que||{})[k];if(!c||c.length<2)return"";
  const name=z=>pieceA(z,p),parts=c.slice(1).map(([z,t,via])=>`${VERBO[t]||"usa"} ${name(z)}${via&&mOpts(via).length>1?` <span class="mute">(una de las formas de «${esc(pieceShort(via))}»)</span>`:""}`);
  return `<details class="more porque"><summary>¿Por qué está esto en mi camino?</summary><p class="small">${name(c[0][0])} ${parts.join(", que ")}.</p></details>`};
// The mark after the step where a route completes materias of the base (compMarks): «Hasta acá: queda completa la materia
// Banach–Hilbert (154 h)», with the hours of the list up to there (from scratch, in «el camino desde cero»).
// When the advised cost up to there differs from the minimum, it goes beside it («(140 h; aconsejado, 254 h)»).
const compHTML=(xs,cero)=>xs&&xs.length?`<p class="mcomp">Hasta acá: ${xs.length>1?"quedan completas las materias":"queda completa la materia"} ${listY(xs.map(x=>`<a href="#materia/${esc(x.m.id)}">${esc(x.m.t)}</a>`))} <span class="mcomp-h">(${nf(xs[0].h)} h${cero?" desde cero":""}${xs[0].ha!=null&&xs[0].ha!==xs[0].h?`; aconsejado, ${nf(xs[0].ha)} h`:""})</span></p>`:"";
// Cost in pages counting what a route needs from others (its minimum): from scratch, and with Medida done; the advised
// cost beside it when it is more.
const costLine=p=>{const c=p.costo;if(!c||c.desde_cero<=c.propias)return"";const a=c.aconsejado||{};return `<span class="rc-m">Con lo que pide de otras rutas, el mínimo: ${nf(c.desde_cero)} pág. (unas ${nf(c.horas_desde_cero||0)} h) desde cero${p.id!=="mira"&&c.tras_medida<c.desde_cero?`; ${nf(c.tras_medida)} (${nf(c.horas_tras_medida||0)} h) si ya hiciste Medida`:""}${a.horas_desde_cero>c.horas_desde_cero?`. Aconsejado, unas ${nf(a.horas_desde_cero)} h desde cero`:""}.</span>`};
// A location in a canonical form, to tell whether a label already says it: Roman and Arabic chapters are the same
// («cap. VII», «cap. 7»), «Cap. 4, §6» is §4.6 («Cap. II (Cassels), §§4–11» too), «de §1.1 a §3.2» is §§1.1–3.2,
// «§§4-1 a 4-5» (do Carmo numbers sections with a hyphen) is §§4.1–4.5, and «§5.2 y §5.3.1» is §§5.2–5.3.1.
const ROMN={I:1,V:5,X:10,L:50,C:100},romn=s=>{let v=0;for(let i=0;i<s.length;i++){const a=ROMN[s[i]],b=ROMN[s[i+1]]||0;v+=b>a?-a:a}return v};
const locCanon=t=>{let s=String(t||"").split(":")[0].replace(/\*/g,"").replace(/\s*\([^)\d]*\)/g,"");
  s=s.replace(/(§§?\s*)(\d+)-(\d+)(?:(\s*(?:a|y)\s*)(\d+)-(\d+))?/g,(m,p,a,b,j,c,d)=>p+a+"."+b+(j?"–"+c+"."+d:""));
  s=s.replace(/\bde §\s*(\S+?) a §\s*(\S+)/g,"§§$1–$2").replace(/\b([IVXLC]+)(?=[.\s,)–-]|$)/g,(m,r)=>String(romn(r)));
  s=s.replace(/caps?\.\s*(\d+)\s*,\s*§§?\s*(\d+)(?![\d.])(?:\s*[–-]\s*(\d+)(?![\d.]))?/gi,(m,c,a,b)=>"§§"+c+"."+a+(b?"–"+c+"."+b:""));
  return s.toLowerCase().replace(/caps?\.|cap[ií]tulos?|§§?|lecci[oó]n(es)?|partes?|ap[eé]ndices?|ap\./g," ").replace(/\s+/g," ").replace(/\s*([–.,-])\s*/g,(m,c)=>c==","?", ":c).replace(/-/g,"–").replace(/(\d) y (\d)/g,"$1–$2").trim()};
// The label says the location when it opens with it, after the book («Lang, cap. VII», «Shafarevich 1.6») or after a
// comma, as a whole: «cap. 1» is not in «Cap. 11», nor «apéndice C» in «Apéndices B–C», nor §9.3 in «Teorema 9.3».
const locSays=(txt,u)=>{const L=locCanon(txt),U=locCanon(u);if(!U)return true;
  for(let i=L.indexOf(U);i>=0;i=L.indexOf(U,i+1)){const pre=L.slice(0,i),post=L[i+U.length];
    if(post&&/[\p{L}\d.–]/u.test(post))continue;
    if(!pre||/, $/.test(pre)||(/^\S+ $/.test(pre)&&!/^(teorema|lema|proposici[oó]n|corolario|definici[oó]n|ejemplos?|ejercicios?|problemas?|figura|tabla) $/.test(pre)))return true}
  return false};
const nloc=t=>String(t||"").toLowerCase().replace(/\s+/g,"");
const rloc=(r,txt)=>{const u=r.ubic&&r.ubic.t;return u&&!nloc(txt).includes(nloc(u))&&!locSays(txt,u)?u+" · ":""};  // «caps. 4–5 · », unless the label or number already says it
// The edition the printed pages refer to, and its year: «(2ª ed., 2015)».
const edTxt=r=>{const inName=/ed\.\)|edici/i.test(r.book||""),ed=r.ed&&!inName?(/edici/i.test(r.ed)?r.ed:`${r.ed} ed.`):"",parts=[ed,r.anio?String(r.anio):""].filter(Boolean);return parts.length?` (${parts.join(", ")})`:""};
const readingHTML=r=>`<div class="rd"><b>${md(r.book)}${esc(edTxt(r))}</b> <span>${md(r.label)}</span> <em>${esc(r.a?`${rloc(r,r.label)}${(x=>x?x+" · ":"")(ppTxt(r))}${r.n} pág.${r.buy?" · para conseguir":""}`:(r.note||""))}</em>${bookTags(r)}</div>`;
const rowHTML=(l,a)=>a&&a.length?`<div class="ul"><span class="k">${l}</span><div class="rds">${a.map(readingHTML).join("")}</div></div>`:"";
// Pages: the printed ones of the edition next to the book (the file's own page numbers depend on the copy and are not
// shown). A book whose printed numbers could not be read shows only its location and its number of pages.
const ppTxt=(r0,rN)=>{rN=rN||r0;return r0.printed?`p. ${r0.a}–${rN.b}`:r0.pa&&rN.pb?`p. ${r0.pa}–${rN.pb}`:""};
const rpg=(r0,rN)=>{rN=rN||r0;if(!r0.a)return"para conseguir";const t=ppTxt(r0,rN)||`${nf(rN.b-r0.a+1)} pág.`;return t+(r0.buy?" · para conseguir":"")};
const locPages=(r,txt,rN)=>[rloc(r,txt).replace(/ · $/,""),rpg(r,rN)].filter(Boolean).join(" · ");
const listRow=(l,a,c,lc)=>a&&a.length?`<div class="ul${c?" "+c:""}"><span class="k">${l}</span><div class="rds"><ul class="tl${lc?" "+lc:""}">${a.map(x=>`<li>${md(x)}</li>`).join("")}</ul></div></div>`:"";
// «¿Cómo encararla?»: a quiet line at the top of every unit, tramo and piece of the base, to the study guide's cycle
// (#estudiar/ciclo); `fem` picks the pronoun («encararla» for a unit or a reading, «encararlo» for a tramo).
const encararHTML=fem=>`<p class="encarar small"><a href="#estudiar/ciclo">¿Cómo encarar${fem?"la":"lo"}?</a></p>`;
const textRow=(l,t,c)=>t?`<div class="ul${c?" "+c:""}"><span class="k">${l}</span><div class="rds"><div class="rd">${md(t)}</div></div></div>`:"";
const IC={ok:'<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 8.5l3 3 6-7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  book:'<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2.5 3.5H6A2 2 0 0 1 8 5.5v8a1.5 1.5 0 0 0-1.5-1.5h-4zM13.5 3.5H10a2 2 0 0 0-2 2v8a1.5 1.5 0 0 1 1.5-1.5h4z" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/></svg>'};
const shortNum=x=>String(x).replace(/^T\. (\d+), cap\. /,"T$1·");
// The ficha of a materia (site/data/materias.json, from the generator; DECISIONES-V3.md, section 16): its level and why,
// the exams that take it (the five general qualifying exams, the undergraduate references, those that take it as known
// and the exams of one area), its exam problems by class and its hours from scratch, as text.
const NIVEL_DE={calificacion:"De calificación",area:"De área",grado:"De grado",especialidad:"De especialidad"};
const PAPEL_T={camino:"camino",alternativa:"otro camino",primera_vuelta:"primera vuelta",opcionales:"opcional",repaso:"repaso"};
// The name of a class of exam inside a sentence: «calificación general», but «Part III» as it is.
const claseT=t=>/^[A-Z][a-z]+ [IVX]+$/.test(t)?t:lowF(t);
function examenesTxt(f,progs){const P=Object.fromEntries((progs||[]).map(p=>[p.id,p])),xs=f.piden||[],nm=x=>(P[x.p]||{}).t||x.p,of=c=>xs.filter(x=>(P[x.p]||{}).clase===c&&x.marca!=="supone");
  // the ones that take it whole, then «en parte» and the ones that take part of it: «Stanford y UCLA (áreas); en parte, Harvard»
  const grupo=(rot,c)=>{const g=of(c),e=g.filter(x=>x.marca===1).map(nm),p=g.filter(x=>x.marca!==1).map(nm);return g.length?`${rot}: ${[e.length?listY(e):"",p.length?`en parte, ${listY(p)}`:""].filter(Boolean).join("; ")}.`:""};
  const sab=xs.filter(x=>x.marca==="supone").map(nm),ar=f.examenes_de_area||[];
  return [grupo("Calificaciones generales","general"),grupo("Referencias de grado","grado"),sab.length?`La da${sab.length>1?"n":""} por sabida: ${listY(sab)}.`:"",ar.length?`${ar.length>1?"Exámenes":"Examen"} de área: ${listY(ar.map(x=>`«${esc(x.t||x)}»`))}.`:""].filter(Boolean).join(" ")||"Ningún temario de calificación la toma."}
function verifTxt(f,clases){const P=f.problemas||{},cs=Object.keys(P),n=cs.reduce((a,c)=>a+P[c].length,0);if(!n)return "Todavía no hay problemas de examen en su camino.";
  return `${nf(n)} ${n===1?"problema":"problemas"} de examen en su camino: ${listY(cs.map(c=>`${nf(P[c].length)} de ${claseT(((clases||{})[c]||{}).t||"otra clase")}`))}.`}
function horasTxt(f){const h=f.desde_cero;if(!h)return"";const mn=h.minimo.horas,ac=h.aconsejado.horas;return `Desde cero, con todo lo que pide antes: ${nf(h.minimo.paginas)} pág., unas ${nf(mn)} h${ac>mn?`; con lo que se aconseja leer antes, unas ${nf(ac)} h`:""}.`}
// The hours on a materia's card in the catalog (`costo` of the index): its path's and, when it asks for something before,
// the ones from scratch, the minimum and the advised cost, the same figures as the row «Horas» of its ficha: «unas 71 h ·
// desde cero, unas 169 h» or «unas 123 h · desde cero, unas 567 h (aconsejado, unas 593 h)».
const horasCard=c=>{const h=c.horas,z=c.horas_desde_cero??h,a=c.horas_aconsejado??z;return `unas ${nf(h)} h${z>h||a>z?` · desde cero, unas ${nf(z)} h${a>z?` (aconsejado, unas ${nf(a)} h)`:""}`:""}`};
// Since stage C: how a program takes a materia (its mark), «La piden» (each program with its exam, its mark, the topics it
// takes and a link to its source, the quote on hover, and below what it also asks that the path does not bring; then the
// exams of one area, each linked to one of its exams), a topic of the syllabus with the programs that take it, and what is
// left of a materia with what you marked.
const MARCA_T=x=>x===1?"entera":x==="supone"?"la da por sabida":"en parte";
const httpsA=(u,t,ti)=>/^https:\/\//.test(u||"")?`<a href="${esc(u)}" target="_blank" rel="noopener"${ti?` title="${esc(ti)}"`:""}>${t}</a>`:t;
// A topic a program asks under a materia whose path does not bring it (`fuera` of its mark): with the piece of the site
// that teaches it and its hours, or that no piece does yet, and its note. `hecha(k)`: the mark of a piece done, or "".
const fueraTemaTxt=(x,hecha)=>`${md(x.t)} (${x.en?`en ${pieceA(x.en,null)}${hecha?hecha(x.en):""}, unas ${nf(Math.round(pieceHours(x.en)))} h`:"todavía en ninguna pieza del sitio"}${x.nota?`; ${md(String(x.nota).replace(/\.$/,""))}`:""})`;
function pidenHTML(f,progs,hecha){const P=Object.fromEntries((progs||[]).map(p=>[p.id,p])),ix=x=>(progs||[]).indexOf(P[x.p]);
  const xs=[...(f.piden||[])].sort((a,b)=>(a.marca==="supone")-(b.marca==="supone")||ix(a)-ix(b));
  const tp=x=>typeof x.marca==="number"&&(x.fuera||[]).length?`<span class="tp">También pide: ${listY(x.fuera.map(y=>fueraTemaTxt(y,hecha)))}.</span>`:"";
  const li=[...xs.map(x=>{const p=P[x.p]||{t:x.p};return `<li><b>${esc(p.t)}</b>${p.examen?` <span class="mute">· ${esc(p.examen)}</span>`:""}: ${MARCA_T(x.marca)}${(x.temas||[]).length?` — ${esc(x.temas.join("; "))}`:""}. ${httpsA(x.fuente,"Fuente",x.cita)}${tp(x)}</li>`}),
    ...(f.examenes_de_area||[]).map(e=>`<li>${httpsA(e.url,`«${esc(e.t)}»`)}: examen de área.</li>`)];
  return li.length?`<ul class="tl small">${li.join("")}</ul>`:""}
const temaHTML=(x,progs)=>{const P=Object.fromEntries((progs||[]).map(p=>[p.id,p.t])),ps=(x.programas||[]).map(p=>P[p]||p);return `${md(x.t)}${ps.length?` <span class="mute">· ${esc(listY(ps))}</span>`:""}`};
// dz: the materia from where you are (desdeCero with what is marked); pre, preA: the hours of what it asks before, in each cost.
function faltaTxt(dz,pre,preA){const mn=dz.minimo.horas,ac=dz.aconsejado.horas;
  if(!mn&&!ac)return "Con lo que marcaste, ya está todo: su camino y lo que pide antes.";
  if(!mn)return `Con lo que marcaste, ya está lo imprescindible; lo aconsejado suma unas ${nf(ac)} h.`;
  return `Con lo que marcaste te faltan unas ${nf(mn)} h${ac>mn?` (aconsejado, unas ${nf(ac)} h)`:""}${pre||preA?`; de eso, lo que pide antes: unas ${nf(pre)} h${preA>pre?` (aconsejado, unas ${nf(preA)} h)`:""}`:""}.`}
// Who asks a materia of a block, among the chosen programs: «Harvard y Stanford; en parte, UNAM».
function quienesTxt(m,ids,marca,progs){const P=Object.fromEntries((progs||[]).map(p=>[p.id,p.t])),e=ids.filter(p=>marca(p,m)===1).map(p=>P[p]||p),q=ids.filter(p=>typeof marca(p,m)==="number"&&marca(p,m)!==1).map(p=>P[p]||p);
  return [e.length?listY(e):"",q.length?`en parte, ${listY(q)}`:""].filter(Boolean).join("; ")}
