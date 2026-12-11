// La portada (#inicio, con la tapa y su emblema animado, «¿Adónde querés llegar?» y los planes sugeridos en el carrusel)
// y «Por dónde empezar» (#empezar), las dos en renderHome, y la ficha de cada área (#area/<id>, renderArea).
// The home page says what the site is and how it works. planCarOrder: the plans of the home carousel, one family after
// another in turn, so that neighbours differ in colour.

const planCarOrder=()=>{const g=new Map();for(const p of PLANS.planes){const k=p.familia||p.grupo;(g.get(k)||g.set(k,[]).get(k)).push(p)}
  const xs=[...g.values()],out=[];while(xs.some(x=>x.length))for(const x of xs)if(x.length)out.push(x.shift());return out};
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
  const goals=["mira","topologia-algebraica","geometria-algebraica","geometria-diferencial"].map(id=>PROGS.find(q=>q.id===id)).filter(Boolean).map(q=>md(String(q.goal_short||"")));
  // an area's card names its plans once the plans' index is there: the ones its routes lead to, then those no route
  // leads to whose family is of this area (Teoría de grafos, in Combinatoria); before, the topics of its routes
  const sinRuta=id=>((PLANS&&PLANS.planes)||[]).filter(p=>p.grupo!=="examen"&&!(p.rutas||[]).length&&(famDe(p.familia)||[])[2]===id).map(p=>p.id);
  const areaCard=([a,ps])=>{const id=areaId(a),pl=[...planesDeRutas(ps.map(q=>q.id)),...(id?sinRuta(id):[])],inner=`<i></i><b>${esc(a)}</b><span>${pl.length?listY(pl.map(x=>md(planT(x)))):listY(ps.map(q=>esc(q.tag||q.short)))}</span>`,st=`style="--ac:${ACOL[a]||"var(--mute)"}"`;return id?`<a class="ag" href="#area/${esc(id)}" ${st}>${inner}</a>`:`<div class="ag" ${st}>${inner}</div>`};
  return `<section class="land-sec"><h2 class="land-h">Cómo funciona</h2>
  <ol class="steps">
    <li><b>Elegí un destino</b><p>Un libro clásico de posgrado, como ${listY(goals)}; un bloque de un examen de calificación, o una materia. Cada libro dice qué supone y cuánto lleva desde cero y con lo que ya hiciste.</p></li>
    <li><b>Seguí un plan</b><p>Un plan sugerido es el camino paso a paso: qué leer, con las páginas exactas, ejercicios y lo que deberías poder hacer al terminar. ${PLANS?`Hay ${PLANS.planes.length}, y casi todos continúan otro.`:"Casi todos continúan otro."}</p></li>
    <li><b>Marcá lo que hacés</b><p>Tu progreso queda guardado en este navegador y se puede exportar. Una lectura que está en varios destinos, planes o materias queda marcada en todas partes.</p></li>
  </ol>
  <div class="anat" role="img" aria-label="Así es un plan: pasos que son materias o un libro destino hasta una parada y, al final, exámenes para practicar"><span class="an u"><i>1</i>Materia</span><span class="ar">→</span><span class="an u"><i>2</i>Materia</span><span class="ar">→</span><span class="an g">${IC.book}Libro destino, hasta una parada</span><span class="ar">→</span><span class="an u"><i>4</i>Materia</span><span class="ar">→</span><span class="an g">${IC.book}El libro, entero</span><span class="ar">→</span><span class="an d">…</span><span class="ar">→</span><span class="an x">Exámenes para practicar</span></div></section>
  <section class="land-sec land-atlas"><div><h2 class="land-h">Un atlas de la matemática pura</h2>
    <p>«Orbis», en latín, es el círculo y también el mundo: Orbis Mathematicus, el mundo de la matemática. En geometría, a un mundo así lo describe un atlas, una familia de cartas que, juntas, lo cubren todo y coinciden donde se superponen.</p>
    <p>Acá cada destino es una carta: ninguno alcanza solo, y lo que dos comparten se estudia una sola vez.</p></div>
    <div class="areas-g">${progsByArea().filter(([a])=>a!=="Otras").map(areaCard).join("")}</div></section>
  <section class="land-sec land-two">
    <div><h3>Para quién</h3><p>Para quien tiene firme el cálculo de una carrera de ciencias o de ingeniería, aunque nunca haya escrito una demostración, y quiere llegar, a su ritmo, al nivel de los exámenes de doctorado. Los planes piden poco conocimiento previo pero meses de constancia: la costumbre de leer y escribir demostraciones se construye en el camino, y hace falta alguna forma de saber si lo hecho está bien. Los planes de fundamentos parten del grado y suben de a poco, algunos con libros guiados. <a href="#empezar">Antes de empezar</a></p></div>
    <div><h3>Cómo se armó</h3><p>Cada destino salió de leer el libro para ver qué usa de verdad, y se comparó con programas y exámenes de calificación de universidades como Harvard, UCLA, Princeton y la UNAM (<a href="#acerca">más detalle</a>).</p></div>
    <div><h3>Qué abarca</h3><p>Análisis, álgebra, geometría y topología, teoría de números, lógica, combinatoria, probabilidad y sistemas dinámicos. No entran el análisis numérico, la optimización, la estadística ni la física matemática.</p></div>
  </section>`}
