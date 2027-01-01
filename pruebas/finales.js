// Prueba los finales de partida, rendirse, el PGN y el reloj jugando en la app de verdad (DISENO.md 5.6 a 5.8).
// Uso: node pruebas/finales.js [carpeta de capturas]     (necesita Playwright con Chromium)
const { chromium } = require("playwright"), http = require("http"), fs = require("fs"), path = require("path"), assert = require("assert");
const RAIZ = path.join(__dirname, ".."), CAP = process.argv[2], INI = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq";
const TIPO = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".wasm": "application/wasm", ".mp3": "audio/mpeg" };
const srv = http.createServer((q, r) => { const f = path.join(RAIZ, decodeURIComponent(q.url.split("?")[0])); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { "Content-Type": TIPO[path.extname(f)] || "application/octet-stream" }); r.end(d) }) });
let bien = 0, mal = 0, pg, nav;
async function prueba(n, f) { try { await f(); bien++; console.log("OK    " + n) } catch (e) { mal++; console.log("FALLA " + n + "\n      " + String(e.message).split("\n").slice(0, 6).join("\n      ")) } }
const js = (f, a) => pg.evaluate(f, a), espera = ms => pg.waitForTimeout(ms);
const abre = async (start, extra = {}) => { await js(([start, extra]) => { localStorage.setItem("ajedrez-v1", JSON.stringify({ start, moves: [], all: [], mode: "free", rival: "none", ...extra })) }, [start, extra]);
  await js(() => { window.__noGuarda = true }); await pg.reload(); await pg.waitForFunction(() => window.__fin && window.__lr); await js(() => document.querySelector("#home").classList.remove("on")); await espera(60) };
// jugadas con el dedo: toca la casilla de salida y la de llegada
const toca = async q => { const p = await js(q => { const b = document.querySelector("#board").getBoundingClientRect(), g = document.querySelector(".sq i.f").textContent === "h", x = q.charCodeAt(0) - 97, y = 8 - +q[1], k = b.width / 8; return [b.left + ((g ? 7 - x : x) + .5) * k, b.top + ((g ? 7 - y : y) + .5) * k] }, q); await pg.mouse.click(...p) };
const juega = async l => { for (const u of l.split(" ")) { await toca(u.slice(0, 2)); await toca(u.slice(2, 4)) } };
const pill = () => pg.textContent("#ttext"), toast = () => pg.textContent("#toast"), S = k => js(k => window.__fin.S()[k], k);
const foto = async n => { if (CAP) { fs.mkdirSync(CAP, { recursive: true }); await espera(700); await pg.screenshot({ path: path.join(CAP, n + ".png") }) } };
// comprueba las tres formas de anunciarlo: píldora de arriba, aviso sobre el tablero y tarjeta
const anuncia = async (p, tit, res) => { await espera(330); assert.equal(await pill(), p); assert.equal(await toast(), tit === "Jaque mate" ? "¡Jaque mate!" : tit); assert.equal(await pg.textContent(".finc b"), tit); assert.equal(await pg.textContent(".finc em"), res) };
const quieta = async u => { const n = (await S("all")).length; await juega(u); assert.equal((await S("all")).length, n, "la partida terminada aceptó otra jugada") };

