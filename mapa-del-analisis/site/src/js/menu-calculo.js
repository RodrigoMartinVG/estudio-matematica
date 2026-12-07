// Lo puro del menú del sitio: a qué entrada del menú pertenece cada vista (navDe), qué entradas van dentro de «Más»
// (NAV_MAS) y si la vista activa es una de ellas (masActivo), y si la barra se esconde al desplazarse (barraOculta). Lo
// que toca la página está en menu.js. Archivo puro: lo cargan las pruebas.

// A route and an area's card belong to «Rutas»; every other view is its own entry.
const NAV_OF={programas:"rutas",area:"rutas"};
const navDe=t=>NAV_OF[t]||t;
// The entries folded into «Más» (on a phone, all of them go in «Menú»). The rest are always in sight: «Rutas», «Base» and «Mi plan».
const NAV_MAS=["empezar","estudiar","glosario","acerca"];
const masActivo=t=>NAV_MAS.includes(navDe(t));
// Whether the bar is hidden after the page moved from y0 to y (px from the top). Going down past the bar's own height
// hides it, going up shows it; a move of a few px leaves it as it was (the bounce of a touch scroll). It never hides near
// the top, nor while it must stay (a menu open, or the keyboard's focus inside it).
const BARRA_PASO=6;
const barraOculta=(oculta,y0,y,alto,quieta)=>quieta||y<=alto?false:y-y0>BARRA_PASO?true:y0-y>BARRA_PASO?false:oculta;
