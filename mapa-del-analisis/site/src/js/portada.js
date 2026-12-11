// La portada (#inicio, con la tapa y su emblema animado), el catálogo (#rutas) y «Por dónde empezar» (#empezar), los tres
// en renderHome, y la ficha de cada área (#area/<id>, renderArea).
// The home page says what the site is and how it works; the catalogue of routes is #rutas. carOrder: the routes of
// the home carousel, one area after another in turn, so that neighbours differ in colour.

const carOrder=()=>{const g=progsByArea().map(([,ps])=>ps.slice()),out=[];while(g.some(x=>x.length))for(const x of g)if(x.length)out.push(x.shift());return out};
// The cover: «Entrar» glides down to the home page proper, and the menu brand shows once the cover's name has scrolled away.
{const nm=document.querySelector(".cv-name");if(nm){if("IntersectionObserver" in window)new IntersectionObserver(([e])=>document.body.classList.toggle("cv-past",!e.isIntersecting),{rootMargin:"-48px 0px 0px 0px"}).observe(nm);else document.body.classList.add("cv-past")}}
document.addEventListener("click",e=>{if(!e.target.closest("[data-cv-go]"))return;const t=document.getElementById("portada");if(t)t.scrollIntoView({behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"auto":"smooth"})});
// The cover's emblem, drawn frame by frame on a canvas over the static drawing: the sphere opens into a torus and closes
// again, every 30 s. At rest the nine circles are the drawing's great circles (tilted by acos(46/148), 20° apart), and
// any two of them cut each other at two points. On the torus (radii .64 and .36 of the sphere's) they are Villarceau
// circles, 40° apart, and any two of them are linked, like the fibres of the Hopf fibration. In between, each circle's
// centre moves out from the middle while its radius shrinks by as much, so all of them stay circles inside the sphere,
// and the torus's axis leans back a little so that its hole shows. The route is the circle at 0°: its units and goal
// stay at the same points of it, and the light runs from the first unit to the goal at even speed. The whole thing turns
// once every two minutes, like the static drawing. It runs only while the cover is on screen; with reduced motion, or
// without canvas, the static drawing stays.
{const box=document.querySelector(".cv-orb");
 if(box&&document.createElement("canvas").getContext){
  const cv=document.createElement("canvas"),ctx=cv.getContext("2d"),RM=matchMedia("(prefers-reduced-motion: reduce)");
  cv.className="orb-live";cv.setAttribute("aria-hidden","true");box.appendChild(cv);
  const R=148,TH0=Math.acos(46/R),RR=.36,TH1=Math.asin(RR/(1-RR)),LEAN=.5,N=9,M=96,D=Math.PI/180,
        UNITS=[.5,1,1.59,2.1].map(s=>Math.PI-s),GOAL=Math.PI-2.65,
        sm=x=>x<=0?0:x>=1?1:x*x*(3-2*x);
  let acc="#e8380f",ink="#151110",vis=false,raf=0,prev=0,T=0,cyc=0,n=0;
  const pal=()=>{cv.style.color="var(--acc)";acc=getComputedStyle(cv).color;cv.style.color="var(--ink)";ink=getComputedStyle(cv).color};
  const fit=()=>{const w=box.clientWidth,r=window.devicePixelRatio||1;if(w&&cv.width!==Math.round(w*r)){cv.width=cv.height=Math.round(w*r)}};
  const path=(segs,w,c,o)=>{ctx.globalAlpha=o;ctx.lineWidth=w;ctx.strokeStyle=c;ctx.beginPath();for(const [a,b] of segs){ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1])}ctx.stroke()};
  const knock=draw=>{ctx.globalCompositeOperation="destination-out";ctx.globalAlpha=1;draw();ctx.globalCompositeOperation="source-over"};
  const disc=(p,r,c,o)=>{ctx.globalAlpha=o;ctx.fillStyle=c;ctx.beginPath();ctx.arc(p[0],p[1],r,0,7);ctx.fill()};
  const frame=now=>{
   raf=0;if(!vis||RM.matches)return;
   const dt=prev?Math.min(.1,(now-prev)/1000):0;prev=now;T+=dt;cyc=(cyc+dt)%30;if(n++%120===0){pal();fit()}
   const c=cyc,e=sm(c<10?0:c<16?(c-10)/6:c<24?1:1-(c-24)/6),
         d=RR*e,rho=1-d,th=TH0+(TH1-TH0)*e,ct=Math.cos(th),st=Math.sin(th),cb=Math.cos(LEAN*e),sb=Math.sin(LEAN*e),
         spin=T*Math.PI/60-16*D,step=(20+20*e)*D;
   const P=(u,t)=>{const cu=Math.cos(u),su=Math.sin(u),a=d+rho*Math.cos(t),q=rho*Math.sin(t),
                       x=a*cu-q*su*ct,y=a*su+q*cu*ct,z=q*st;return[x*R,(y*cb-z*sb)*R,y*sb+z*cb]};
   const k=cv.width/400,segs=[];
   for(let j=0;j<N;j++){const u=spin+j*step;let p=P(u,0);
    for(let i=1;i<=M;i++){const q=P(u,i/M*2*Math.PI);segs.push([p,q,(p[2]+q[2])/2,j]);p=q}}
   const route=spin,dots=UNITS.map(t=>P(route,t)),goal=P(route,GOAL),f=(T%5)/5;
   let light=null;
   if(f<.7){const pts=[],L=[0];for(let i=0;i<=40;i++){pts.push(P(route,UNITS[0]+(GOAL-UNITS[0])*i/40));if(i)L.push(L[i-1]+Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]))}
    const want=L[40]*f/.7;let i=1;while(i<40&&L[i]<want)i++;const g=(want-L[i-1])/((L[i]-L[i-1])||1),a=pts[i-1],b=pts[i];
    light=[a[0]+(b[0]-a[0])*g,a[1]+(b[1]-a[1])*g,a[2]+(b[2]-a[2])*g,f<.08?f/.08:f<.64?1:(.7-f)/.06]}
   const items=segs.concat(dots.map(p=>[p,null,p[2]+.01,"d"]),[[goal,null,goal[2]+.01,"g"]],light?[[light,null,light[2]+.02,"l"]]:[]);
   items.sort((A,B)=>A[2]-B[2]);
   ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,cv.width,cv.height);ctx.setTransform(k,0,0,k,cv.width/2,cv.height/2);
   // Segments go out in batches of the same kind, shade and depth slice, so each batch is one path: fewer calls, and no
   // darker beads where the faint ones join.
   const soft=.12+.3*e;let key="",batch=[];
   const flush=()=>{if(!batch.length)return;const rt=key[0]==="r",s=+key.split(":")[1]/8,w=rt?1.3+1.1*s:1+.4*s;
    if(s>.5)knock(()=>{ctx.lineCap="butt";path(batch,w+5.6,"#000",1)});
    ctx.lineCap="round";path(batch,w,rt?ink:acc,.3+.7*s);batch=[]};
   for(const [a,b,z,j] of items){const s=sm((z+soft)/(2*soft));
    if(b){const kk=(j===0?"r":"o")+":"+Math.round(s*8)+":"+Math.floor(z*16);if(kk!==key){flush();key=kk}batch.push([a,b]);continue}
    flush();key="";
    if(j==="d"){knock(()=>disc(a,7,"#000",1));disc(a,3.6,ink,.35+.65*s)}
    else if(j==="g"){knock(()=>disc(a,10.5,"#000",1));disc(a,6.4,acc,.45+.55*s);
     if(f>=.7){const q=(f-.7)/.3;ctx.globalAlpha=.85*(1-q);ctx.lineWidth=1.6;ctx.strokeStyle=acc;ctx.beginPath();ctx.arc(a[0],a[1],6.4+15.6*q,0,7);ctx.stroke()}}
    else{ctx.shadowColor=acc;ctx.shadowBlur=5*k;disc(a,4.4,ink,a[3]);ctx.shadowBlur=0}}
   flush();
   ctx.globalAlpha=1-.6*e;ctx.lineWidth=2.6;ctx.strokeStyle=acc;ctx.beginPath();ctx.arc(0,0,R,0,7);ctx.stroke();ctx.globalAlpha=1;
   box.classList.add("live");
   raf=requestAnimationFrame(frame)};
  const go=()=>{if(vis&&!RM.matches){if(!raf){prev=0;pal();fit();raf=requestAnimationFrame(frame)}}
   else{if(raf)cancelAnimationFrame(raf);raf=0;if(RM.matches){box.classList.remove("live");ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,cv.width,cv.height)}}};
  if("IntersectionObserver" in window)new IntersectionObserver(([en])=>{vis=en.isIntersecting;go()}).observe(box);else{vis=true;go()}
  if("ResizeObserver" in window)new ResizeObserver(fit).observe(box);
  RM.addEventListener?.("change",go)}}
