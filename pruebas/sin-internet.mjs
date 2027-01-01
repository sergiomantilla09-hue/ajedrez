// Abrir la app sin internet, toques muy rápidos, sin espacio, la jugada que se recuerda en «Tus errores» y el final de la partida comentada (DISENO 0, 5c.4 y 5.4p).
// node pruebas/sin-internet.mjs [CARPETA]   (CHROME=ruta si no es google-chrome). Otra carpeta sirve para ver que la versión vieja falla.
import http from 'node:http'; import fs from 'node:fs'; import { spawn } from 'node:child_process'; import { tmpdir } from 'node:os'; import { join, dirname, resolve, sep, extname } from 'node:path'; import { fileURLToPath } from 'node:url';
const R = resolve(process.argv[2] || dirname(dirname(fileURLToPath(import.meta.url)))), esp = ms => new Promise(r => setTimeout(r, ms));
const TIPO = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.wasm': 'application/wasm', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.png': 'image/png', '.webmanifest': 'application/manifest+json' };
let red = true, mal = 0; const ve = (n, ok, x) => { console.log(ok ? 'bien ' : 'FALLA', n, x ?? ''); if (!ok) mal++; };
// la app no deja ver sus variables desde afuera: a la copia que se sirve se le agrega __ev
const srv = http.createServer((q, r) => { if (!red) return q.socket.destroy(); let f = join(R, decodeURIComponent(q.url.split('?')[0])); if (f.endsWith(sep)) f += 'index.html';
  if (!f.startsWith(R) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } let b = fs.readFileSync(f);
  if (f.endsWith('index.html')) b = b.toString().replace(/hoyPaint\(\);\r?\nhomeOpen\(\);/, 'window.__ev=s=>eval(s);$&'); r.writeHead(200, { 'content-type': TIPO[extname(f)] || 'application/octet-stream', 'cache-control': 'no-cache' }); r.end(b); });