// It draws the one of #inicio, #rutas and #empezar on screen, and leaves the other two for showTab.
function renderHome(){
  const el=$("#homeView");if(!el||!PROGS.length)return;
  const tab=document.body.dataset.cur;for(const t of HOME_TABS)if(t!==tab)STALE.add(t);if(!HOME_TABS.includes(tab))return;STALE.delete(tab);
  const on=progOnNow();
  // «Seguí donde quedaste»: the active plan of «Mi plan», with its progress and the first piece not done in the order of
  // its blocks (mpSeguir); without one, the last destination or suggested plan opened in this browser (ultimoAbierto).
  const S=PLANS&&DESTS?mpSeguir():null;
  const artDe=d=>{const e=d&&DESTS&&DESTS.libros[d],r=e&&destRuta(e);return r?`<div class="hero-art">${artSVG(r)}</div>`:""};
  const heroPlan=()=>{const b=S.bloque,lab=b?`Bloque ${S.bi+1} de ${S.n}: ${b.item&&b.item.tipo==="vuelta"?"primera vuelta, ":""}${mpT(b.t)}`:"";
    return `<div class="hero" style="--ac:var(--acc)"><div><div class="nx-k">${S.empezado?"Seguí donde quedaste":"Para empezar"}</div><h2>${esc(S.plan.nombre)}</h2>${S.empezado?`<div class="pctl"><b>${S.Y.pct} %</b>de tu plan</div>`:""}${S.k?`<div class="rd" style="margin-top:8px"><b>${S.empezado?"Lo próximo":"Lo primero"}:</b> ${pieceA(S.k,null)}</div><p class="small mute" style="margin:4px 0 0">${lab}</p>`:`<p class="small">Terminaste este plan.</p>`}<div class="nx-a">${S.k?`<a class="btn-p tab" href="#${esc(pieceHash(S.k))}">${S.empezado?"Seguir":"Empezar"}</a> `:""}<a class="tab" href="#mi-plan">Ver Mi plan</a></div></div>${artDe(b&&b.d)}</div>`};
  const heroUltimo=u=>{const [k,id]=u.split("/"),e=k==="destino"?DESTS.libros[id]:null,p=k==="plan"?planIdx(id):null;if(!e&&!p)return"";
    const r=e?destRuta(e):planRuta(p),fig=e?`Desde cero, ${dosCifras(e.minimo.horas,e.aconsejado.horas)}`:planCifras(p);
    return `<div class="hero" style="--ac:${e?ACOL[destArea(e)]||"var(--acc)":planAc(p)}"><div><div class="nx-k">Lo último que abriste</div><h2>${md(e?e.t:p.t)}</h2><p class="small" style="margin:6px 0 0">${e?"Destino":"Plan sugerido"} · ${fig}</p><p class="small mute" style="margin:6px 0 0;max-width:60ch">Para seguirlo paso a paso, con lo que te falta y a tu ritmo, ${e?"agregalo":"copialo"} a <a href="#mi-plan">Mi plan</a>.</p><div class="nx-a"><a class="btn-p tab" href="#${esc(u)}">Volver ${e?"al destino":"al plan"}</a></div></div>${r?`<div class="hero-art">${artSVG(r)}</div>`:""}</div>`};
  const hero=()=>{if(S)return heroPlan();const u=PLANS&&DESTS&&ultimoAbierto();return u?heroUltimo(u):""};
  const baseCard=()=>{if(!MATS.length)return"";const cub=(PROG.data&&PROG.data.cubiertas)||{},nuc=MATS.filter(m=>m.nivel==="calificacion"),done=m=>cub[m.id]||(s=>s.n&&s.d===s.n)(baseStats(m));
    const ok=nuc.filter(done).length,pctB=on&&nuc.length?Math.round(100*ok/nuc.length):0;
    const art=`<svg viewBox="0 0 240 80" preserveAspectRatio="xMidYMid meet" style="width:100%;height:100%;display:block" aria-hidden="true">${nuc.map((m,i)=>`<rect x="${8+i*15.2}" y="${18+(i%2)*6}" width="11" height="38" rx="3" fill="var(--ac)" opacity="${done(m)?1:.28}"/>`).join("")}</svg>`;
    return `<a class="rc base-c" href="#materias" style="--ac:var(--acc)"><span class="rc-art">${art}</span><span class="rc-t">Base de posgrado</span><span class="rc-g">El tronco común de los exámenes de calificación, por materia, con lo que ya cubrió tu carrera.</span><span class="bar"><i style="width:${pctB}%"></i></span><span class="rc-s">${on&&ok?`<b>${ok} de ${nuc.length}</b> materias de calificación`:`${nuc.length} materias de calificación`}</span><span class="rc-m">${nf(nuc.reduce((a,m)=>a+m.costo.paginas,0))} pág. en las de calificación, más ${MATS.length-nuc.length} de grado, de área y de especialidad</span></a>`};
  // «Mi plan», as a card: the active plan's steps, its two figures and how much is done.
  const miPlanCard=()=>{const P=mpPlanes(),p=mpActivo(P),n=p?p.pasos.length:0,K=n&&PLANS&&DESTS?mpCuenta(p).K:null,Y=K?mpHecho(K,p.costo,mpHechos().leido):null;
    const ts=n?p.pasos.slice(0,4).map(x=>plainT(String(x.t).split(" ∥ ").join(" y "))):[];
    return `<a class="rc base-c" href="#mi-plan" style="--ac:var(--acc)"><span class="rc-t">${n?esc(p.nombre):"Mi plan"}</span><span class="rc-g">${n?`${esc(ts.join(" → "))}${n>4?" → …":""}`:"Copiá un plan sugerido o agregá destinos uno por uno, en el orden que quieras: lo compartido se cuenta una sola vez."}</span><span class="bar"><i style="width:${Y&&on?Y.pct:0}%"></i></span><span class="rc-s">${K?`<b>${n} ${n===1?"paso":"pasos"}</b> · ${dosCifras(K.minimo,K.aconsejado)}`:n?`<b>${n} ${n===1?"paso":"pasos"}</b>`:"Todavía vacío"}</span><span class="rc-m">${P.guardados.length>1?`${P.guardados.length} planes guardados; este es el activo`:n?"Tu plan activo":"Se guarda con tu progreso y se puede exportar"}</span></a>`};
  // «Empezar» (#empezar) orients in four steps and ends in «Mi plan».
  const pf=perfil(),opt=(k,v,l)=>`<button type="button" class="tab" data-pf="${k}=${v}" aria-pressed="${pf[k]===v}">${l}</button>`;
  const ask=(label,body)=>`<div class="aq"><span class="k">${label}</span><div class="aopts">${body}</div></div>`;
  const proofLk=`<a href="#materia/demostraciones/lenguaje-y-demostracion">Lenguaje y demostración</a>`;
  const proofNote=`<p class="small" style="margin:8px 0 14px">${pf.demostraciones==="si"?`Bien: ${proofLk} (Velleman, <i>How to Prove It</i>) queda como optativa, para repasar, y no se cuenta en las horas.`:pf.demostraciones?`Tu primer paso es ${proofLk}: Velleman, <i>How to Prove It</i>, enseña a demostrar desde cero. Se cuenta en las horas de cada destino y de cada plan, y en los que la tienen aparece como recomendada para vos.`:`Si nunca escribiste demostraciones, el primer paso es ${proofLk} (Velleman, <i>How to Prove It</i>).`}</p>`;
  const startQs=`<div class="asist">${ask("¿Ya escribiste demostraciones?",opt("demostraciones","si","Sí, con soltura")+opt("demostraciones","algo","Algunas, me cuesta")+opt("demostraciones","no","No, nunca"))}${proofNote}${ask("¿Qué tenés hecho?",opt("base","nada","Recién empiezo")+opt("base","medida","Teoría de la medida")+opt("base","base","La base de posgrado"))}</div>`;
  const A=AREAS.map(a=>a[0]),pa=AREA_OLD[pf.area]||pf.area,areaOk=pa==="todas"||A.includes(pa);
  // Up to three suggested plans for the area and the goal: for the exam level, the area's foundations and the exam's
  // plan; for a specialty, the area's plans past the foundations, the cheapest first. An area's plans are the ones its
  // routes lead to (PLANS.rutas), in the area's order; «No sé todavía» takes the foundations of analysis and algebra, or
  // the trunks.
  const planesDelArea=a=>{const rs=a==="todas"?[]:((AREAS.find(x=>x[0]===a)||[0,[]])[1]),out=[];
    for(const r of rs){const l=((PLANS.rutas||{})[r]||{}).lleva_a||"";if(l.startsWith("plan:")){const q=planIdx(l.slice(5));if(q&&!out.includes(q))out.push(q)}}return out};
  const recsHTML=()=>{if(!(areaOk&&pf.meta&&pf.base))return `<p class="small mute" style="margin:8px 0 0">Respondé estas dos${pf.base?"":" y «¿Qué tenés hecho?», en el paso 1,"} y te sugiere hasta tres planes.</p>`;
    if(!PLANS||!DESTS)return '<p class="small mute" style="margin:8px 0 0">Cargando los planes…</p>';
    const ex=planIdx("examen"),fund=q=>q.grupo==="fundamentos",cost=q=>q.desde_cero?q.desde_cero.minimo:0,xs=planesDelArea(pa);
    const recs=(pf.meta==="P1"?(pa==="todas"?["fundamentos-analisis","fundamentos-algebra"].map(planIdx):xs.filter(fund).slice(0,2)).concat(ex?[ex]:[])
      :(pa==="todas"?PLANS.planes.filter(q=>q.grupo==="tronco"):xs.filter(q=>!fund(q)&&q.grupo!=="examen").sort((a,b)=>cost(a)-cost(b)))).filter(Boolean).slice(0,3);
    const nota=pf.base==="nada"&&recs.some(q=>!fund(q)&&q.grupo!=="examen")?`<p class="small" style="margin:0 0 8px">Como recién empezás, estos planes traen sus fundamentos: el primer paso de cada uno es un plan de fundamentos o la base de posgrado (paso 2).</p>`
      :pf.base==="base"?`<p class="small" style="margin:0 0 8px">Con la base hecha, la cifra que te importa es la segunda: lo que suma cada plan después de lo que continúa. En Mi plan, lo que ya marcaste no se vuelve a contar.</p>`:"";
    return `<div class="as-h" style="margin-top:12px">Te sugiere</div>${nota}${recs.length?`<div class="rcs">${recs.map(planCard).join("")}</div><p class="small mute" style="margin:8px 0 0;max-width:72ch">Cada plan tiene «Copiar a Mi plan»: lo traés entero, con lo que continúa, y después lo cambiás paso por paso.</p>`:'<p class="small mute">Esta área todavía no tiene un plan sugerido: sus libros están en <a href="#destinos">Destinos</a>.</p>'}`};
  // The two goals (the reference bibliography's analysis, 10 December): an exam or the books; the readings are the same,
  // the practice is not (#estudiar/examen).
  const metasHTML=`<p class="small mute" style="margin:2px 0 10px;max-width:72ch">Hay dos metas posibles, y las lecturas sirven para las dos: aprobar un <a href="#glosario/examen">examen de calificación</a> o llegar a leer los libros de posgrado de un área. Si es un examen, elegí «Nivel de examen de calificación»: las sugerencias priorizan los planes de fundamentos y el del examen. Lo que cambia es la práctica: problemas de examen con tiempo, la práctica mezclada de la base y exámenes viejos completos (<a href="#estudiar/examen">Si preparás un examen</a>).</p>`;
  const choose=()=>`<div class="asist">${ask("¿Qué te atrae más?",A.map(a=>`<button type="button" class="tab" data-pf="area=${esc(a)}" aria-pressed="${pa===a}">${esc(a)}</button>`).join("")+opt("area","todas","No sé todavía"))}${ask("¿Hasta dónde querés llegar?",opt("meta","P1","Nivel de examen de calificación")+opt("meta","P2","Especialidad"))}${metasHTML}${recsHTML()}</div>`;
  const mini=p=>{const r=planRuta(p);return `<a class="rc mini" href="#plan/${esc(p.id)}" style="--ac:${planAc(p)}">${r?`<span class="rc-art">${artSVG(r)}</span>`:""}<span class="rc-area"><i></i>${esc(famT(p.familia))}</span><span class="rc-t">${md(p.t)}</span><span class="rc-g">Desde cero, ${dosCifras(p.desde_cero.minimo,p.desde_cero.aconsejado)}</span></a>`};
  const step=(n,t,body)=>`<li class="es"><div class="es-n" aria-hidden="true">${n}</div><div><h3 class="es-t">${t}</h3>${body}</div></li>`;
  // «Antes de empezar»: what is needed to start, three ways in by profile, and the advice of a course with a teacher (from the report «La puerta de entrada»).
  const antesHTML=`<details class="more antes" data-key="antes"${OPEN.antes?" open":""}><summary>Antes de empezar: ¿tenés lo que hace falta?</summary>
    <p class="small">Si podés hacer esto, podés empezar:</p>
    <ul class="small"><li>derivar e integrar funciones elementales (regla de la cadena, sustitución, partes);</li><li>estudiar una función: límites, máximos y mínimos, asíntotas;</li><li>resolver un sistema de ecuaciones lineales y operar con matrices;</li><li>manipular desigualdades y valores absolutos.</li></ul>
    <p class="small"><b>Si todavía no tenés cálculo universitario,</b> empezá fuera de este sitio: <a href="https://openstax.org/details/books/c%C3%A1lculo-volumen-1" target="_blank" rel="noopener"><i>Cálculo volumen 1</i></a>, de OpenStax, es gratuito y está en castellano. Para esta etapa, un curso con docente (el ingreso a una universidad, una carrera a distancia) funciona mejor que estudiar solo. Después, volvé a <a href="#materia/demostraciones/lenguaje-y-demostracion">Lenguaje y demostración</a>.</p>
    <p class="small"><b>Si tenés cálculo pero nunca demostraste,</b> empezá por <a href="#materia/demostraciones/lenguaje-y-demostracion">Lenguaje y demostración</a>, en la base, y seguí con Medida, que sube de a poco. En castellano, para la misma etapa, sirven las notas de <a href="https://web.archive.org/web/20250715050951/https://cms.dm.uba.ar/depto/public/grado/fascgrado9.pdf" target="_blank" rel="noopener"><i>Álgebra I</i></a> de Teresa Krick (UBA).</p>
    <p class="small"><b>Si estás cursando la licenciatura,</b> usá los destinos y los planes como complemento: en la <a href="#materias">base de posgrado</a> podés marcar lo que ya cursaste, y cada destino y cada plan descuenta lo que ya tenés.</p>
    <p class="small mute">En cualquier caso, hace falta alguna forma de saber si lo que hacés está bien: un libro con soluciones, un grupo de estudio o alguien que te corrija.</p></details>`;
  const empezarHTML=()=>`<ol class="esteps">
    ${step("01","Tu punto de partida",antesHTML+startQs)}
    ${step("02","Dos maneras de arrancar",`<p class="small mute" style="margin:0 0 12px;max-width:72ch">Si venís de la licenciatura y querés llegar al nivel de posgrado, empezá por la base: junta por materia lo que evalúan los exámenes de calificación y te deja marcar lo que ya cubrió tu carrera. Si preferís entrar por un área, los planes de fundamentos parten del grado y suben de a poco, algunos con una primera vuelta en un libro guiado; los demás planes los continúan.</p><div class="rcs mini">${baseCard()}${PLANS?PLANS.planes.filter(q=>q.grupo==="fundamentos"&&!(q.extiende||[]).length).map(mini).join(""):""}</div><p class="small" style="margin:14px 0 0;max-width:72ch">Antes de la primera lectura, mirá <a href="#estudiar">Cómo estudiar</a>: qué hacer con cada texto, cómo comprobar lo que hiciste y qué hacer cuando te trabás.</p>`)}
    ${step("03","Un plan para vos",choose())}
    ${step("04","Tu plan",`<p class="small mute" style="margin:0 0 12px;max-width:72ch">En Mi plan juntás destinos y planes en el orden que quieras y ves el recorrido conjunto: cuántas horas son, en cuántos años a tu ritmo y por dónde seguir. Lo que comparten se cuenta una sola vez, y lo que ya marcaste también cuenta.</p><div class="rcs mini">${miPlanCard()}</div>`)}
  </ol>`;
  if(tab==="inicio"){el.innerHTML=`${hero()}<section class="land-sec adonde-sec"><h2 class="land-h">¿Adónde querés llegar?</h2>${adondeHTML()}</section>${landHTML()}`;
  // without the indexes (they load after the first paint), «¿Adónde querés llegar?» waits for them; a failure, noticed
  if(!PLANS||!DESTS)needData([loadIdx()],"inicio",renderHome,"No se pudieron cargar los destinos y los planes.");
  // «Planes sugeridos», in the carousel: drawn once (restarting it would make it jump), when the plans' index is there
  {const car=$("#landCar"),ps=PLANS?planCarOrder():[];if(car&&ps.length&&car.dataset.n!==String(ps.length)){car.dataset.n=ps.length;
    const set=dup=>`<div class="car-set"${dup?' aria-hidden="true"':""}>${ps.map(p=>planCarCard(p,dup)).join("")}</div>`;
    car.innerHTML=`<div class="car-track" style="--dur:${ps.length*9}s">${set(false)}${set(true)}</div>`}}
  renderHeadFigs()}
  if(tab==="empezar"){const ev=$("#empezarView");if(ev)ev.innerHTML=empezarHTML();if(!PLANS||!DESTS)needData([loadIdx()],"empezar",renderHome,"No se pudieron cargar los destinos y los planes.")}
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
  // since stage D, what the site has is counted in plans and destinations (once their index is there), readings and pages
  const what=[...(PLANS?[f(PLANS.planes.length,null,"planes sugeridos")]:[]),...(DESTS?[f(Object.keys(DESTS.libros).length,null,"libros de destino")]:[]),f(unitsTot,null,"lecturas distintas"),f(pages.size,null,"páginas distintas")];
  el.innerHTML=on&&(started||units||tramos)?[f(units,unitsTot,"lecturas hechas"),f(pagesDone.size,null,"páginas leídas"),f(tramos,tramosTot,"tramos de los libros de destino")].join(""):what.join("");
}
// The card of an area (#area/<id>): what it studies, its subareas with the plans (or materias) that cover them, what the
// site lacks (with books to start and whether a plan is saved for later), where to go next, its plans and its
// destinations. A subarea is covered by routes (the areas' report); each route leads to a plan or a materia
// (PLANS.rutas), which is what the page links.
function renderArea(id){const el=$("#areaView");if(!el)return;if(!PROGS.length){el.innerHTML='<p class="mute">Cargando el área…</p>';return}
  const a=AREAD.find(x=>x.id===id);if(!a){el.innerHTML=`<a class="back" href="#destinos">← Destinos</a><p class="empty">No hay un área «${esc(id)}».</p>`;return}
  if(!PLANS||!DESTS){el.innerHTML='<p class="mute">Cargando el área…</p>';needData([loadIdx()],"area",()=>renderArea(id),"No se pudieron cargar los destinos y los planes.");return}
  const lleva=r=>((PLANS.rutas||{})[r]||{}).lleva_a||"";
  const adonde=rs=>{const out=[];for(const r of rs){const l=lleva(r);if(l&&!out.includes(l))out.push(l)}return out};
  const ref=l=>{const [k,x]=l.split(/:(.*)/);if(k==="plan"){const p=planIdx(x);return p?planA(x):""}if(k==="materia"){const m=MAT[x];return m?`<a href="#materia/${esc(x)}">${esc(m.t)}</a>`:""}return ""};
  const rl=rs=>listY(adonde(rs).map(ref).filter(Boolean));
  const have=a.subareas.filter(x=>x.rutas&&x.rutas.length),miss=a.subareas.filter(x=>!x.rutas||!x.rutas.length);
  const plansOf=rs=>adonde(rs).filter(l=>l.startsWith("plan:")).map(l=>planIdx(l.slice(5))).filter(Boolean);
  const ps=plansOf(a.rutas||[]),cross=plansOf(PROGS.filter(q=>(ALSO[q.id]||[]).includes(a.t)).map(q=>q.id)).filter(p=>!ps.includes(p));
  const ds=((destPorArea().find(([t])=>t===a.t))||[0,[]])[1];
  el.innerHTML=`<a class="back" href="#destinos" data-back>← Volver</a><div class="rhero" style="--ac:${ACOL[a.t]||"var(--mute)"}"><div><div class="rh-area"><i></i>Área</div><h2>${esc(a.t)}</h2><p class="lede" style="margin-top:4px">${md(a.estudia)}</p></div></div>
    <h3 class="sub-h">Lo que cubren los planes</h3><ul class="sub-list">${have.map(x=>`<li><b>${esc(x.t)}</b><div class="sr">${rl(x.rutas)}${x.pendiente&&x.libros?`; un plan propio, con ${md(x.libros)}, está guardado para hacer`:""}</div></li>`).join("")}</ul>
    ${miss.length?`<h3 class="sub-h">Lo que todavía no tiene plan</h3><p class="small mute" style="margin:0 0 4px">Con qué libros empezar. Las marcadas ya tienen un plan guardado en la hoja de ruta del proyecto.</p><ul class="sub-list">${miss.map(x=>`<li><b>${esc(x.t)}</b>${x.pendiente?' <span class="ch">plan guardado para hacer</span>':""}<div class="sr">${md(x.libros||"")}</div></li>`).join("")}</ul>`:""}
    ${a.seguir&&a.seguir.length?`<h3 class="sub-h">Adónde seguir</h3><p class="small mute" style="margin:0 0 4px">Además de lo que cada plan sugiere al final, en «Sigue con».</p><ul class="tl small">${a.seguir.map(x=>`<li>${md(x)}</li>`).join("")}</ul>`:""}
    ${a.nota?`<div class="deepnote" style="margin-top:16px"><b>Para tener en cuenta.</b> ${md(a.nota)}</div>`:""}
    ${ps.length?`<h3 class="sub-h">Los planes del área</h3><div class="rcs">${ps.map(planCard).join("")}</div>`:""}
    ${ds.length?`<h3 class="sub-h">Los libros de destino del área</h3><div class="rcs">${ds.map(([b,e])=>destCard(b,e)).join("")}</div>`:""}
    ${cross.length?`<h3 class="sub-h">Planes de otras áreas que también la tocan</h3><div class="rcs">${cross.map(planCard).join("")}</div>`:""}
    <p class="small mute" style="margin-top:18px">Fuente: el informe sobre las áreas de la matemática pura de posgrado del proyecto. <a href="#glosario">Glosario</a></p>`}
