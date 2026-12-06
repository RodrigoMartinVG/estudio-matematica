// El dibujo de cada ruta (ART, hecho con la matemática de su área, en un viewBox de 320×150) y artSVG, que lo calcula una
// vez. Cada ruta nueva necesita el suyo: lo pide CHEQUEOS.md, sección 1, y check/estilo.py lo comprueba. Archivo puro.
// Colours: currentColor for structure, --ac (the route's area colour) for the main figure, --acc for one highlight.

const PTH=pts=>pts.map((p,i)=>(i?"L":"M")+p[0].toFixed(1)+","+p[1].toFixed(1)).join("");
const ART={
  // Measure: the integral cut horizontally, by level sets, the way Lebesgue does it.
  "mira":()=>{const f=x=>75-38*Math.sin(x*0.022)-18*Math.sin(x*0.061+1)-8*Math.sin(x*0.13),xs=[];for(let x=10;x<=310;x+=2)xs.push([x,f(x)]);
    let r="";for(let k=0;k<7;k++){const y=128-k*14;let run=null;xs.forEach(([x,yy],i)=>{const up=yy<y;if(up&&run===null)run=x;if((!up||i===xs.length-1)&&run!==null){r+=`<rect x="${run}" y="${y-12}" width="${Math.max(2,x-run)}" height="12" rx="2" style="fill:var(--ac);opacity:${(0.16+k*0.1).toFixed(2)}"/>`;run=null}})}
    return r+`<line x1="10" y1="130" x2="310" y2="130" stroke="currentColor" stroke-opacity=".45"/><path d="${PTH(xs)}" fill="none" style="stroke:var(--acc)" stroke-width="2.5"/>`},
  // Algebraic topology: a torus and its two generating loops.
  "topologia-algebraica":()=>{const cx=160,cy=76;return `<ellipse cx="${cx}" cy="${cy}" rx="134" ry="58" fill="none" stroke="currentColor" stroke-opacity=".5" stroke-width="1.5"/><path d="M${cx-64},${cy-4} Q${cx},${cy+28} ${cx+64},${cy-4}" fill="none" stroke="currentColor" stroke-opacity=".5" stroke-width="1.5"/><path d="M${cx-50},${cy+5} Q${cx},${cy-16} ${cx+50},${cy+5}" fill="none" stroke="currentColor" stroke-opacity=".5" stroke-width="1.5"/><ellipse cx="${cx}" cy="${cy+2}" rx="98" ry="38" fill="none" style="stroke:var(--ac)" stroke-width="2.6"/><ellipse cx="${cx+116}" cy="${cy+4}" rx="13" ry="34" fill="none" style="stroke:var(--acc)" stroke-width="2.6"/>`},
  // Algebraic geometry: the cubic y² = x³ − x and a line cutting it in three points.
  "geometria-algebraica":()=>{const X=x=>20+(x+1.6)*(280/3.8),Y=y=>75-y*24,g=x=>x*x*x-x;
    const U=[],L=[];for(let i=0;i<=80;i++){const x=-1+i/80,v=Math.max(0,g(x));U.push([X(x),Y(Math.sqrt(v))]);L.push([X(x),Y(-Math.sqrt(v))])}
    const oval=PTH(U.concat(L.reverse()))+"Z";const BU=[],BL=[];for(let i=0;i<=120;i++){const x=1+1.15*i/120,y=Math.sqrt(Math.max(0,g(x)));BU.push([X(x),Y(y)]);BL.push([X(x),Y(-y)])}
    const branch=PTH(BU.reverse().concat(BL)),m=0.55,b=0.35,h=x=>g(x)-(m*x+b)**2;let dots="";
    for(let i=0;i<380;i++){let a=-1.6+i*0.01,c=a+0.01;if(h(a)*h(c)<=0){for(let k=0;k<40;k++){const mm=(a+c)/2;if(h(a)*h(mm)<=0)c=mm;else a=mm}const x=(a+c)/2;dots+=`<circle cx="${X(x).toFixed(1)}" cy="${Y(m*x+b).toFixed(1)}" r="4.5" style="fill:var(--acc)"/>`}}
    return `<line x1="20" y1="75" x2="300" y2="75" stroke="currentColor" stroke-opacity=".3"/><path d="${oval}" fill="none" style="stroke:var(--ac)" stroke-width="2.6"/><path d="${branch}" fill="none" style="stroke:var(--ac)" stroke-width="2.6"/><line x1="${X(-1.6)}" y1="${Y(m*-1.6+b)}" x2="${X(2.2)}" y2="${Y(m*2.2+b)}" stroke="currentColor" stroke-opacity=".7" stroke-width="1.5"/>${dots}`},
  // Number theory: the Gaussian primes in ℤ[i].
  "aritmetica":()=>{const isP=n=>{if(n<2)return false;for(let d=2;d*d<=n;d++)if(n%d===0)return false;return true},gp=(a,b)=>{a=Math.abs(a);b=Math.abs(b);return a===0?isP(b)&&b%4===3:b===0?isP(a)&&a%4===3:isP(a*a+b*b)};
    let s="";for(let a=-12;a<=12;a++)for(let b=-5;b<=5;b++){const x=160+a*12,y=75+b*12;s+=gp(a,b)?`<rect x="${x-4}" y="${y-4}" width="8" height="8" rx="2" style="fill:${(a===0||b===0)?"var(--acc)":"var(--ac)"}"/>`:`<circle cx="${x}" cy="${y}" r="1.4" fill="currentColor" fill-opacity=".45"/>`}return s},
  // The Riemann hypothesis: Hardy's Z(t) on the critical line and its first zeros.
  "riemann":()=>{const th=t=>t/2*Math.log(t/(2*Math.PI))-t/2-Math.PI/8+1/(48*t)+7/(5760*t*t*t);
    const Z=t=>{const a=Math.sqrt(t/(2*Math.PI)),N=Math.floor(a);let p=a-N,s=0;for(let n=1;n<=N;n++)s+=Math.cos(th(t)-t*Math.log(n))/Math.sqrt(n);let c=Math.cos(2*Math.PI*p);if(Math.abs(c)<1e-3)c=c<0?-1e-3:1e-3;return 2*s+((N-1)%2?-1:1)*Math.pow(t/(2*Math.PI),-0.25)*Math.cos(2*Math.PI*(p*p-p-1/16))/c};
    const X=t=>14+(t-10)*(292/42),pts=[];for(let t=10;t<=52;t+=0.05){pts.push([X(t),Math.max(8,Math.min(142,75-Z(t)*15))])}
    const zs=[14.1347,21.022,25.0109,30.4249,32.9351,37.5862,40.9187,43.3271,48.0052,49.7738].map(z=>`<circle cx="${X(z).toFixed(1)}" cy="75" r="4" style="fill:var(--acc)"/>`).join("");
    return `<line x1="10" y1="75" x2="310" y2="75" stroke="currentColor" stroke-opacity=".45"/><path d="${PTH(pts)}" fill="none" style="stroke:var(--ac)" stroke-width="2.4"/>${zs}`},
  // Differential geometry: a geodesic triangle on the sphere and a tangent plane with a vector.
  "geometria-diferencial":()=>{const cx=140,cy=80,r=60;return `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="currentColor" stroke-opacity=".55" stroke-width="1.5"/><ellipse cx="${cx}" cy="${cy}" rx="${r}" ry="17" fill="none" stroke="currentColor" stroke-opacity=".35" stroke-width="1.2"/><ellipse cx="${cx}" cy="${cy}" rx="24" ry="${r}" fill="none" stroke="currentColor" stroke-opacity=".35" stroke-width="1.2"/><path d="M${cx},${cy-r} Q${cx-30},${cy-18} ${cx-40},${cy+12} Q${cx},${cy+22} ${cx+28},${cy+14} Q${cx+22},${cy-20} ${cx},${cy-r}Z" style="fill:var(--ac);fill-opacity:.28;stroke:var(--ac)" stroke-width="2.2"/><polygon points="${cx+18},${cy-46} ${cx+92},${cy-74} ${cx+150},${cy-54} ${cx+76},${cy-26}" style="fill:var(--ac);fill-opacity:.14;stroke:var(--ac)" stroke-width="1.4"/><circle cx="${cx+84}" cy="${cy-50}" r="3.5" style="fill:var(--acc)"/><line x1="${cx+84}" y1="${cy-50}" x2="${cx+126}" y2="${cy-62}" style="stroke:var(--acc)" stroke-width="2.4"/><path d="M${cx+126},${cy-62} l-9,-1 l4,7z" style="fill:var(--acc)"/>`},
  // Functional analysis: Fourier partial sums of a square wave (and Gibbs' overshoot).
  "analisis-funcional":()=>{const f=(x,N)=>{let s=0;for(let k=1;k<=N;k+=2)s+=Math.sin(k*x)/k;return 4/Math.PI*s},X=x=>12+x*(296/(4*Math.PI));
    const curve=(N,st)=>{const p=[];for(let i=0;i<=600;i++){const x=i*4*Math.PI/600;p.push([X(x),75-f(x,N)*40])}return `<path d="${PTH(p)}" fill="none" ${st}/>`};
    const sq=PTH([[12,75],[12,35],[X(Math.PI),35],[X(Math.PI),115],[X(2*Math.PI),115],[X(2*Math.PI),35],[X(3*Math.PI),35],[X(3*Math.PI),115],[308,115],[308,75]]);
    return `<path d="${sq}" fill="none" stroke="currentColor" stroke-opacity=".35" stroke-dasharray="4 4"/>${curve(1,'style="stroke:var(--ac);opacity:.35" stroke-width="2"')}${curve(3,'style="stroke:var(--ac);opacity:.6" stroke-width="2"')}${curve(9,'style="stroke:var(--ac)" stroke-width="2"')}${curve(41,'style="stroke:var(--acc)" stroke-width="2"')}`},
  // Probability: random walks and the normal curve they tend to.
  "probabilidad":()=>{let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;let s="";
    for(let w=0;w<6;w++){let y=75;const p=[[12,y]];for(let i=1;i<=140;i++){y+=rnd()<0.5?-2.6:2.6;p.push([12+i*1.6,Math.max(6,Math.min(144,y))])}s+=`<path d="${PTH(p)}" fill="none" style="stroke:${w===0?"var(--acc)":"var(--ac)"};opacity:${w===0?1:0.55}" stroke-width="${w===0?2.4:1.6}"/>`}
    const g=[];for(let y=8;y<=142;y+=2)g.push([244+58*Math.exp(-((y-75)**2)/(2*31*31)),y]);
    return `<line x1="244" y1="8" x2="244" y2="142" stroke="currentColor" stroke-opacity=".4"/><path d="${PTH([[244,8],...g,[244,142]])}Z" style="fill:var(--ac);fill-opacity:.22;stroke:var(--ac)" stroke-width="1.6"/>${s}`},
  // Riemann surfaces: the helicoid of log z, sheet over sheet.
  "superficies-riemann":()=>{const cx=160,T=6*Math.PI,P=th=>[cx+112*Math.cos(th),34+th/T*80+20*Math.sin(th)],A=th=>[cx,34+th/T*80];let s="";
    for(let th=0;th<=T;th+=Math.PI/9){const a=A(th),b=P(th);s+=`<line x1="${a[0]}" y1="${a[1].toFixed(1)}" x2="${b[0].toFixed(1)}" y2="${b[1].toFixed(1)}" stroke="currentColor" stroke-opacity=".28"/>`}
    const h=[],k=[];for(let th=0;th<=T;th+=0.05)h.push(P(th));for(let th=2*Math.PI;th<=4*Math.PI;th+=0.05)k.push(P(th));
    return `${s}<line x1="${cx}" y1="22" x2="${cx}" y2="128" stroke="currentColor" stroke-opacity=".6" stroke-width="1.4"/><path d="${PTH(h)}" fill="none" style="stroke:var(--ac)" stroke-width="2.2"/><path d="${PTH(k)}" fill="none" style="stroke:var(--acc)" stroke-width="2.6"/>`},
  // Representation theory: the A₂ root system, its weight lattice and the hexagon of the adjoint representation.
  "representaciones":()=>{const cx=160,cy=75,a=[26,0],b=[13,22.5];let s="";
    for(let i=-7;i<=7;i++)for(let j=-3;j<=3;j++){const x=cx+i*a[0]+j*b[0],y=cy-j*b[1];if(x>8&&x<312)s+=`<circle cx="${x}" cy="${y}" r="1.6" fill="currentColor" fill-opacity=".45"/>`}
    const R=[[1,0],[0,1],[-1,1],[-1,0],[0,-1],[1,-1]].map(([i,j])=>[cx+i*a[0]+j*b[0],cy-j*b[1]]);
    const T3=[[3,0],[-3,3],[0,-3]].map(([i,j])=>[cx+i*a[0]+j*b[0],cy-j*b[1]]);
    return `${s}<polygon points="${T3.map(p=>p.join(",")).join(" ")}" style="fill:var(--ac);fill-opacity:.12;stroke:var(--ac)" stroke-width="1.4"/><polygon points="${R.map(p=>p.join(",")).join(" ")}" fill="none" style="stroke:var(--acc)" stroke-width="2.2"/>${R.map(p=>`<line x1="${cx}" y1="${cy}" x2="${p[0]}" y2="${p[1]}" style="stroke:var(--ac)" stroke-width="2.2"/><circle cx="${p[0]}" cy="${p[1]}" r="4" style="fill:var(--ac)"/>`).join("")}<circle cx="${cx}" cy="${cy}" r="5" style="fill:var(--acc)"/>`},
  // General topology: the topologist's sine curve, connected but not path-connected, with the segment its closure adds.
  "topologia-general":()=>{const X0=70,W=232,pts=[];for(let t=1;t<=60;t+=0.02){const x=1/t;pts.push([X0+x*W,75-52*Math.sin(t)])}
    return `<line x1="${X0-40}" y1="75" x2="306" y2="75" stroke="currentColor" stroke-opacity=".3"/><path d="${PTH(pts)}" fill="none" style="stroke:var(--ac)" stroke-width="1.8"/><line x1="${X0}" y1="23" x2="${X0}" y2="127" style="stroke:var(--acc)" stroke-width="3" stroke-linecap="round"/><circle cx="${X0+W}" cy="${75-52*Math.sin(1)}" r="3.5" style="fill:var(--ac)"/>`},
  // Complex analysis: a square grid under z ↦ z², two families of parabolas that still meet at right angles.
  "variable-compleja":()=>{const M=([x,y])=>[x*x-y*y,2*x*y],P=([u,v])=>[160+u*95,140-v*44];let s="";
    for(let k=1;k<=6;k++){const c=k*0.2,h=[],w=[];for(let t=0;t<=1.2001;t+=0.02){h.push(P(M([t,c])));w.push(P(M([c,t])))}
      s+=`<path d="${PTH(h)}" fill="none" style="stroke:${k===3?"var(--acc)":"var(--ac)"}" stroke-opacity="${k===3?1:0.75}" stroke-width="${k===3?2.4:1.5}"/>`;
      s+=`<path d="${PTH(w)}" fill="none" stroke="currentColor" stroke-opacity=".5" stroke-width="1.3"/>`}
    return `<line x1="14" y1="140" x2="306" y2="140" stroke="currentColor" stroke-opacity=".35"/>${s}`},
  // Abstract algebra: the lattice of subgroups of D₄, the symmetries of the square. Filled nodes are the normal subgroups;
  // the highlighted chain D₄ ⊃ C₄ ⊃ ⟨r²⟩ ⊃ 1 is a composition series.
  "algebra":()=>{const N={D:[160,16,1],A:[76,56,1],C:[160,56,1],B:[244,56,1],s:[36,96,0],t:[106,96,0],z:[160,96,1],u:[214,96,0],v:[284,96,0],e:[160,134,1]};
    const E=[["D","A"],["D","C"],["D","B"],["A","s"],["A","t"],["A","z"],["C","z"],["B","z"],["B","u"],["B","v"],["s","e"],["t","e"],["z","e"],["u","e"],["v","e"]],H=new Set(["D-C","C-z","z-e"]);
    const ln=E.map(([a,b])=>{const h=H.has(a+"-"+b),[ax,ay]=N[a],[bx,by]=N[b],L=Math.hypot(bx-ax,by-ay),dx=(bx-ax)/L*8,dy=(by-ay)/L*8,x1=(ax+dx).toFixed(1),y1=(ay+dy).toFixed(1),x2=(bx-dx).toFixed(1),y2=(by-dy).toFixed(1);return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" style="stroke:${h?"var(--acc)":"currentColor"}" stroke-opacity="${h?1:0.4}" stroke-width="${h?2.8:1.4}"/>`}).join("");
    const nd=Object.entries(N).map(([k,[x,y,nrm]])=>{const h=k==="D"||k==="C"||k==="z"||k==="e";return nrm?`<circle cx="${x}" cy="${y}" r="6" style="fill:${h?"var(--acc)":"var(--ac)"}"/>`:`<circle cx="${x}" cy="${y}" r="5.5" fill="none" style="stroke:var(--ac)" stroke-width="2"/>`}).join("");
    return ln+nd},
  // Combinatorics: the Petersen graph with a proper 3-colouring (filled, highlighted, hollow), and the Young diagram of
  // the partition 6+4+4+2+1 with the hook of one cell, the shapes that enumerative combinatorics counts.
  "combinatoria":()=>{const cx=84,cy=78,R=60,r=28,P=[],Q=[];for(let k=0;k<5;k++){const a=-Math.PI/2+k*2*Math.PI/5;P.push([cx+R*Math.cos(a),cy+R*Math.sin(a)]);Q.push([cx+r*Math.cos(a),cy+r*Math.sin(a)])}
    const E=[];for(let k=0;k<5;k++){E.push([P[k],P[(k+1)%5]],[P[k],Q[k]],[Q[k],Q[(k+2)%5]])}
    const ln=E.map(([[ax,ay],[bx,by]])=>{const L=Math.hypot(bx-ax,by-ay),dx=(bx-ax)/L*7,dy=(by-ay)/L*7;return `<line x1="${(ax+dx).toFixed(1)}" y1="${(ay+dy).toFixed(1)}" x2="${(bx-dx).toFixed(1)}" y2="${(by-dy).toFixed(1)}" stroke="currentColor" stroke-opacity=".55" stroke-width="1.5"/>`}).join("");
    const col=["a","b","a","b","c"].concat(["b","c","c","a","a"]),nd=P.concat(Q).map(([x,y],i)=>col[i]==="c"?`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="5" fill="none" stroke="currentColor" stroke-width="2"/>`:`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="5.5" style="fill:${col[i]==="a"?"var(--ac)":"var(--acc)"}"/>`).join("");
    const lam=[6,4,4,2,1],S=17,X0=196,Y0=34,hook=(i,j)=>(i===0&&j>=1)||(j===1&&i>=0&&i<lam.length&&lam[i]>1);let yd="";
    lam.forEach((m,i)=>{for(let j=0;j<m;j++){const h=hook(i,j);yd+=`<rect x="${X0+j*S}" y="${Y0+i*S}" width="${S}" height="${S}" style="fill:${h?"var(--acc)":"var(--ac)"};fill-opacity:${h?0.55:0.16};stroke:var(--ac)" stroke-width="1.4"/>`}});
    return ln+nd+yd},
  // Order: the Boolean lattice of subsets of {a, b, c} with the ultrafilter of the sets that contain a (highlighted, filled),
  // next to M₃ and N₅, the two lattices whose absence characterizes modular and distributive lattices.
  "orden-categorias":()=>{const ln=(A,B,h)=>{const [ax,ay]=A,[bx,by]=B,L=Math.hypot(bx-ax,by-ay),dx=(bx-ax)/L*7,dy=(by-ay)/L*7;return `<line x1="${(ax+dx).toFixed(1)}" y1="${(ay+dy).toFixed(1)}" x2="${(bx-dx).toFixed(1)}" y2="${(by-dy).toFixed(1)}" style="stroke:${h?"var(--acc)":"currentColor"}" stroke-opacity="${h?1:0.5}" stroke-width="${h?2.6:1.5}"/>`};
    const C={"":[82,134],a:[36,98],b:[82,98],c:[128,98],ab:[36,54],ac:[82,54],bc:[128,54],abc:[82,18]},sub=(x,y)=>[...x].every(ch=>y.includes(ch))&&y.length===x.length+1;
    const K=Object.keys(C);let s="";K.forEach(x=>K.forEach(y=>{if(sub(x,y))s+=ln(C[x],C[y],x.includes("a"))}));
    s+=K.map(k=>k.includes("a")?`<circle cx="${C[k][0]}" cy="${C[k][1]}" r="6.5" style="fill:var(--acc)"/>`:`<circle cx="${C[k][0]}" cy="${C[k][1]}" r="5.5" fill="none" style="stroke:var(--ac)" stroke-width="2.2"/>`).join("");
    const M=[[206,134],[176,76],[206,76],[236,76],[206,18]],N=[[284,134],[262,100],[262,52],[306,76],[284,18]];
    [[0,1],[0,2],[0,3],[1,4],[2,4],[3,4]].forEach(([i,j])=>s+=ln(M[i],M[j]));[[0,1],[1,2],[2,4],[0,3],[3,4]].forEach(([i,j])=>s+=ln(N[i],N[j]));
    s+=M.concat(N).map(([x,y])=>`<circle cx="${x}" cy="${y}" r="5" style="fill:var(--ac)"/>`).join("");
    return s},
  // Harmonic analysis: a Littlewood–Paley partition of unity in frequency (dyadic bumps on a logarithmic axis, summing to 1)
  // and, above, a wave packet whose frequencies live in the highlighted bump.
  "analisis-armonico":()=>{const S=t=>t<=0?0:t>=1?1:t*t*(3-2*t),X=u=>24+(u+0.6)*34,Y=v=>140-v*46,H=4;let s="";
    for(let j=0;j<=7;j++){const p=[];for(let u=j-1;u<=j+1.0001;u+=0.04)p.push([X(u),Y(S(u-j+1)-S(u-j))]);const h=j===H;
      s+=`<path d="${PTH([[X(j-1),Y(0)],...p,[X(j+1),Y(0)]])}Z" style="fill:${h?"var(--acc)":"var(--ac)"};fill-opacity:${h?0.45:0.14};stroke:${h?"var(--acc)":"var(--ac)"}" stroke-width="${h?2.2:1.4}"/>`}
    s+=`<line x1="${X(-0.6)}" y1="${Y(1)}" x2="${X(8.1)}" y2="${Y(1)}" stroke="currentColor" stroke-opacity=".5" stroke-dasharray="4 4"/><line x1="${X(-0.6)}" y1="${Y(0)}" x2="${X(8.1)}" y2="${Y(0)}" stroke="currentColor" stroke-opacity=".45"/>`;
    const w=[];for(let x=16;x<=304;x+=1){const t=(x-160)/40;w.push([x,46-30*Math.exp(-t*t)*Math.cos(t*7.5)])}
    return s+`<line x1="16" y1="46" x2="304" y2="46" stroke="currentColor" stroke-opacity=".3"/><path d="${PTH(w)}" fill="none" style="stroke:var(--acc)" stroke-width="2.2"/>`},
  // Dynamics: the bifurcation diagram of the logistic map x ↦ rx(1 − x), period doubling into chaos; the period-3 window highlighted.
  "dinamica":()=>{let a="",b="";for(let i=0;i<=230;i++){const r=2.85+1.15*i/230;let x=0.5;for(let k=0;k<160;k++)x=r*x*(1-x);
      const w=r>=3.828&&r<=3.857;for(let k=0;k<36;k++){x=r*x*(1-x);const seg=`M${(12+i*1.28).toFixed(1)} ${(140-x*128).toFixed(1)}h1.1`;if(w)b+=seg;else a+=seg}}
    return `<path d="${a}" style="stroke:var(--ac)" stroke-opacity=".75" stroke-width="1.2"/><path d="${b}" style="stroke:var(--acc)" stroke-width="1.6"/>`},
  // Lie groups: the root system G₂ (six long and six short roots), the Weyl chamber between 0° and 30° and its two simple roots (long at 90°, short at 300°).
  "lie":()=>{const cx=160,cy=75,L=62,S=L/Math.sqrt(3),P=(r,deg)=>[cx+r*Math.cos(deg*Math.PI/180),cy-r*Math.sin(deg*Math.PI/180)];let s="";
    const ch=[P(140,0),P(140,30)];s+=`<path d="M${cx},${cy}L${ch[0][0].toFixed(1)},${ch[0][1].toFixed(1)}A140,140 0 0 0 ${ch[1][0].toFixed(1)},${ch[1][1].toFixed(1)}Z" style="fill:var(--acc);fill-opacity:.13"/>`;
    const ar=(r,d,h)=>{const [x,y]=P(r,d),[ux,uy]=[(x-cx)/r,(y-cy)/r],c=h?"var(--acc)":"var(--ac)";return `<line x1="${cx}" y1="${cy}" x2="${(x-ux*6).toFixed(1)}" y2="${(y-uy*6).toFixed(1)}" style="stroke:${c}" stroke-width="${h?2.8:2}"/><path d="M${x.toFixed(1)},${y.toFixed(1)}l${(-ux*9-uy*4.5).toFixed(1)},${(-uy*9+ux*4.5).toFixed(1)}l${(uy*9).toFixed(1)},${(-ux*9).toFixed(1)}Z" style="fill:${c}"/>`};
    for(let k=0;k<6;k++){s+=ar(L,30+k*60,k===1);s+=ar(S,k*60,k===5)}
    return s+`<circle cx="${cx}" cy="${cy}" r="3.5" fill="currentColor" fill-opacity=".6"/>`},
  // Complex geometry: a complex torus ℂ/Λ (the lattice and a fundamental parallelogram) and the Hodge diamond of a K3 surface,
  // dots sized by h^{p,q} (1; 0 0; 1 20 1; 0 0; 1) with h^{1,1} = 20 highlighted.
  "geometria-compleja":()=>{let s="";const o=[38,96],u=[34,0],v=[14,-30];
    for(let i=-1;i<=3;i++)for(let j=-1;j<=3;j++){const x=o[0]+i*u[0]+j*v[0],y=o[1]+i*u[1]+j*v[1];if(x>4&&x<150&&y>8&&y<146)s+=`<circle cx="${x}" cy="${y}" r="2.6" fill="currentColor" fill-opacity=".55"/>`}
    const q=[[0,0],[1,0],[1,1],[0,1]].map(([i,j])=>[o[0]+i*u[0]+j*v[0],o[1]+i*u[1]+j*v[1]]);
    s+=`<polygon points="${q.map(p=>p.join(",")).join(" ")}" style="fill:var(--ac);fill-opacity:.22;stroke:var(--ac)" stroke-width="2"/>`;
    const H={"0,0":1,"1,0":0,"0,1":0,"2,0":1,"1,1":20,"0,2":1,"2,1":0,"1,2":0,"2,2":1},cx=232,cy=75,d=26;
    for(const k in H){const [p,qq]=k.split(",").map(Number),x=cx+(p-qq)*d,y=cy+(2-p-qq)*d*0.95,h=H[k];
      s+=h?`<circle cx="${x}" cy="${y.toFixed(1)}" r="${(3.5+2.2*Math.sqrt(h)).toFixed(1)}" style="fill:${k==="1,1"?"var(--acc)":"var(--ac)"}" fill-opacity="${k==="1,1"?0.9:0.8}"/>`:`<circle cx="${x}" cy="${y.toFixed(1)}" r="3.5" fill="none" stroke="currentColor" stroke-opacity=".55" stroke-width="1.5"/>`}
    return s},
  // Stochastic analysis: paths of geometric Brownian motion dX = μX dt + σX dW, their mean e^{μt} (dashed) and the lognormal law at time T.
  "analisis-estocastico":()=>{let seed=11;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647,g=()=>{let a=0;for(let i=0;i<6;i++)a+=rnd();return (a-3)*Math.SQRT2};
    const N=120,T=1,mu=0.6,sig=0.45,X=t=>14+t*222,Y=x=>140-x*44;let s="";
    for(let w=0;w<7;w++){let x=1,p=[[X(0),Y(1)]];for(let i=1;i<=N;i++){const dt=T/N;x*=Math.exp((mu-sig*sig/2)*dt+sig*Math.sqrt(dt)*g());p.push([X(i*dt),Math.max(6,Math.min(144,Y(x)))])}
      s+=`<path d="${PTH(p)}" fill="none" style="stroke:${w===0?"var(--acc)":"var(--ac)"};opacity:${w===0?1:0.55}" stroke-width="${w===0?2.3:1.4}"/>`}
    const m=[];for(let i=0;i<=40;i++){const t=i/40;m.push([X(t),Y(Math.exp(mu*t))])}
    const dens=[];for(let x=0.15;x<=3.1;x+=0.05){const l=Math.log(x),m0=mu-sig*sig/2,f=Math.exp(-((l-m0)**2)/(2*sig*sig))/(x*sig*Math.sqrt(2*Math.PI));dens.push([X(1)+6+f*44,Y(x)])}
    return `<line x1="${X(0)}" y1="140" x2="${X(1)}" y2="140" stroke="currentColor" stroke-opacity=".35"/><line x1="${X(1)+6}" y1="8" x2="${X(1)+6}" y2="142" stroke="currentColor" stroke-opacity=".35"/>${s}<path d="${PTH(m)}" fill="none" stroke="currentColor" stroke-opacity=".75" stroke-dasharray="4 3" stroke-width="1.6"/><path d="${PTH([[X(1)+6,Y(0.15)],...dens,[X(1)+6,Y(3.1)]])}" style="fill:var(--ac);fill-opacity:.2;stroke:var(--ac)" stroke-width="1.5"/>`},
  // Operator algebras: the unilateral shift S, its matrix (ones below the diagonal) and its spectrum, the closed unit disk,
  // whose boundary circle (the essential spectrum, the spectrum of the bilateral shift) is highlighted.
  "algebras-operadores":()=>{const cx=78,cy=75,r=56;let s=`<circle cx="${cx}" cy="${cy}" r="${r}" style="fill:var(--ac);fill-opacity:.22"/><circle cx="${cx}" cy="${cy}" r="${r}" fill="none" style="stroke:var(--acc)" stroke-width="3"/>`;
    s+=`<line x1="${cx-r-12}" y1="${cy}" x2="${cx+r+12}" y2="${cy}" stroke="currentColor" stroke-opacity=".35"/><line x1="${cx}" y1="${cy-r-12}" x2="${cx}" y2="${cy+r+12}" stroke="currentColor" stroke-opacity=".35"/>`;
    const x0=176,y0=14,c=17,n=7;for(let i=0;i<n;i++)for(let j=0;j<n;j++){const on=i===j+1;s+=`<rect x="${x0+j*c}" y="${y0+i*c}" width="${c-3}" height="${c-3}" rx="2" style="fill:${on?"var(--acc)":"var(--ac)"};fill-opacity:${on?0.85:0.12}"/>`}
    return s},
  // Descriptive set theory: the construction of the Cantor set, the model of the Cantor space 2^ℕ, with one point (one branch) highlighted.
  "descriptiva":()=>{let s="";const L=6,x0=14,W=292,path=[0,1,1,0,1,0];let segs=[[x0,x0+W]],sel=[x0,x0+W];
    for(let k=0;k<L;k++){const y=14+k*22,next=[];for(const [a,b] of segs){const h=sel[0]===a&&sel[1]===b;s+=`<rect x="${a.toFixed(2)}" y="${y}" width="${Math.max(0.8,b-a).toFixed(2)}" height="9" rx="1.5" style="fill:${h?"var(--acc)":"var(--ac)"};fill-opacity:${h?0.95:0.55}"/>`;const t=(b-a)/3;next.push([a,a+t],[b-t,b])}
      const t=(sel[1]-sel[0])/3;sel=path[k]?[sel[1]-t,sel[1]]:[sel[0],sel[0]+t];segs=next}
    return s},
  // Modular forms: the Farey tessellation of the upper half-plane, with the fundamental domain of SL₂(ℤ) and its corners i and ρ.
  "formas-modulares":()=>{let s="";const X=x=>160+x*100,Y=y=>140-y*100,g=(a,b)=>b?g(b,a%b):Math.abs(a),fr=[];
    for(let q=1;q<=6;q++)for(let p=Math.ceil(-1.55*q);p<=Math.floor(1.55*q);p++)if(g(p,q)===1)fr.push([p,q]);
    for(let i=0;i<fr.length;i++)for(let j=0;j<fr.length;j++){const [a,b]=fr[i],[c,d]=fr[j];if(a*d-c*b!==-1)continue;const x1=a/b,x2=c/d,r=(x2-x1)/2*100;
      s+=`<path d="M${X(x1).toFixed(1)} 140 A${r.toFixed(1)} ${r.toFixed(1)} 0 0 1 ${X(x2).toFixed(1)} 140" fill="none" stroke="currentColor" stroke-opacity="${Math.max(0.18,0.6-0.08*(b+d))}" stroke-width="1.1"/>`}
    for(const x of [-1,0,1])s+=`<line x1="${X(x)}" y1="140" x2="${X(x)}" y2="6" stroke="currentColor" stroke-opacity=".35" stroke-width="1.1"/>`;
    s+=`<line x1="10" y1="140" x2="310" y2="140" stroke="currentColor" stroke-opacity=".6" stroke-width="1.2"/>`;
    const h=Math.sqrt(3)/2;s+=`<path d="M${X(-0.5)} 6 L${X(-0.5)} ${Y(h).toFixed(1)} A100 100 0 0 1 ${X(0.5)} ${Y(h).toFixed(1)} L${X(0.5)} 6 Z" style="fill:var(--ac);fill-opacity:.28;stroke:var(--ac)" stroke-width="2.2"/>`;
    s+=`<circle cx="${X(0)}" cy="${Y(1)}" r="4.5" style="fill:var(--acc)"/><circle cx="${X(-0.5)}" cy="${Y(h).toFixed(1)}" r="4" style="fill:var(--acc)"/><circle cx="${X(0.5)}" cy="${Y(h).toFixed(1)}" r="4" style="fill:var(--acc)" fill-opacity=".55"/>`;
    return s},
  // Characteristic classes: the Möbius band, the line bundle over the circle with w₁ ≠ 0, and a tangent field on the sphere that must vanish at the poles.
  "clases-caracteristicas":()=>{let s="";const cx=92,cy=76,R=64,r=24,N=40;
    s+=`<ellipse cx="${cx}" cy="${cy}" rx="${R}" ry="${r}" fill="none" stroke="currentColor" stroke-opacity=".5" stroke-width="1.3"/>`;
    {const e=[];for(let i=0;i<=240;i++){const t=4*Math.PI*i/240,a=t/2,h=22;e.push(`${(cx+R*Math.cos(t)+h*Math.sin(a)*Math.cos(t)).toFixed(1)},${(cy+r*Math.sin(t)+h*(-Math.cos(a)+0.35*Math.sin(a)*Math.sin(t))).toFixed(1)}`)}
      s+=`<polyline points="${e.join(" ")}" fill="none" style="stroke:var(--ac)" stroke-width="1.6" stroke-opacity=".9"/>`}
    for(let k=0;k<N;k++){const t=2*Math.PI*k/N,bx=cx+R*Math.cos(t),by=cy+r*Math.sin(t),a=t/2,h=22,dx=h*Math.sin(a)*Math.cos(t),dy=h*(-Math.cos(a)+0.35*Math.sin(a)*Math.sin(t)),hl=k===12;
      s+=`<line x1="${(bx-dx).toFixed(1)}" y1="${(by-dy).toFixed(1)}" x2="${(bx+dx).toFixed(1)}" y2="${(by+dy).toFixed(1)}" style="stroke:${hl?"var(--acc)":"var(--ac)"}" stroke-width="${hl?2.8:1.6}" stroke-opacity="${hl?1:Math.sin(t)>0?0.85:0.4}"/>`}
    const sx=240,sy=75,S=58;s+=`<circle cx="${sx}" cy="${sy}" r="${S}" style="fill:var(--ac);fill-opacity:.1;stroke:currentColor;stroke-opacity:.55" stroke-width="1.3"/>`;
    for(const ph of [-60,-30,0,30,60]){const f=ph*Math.PI/180,ry=sy-S*Math.sin(f),rx=S*Math.cos(f);s+=`<ellipse cx="${sx}" cy="${ry.toFixed(1)}" rx="${rx.toFixed(1)}" ry="${(rx*0.26).toFixed(1)}" fill="none" stroke="currentColor" stroke-opacity=".25" stroke-width="1"/>`;
      for(const th of [0.35,0.95,1.57,2.19,2.79]){const px=sx+rx*Math.cos(th),py=ry+rx*0.26*Math.sin(th),L=13*Math.cos(f),vx=-Math.sin(th)*L,vy=0.26*Math.cos(th)*L;
        s+=`<line x1="${px.toFixed(1)}" y1="${py.toFixed(1)}" x2="${(px+vx).toFixed(1)}" y2="${(py+vy).toFixed(1)}" style="stroke:var(--ac)" stroke-width="1.8"/><circle cx="${(px+vx).toFixed(1)}" cy="${(py+vy).toFixed(1)}" r="1.9" style="fill:var(--ac)"/>`}}
    s+=`<circle cx="${sx}" cy="${sy-S}" r="4.5" style="fill:var(--acc)"/><circle cx="${sx}" cy="${sy+S}" r="4.5" style="fill:var(--acc)"/>`;
    return s},
  // Symplectic geometry: the phase portrait of the pendulum, level sets of H = p²/2 − cos q, with the separatrix and the area enclosed by one orbit.
  "simplectica":()=>{let s="";const k=146/(2*Math.PI),X=q=>160+q*k,Y=p=>75-p*24,Q=(160-6)/k;
    const branch=(E,c,sg,lo,hi)=>{const pts=[];for(let i=0;i<=160;i++){const q=lo+(hi-lo)*i/160,v=2*(E+Math.cos(q));if(v<0)continue;const x=X(q+c);if(x<6||x>314)continue;pts.push(`${x.toFixed(1)},${Y(sg*Math.sqrt(v)).toFixed(1)}`)}return pts};
    const line=(pts,st)=>pts.length>1?`<polyline points="${pts.join(" ")}" fill="none" ${st}/>`:"";
    for(const c of [-2*Math.PI,0,2*Math.PI])for(const E of [-0.7,-0.3,0.15,0.6]){const m=Math.acos(-E);
      if(c===0&&E===0.15){const up=branch(E,0,1,-m,m),dn=branch(E,0,-1,-m,m).reverse();s+=`<polygon points="${up.concat(dn).join(" ")}" style="fill:var(--ac);fill-opacity:.25"/>`}
      for(const sg of [1,-1])s+=line(branch(E,c,sg,-m,m),`style="stroke:var(--ac)" stroke-width="1.6" stroke-opacity=".85"`)}
    for(const E of [1.7,2.8])for(const sg of [1,-1])s+=line(branch(E,0,sg,-Q,Q),`stroke="currentColor" stroke-opacity=".45" stroke-width="1.3"`);
    for(const sg of [1,-1])s+=line(branch(1,0,sg,-Q,Q),`style="stroke:var(--acc)" stroke-width="2.4"`);
    for(const c of [-2*Math.PI,0,2*Math.PI])s+=`<circle cx="${X(c).toFixed(1)}" cy="${Y(0)}" r="3" style="fill:var(--ac)"/>`;
    for(const c of [-Math.PI,Math.PI])s+=`<circle cx="${X(c).toFixed(1)}" cy="${Y(0)}" r="4" style="fill:var(--acc)"/>`;
    return s},
  // Logic: the binary tree of finite conditions and one generic branch through it.
  "logica":()=>{let s="";const path=[1,0,1,1,0,1];const go=(x,y,d,spread,on)=>{if(d>5)return;const ys=[y-spread,y+spread];ys.forEach((ny,i)=>{const nx=x+56,hl=on&&path[d-1]===i;s+=`<line x1="${x}" y1="${y}" x2="${nx}" y2="${ny}" style="stroke:${hl?"var(--acc)":"currentColor"}" stroke-opacity="${hl?1:0.4}" stroke-width="${hl?2.6:1.2}"/>`;go(nx,ny,d+1,spread*0.56,hl)});s+=`<circle cx="${x}" cy="${y}" r="${d===1?4.5:3}" style="fill:${on?"var(--acc)":"var(--ac)"}"/>`};go(22,75,1,40,true);return s},
  // Commutative algebra: the monomials of k[x, y] as lattice points, a monomial ideal (shaded, above its staircase) and the standard monomials below it, whose count gives the Hilbert function.
  "algebra-conmutativa":()=>{let s="";const X=i=>40+i*24,Y=j=>130-j*20,gens=[[0,5],[1,3],[3,2],[5,1],[8,0]],inI=(i,j)=>gens.some(([a,b])=>i>=a&&j>=b);
    let st=`M${X(0)},${Y(5)-6}`;const pts=[[0,5],[1,5],[1,3],[3,3],[3,2],[5,2],[5,1],[8,1],[8,0]];st=pts.map((p,k)=>(k?"L":"M")+X(p[0])+","+Y(p[1])).join("");
    s+=`<path d="${st}L${X(10)},${Y(0)}L${X(10)},${Y(5.6)}L${X(0)},${Y(5.6)}Z" style="fill:var(--acc)" fill-opacity=".14"/><path d="${st}" fill="none" style="stroke:var(--acc)" stroke-width="2.2"/>`;
    s+=`<line x1="${X(0)}" y1="${Y(0)}" x2="${X(10.4)}" y2="${Y(0)}" stroke="currentColor" stroke-opacity=".45"/><line x1="${X(0)}" y1="${Y(0)}" x2="${X(0)}" y2="${Y(5.8)}" stroke="currentColor" stroke-opacity=".45"/>`;
    for(let i=0;i<=10;i++)for(let j=0;j<=5;j++){const g=gens.some(([a,b])=>a===i&&b===j),inside=inI(i,j);s+=`<circle cx="${X(i)}" cy="${Y(j)}" r="${g?4.4:inside?2.2:3.2}" style="fill:${g?"var(--acc)":inside?"currentColor":"var(--ac)"}" fill-opacity="${g?1:inside?.35:.9}"/>`}
    return s},
  // Probabilistic combinatorics: a random geometric graph past the threshold, its giant component highlighted and the small components and isolated points faded.
  "combinatoria-probabilistica":()=>{let s="";let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;const N=46,P=[];for(let i=0;i<N;i++)P.push([18+rnd()*284,12+rnd()*126]);
    const E=[];for(let i=0;i<N;i++)for(let j=i+1;j<N;j++){const d=Math.hypot(P[i][0]-P[j][0],P[i][1]-P[j][1]);if(d<46&&rnd()<0.8)E.push([i,j])}
    const par=[...Array(N).keys()],f=x=>par[x]===x?x:(par[x]=f(par[x]));for(const [a,b] of E)par[f(a)]=f(b);const cnt={};for(let i=0;i<N;i++)cnt[f(i)]=(cnt[f(i)]||0)+1;const big=+Object.keys(cnt).sort((a,b)=>cnt[b]-cnt[a])[0];
    for(const [a,b] of E){const g=f(a)===big;s+=`<line x1="${P[a][0].toFixed(1)}" y1="${P[a][1].toFixed(1)}" x2="${P[b][0].toFixed(1)}" y2="${P[b][1].toFixed(1)}" style="stroke:${g?"var(--acc)":"var(--ac)"}" stroke-width="${g?1.8:1.1}" stroke-opacity="${g?.9:.45}"/>`}
    for(let i=0;i<N;i++){const g=f(i)===big;s+=`<circle cx="${P[i][0].toFixed(1)}" cy="${P[i][1].toFixed(1)}" r="${g?4:3}" style="fill:${g?"var(--acc)":"var(--ac)"}" fill-opacity="${g?1:.6}"/>`}
    return s},
  // Large cardinals: the universe V as a cone of levels V_α and the target M of an embedding j: V → M with critical point κ. Below κ (shaded) M agrees with V; above, M is narrower, and j sends κ up to j(κ).
  "cardinales-grandes":()=>{let s="";const ax=160,ay=142,tp=8,yk=74,kV=130/(ay-tp),xL=y=>ax-kV*(ay-y),xR=y=>ax+kV*(ay-y),mT=58;
    s+=`<path d="M${ax},${ay}L${xL(yk).toFixed(1)},${yk}L${xR(yk).toFixed(1)},${yk}Z" style="fill:var(--acc)" fill-opacity=".14"/>`;
    for(const y of [128,114,100,87,60,47,35,24,15])s+=`<line x1="${xL(y).toFixed(1)}" y1="${y}" x2="${xR(y).toFixed(1)}" y2="${y}" stroke="currentColor" stroke-opacity="${y>yk?.28:.18}" stroke-width="1"/>`;
    s+=`<path d="M${xL(tp)},${tp}L${ax},${ay}L${xR(tp)},${tp}" fill="none" stroke="currentColor" stroke-opacity=".6" stroke-width="1.6"/>`;
    s+=`<path d="M${xL(yk).toFixed(1)},${yk}L${ax-mT},${tp}M${xR(yk).toFixed(1)},${yk}L${ax+mT},${tp}" fill="none" style="stroke:var(--ac)" stroke-width="1.8" stroke-dasharray="5 4"/>`;
    s+=`<line x1="${xL(yk).toFixed(1)}" y1="${yk}" x2="${xR(yk).toFixed(1)}" y2="${yk}" style="stroke:var(--acc)" stroke-width="2.4"/>`;
    const yj=30;s+=`<path d="M${ax+6},${yk-4}Q${ax+44},${(yk+yj)/2} ${ax+8},${yj+3}" fill="none" style="stroke:var(--acc)" stroke-width="1.8"/>`;
    s+=`<polygon points="${ax+8},${yj+3} ${ax+17},${yj+4} ${ax+12},${yj+11}" style="fill:var(--acc)"/>`;
    for(const [y,r] of [[yk,4.6],[yj,4]])s+=`<circle cx="${ax}" cy="${y}" r="${r}" style="fill:var(--acc)"/>`;
    return s},
  // Schemes: Mumford's picture of Spec ℤ[x], the fibers over the primes and the curve x² + 1 = 0, which meets the fiber in two points over the primes p ≡ 1 mod 4, in one point over the others, and touches it over 2.
  "esquemas":()=>{let s="";const P=[0,0,22,0,0,22],X=i=>36+i*40,yc=66,yb=136;
    s+=`<line x1="14" y1="${yb}" x2="306" y2="${yb}" stroke="currentColor" stroke-opacity=".55" stroke-width="1.3"/>`;
    for(let i=0;i<6;i++)s+=`<line x1="${X(i)}" y1="10" x2="${X(i)}" y2="124" stroke="currentColor" stroke-opacity=".3" stroke-width="1.1"/><circle cx="${X(i)}" cy="${yb}" r="3" style="fill:var(--ac)"/>`;
    s+=`<line x1="292" y1="10" x2="292" y2="124" stroke="currentColor" stroke-opacity=".3" stroke-width="1.1" stroke-dasharray="3 4"/><circle cx="292" cy="${yb}" r="3.2" fill="none" style="stroke:var(--ac)" stroke-width="1.5"/>`;
    const amp=x=>{if(x<=X(0))return 0;if(x>=X(5)){const t=Math.min(1,(x-X(5))/40);return 22-8*Math.sin(Math.PI*t/2)}const i=Math.floor((x-X(0))/40),t=(x-X(i))/40;return P[i]*(1-t)+P[i+1]*t+14*Math.sin(Math.PI*t)};
    const br=sg=>{const pts=[];for(let x=X(0);x<=304;x+=2)pts.push([x,yc+sg*amp(x)]);return pts};
    s+=`<path d="${PTH(br(1))}" fill="none" style="stroke:var(--acc)" stroke-width="2.2"/><path d="${PTH(br(-1))}" fill="none" style="stroke:var(--acc)" stroke-width="2.2"/>`;
    for(let i=0;i<6;i++){if(P[i])s+=`<circle cx="${X(i)}" cy="${yc-P[i]}" r="3.6" style="fill:var(--acc)"/><circle cx="${X(i)}" cy="${yc+P[i]}" r="3.6" style="fill:var(--acc)"/>`;else s+=`<circle cx="${X(i)}" cy="${yc}" r="${i?5:3.6}" style="fill:var(--acc)"/>`}
    s+=`<circle cx="${X(0)}" cy="${yc}" r="7" fill="none" style="stroke:var(--acc)" stroke-width="1.4"/>`;
    for(let i=0;i<6;i++)for(const y of [24+(i*37)%30,104-(i*23)%26])s+=`<circle cx="${X(i)}" cy="${y}" r="2" style="fill:currentColor" fill-opacity=".45"/>`;
    return s},
  // Class field theory: the twelfth roots of unity, the primitive ones marked, and the Frobenius at 5, ζ ↦ ζ⁵, which swaps them in pairs: in ℚ(ζ₁₂) a prime decomposes according to its residue mod 12.
  "cuerpos-de-clases":()=>{let s="";const cx=160,cy=75,R=60,pt=k=>[cx+R*Math.cos(Math.PI/2-k*Math.PI/6),cy-R*Math.sin(Math.PI/2-k*Math.PI/6)],g=(a,b)=>b?g(b,a%b):a;
    s+=`<circle cx="${cx}" cy="${cy}" r="${R}" fill="none" stroke="currentColor" stroke-opacity=".35" stroke-width="1.2"/>`;
    s+=`<polygon points="${[0,1,2,3,4,5,6,7,8,9,10,11].map(k=>pt(k).map(v=>v.toFixed(1)).join(",")).join(" ")}" fill="none" stroke="currentColor" stroke-opacity=".18"/>`;
    const arc=(a,b,op,w)=>{const [x1,y1]=pt(a),[x2,y2]=pt(b),mx=(x1+x2)/2,my=(y1+y2)/2,qx=cx+(mx-cx)*0.25,qy=cy+(my-cy)*0.25;return `<path d="M${x1.toFixed(1)},${y1.toFixed(1)} Q${qx.toFixed(1)},${qy.toFixed(1)} ${x2.toFixed(1)},${y2.toFixed(1)}" fill="none" style="stroke:var(--acc)" stroke-width="${w}" stroke-opacity="${op}"/>`};
    s+=arc(1,5,1,2.2)+arc(7,11,1,2.2)+arc(1,7,.35,1.4)+arc(5,11,.35,1.4);
    for(let k=0;k<12;k++){const [x,y]=pt(k),pr=g(k,12)===1;s+=`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${pr?5:3}" style="fill:${pr?"var(--acc)":"var(--ac)"}" fill-opacity="${pr?1:.6}"/>`}
    return s},
  // Homotopy: the Hopf fibration seen in ℝ³, linked circles (the fibers over a circle of S²) filling a torus, one of them highlighted, with the fiber through infinity as the vertical axis.
  "homotopia":()=>{let s="";const cx=160,cy=75,N=14;
    s+=`<line x1="${cx}" y1="6" x2="${cx}" y2="144" stroke="currentColor" stroke-opacity=".35" stroke-width="1.2"/>`;
    for(let k=0;k<N;k++){const th=k*Math.PI/N,hl=k===3,ex=cx+30*Math.cos(2*th),ey=cy+10*Math.sin(2*th);
      s+=`<ellipse cx="${ex.toFixed(1)}" cy="${ey.toFixed(1)}" rx="56" ry="22" transform="rotate(${(th*180/Math.PI).toFixed(1)} ${ex.toFixed(1)} ${ey.toFixed(1)})" fill="none" style="stroke:${hl?"var(--acc)":"var(--ac)"}" stroke-width="${hl?2.6:1.3}" stroke-opacity="${hl?1:0.55}"/>`}
    s+=`<circle cx="${cx}" cy="${cy}" r="4" style="fill:var(--acc)"/>`;
    return s},
  // Homological algebra: a page of a spectral sequence, the terms E₂^{p,q} on a grid and the differentials d₂ that go two steps right and one down; three of them highlighted.
  "algebra-homologica":()=>{let s="";const X=p=>44+p*40,Y=q=>124-q*26,hl=new Set(["0,2","2,3","1,1"]);
    const arrow=(x1,y1,x2,y2,st)=>{const a=Math.atan2(y2-y1,x2-x1),h=6;return `<line x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" ${st}/><polygon points="${x2.toFixed(1)},${y2.toFixed(1)} ${(x2-h*Math.cos(a-0.45)).toFixed(1)},${(y2-h*Math.sin(a-0.45)).toFixed(1)} ${(x2-h*Math.cos(a+0.45)).toFixed(1)},${(y2-h*Math.sin(a+0.45)).toFixed(1)}" ${st.replace(/stroke/g,"fill").replace(/fill-width="[^"]*"/,"")}/>`};
    s+=`<line x1="26" y1="${Y(0)+14}" x2="308" y2="${Y(0)+14}" stroke="currentColor" stroke-opacity=".5" stroke-width="1.2"/><line x1="${X(0)-16}" y1="8" x2="${X(0)-16}" y2="${Y(0)+14}" stroke="currentColor" stroke-opacity=".5" stroke-width="1.2"/>`;
    for(let p=0;p+2<=6;p++)for(let q=1;q<=4;q++){const on=hl.has(p+","+q),x1=X(p),y1=Y(q),x2=X(p+2),y2=Y(q-1),d=Math.hypot(x2-x1,y2-y1),ux=(x2-x1)/d,uy=(y2-y1)/d;
      s+=arrow(x1+ux*6,y1+uy*6,x2-ux*7,y2-uy*7,on?'style="stroke:var(--acc)" stroke-width="2.2"':'style="stroke:var(--ac)" stroke-width="1" stroke-opacity=".35"')}
    for(let p=0;p<=6;p++)for(let q=0;q<=4;q++){const on=hl.has(p+","+q)||hl.has((p-2)+","+(q+1));s+=`<circle cx="${X(p)}" cy="${Y(q)}" r="${on?4.2:3}" style="fill:${on?"var(--acc)":"var(--ac)"}" fill-opacity="${on?1:0.75}"/>`}
    return s},
  // Nonlinear PDE: the characteristics of Burgers' equation from a step, fast on the left and at rest on the right; they cross and form a shock (the highlighted curve).
  "edp-no-lineales":()=>{let s="";const X=x=>160+x*46,T=t=>134-t*48;
    s+=`<line x1="14" y1="${T(0)}" x2="306" y2="${T(0)}" stroke="currentColor" stroke-opacity=".55" stroke-width="1.3"/>`;
    for(let x0=-3;x0<0;x0+=0.3){const ts=Math.min(-2*x0,2.5);s+=`<line x1="${X(x0).toFixed(1)}" y1="${T(0)}" x2="${X(x0+ts).toFixed(1)}" y2="${T(ts).toFixed(1)}" style="stroke:var(--ac)" stroke-width="1.2" stroke-opacity=".7"/>`}
    for(let x0=0.15;x0<=3.1;x0+=0.3){const ts=Math.min(2*x0,2.5);s+=`<line x1="${X(x0).toFixed(1)}" y1="${T(0)}" x2="${X(x0).toFixed(1)}" y2="${T(ts).toFixed(1)}" stroke="currentColor" stroke-width="1.1" stroke-opacity=".4"/>`}
    s+=`<line x1="${X(0)}" y1="${T(0)}" x2="${X(1.25).toFixed(1)}" y2="${T(2.5).toFixed(1)}" style="stroke:var(--acc)" stroke-width="2.8"/><circle cx="${X(0)}" cy="${T(0)}" r="4" style="fill:var(--acc)"/>`;
    return s},
  // Geometric measure theory: the Koch curve, of Hausdorff dimension log 4 / log 3, over its first stages.
  "medida-geometrica":()=>{let s="";const koch=(a,b,n)=>{if(!n)return [a];const [x1,y1]=a,[x2,y2]=b,dx=(x2-x1)/3,dy=(y2-y1)/3,p=[x1+dx,y1+dy],q=[x1+2*dx,y1+2*dy],r=[p[0]+dx/2+dy*Math.sqrt(3)/2,p[1]+dy/2-dx*Math.sqrt(3)/2];return [...koch(a,p,n-1),...koch(p,r,n-1),...koch(r,q,n-1),...koch(q,b,n-1)]};
    const A=[18,128],B=[302,128];
    for(const [n,op,w] of [[1,.25,1.2],[2,.4,1.2]]){const pts=[...koch(A,B,n),B];s+=`<path d="${PTH(pts)}" fill="none" stroke="currentColor" stroke-opacity="${op}" stroke-width="${w}"/>`}
    const pts=[...koch(A,B,5),B];s+=`<path d="${PTH(pts)}" fill="none" style="stroke:var(--acc)" stroke-width="1.6"/>`;
    for(const p of [A,B])s+=`<circle cx="${p[0]}" cy="${p[1]}" r="3.2" style="fill:var(--ac)"/>`;
    return s},
  // Low-dimensional topology: the trefoil knot, with its three crossings drawn over and under.
  "baja-dimension":()=>{let s="";const N=600,P=t=>[160+25*(Math.sin(t)+2*Math.sin(2*t)),64-25*(Math.cos(t)-2*Math.cos(2*t))],Z=t=>-Math.sin(3*t),T=i=>2*Math.PI*i/N,pts=[];for(let i=0;i<=N;i++)pts.push(P(T(i)));
    const cut=new Set();for(let i=0;i<N;i++)for(let j=i+20;j<N;j++){if(i===0&&j>N-20)continue;const [a,b]=[pts[i],pts[i+1]],[c,d]=[pts[j],pts[j+1]],den=(b[0]-a[0])*(d[1]-c[1])-(b[1]-a[1])*(d[0]-c[0]);if(!den)continue;
      const u=((c[0]-a[0])*(d[1]-c[1])-(c[1]-a[1])*(d[0]-c[0]))/den,v=((c[0]-a[0])*(b[1]-a[1])-(c[1]-a[1])*(b[0]-a[0]))/den;if(u<0||u>1||v<0||v>1)continue;
      const under=Z(T(i))<Z(T(j))?i:j;for(let k=-11;k<=11;k++)cut.add((under+k+N)%N)}
    let run=[];const flush=()=>{if(run.length>1)s+=`<path d="${PTH(run)}" fill="none" style="stroke:var(--acc)" stroke-width="3.2" stroke-linecap="round"/>`;run=[]};
    for(let i=0;i<=N;i++){if(cut.has(i%N)){flush();continue}run.push(pts[i])}flush();
    return s}
};
// Each drawing depends only on its route (colours come from CSS), so it is computed once and reused.
const ART_SVG=new Map();
const artSVG=(id,cls)=>{const key=id+"|"+(cls||"");let s=ART_SVG.get(key);if(s===undefined){const f=ART[id];s=f?`<svg class="art${cls?" "+cls:""}" viewBox="0 0 320 150" preserveAspectRatio="xMidYMid meet" aria-hidden="true" focusable="false">${f()}</svg>`:"";ART_SVG.set(key,s)}return s};