await new Promise(r => srv.listen(0, '127.0.0.1', r)); const P = srv.address().port, D = P > 60000 ? P - 1000 : P + 1000, U = `http://localhost:${P}/`, perfil = fs.mkdtempSync(join(tmpdir(), 'sin-'));
const nav = spawn(process.env.CHROME || 'google-chrome', ['--headless=new', '--no-sandbox', '--no-first-run', '--mute-audio', `--remote-debugging-port=${D}`, `--user-data-dir=${perfil}`, '--window-size=390,844', 'about:blank'], { stdio: 'ignore' });
try {
  let L; for (let i = 0; i < 60 && !L; i++) { await esp(250); L = await fetch(`http://127.0.0.1:${D}/json`).then(r => r.json()).catch(() => 0); }
  const ws = new WebSocket(L.find(x => x.type === 'page').webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let n = 0; const Q = new Map(); ws.onmessage = e => { const m = JSON.parse(e.data); if (Q.has(m.id)) { Q.get(m.id)(m); Q.delete(m.id); } };
  const cdp = (method, params = {}) => new Promise(r => { Q.set(++n, r); ws.send(JSON.stringify({ id: n, method, params })); });
  const js = async expression => { const m = await cdp('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }); if (m.result.exceptionDetails) throw new Error(m.result.exceptionDetails.exception?.description || 'error'); return m.result.result.value; }, ev = x => js(`__ev(${JSON.stringify(x)})`);
  const ir = async () => { await cdp('Page.navigate', { url: U }); for (let i = 0; i < 40; i++) { await esp(250); if (await js('document.readyState==="complete"&&!!window.__ev').catch(() => 0)) return true; } return false; };
  await cdp('Page.enable'); await cdp('Page.addScriptToEvaluateOnNewDocument', { source: 'window.__sinTrofeos=1;window.__sinVd=1' }); await ir();

  // el análisis de una partida termina mientras en pantalla hay otra
  const jugo = await ev(`(()=>{homeClose();S.mode="free";S.rival="none";newGame();for(const u of["d2d4","d7d5","c2c4","e7e6"])doMove(legal(pos).find(x=>uci(x)===u),false);drawAll();
    const b={c:"mejor",l:0};recordGame({id:"gP",H:{},me:"w",start:START,moves:["e2e4","e7e5","d1h5","b8c6"],accW:80,accB:80,cls:[b,b,{c:"err",l:20,best:"g1f3",bW:55,bpv:["g1f3"],rpv:[]},b]});return store.get("ajedrez-progreso",[]).pop().pz[0].played})()`);
  ve('el ejercicio recuerda la jugada de esa partida', jugo === 'Dh5', jugo);

  // partida comentada: [final de la partida, jugadas mías comentadas, debe cerrarse, debe aprobarse]
  await ev('cmData().then(()=>1)');
  for (const [t, jug, buenas, cierra, aprueba] of [['ganar en 4 jugadas la aprueba', 'e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7', 3, true, true], ['tablas en 4 jugadas la cierran sin aprobar', 'g1f3 g8f6 f3g1 f6g8 g1f3 g8f6 f3g1 f6g8', 4, true, false], ['una partida en marcha sigue abierta', 'e2e4 e7e5 d1h5', 2, false, false]]) {
    const r = await ev(`(async()=>{const s=CMD.all.find(x=>cmTipo(x)==="gu"),c=cmGet();delete c.p[s.id];cmPut(c);CM.run={s,k:"gu",todo:[0],de:1,n:0,e:0,vio:0,an:0};cmLanza(CM.run,"gu");S.rival="b";S.color="w";S.flip=false;busy=true;
      for(const u of"${jug}".split(" "))doMove(legal(pos).find(x=>uci(x)===u),false);CO.list=Array(${buenas}).fill({cls:"ok"});await new Promise(r=>setTimeout(r,2600));const p=cmGet().p[s.id],o=[!CM.run,!!(p&&p.ok)];CM.run=null;busy=false;return o})()`);
    ve(t, r[0] === cierra && r[1] === aprueba, `cerrada: ${r[0]}, aprobada: ${r[1]}`); }

  // toques muy rápidos: lo que estaba pensando la partida o el ejercicio anterior no mueve en el nuevo (nPart y pzN)
  const W = 'const W=ms=>new Promise(r=>setTimeout(r,ms)),mk=(id,pre,sol)=>({src:"x",id,start:START.split(" ").slice(0,3).join(" "),pre,sol,themes:[]});', limpio = 'CM.run=null;S.cad="no";S.level=2000;';
  const t1 = await ev(`(async()=>{${W}${limpio}S.mode="free";S.rival="b";newGame();await W(600);doMove(legal(pos).find(x=>uci(x)==="e2e4"));let i=0;while(!busy&&i++<40)await W(50);const b=busy;S.rival="w";newGame();await W(5500);return[b,S.all.length,busy]})()`);
  ve('partida nueva mientras piensa: la máquina sale una vez', t1[0] && t1[1] === 1 && !t1[2], JSON.stringify(t1));
  const t2 = await ev(`(async()=>{${W}loadPuzzle(mk("A","e2e4",["e7e5"]));await W(300);loadPuzzle(mk("B","d2d4",["d7d5"]));await W(1600);return S.all.join(" ")})()`); ve('ejercicio nuevo enseguida: solo su jugada', t2 === 'd2d4', t2);
  const t3 = await ev(`(async()=>{${W}loadPuzzle(mk("A","e2e4",["e7e5","g1f3","b8c6"]));await W(900);pzTry(legal(pos).find(x=>uci(x)==="e7e5"));await W(100);S.mode="free";S.rival="none";newGame();await W(1200);return S.all.join(" ")})()`); ve('salir tras acertar: nada se mueve en el otro tablero', t3 === '', t3);

  // el número del título es el de «Ejercicio N de M»
  const nums = await ev(`(async()=>{${W}const o=[];for(const k of["es","li","du","tr"]){const s=CMD.all.find(x=>cmTipo(x)===k);for(let i=0;i<3;i++){CM.run=null;cmReto(s.id);await W(1300);o.push([$("title").textContent.match(/\\d+\\/\\d+/)[0],($("panel").textContent.match(/Ejercicio (\\d+ de \\d+)/)||[])[1]])}}CM.run=null;return o})()`);
  ve('el reto dice el mismo número arriba y abajo', nums.every(([a, b]) => b && a === b.replace(' de ', '/')), JSON.stringify(nums));

  // sin espacio en el aparato: avisa, sigue con lo nuevo en memoria y lo guarda cuando se puede
  const esp1 = await ev(`(()=>{const o=Storage.prototype.setItem;Storage.prototype.setItem=()=>{throw new Error("lleno")};const v=store.get("ajedrez-pz-rating",0);store.set("ajedrez-pz-rating",1333);const a=[!!$("sinEsp"),store.get("ajedrez-pz-rating",0)];Storage.prototype.setItem=o;$("sinEsp")&&$("sinEsp").click();a.push(localStorage.getItem("ajedrez-pz-rating"),!$("sinEsp"));store.set("ajedrez-pz-rating",v);return a})()`).catch(e => [String(e).slice(0, 80)]);
  ve('sin espacio avisa, y guarda al volver a haber', esp1[0] === true && esp1[1] === 1333 && esp1[2] === '1333' && esp1[3], JSON.stringify(esp1));

  // en localhost la app no registra el trabajador (solo con https): se registra aquí
  await js('navigator.serviceWorker.register("sw.js").then(()=>navigator.serviceWorker.ready).then(()=>1)');
  for (let i = 0; i < 60 && !(await js('navigator.serviceWorker.getRegistration().then(r=>!!r.active&&r.active.state==="activated")')); i++) await esp(300);
  await ir(); red = false; srv.closeAllConnections();
  const v = await js('fetch("version.txt?t=1",{cache:"no-store"}).then(r=>r.text()).then(t=>t.slice(0,15),()=>"sin red")'); ve('sin red, version.txt no trae otra cosa', v === 'sin red', v);
  for (const t of ['abre sin internet', 'y vuelve a abrir']) { const a = await ir(); await esp(4500); ve(t + ', y sigue abierta', a && await js('!!window.__ev&&document.querySelectorAll("#home button").length>5&&!document.querySelector(".updbar")').catch(() => false)); }
  // una red de hotel o de aeropuerto contesta con su propia página
  red = true; ve('una página de wifi no pasa por versión nueva', await js(`(async()=>{const f=window.fetch;window.fetch=()=>Promise.resolve(new Response("<html>Entra al wifi</html>"));document.dispatchEvent(new Event("visibilitychange"));await new Promise(r=>setTimeout(r,1500));window.fetch=f;return!document.querySelector(".updbar")&&(await caches.keys()).some(k=>k.startsWith("ajedrez-v"))})()`).catch(() => false));
} catch (e) { mal++; console.log('FALLA', e.message); } finally { nav.kill(); srv.close(); await esp(600); try { fs.rmSync(perfil, { recursive: true, force: true }); } catch { } }
console.log(mal ? 'FALLA' : 'OK'); process.exit(mal ? 1 : 0);