(async () => {
  await new Promise(r => srv.listen(0, r)); nav = await chromium.launch();
  const ctx = await nav.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: CAP ? 2 : 1, colorScheme: "light", serviceWorkers: "block", reducedMotion: "reduce", acceptDownloads: true, permissions: ["clipboard-read", "clipboard-write"] });
  // al recargar, la app guarda lo que tenía: se evita para poder dejar puesta la posición de cada prueba
  await ctx.addInitScript(() => { const o = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) { if (window.__noGuarda) return; o.call(this, k, v) } });
  await ctx.route(u => u.hostname !== "localhost" && !(CAP && /fonts\./.test(u.hostname)), r => r.abort());
  pg = await ctx.newPage(); const errs = []; pg.on("pageerror", e => errs.push(String(e)));
  await pg.goto(`http://localhost:${srv.address().port}/index.html`); await pg.waitForFunction(() => window.__fin);
  const tab = (f, l = "") => js(([f, l]) => { const r = window.__fin.tablero(f, l ? l.split(" ") : []); return r && r.t }, [f, l]);

  console.log("— Reglas");
  const VA = "g1f3 g8f6 f3g1 f6g8";
  await prueba("repetición: a la tercera, no a la segunda", async () => { assert.equal(await tab(INI, VA), null); assert.equal(await tab(INI, VA + " g1f3 g8f6 f3g1"), null); assert.equal(await tab(INI, VA + " " + VA), "repeticion") });
  await prueba("repetición: perder el enroque cambia la posición", async () => { const f = "r3k2r/8/8/8/8/8/8/R3K2R w KQkq", v = "e1e2 e8e7 e2e1 e7e8"; assert.equal(await tab(f, v + " " + v), null); assert.equal(await tab(f, [v, v, v].join(" ")), "repeticion") });
  await prueba("repetición: la captura al paso posible cuenta, la imposible no", async () => {
    const v = "g1f3 g8f6 f3g1 f6g8";
    assert.equal(await tab(INI, "e2e4 " + "g8f6 g1f3 f6g8 f3g1 g8f6 g1f3 f6g8 f3g1"), "repeticion");
    const f = "4k1n1/8/8/8/3p4/8/4P3/4K1N1 w -"; assert.equal(await tab(f, "e2e4 g8f6 g1f3 f6g8 f3g1 g8f6 g1f3 f6g8 f3g1"), null);
    assert.equal(await tab(f, "e2e4 g8f6 g1f3 f6g8 f3g1 g8f6 g1f3 f6g8 f3g1 g8f6"), "repeticion") });
  for (const [f, t] of [["4k3/8/8/8/8/8/8/4K3 w -", "material"], ["4k3/8/8/8/8/8/8/4KB2 w -", "material"], ["4k1n1/8/8/8/8/8/8/4K3 w -", "material"], ["2b1k3/8/8/8/8/8/8/4KB2 w -", "material"], ["4kb2/8/8/8/8/8/8/4KB2 w -", null], ["4k3/8/8/8/8/8/8/3NKN2 w -", null], ["4k1n1/8/8/8/8/8/8/4K1N1 w -", null], ["4k3/7p/8/8/8/8/8/4K3 w -", null], ["4k3/8/8/8/8/8/8/R3K3 w -", null], ["4k3/8/8/8/8/8/8/2B1KB2 w -", null]])
    await prueba(`material: ${f} → ${t || "sigue"}`, async () => assert.equal(await tab(f), t));
  // dos reyes que dan vueltas de 12 y de 10 casillas: en 50 jugadas la posición no se repite ni una vez
  const F50 = "3k4/8/8/p7/P7/8/8/2K5 w -", B = "c1 d1 e1 f1 g1 h1 h2 g2 f2 e2 d2 c2".split(" "), N = "d8 e8 f8 g8 h8 h7 g7 f7 e7 d7".split(" ");
  const vuelta = n => Array.from({ length: n }, (_, i) => { const L = i % 2 ? N : B, k = i >> 1; return L[k % L.length] + L[(k + 1) % L.length] });
  await prueba("50 jugadas: a las 99 medias jugadas sigue, a las 100 son tablas", async () => { assert.equal(await tab(F50, vuelta(99).join(" ")), null); assert.equal(await tab(F50, vuelta(100).join(" ")), "cincuenta") });
  await prueba("50 jugadas: un movimiento de peón vuelve a empezar la cuenta", async () => { const f = F50.replace("8/8/2K5", "7P/8/2K5"), v = vuelta(98); assert.equal(await tab(f, v.concat(["h3h4", vuelta(100)[99]]).join(" ")), null) });

  console.log("— En la app");
  await prueba("repetición: se anuncia y no deja seguir", async () => { await abre(INI); await juega(VA + " " + VA); await anuncia("Tablas", "Tablas por repetición", "½–½"); await foto("1-repeticion"); await quieta("e2e4") });
  await prueba("deshacer permite seguir; repasar no borra el final", async () => { await pg.click("#nPrev"); await espera(60); assert.notEqual(await pill(), "Tablas"); await pg.click("#nNext"); await espera(60); assert.equal(await pill(), "Tablas"); await pg.click("#bUndo"); await espera(60); assert.equal(await pg.$(".finc"), null); await juega("a7a6"); assert.equal((await S("all")).length, 8) });
  await prueba("material insuficiente al capturar la última pieza", async () => { await abre("4k3/8/8/8/8/8/4r3/4K3 w -"); await juega("e1e2"); await anuncia("Tablas", "Tablas por material insuficiente", "½–½"); await foto("2-material") });
  await prueba("50 jugadas en la app", async () => { const l = vuelta(100); await abre(F50, { all: l.slice(0, 99), moves: l.slice(0, 99) }); assert.equal(await pg.$(".finc"), null); await juega(l[99]); await anuncia("Tablas", "Tablas por 50 jugadas", "½–½") });
  await prueba("ahogado", async () => { await abre("7k/8/6K1/8/8/8/8/5Q2 w -"); await juega("f1f7"); await anuncia("Tablas", "Tablas por ahogado", "½–½") });
  await prueba("jaque mate contra la máquina", async () => { await abre("6k1/5ppp/8/8/8/8/5PPP/R5K1 w -", { rival: "b" }); await juega("a1a8"); await anuncia("Ganan blancas", "Jaque mate", "1–0"); assert.equal(await pg.textContent(".finc small"), "Ganaste la partida.") });
  await prueba("máquina Fuerte: Stockfish recibe la partida entera y responde", async () => { await abre(INI, { rival: "b", level: 3 }); await juega("e2e4"); await pg.waitForFunction(() => window.__fin.S().all.length === 2, null, { timeout: 20000 }) });
  await prueba("un ejercicio no se corta por material ni repetición", async () => { await abre("4k3/8/8/8/8/8/4r3/4K3 w -", { mode: "tr" }); assert.equal(await js(() => window.__fin.ver()), null) });
  await prueba("rendirse: se puede cancelar", async () => { await abre(INI); await juega("e2e4 e7e5"); await pg.click("#aPar"); await pg.click("#parRen"); assert.match(await pg.textContent("#prSheet h2"), /blancas/); await pg.click("#prNo"); await espera(60); assert.equal(await S("fin"), null) });
  await prueba("rendirse: gana el otro bando", async () => { await pg.click("#aPar"); await foto("3-hoja-partida"); await pg.click("#parRen"); await foto("4-rendirse"); await pg.click("#prSi"); await anuncia("Ganan negras", "Rendición", "0–1"); await quieta("g1f3") });
  await prueba("rendirse contra la máquina mientras piensa: no mueve después", async () => { await abre(INI, { rival: "b", level: 1 }); await juega("e2e4"); await pg.click("#aPar"); await pg.click("#parRen"); await pg.click("#prSi"); await espera(3200); assert.equal((await S("all")).length, 1); assert.equal(await pill(), "Ganan negras"); assert.equal(await pg.textContent(".finc small"), "Ganó la máquina."); await foto("5-rendicion") });
  await prueba("la rendición sobrevive a cerrar la app y «Otra» empieza de cero", async () => { await pg.reload(); await pg.waitForFunction(() => window.__fin); assert.equal(await pill(), "Ganan negras"); await js(() => document.querySelector("#home").classList.remove("on")); await pg.click("#finNew"); await espera(60); assert.equal((await S("all")).length, 0); assert.equal(await S("fin"), null) });

  await prueba("juego guiado: también termina y lo dice completo", async () => { await abre("4k3/8/8/8/8/8/4r3/4K3 w -", { mode: "guia", rival: "b" }); await juega("e1e2"); await espera(330); assert.equal(await pill(), "Tablas por material"); assert.equal(await toast(), "Tablas por material insuficiente") });

  console.log("— PGN");
  await prueba("PGN de una partida normal: copiar y volver a leer", async () => { await abre(INI); await juega("f2f3 e7e5 g2g4 d8h4"); await espera(300); await pg.click("#finPgn"); await pg.click("#parCop"); await espera(100); const t = await js(() => navigator.clipboard.readText());
    for (const x of ['[White "Blancas"]', '[Result "0-1"]', '[Termination "normal"]', "1. f3 e5 2. g4 Qh4# 0-1"]) assert.ok(t.includes(x), x + "\n" + t); assert.ok(!t.includes("FEN")); assert.deepEqual(await js(t => window.__fin.lee(t).moves, t), ["f2f3", "e7e5", "g2g4", "d8h4"]) });
  await prueba("PGN desde una posición: FEN, mueven negras, coronación y enroque", async () => { const f = "r3k3/8/8/8/8/8/p7/4K2R b Kq", m = ["a2a1n", "e1g1", "e8c8"]; const t = await js(([f, m]) => window.__fin.pgn({ start: f, moves: m, H: { White: 'A "B"' }, res: "*" }), [f, m]);
    assert.ok(t.includes('[SetUp "1"]') && t.includes(`[FEN "${f} - 0 1"]`), t); assert.ok(t.includes("1... a1=N 2. O-O O-O-O *"), t); assert.ok(t.includes('[White "A B"]')); const l = await js(t => window.__fin.lee(t), t); assert.deepEqual([l.start, l.moves], [f, m]) });
  await prueba("PGN: guardar archivo", async () => { await pg.click("#finPgn"); const [d] = await Promise.all([pg.waitForEvent("download"), pg.click("#parArc")]); assert.match(d.suggestedFilename(), /^reto-2200-\d{4}-\d\d-\d\d\.pgn$/); assert.ok(fs.readFileSync(await d.path(), "utf8").includes("Qh4# 0-1")) });
  await prueba("PGN sin terminar lleva *", async () => { await abre(INI); await juega("e2e4"); assert.ok((await js(() => window.__fin.aqui())).trim().endsWith("1. e4 *")) });

  console.log("— Reloj");
  const reloj = () => js(() => [...document.querySelectorAll(".rjc")].map(e => e.querySelector("b").textContent)), pone = (a, b) => js(([a, b]) => window.__fin.reloj(a, b), [a, b]);
  await prueba("sin reloj no aparece nada", async () => { await abre(INI); await juega("e2e4"); assert.equal(await pg.$("#rj"), null) });
  await prueba("elegir 3 + 2: arranca con la primera jugada, corre solo el que mueve y suma 2 s", async () => { await abre(INI); await pg.click("#aPar"); await pg.click('[data-v="3+2"]'); await pg.click("#prX"); await espera(500); assert.equal(await js(() => window.__fin.S().rj.t), 0); await juega("e2e4"); await espera(1200); const [b, n] = await reloj(); assert.equal(b, "3:00"); assert.equal(n, "2:59"); await juega("e7e5"); await espera(200); assert.match((await reloj())[1], /^3:0[01]$/); await foto("6-reloj") });
  await prueba("se para con una ventana encima; deshacer devuelve el tiempo", async () => { await pg.click("#aPar"); await espera(150); const a = await js(() => window.__fin.S().rj.t); await espera(500); assert.equal(await js(() => window.__fin.S().rj.t), a); await pg.click("#prX"); await pone(9000, 9000); await juega("g1f3"); await pg.click("#bUndo"); await espera(150); assert.match((await reloj())[0], /^0:0[89]\.\d$/) });
  await prueba("el reloj sigue igual al volver a abrir la app", async () => { await pone(65000, 70000); await js(() => window.dispatchEvent(new Event("pagehide"))); await pg.reload(); await pg.waitForFunction(() => window.__fin); assert.deepEqual(await reloj(), ["1:05", "1:10"]); await js(() => document.querySelector("#home").classList.remove("on")) });
  await prueba("caída de bandera: pierde el que se quedó sin tiempo", async () => { await pone(400, 60000); await espera(500); await anuncia("Ganan negras", "Se acabó el tiempo", "0–1"); assert.equal((await reloj())[0], "0:00.0"); await quieta("g1f3"); assert.ok((await js(() => window.__fin.aqui())).includes('[Termination "time forfeit"]')); await foto("7-tiempo") });
  await prueba("caída de bandera contra un rey solo: tablas", async () => { await abre("4k3/8/8/8/8/8/8/R3K3 w -", { cad: "1+0" }); await pg.click("#aPar"); await pg.click('[data-v="1+0"]'); await pg.click("#prX"); await juega("a1a2 e8e7"); await pone(300, 60000); await espera(450); await anuncia("Tablas", "Tablas por tiempo", "½–½") });
  await prueba("la máquina se apura cuando le queda poco", async () => { await abre(INI, { rival: "b", level: 1 }); await pg.click("#aPar"); await pg.click('[data-v="1+0"]'); await pg.click("#prX"); await js(() => { }); await juega("e2e4"); await pone(60000, 4000); await espera(3200); await juega("d2d4"); await pone(60000, 4000); const t = Date.now(); while ((await S("all")).length < 4 && Date.now() - t < 3000) await espera(50); assert.ok(Date.now() - t < 1000, "tardó " + (Date.now() - t)) });
  await prueba("guardar y abrir una partida con reloj y final", async () => { await abre(INI); await pg.click("#aPar"); await pg.click('[data-v="5+0"]'); await pg.click("#prX"); await juega("e2e4 e7e5"); await pg.click("#aPar"); await pg.click("#parRen"); await pg.click("#prSi"); await espera(100); await pg.click("#bSave"); await pg.click("#prSi"); await pg.click("#finNew"); await pg.click("#aSaved"); await pg.click(".gdo"); await espera(200); assert.equal(await pill(), "Ganan negras"); assert.equal((await S("rj")).b, 300000) });
  await prueba("sin errores de la página", async () => assert.deepEqual(errs, []));
  console.log(`\n${bien} bien, ${mal} con fallas`); await nav.close(); srv.close(); process.exit(mal ? 1 : 0);
})();