function landHTML(){
  const main=PROGS.filter(q=>!isDeep(q)),deep=PROGS.filter(isDeep),entry=PROGS.filter(q=>q.entrada).map(q=>esc(q.tag||q.short));
  const goals=["mira","topologia-algebraica","geometria-algebraica","geometria-diferencial"].map(id=>PROGS.find(q=>q.id===id)).filter(Boolean).map(q=>md(String(q.goal_short||"")));
  const areaCard=([a,ps])=>{const id=areaId(a),inner=`<i></i><b>${esc(a)}</b><span>${listY(ps.map(q=>esc(q.tag||q.short)))}</span>`,st=`style="--ac:${ACOL[a]||"var(--mute)"}"`;return id?`<a class="ag" href="#area/${esc(id)}" ${st}>${inner}</a>`:`<div class="ag" ${st}>${inner}</div>`};
  return `<section class="land-sec"><h2 class="land-h">Cómo funciona</h2>
  <ol class="steps">
    <li><b>Elegí una ruta</b><p>Cada ruta lleva a un libro clásico de posgrado de un área, como ${listY(goals)}. Hay ${main.length} rutas principales${deep.length?` y ${deep.length} para profundizar`:""}.</p></li>
    <li><b>Avanzá por unidades</b><p>Como el programa de una materia: qué leer, con las páginas exactas, ejercicios y lo que deberías poder hacer al terminar. Los tramos del libro meta aparecen cuando ya tenés lo que usan.</p></li>
    <li><b>Marcá lo que hacés</b><p>Tu progreso queda guardado en este navegador y se puede exportar. Una lectura que leen varias rutas, o la base, queda marcada en todas partes.</p></li>
  </ol>
  <div class="anat" role="img" aria-label="Así es una ruta: unidades, tramos del libro meta intercalados y, al final, exámenes para practicar"><span class="an u"><i>1</i>Unidad</span><span class="ar">→</span><span class="an u"><i>2</i>Unidad</span><span class="ar">→</span><span class="an g">${IC.book}Tramo del libro meta</span><span class="ar">→</span><span class="an u"><i>3</i>Unidad</span><span class="ar">→</span><span class="an g">${IC.book}Tramo</span><span class="ar">→</span><span class="an d">…</span><span class="ar">→</span><span class="an x">Exámenes para practicar</span></div></section>
  <section class="land-sec land-atlas"><div><h2 class="land-h">Un atlas de la matemática pura</h2>
    <p>«Orbis», en latín, es el círculo y también el mundo: Orbis Mathematicus, el mundo de la matemática. En geometría, a un mundo así lo describe un atlas, una familia de cartas que, juntas, lo cubren todo y coinciden donde se superponen.</p>
    <p>Acá cada ruta es una carta: ninguna alcanza sola, y lo que dos rutas comparten se estudia una sola vez.</p></div>
    <div class="areas-g">${progsByArea().filter(([a])=>a!=="Otras").map(areaCard).join("")}</div></section>
  <section class="land-sec land-two">
    <div><h3>Para quién</h3><p>Para quien tiene firme el cálculo de una carrera de ciencias o de ingeniería, aunque nunca haya escrito una demostración, y quiere llegar, a su ritmo, al nivel de los exámenes de doctorado. Las rutas piden poco conocimiento previo pero meses de constancia: la costumbre de leer y escribir demostraciones se construye en el camino, y hace falta alguna forma de saber si lo hecho está bien.${entry.length?` Las rutas de entrada, ${listY(entry)}, suben de a poco, con libros guiados.`:""} <a href="#empezar">Antes de empezar</a></p></div>
    <div><h3>Cómo se armó</h3><p>Cada ruta salió de leer el libro meta para ver qué usa de verdad, y se comparó con programas y exámenes de calificación de universidades como Harvard, UCLA, Princeton y la UNAM (<a href="#acerca">más detalle</a>).</p></div>
    <div><h3>Qué abarca</h3><p>Análisis, álgebra, geometría y topología, teoría de números, lógica, combinatoria, probabilidad y sistemas dinámicos. No entran el análisis numérico, la optimización, la estadística ni la física matemática.</p></div>
  </section>`}
