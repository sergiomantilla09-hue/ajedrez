// Guarda la app en el teléfono para que funcione sin internet.
// La página principal se pide a internet con un tope de 3 s (si la red está lenta, sale la guardada al instante);
// los demás archivos salen de lo guardado y se actualizan por detrás. Así la app nunca se queda esperando a la red.
const CACHE = "ajedrez-v148";
const FILES = ["./", "./index.html", "./inicio/tarde.webp", "./inicio/caballo-tarde.webp", "./inicio/dia.webp", "./inicio/caballo-dia.webp", "./inicio/noche.webp", "./inicio/caballo-noche.webp", "./inicio/fondo-dia.webp", "./inicio/fondo-noche.webp", "./inicio/fondo-tarde.webp", "./mesa/B0.webp", "./mesa/B1.webp", "./mesa/B2.webp", "./mesa/B3.webp", "./mesa/B4.webp", "./mesa/K0.webp", "./mesa/K1.webp", "./mesa/K2.webp", "./mesa/K3.webp", "./mesa/K4.webp", "./mesa/N0.webp", "./mesa/N1.webp", "./mesa/N2.webp", "./mesa/N3.webp", "./mesa/N4.webp", "./mesa/P0.webp", "./mesa/P1.webp", "./mesa/P2.webp", "./mesa/P3.webp", "./mesa/P4.webp", "./mesa/Q0.webp", "./mesa/Q1.webp", "./mesa/Q2.webp", "./mesa/Q3.webp", "./mesa/Q4.webp", "./mesa/R0.webp", "./mesa/R1.webp", "./mesa/R2.webp", "./mesa/R3.webp", "./mesa/R4.webp", "./mesa/copa0.webp", "./mesa/copa1.webp", "./mesa/copa2.webp", "./mesa/copa3.webp", "./mesa/copa4.webp", "./mesa/logo.webp", "./manifest.webmanifest", "./icon-180.png", "./icon-192.png", "./icon-512.png", "./openings.json", "./estudios.json", "./camino.json", "./examen.json", "./fichas.json", "./grandes/partidas.json", "./ascenso/10a.svg", "./ascenso/10b.svg", "./ascenso/10c.svg", "./ascenso/10d.svg", "./ascenso/10e.svg", "./ascenso/11a.svg", "./ascenso/11b.svg", "./ascenso/11c.svg", "./ascenso/11d.svg", "./ascenso/1a.svg", "./ascenso/1b.svg", "./ascenso/1c.svg", "./ascenso/1d.svg", "./ascenso/2a.svg", "./ascenso/2b.svg", "./ascenso/2c.svg", "./ascenso/2d.svg", "./ascenso/3a.svg", "./ascenso/3b.svg", "./ascenso/3c.svg", "./ascenso/3d.svg", "./ascenso/4a.svg", "./ascenso/4b.svg", "./ascenso/4c.svg", "./ascenso/4d.svg", "./ascenso/5a.svg", "./ascenso/5b.svg", "./ascenso/5c.svg", "./ascenso/5d.svg", "./ascenso/5e.svg", "./ascenso/6a.svg", "./ascenso/6b.svg", "./ascenso/6c.svg", "./ascenso/6d.svg", "./ascenso/6e.svg", "./ascenso/7a.svg", "./ascenso/7b.svg", "./ascenso/7c.svg", "./ascenso/7d.svg", "./ascenso/8a.svg", "./ascenso/8b.svg", "./ascenso/8c.svg", "./ascenso/8d.svg", "./ascenso/9a.svg", "./ascenso/9b.svg", "./ascenso/9c.svg", "./ascenso/9d.svg", "./ascenso/9e.svg", "./ascenso/f1.webp", "./ascenso/f11.webp", "./ascenso/f3a.webp", "./ascenso/f3b.webp", "./ascenso/f4.webp", "./ascenso/f7.webp", "./ascenso/f8.webp", "./ascenso/p1.svg", "./ascenso/p10.svg", "./ascenso/p11.svg", "./ascenso/p2.svg", "./ascenso/p3.svg", "./ascenso/p4.svg", "./ascenso/p5.svg", "./ascenso/p6.svg", "./ascenso/p7.svg", "./ascenso/p8.svg", "./ascenso/p9.svg", "./animadas/indice.json", "./stockfish-19-lite-single.js","./lozza.js","./wintr.js","./avances.js","./cuenta.js","./rough.js","./foto.js","./foto-modelo.bin", "./stockfish-19-lite-single.wasm", "./ascenso/j-alekhine.webp", "./ascenso/j-anand.webp", "./ascenso/j-botvinnik.webp", "./ascenso/j-capablanca.webp", "./ascenso/j-carlsen.webp", "./ascenso/j-caruana.webp", "./ascenso/j-ding.webp", "./ascenso/j-euwe.webp", "./ascenso/j-fischer.webp", "./ascenso/j-gaprindashvili.webp", "./ascenso/j-gukesh.webp", "./ascenso/j-hou.webp", "./ascenso/j-karpov.webp", "./ascenso/j-kasparov.webp", "./ascenso/j-kramnik.webp", "./ascenso/j-lasker.webp", "./ascenso/j-menchik.webp", "./ascenso/j-morphy.webp", "./ascenso/j-nakamura.webp", "./ascenso/j-nimzowitsch.webp", "./ascenso/j-petrosian.webp", "./ascenso/j-polgar.webp", "./ascenso/j-smyslov.webp", "./ascenso/j-spassky.webp", "./ascenso/j-steinitz.webp", "./ascenso/j-tal.webp", "./grandes/alekhine.webp", "./grandes/anand.webp", "./grandes/botvinnik.webp", "./grandes/capablanca.webp", "./grandes/carlsen.webp", "./grandes/caruana.webp", "./grandes/ding.webp", "./grandes/euwe.webp", "./grandes/fischer.webp", "./grandes/gaprindashvili.webp", "./grandes/gukesh.webp", "./grandes/hou.webp", "./grandes/karpov.webp", "./grandes/kasparov.webp", "./grandes/kramnik.webp", "./grandes/lasker.webp", "./grandes/menchik.webp", "./grandes/morphy.webp", "./grandes/nakamura.webp", "./grandes/nimzowitsch.webp", "./grandes/petrosian.webp", "./grandes/polgar.webp", "./grandes/smyslov.webp", "./grandes/spassky.webp", "./grandes/steinitz.webp", "./grandes/tal.webp"];
// al instalar se pide todo SIN la caché del navegador (GitHub guarda las páginas 10 min y si no, llegaba la versión vieja)
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, { cache: "reload" }))))); self.skipWaiting(); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE && !k.startsWith("voz-")).map(k => caches.delete(k))))); self.clients.claim(); });
const guardar = (req, r) => { if (r && r.ok && new URL(req.url).origin === location.origin) { const c = r.clone(); caches.open(CACHE).then(x => x.put(req, c)); } return r; };
self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return; // lo de afuera (voces, ejercicios) lo maneja la app
  if (url.pathname.includes("/voz/kokoro/") || url.pathname.includes("/voz/dora/")) return; // voces grandes: las guarda la app aparte // la voz Dora (archivos grandes) la guarda su propio proceso, una sola vez
  // audio de las lecciones animadas: el nombre cambia con el contenido, así que se baja una sola vez y sobrevive a las versiones
  if (url.pathname.includes("/voz/lecciones/")) { e.respondWith(caches.open("voz-lecciones").then(c => c.match(req).then(g => g || fetch(req).then(r => { if (r.ok && r.status === 200) c.put(req, r.clone()); return r; })))); return; }
  const esPagina = req.mode === "navigate" || url.pathname.endsWith("/") || url.pathname.endsWith("index.html") || url.pathname.endsWith("sw.js");
  if (esPagina) {
    const red = fetch(req, { cache: "no-store" }).then(r => guardar(req, r));
    e.respondWith(new Promise(res => {
      let listo = false;
      const t = setTimeout(() => caches.match(req).then(c => { if (c && !listo) { listo = true; res(c); } }), 3000);
      red.then(r => { clearTimeout(t); if (!listo) { listo = true; res(r); } })
         .catch(() => caches.match(req).then(c => { clearTimeout(t); if (!listo) { listo = true; res(c || caches.match("./index.html")); } }));
    }));
    return;
  }
  // datos y programas pedidos con su versión: los de esta versión salen de lo guardado al instalarla; los de otra, de internet (y sin red, lo que haya)
  const v = url.searchParams.get("v");
  if (v && !url.pathname.includes("/voz/")) {
    const aqui = () => caches.open(CACHE).then(c => c.match(req, { ignoreSearch: true })), red = () => fetch(req).then(r => r.ok ? guardar(req, r) : r);
    e.respondWith(CACHE === "ajedrez-v" + v ? aqui().then(c => c || red()) : red().catch(() => aqui().then(c => c || Response.error())));
    return;
  }
  e.respondWith(caches.match(req).then(c => {
    const red = fetch(req).then(r => guardar(req, r)).catch(() => null);
    return c || red.then(r => r || Response.error()); // sin red, lo que no está guardado falla: dar la página en su lugar hacía creer que version.txt había cambiado
  }));
});
