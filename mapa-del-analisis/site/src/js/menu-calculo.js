// Lo puro del menú del sitio: a qué entrada del menú pertenece cada vista (navDe), qué entradas van dentro de «Más»
// (NAV_MAS) y si la vista activa es una de ellas (masActivo), si la barra se esconde al desplazarse (barraOculta) y la
// dirección nueva de un enlace viejo al catálogo de materias (hashNuevo). Lo
// que toca la página está en menu.js. Archivo puro: lo cargan las pruebas.

// A book's page belongs to «Destinos», a plan's page and an area's card to «Planes» (an area's card lists the routes of
// before, which lead to plans now); every other view is its own entry.
const NAV_OF={destino:"destinos",sugerido:"planes",area:"planes"};
const navDe=t=>NAV_OF[t]||t;
// The entries folded into «Más» (on a phone, all of them go in «Menú»). The rest are always in sight: «Destinos»,
// «Planes», «Materias» and «Mi plan». The qualifying exams go in «Más», after «Por dónde empezar»: they are also a kind
// of destination, in «Destinos».
const NAV_MAS=["empezar","examen","estudiar","glosario","acerca"];
const masActivo=t=>NAV_MAS.includes(navDe(t));
// Whether the bar is hidden after the page moved from y0 to y (px from the top). Going down past the bar's own height
// hides it, going up shows it; a move of a few px leaves it as it was (the bounce of a touch scroll). It never hides near
// the top, nor while it must stay (a menu open, or the keyboard's focus inside it).
const BARRA_PASO=6;
const barraOculta=(oculta,y0,y,alto,quieta)=>quieta||y<=alto?false:y-y0>BARRA_PASO?true:y0-y>BARRA_PASO?false:oculta;
// The catalog of materias was «#base» until stage C, the routes' catalog «#rutas» and «Mi plan» «#plan» until stage D: an
// old link lands on the new address (#materias, #materia/<id>, with the piece if it had one; #planes; #mi-plan); any other
// hash stays (null). A link to one route (#ruta/<id>) needs the data to know where it goes: applyHash, with rutaHash.
const hashNuevo=h=>h==="base"?"materias":h.startsWith("base/")?"materia/"+h.slice(5):h==="rutas"?"planes":h==="plan"?"mi-plan":null;