// It draws the one of #inicio, #rutas and #empezar on screen, and leaves the other two for showTab.
function renderHome(){
  const el=$("#homeView");if(!el||!PROGS.length)return;
  const tab=document.body.dataset.cur;for(const t of HOME_TABS)if(t!==tab)STALE.add(t);if(!HOME_TABS.includes(tab))return;STALE.delete(tab);
  const on=progOnNow(),cov=coverage(),cur=PROGS[progOn]||PROGS[0];
  const card=(p,ctx)=>{const st=progStats(p,cov),pct=on&&st.total?Math.round(100*st.done/st.total):0,started=on&&st.done>0,nx=nextOf(p,cov,on),a=areaOf(p.id);
    const nUnits=p.units.filter(u=>!u.opt).length,nOpt=p.units.length-nUnits,gp=goalPageSet(p).size;
    const s=nx?`${started?`<b>${pct} %</b> · sigue: `:"empieza por: "}${stepTitlePlain(p,nx)}`:"<b>Terminada</b>";
    return `<a class="rc${p.id===cur.id?" cur":""}${isDeep(p)?" deep":""}" href="#ruta/${esc(p.id)}" style="--ac:${ACOL[a]||"var(--mute)"}"><span class="rc-art">${artSVG(p.id)}</span>${ctx==="grid"?"":`<span class="rc-area"><i></i>${esc(a)}</span>`}<span class="rc-t">${esc(p.tag||p.short)}${isDeep(p)?' <span class="tag">opcional</span>':""}</span>${alsoHTML(p.id,"rc-also")}<span class="rc-g">${md(p.goal||p.goal_short||"")}</span>${(()=>{const gx=goalExig(p);return p.etapa||gx?`<span class="rc-et">${etapaTxt(p.etapa,true)}${p.etapa&&gx?" · ":""}${gx?`meta: ${EXIG[gx][0]}`:""}</span>`:""})()}<span class="bar"><i style="width:${pct}%"></i></span><span class="rc-s">${s}</span><span class="rc-dep">${arrHTML(p)}</span><span class="rc-m">${nUnits?`${nUnits} unidad${nUnits===1?"":"es"}${nOpt?` y ${nOpt} opcional${nOpt>1?"es":""}`:""} · ${nf(p.required_pages||0)} pág. de unidades${gp?` y ${nf(gp)} de la meta`:""}`:`Sin unidades obligatorias${nOpt?` (${nOpt} opcional${nOpt>1?"es":""})`:""}${gp?` · ${nf(gp)} pág. de la meta`:""}`}</span>${costLine(p)}</a>`};
  const st=progStats(cur,cov),pct=on&&st.total?Math.round(100*st.done/st.total):0,started=on&&st.done>0,nx=nextOf(cur,cov,on);
  const anyStarted=on&&PROGS.some(q=>progStats(q,cov).done>0);
  const usesMira=PROGS.filter(q=>q.id!=="mira"&&baseNeeds(q).some(m=>m.id==="medida")).length;
  const hint=!anyStarted&&cur.id==="mira"&&usesMira?`<p class="small mute" style="margin:8px 0 0">Medida, la ruta de teoría de la medida, es la primera: casi todas las demás usan algo de ella.</p>`:"";
  const hero=()=>`<div class="hero" style="--ac:${ACOL[areaOf(cur.id)]||"var(--mute)"}"><div><div class="nx-k">${started?"Seguí donde quedaste":anyStarted?"La última ruta que abriste":"Para empezar"}</div><h2>${md(cur.title)}</h2>${started?`<div class="pctl"><b>${pct} %</b>de la lectura principal</div>`:""}${nx?`<div class="rd" style="margin-top:8px"><b>${started?"Próximo paso":"Primer paso"}:</b> ${stepTitle(cur,nx)}</div><div class="rds">${nx.t==="unit"?(nx.u.main||[]).slice(0,2).map(readingHTML).join(""):goalReading(nx.r)}</div>`:`<p class="small">Terminaste esta ruta.</p>`}${hint}<div class="nx-a"><a class="btn-p tab" href="#ruta/${esc(cur.id)}"${nx&&started?` data-open="${esc(nx.key)}"`:""}>${started?"Seguir con esta ruta":"Abrir la ruta"}</a></div></div><div class="hero-art">${artSVG(cur.id)}</div></div>`;
  const baseCard=()=>{if(!MATS.length)return"";const cub=(PROG.data&&PROG.data.cubiertas)||{},nuc=MATS.filter(m=>m.nivel==="calificacion"),done=m=>cub[m.id]||(s=>s.n&&s.d===s.n)(baseStats(m));
    const ok=nuc.filter(done).length,pctB=on&&nuc.length?Math.round(100*ok/nuc.length):0;
    const art=`<svg viewBox="0 0 240 80" preserveAspectRatio="xMidYMid meet" style="width:100%;height:100%;display:block" aria-hidden="true">${nuc.map((m,i)=>`<rect x="${8+i*15.2}" y="${18+(i%2)*6}" width="11" height="38" rx="3" fill="var(--ac)" opacity="${done(m)?1:.28}"/>`).join("")}</svg>`;
    return `<a class="rc base-c" href="#materias" style="--ac:var(--acc)"><span class="rc-art">${art}</span><span class="rc-t">Base de posgrado</span><span class="rc-g">El tronco común de los exámenes de calificación, por materia, con lo que ya cubrió tu carrera.</span><span class="bar"><i style="width:${pctB}%"></i></span><span class="rc-s">${on&&ok?`<b>${ok} de ${nuc.length}</b> materias de calificación`:`${nuc.length} materias de calificación`}</span><span class="rc-m">${nf(nuc.reduce((a,m)=>a+m.costo.paginas,0))} pág. en las de calificación, más ${MATS.length-nuc.length} de grado, de área y de especialidad</span></a>`};
  const planCard=()=>{const ids=planIds(),C=planCalc(ids);return `<a class="rc base-c" href="#plan" style="--ac:var(--acc)"><span class="rc-t">Mi plan de largo plazo</span><span class="rc-g">${ids.length?esc(listY(ids.map(tagOf))):"Elegí varias rutas en orden y mirá el recorrido conjunto, sin contar dos veces lo compartido."}</span><span class="bar"><i style="width:${ids.length&&C.tot.h?Math.round(100*C.tot.dh/C.tot.h):0}%"></i></span><span class="rc-s">${ids.length?`<b>${ids.length} ruta${ids.length===1?"":"s"}</b> · unas ${nf(Math.round(C.tot.h))} h${C.tot.ha>C.tot.h+0.5?` (aconsejado, ${nf(Math.round(C.tot.ha))})`:""}`:"Todavía vacío"}</span><span class="rc-m">${ids.length?`${nf(Math.round(C.tot.p))} pág. sin repetir lo compartido`:"Hay un ejemplo para cargar"}</span></a>`};
  // «Empezar» (#empezar) orients in four steps and ends in the plan; «Rutas» (#rutas) is only the catalogue.
  const pf=perfil(),opt=(k,v,l)=>`<button type="button" class="tab" data-pf="${k}=${v}" aria-pressed="${pf[k]===v}">${l}</button>`;
  const ask=(label,body)=>`<div class="aq"><span class="k">${label}</span><div class="aopts">${body}</div></div>`;
  const proofLk=`<a href="#materia/demostraciones/lenguaje-y-demostracion">Lenguaje y demostración</a>`;
  const proofNote=`<p class="small" style="margin:8px 0 14px">${pf.demostraciones==="si"?`Bien: ${proofLk} (Velleman, <i>How to Prove It</i>) queda como optativa, para repasar, y no se cuenta en las horas.`:pf.demostraciones?`Tu primer paso es ${proofLk}: Velleman, <i>How to Prove It</i>, enseña a demostrar desde cero. Se cuenta en las horas de cada ruta y en las rutas que la tienen aparece como recomendada para vos.`:`Si nunca escribiste demostraciones, el primer paso es ${proofLk} (Velleman, <i>How to Prove It</i>).`}</p>`;
  const startQs=`<div class="asist">${ask("¿Ya escribiste demostraciones?",opt("demostraciones","si","Sí, con soltura")+opt("demostraciones","algo","Algunas, me cuesta")+opt("demostraciones","no","No, nunca"))}${proofNote}${ask("¿Qué tenés hecho?",opt("base","nada","Recién empiezo")+opt("base","medida","Teoría de la medida")+opt("base","base","La base de posgrado"))}</div>`;
  const A=AREAS.map(a=>a[0]),pa=AREA_OLD[pf.area]||pf.area,areaOk=pa==="todas"||A.includes(pa);
  const recsHTML=()=>{if(!(areaOk&&pf.meta&&pf.base))return `<p class="small mute" style="margin:8px 0 0">Respondé estas dos${pf.base?"":" y «¿Qué tenés hecho?», en el paso 1,"} y te sugiere hasta tres rutas.</p>`;
    const rank={G:0,P1:1,P2:2},ids=pa==="todas"?PROGS.map(q=>q.id):((AREAS.find(a=>a[0]===pa)||[0,[]])[1]);
    const fit=q=>{const e=q.etapa||{};return pf.meta==="P1"?(rank[e.hasta]<=1?0:rank[e.desde]<=1?1:2):(rank[e.hasta]===2?0:1)};
    const cost=q=>{const c=q.costo||{};return pf.base==="medida"?c.tras_medida:pf.base==="base"?c.propias:c.desde_cero};
    const recs=PROGS.filter(q=>q.next&&ids.includes(q.id)).sort((a,b)=>fit(a)-fit(b)||(isDeep(a)-isDeep(b))||cost(a)-cost(b)).slice(0,3);
    const cl=pf.base==="medida"?"con Medida hecha":pf.base==="base"?"propias, con la base hecha":"desde cero";
    return `<div class="as-h" style="margin-top:12px">Te sugiere</div>${pf.base==="nada"?`<p class="small" style="margin:0 0 8px">Como recién empezás, antes de cualquiera de estas conviene la base de posgrado o una ruta de entrada (paso 2).</p>`:""}
      <div class="rcs">${recs.map(card).join("")}</div>
      <ul class="tl small" style="margin-top:8px">${recs.map(q=>{const gx=goalExig(q),ap=usedRoutes(q);return `<li><b>${esc(q.tag)}</b>: ${esc(etapaTxt(q.etapa,true))}${gx?`, meta: ${EXIG[gx][0]}`:""}; unas ${nf(cost(q)||0)} pág. ${cl}${ap.length?`; se apoya en ${esc(listY(ap.map(x=>x.tag)))}`:""}. ${planBtn(q.id)}</li>`}).join("")}</ul>`};
  // The two goals (the reference bibliography's analysis, 10 December): an exam or the books; the readings are the same,
  // the practice is not (#estudiar/examen).
  const metasHTML=`<p class="small mute" style="margin:2px 0 10px;max-width:72ch">Hay dos metas posibles, y las lecturas sirven para las dos: aprobar un <a href="#glosario/examen">examen de calificación</a> o llegar a leer los libros de posgrado de un área. Si es un examen, elegí «Nivel de examen de calificación»: las sugerencias priorizan las rutas que llegan hasta ese nivel. Lo que cambia es la práctica: problemas de examen con tiempo, la práctica mezclada de la base y exámenes viejos completos (<a href="#estudiar/examen">Si preparás un examen</a>).</p>`;
  const choose=()=>`<div class="asist">${ask("¿Qué te atrae más?",A.map(a=>`<button type="button" class="tab" data-pf="area=${esc(a)}" aria-pressed="${pa===a}">${esc(a)}</button>`).join("")+opt("area","todas","No sé todavía"))}${ask("¿Hasta dónde querés llegar?",opt("meta","P1","Nivel de examen de calificación")+opt("meta","P2","Especialidad"))}${metasHTML}${recsHTML()}</div>`;
  const mini=p=>{const a=areaOf(p.id);return `<a class="rc mini" href="#ruta/${esc(p.id)}" style="--ac:${ACOL[a]||"var(--mute)"}"><span class="rc-art">${artSVG(p.id)}</span><span class="rc-area"><i></i>${esc(a)}</span><span class="rc-t">${esc(p.tag||p.short)}</span><span class="rc-g">${md(p.goal||p.goal_short||"")}</span><span class="rc-dep">${arrHTML(p)}</span></a>`};
  const step=(n,t,body)=>`<li class="es"><div class="es-n" aria-hidden="true">${n}</div><div><h3 class="es-t">${t}</h3>${body}</div></li>`;
  // «Antes de empezar»: what is needed to start, three ways in by profile, and the advice of a course with a teacher (from the report «La puerta de entrada»).
  const antesHTML=`<details class="more antes" data-key="antes"${OPEN.antes?" open":""}><summary>Antes de empezar: ¿tenés lo que hace falta?</summary>
    <p class="small">Si podés hacer esto, podés empezar:</p>
    <ul class="small"><li>derivar e integrar funciones elementales (regla de la cadena, sustitución, partes);</li><li>estudiar una función: límites, máximos y mínimos, asíntotas;</li><li>resolver un sistema de ecuaciones lineales y operar con matrices;</li><li>manipular desigualdades y valores absolutos.</li></ul>
    <p class="small"><b>Si todavía no tenés cálculo universitario,</b> empezá fuera de este sitio: <a href="https://openstax.org/details/books/c%C3%A1lculo-volumen-1" target="_blank" rel="noopener"><i>Cálculo volumen 1</i></a>, de OpenStax, es gratuito y está en castellano. Para esta etapa, un curso con docente (el ingreso a una universidad, una carrera a distancia) funciona mejor que estudiar solo. Después, volvé a <a href="#materia/demostraciones/lenguaje-y-demostracion">Lenguaje y demostración</a>.</p>
    <p class="small"><b>Si tenés cálculo pero nunca demostraste,</b> empezá por <a href="#materia/demostraciones/lenguaje-y-demostracion">Lenguaje y demostración</a>, en la base, y seguí con Medida, que sube de a poco. En castellano, para la misma etapa, sirven las notas de <a href="https://web.archive.org/web/20250715050951/https://cms.dm.uba.ar/depto/public/grado/fascgrado9.pdf" target="_blank" rel="noopener"><i>Álgebra I</i></a> de Teresa Krick (UBA).</p>
    <p class="small"><b>Si estás cursando la licenciatura,</b> usá las rutas como complemento: cada unidad dice a qué materia de la carrera corresponde, y en la <a href="#materias">base de posgrado</a> podés marcar lo que ya cursaste.</p>
    <p class="small mute">En cualquier caso, hace falta alguna forma de saber si lo que hacés está bien: un libro con soluciones, un grupo de estudio o alguien que te corrija.</p></details>`;
  const empezarHTML=()=>`<ol class="esteps">
    ${step("01","Tu punto de partida",antesHTML+startQs)}
    ${step("02","Dos maneras de arrancar",`<p class="small mute" style="margin:0 0 12px;max-width:72ch">Si venís de la licenciatura y querés llegar al nivel de posgrado, empezá por la base: junta por materia lo que evalúan los exámenes de calificación y te deja marcar lo que ya cubrió tu carrera. Si preferís entrar por un área, las rutas de entrada suben de a poco, con libros guiados, y entrenan para las demás.</p><div class="rcs mini">${baseCard()}${PROGS.filter(q=>q.entrada).map(mini).join("")}</div><p class="small" style="margin:14px 0 0;max-width:72ch">Antes de la primera unidad, mirá <a href="#estudiar">Cómo estudiar</a>: qué hacer con cada texto, cómo comprobar lo que hiciste y qué hacer cuando te trabás.</p>`)}
    ${step("03","Una ruta para vos",choose())}
    ${step("04","Tu plan",`<p class="small mute" style="margin:0 0 12px;max-width:72ch">Juntá varias rutas en orden y mirá el recorrido conjunto: cuántas horas son, en cuántos años a tu ritmo y qué te falta de la base de posgrado. Lo que comparten se cuenta una sola vez.</p><div class="rcs mini">${planCard()}</div>`)}
  </ol>`;
  const F=AREAS.map(x=>x[0]);if(!F.includes(FILT.area))FILT.area="";if(!ETAPA[FILT.hasta])FILT.hasta="";if(!ARR[FILT.arr])FILT.arr="";if(!["area","costo","costo-medida"].includes(FILT.orden))FILT.orden="area";
  const match=q=>(!FILT.area||areaOf(q.id)===FILT.area)&&(!FILT.hasta||(q.etapa||{}).hasta===FILT.hasta)&&(!FILT.arr||(q.arranque||{}).nivel===FILT.arr)&&!(FILT.orden==="costo-medida"&&q.id==="mira");
  const shown=PROGS.filter(match),filtered=FILT.area||FILT.hasta||FILT.arr,hcost=q=>(q.costo||{})[FILT.orden==="costo"?"horas_desde_cero":"horas_tras_medida"]||0;
  const sel=(k,lab,opts)=>`<label class="flt"><span>${lab}</span><select data-filt="${k}">${opts.map(([v,t])=>`<option value="${esc(v)}"${FILT[k]===v?" selected":""}>${esc(t)}</option>`).join("")}</select></label>`;
  const clear='<button class="goto" type="button" data-filt-clear>Quitar los filtros</button>';
  const filterBar=`<div class="flts">${sel("area","Área",[["","Todas"],...F.map(a=>[a,a])])}${sel("hasta","Llega hasta",[["","Cualquier etapa"],...["G","P1","P2"].map(k=>[k,ETAPA_C[k]])])}${sel("arr","Arranque",[["","Cualquiera"],...Object.entries(ARR).map(([k,v])=>[k,v[0]])])}${sel("orden","Orden",[["area","Por área"],["costo","Costo mínimo desde cero"],["costo-medida","Costo mínimo tras Medida"]])}</div>
    <p class="small mute" aria-live="polite" style="margin:0">${filtered||FILT.orden!=="area"?`${filtered?`${shown.length} de ${PROGS.length} rutas`:`${shown.length===PROGS.length?"Las":"Estas"} ${shown.length} rutas`}${FILT.orden==="costo"?", de la que menos horas pide desde cero a la que más, en el mínimo":FILT.orden==="costo-medida"?", de la que menos horas pide con Medida hecha a la que más, en el mínimo (sin Medida)":""}. ${clear}`:""}</p>`;
  const routeGrid=()=>!shown.length?`<p class="small">Ninguna ruta cumple todo eso. ${clear}</p>`:FILT.orden==="area"
    ?progsByArea().map(([a,ps])=>[a,ps.filter(match)]).filter(x=>x[1].length).map(([a,ps])=>`<div class="area"><h4 class="area-h"><i style="background:${ACOL[a]||"var(--mute)"}"></i>${areaId(a)?`<a href="#area/${esc(areaId(a))}">${esc(a)}</a> <a class="area-more" href="#area/${esc(areaId(a))}">qué estudia, qué falta</a>`:esc(a)}</h4><div class="rcs">${ps.map(q=>card(q,"grid")).join("")}</div></div>`).join("")
    :`<div class="rcs" style="margin-top:14px">${shown.slice().sort((x,y)=>hcost(x)-hcost(y)).map(q=>card(q)).join("")}</div>`;
  if(tab==="inicio"){el.innerHTML=`${anyStarted?hero():""}${landHTML()}`;
  {const car=$("#landCar"),ps=carOrder();if(car&&car.dataset.n!==String(ps.length)){car.dataset.n=ps.length;  // drawn once: restarting it would make it jump
    const cc=(q,dup)=>{const a=areaOf(q.id);return `<a class="cc${isDeep(q)?" deep":""}" href="#ruta/${esc(q.id)}" style="--ac:${ACOL[a]||"var(--mute)"}"${dup?' tabindex="-1"':""}><span class="cc-art">${artSVG(q.id)}</span><span class="cc-a"><i></i>${esc(a)}</span><span class="cc-t">${esc(q.tag||q.short)}</span><span class="cc-g">${md((g=>(g.match(/^[^*]*\*[^*]+\*/)||[g])[0])(String(q.goal||q.goal_short||"")))}</span></a>`};
    const set=dup=>`<div class="car-set"${dup?' aria-hidden="true"':""}>${ps.map(q=>cc(q,dup)).join("")}</div>`;
    car.innerHTML=`<div class="car-track" style="--dur:${ps.length*9}s">${set(false)}${set(true)}</div>`}}
  renderHeadFigs()}
  if(tab==="rutas"){const rv=$("#rutasView");if(rv)rv.innerHTML=`${searchBox("todo")}${filterBar}<details class="rutas-ley small"><summary>Cómo leer las tarjetas</summary><p class="mute">Una lectura que leen varias rutas se marca sola cuando la hacés en cualquiera de ellas. En cada área van primero las que se empiezan de una; las barras dicen cuánto piden antes: nada, temas de la carrera o nivel de examen de calificación. Las marcadas «opcional» juntan en un solo recorrido materias que las otras rutas leen por partes: ninguna las necesita, y sirven para tener el área completa o preparar un examen.</p></details>${routeGrid()}`}
  if(tab==="empezar"){const ev=$("#empezarView");if(ev)ev.innerHTML=empezarHTML()}
}
// Required units counted once: units of different routes with the same main readings are one unit.
function uniqueUnits(cov,on,progs){const all=new Set(),done=new Set();for(const p of progs||PROGS)for(const u of p.units){if(u.opt)continue;const s=UP.get(pkU(p,u));const key=s&&s.size?[...s].sort().join(","):pkU(p,u);all.add(key);if(on&&unitStatus(p,u,cov).state!=="none")done.add(key)}return{all,done}}
function renderHeadFigs(){
  const el=$("#figs");if(!el||!PROGS.length)return;
  const on=progOnNow(),cov=coverage();
  let started=0,tramos=0,tramosTot=0;const pages=new Set(),pagesDone=new Set(),uu=uniqueUnits(cov,on),units=uu.done.size,unitsTot=uu.all.size;
  for(const p of PROGS){if(on&&progStats(p,cov).done)started++;
    for(const u of p.units){if(u.opt)continue;for(const pg of UP.get(pkU(p,u))||[]){pages.add(pg);if(on&&cov.has(pg))pagesDone.add(pg)}}
    for(const s of p.route||[])if(s.t==="goal"&&p.next){tramosTot++;if(on&&PROG.done[pkS(p,s)])tramos++}
    for(const pg of goalPageSet(p))pages.add(pg);if(on)for(const pg of goalPageSet(p,true))pagesDone.add(pg)}
  const f=(n,of,l)=>`<div><div class="fig-num">${nf(n)}${of!=null?`<small> de ${nf(of)}</small>`:""}</div><span>${l}</span></div>`;
  el.innerHTML=on&&(started||units||tramos)?[f(started,PROGS.length,"rutas con avance"),f(units,unitsTot,"lecturas hechas"),f(pagesDone.size,null,"páginas leídas"),f(tramos,tramosTot,"tramos de las metas")].join(""):[f(PROGS.filter(q=>!isDeep(q)).length,null,(d=>d?`rutas, y ${d} para profundizar`:"rutas")(PROGS.filter(isDeep).length)),f(unitsTot,null,"lecturas distintas"),f(pages.size,null,"páginas distintas"),f(tramosTot,null,"tramos de las metas")].join("");
}
// The card of an area (#area/<id>): what it studies, its subareas with the routes that cover them, what the site lacks
// (with books to start and whether a route is saved for later), where to go next, and its routes.
function renderArea(id){const el=$("#areaView");if(!el)return;if(!PROGS.length){el.innerHTML='<p class="mute">Cargando el área…</p>';return}
  const a=AREAD.find(x=>x.id===id);if(!a){el.innerHTML=`<a class="back" href="#rutas">← Todas las rutas</a><p class="empty">No hay un área «${esc(id)}».</p>`;return}
  const rl=ids=>listY(ids.map(r=>{const q=PROGS.find(x=>x.id===r);return q?`<a href="#ruta/${esc(r)}">${esc(q.tag||q.short)}</a>`:""}).filter(Boolean));
  const have=a.subareas.filter(x=>x.rutas&&x.rutas.length),miss=a.subareas.filter(x=>!x.rutas||!x.rutas.length);
  const ps=(progsByArea().find(([t])=>t===a.t)||[0,[]])[1],cross=PROGS.filter(q=>(ALSO[q.id]||[]).includes(a.t));
  const card=q=>`<a class="rc" href="#ruta/${esc(q.id)}" style="--ac:${ACOL[areaOf(q.id)]||"var(--mute)"}"><span class="rc-art">${artSVG(q.id)}</span><span class="rc-t">${esc(q.tag||q.short)}${isDeep(q)?' <span class="tag">opcional</span>':""}</span><span class="rc-g">${md(q.goal||q.goal_short||"")}</span><span class="rc-et">${etapaTxt(q.etapa,true)}</span><span class="rc-dep">${arrHTML(q,false)}</span></a>`;
  el.innerHTML=`<a class="back" href="#rutas" data-back>← Volver</a><div class="rhero" style="--ac:${ACOL[a.t]||"var(--mute)"}"><div><div class="rh-area"><i></i>Área</div><h2>${esc(a.t)}</h2><p class="lede" style="margin-top:4px">${md(a.estudia)}</p></div></div>
    <h3 class="sub-h">Lo que cubren las rutas</h3><ul class="sub-list">${have.map(x=>`<li><b>${esc(x.t)}</b><div class="sr">${rl(x.rutas)}${x.pendiente&&x.libros?`; una ruta propia, con ${md(x.libros)}, está guardada para hacer`:""}</div></li>`).join("")}</ul>
    ${miss.length?`<h3 class="sub-h">Lo que todavía no tiene ruta</h3><p class="small mute" style="margin:0 0 4px">Con qué libros empezar. Las marcadas ya tienen una ruta guardada en la hoja de ruta del proyecto.</p><ul class="sub-list">${miss.map(x=>`<li><b>${esc(x.t)}</b>${x.pendiente?' <span class="ch">ruta guardada para hacer</span>':""}<div class="sr">${md(x.libros||"")}</div></li>`).join("")}</ul>`:""}
    ${a.seguir&&a.seguir.length?`<h3 class="sub-h">Adónde seguir</h3><p class="small mute" style="margin:0 0 4px">Además de lo que cada ruta sugiere al final, en «Después de…».</p><ul class="tl small">${a.seguir.map(x=>`<li>${md(x)}</li>`).join("")}</ul>`:""}
    ${a.nota?`<div class="deepnote" style="margin-top:16px"><b>Para tener en cuenta.</b> ${md(a.nota)}</div>`:""}
    <h3 class="sub-h">Las rutas del área</h3><div class="rcs">${ps.map(card).join("")}</div>
    ${cross.length?`<h3 class="sub-h">Rutas de otras áreas que también la tocan</h3><div class="rcs">${cross.map(card).join("")}</div>`:""}
    <p class="small mute" style="margin-top:18px">Fuente: el informe sobre las áreas de la matemática pura de posgrado del proyecto. <a href="#glosario">Glosario</a></p>`}
