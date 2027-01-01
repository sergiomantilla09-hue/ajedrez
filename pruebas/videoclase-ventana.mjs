// La videoclase no se pausa al cambiar de pestaña en el computador (DISENO 5.4q). Cambia de pestaña de verdad, sin simular.
// xvfb-run -a node pruebas/videoclase-ventana.mjs [id]   (CELULAR=1: como teléfono, donde sí se debe pausar)
import { spawn } from 'node:child_process'; import { mkdtempSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join, dirname } from 'node:path'; import { fileURLToPath } from 'node:url';
const AQUI = dirname(dirname(fileURLToPath(import.meta.url))), id = process.argv[2] || 'pensar', CEL = !!process.env.CELULAR, P = 8700 + (CEL ? 1 : 0), D = 9300 + (CEL ? 1 : 0), esp = ms => new Promise(r => setTimeout(r, ms));
const srv = spawn('python3', ['-m', 'http.server', String(P), '--bind', '127.0.0.1'], { cwd: AQUI, stdio: 'ignore' });
const nav = spawn(process.env.CHROME || 'google-chrome', ['--no-sandbox', '--no-first-run', '--autoplay-policy=no-user-gesture-required', `--remote-debugging-port=${D}`, `--user-data-dir=${mkdtempSync(join(tmpdir(), 'vc-'))}`, ...(CEL ? ['--blink-settings=primaryHoverType=1,availableHoverTypes=1,primaryPointerType=2,availablePointerTypes=2'] : ['--blink-settings=primaryHoverType=2,availableHoverTypes=2,primaryPointerType=4,availablePointerTypes=4']), 'about:blank'], { stdio: 'ignore' });
let mal = 0; const ve = (n, ok, x) => { console.log(ok ? 'bien ' : 'FALLA', n, x ?? ''); if (!ok) mal++; };
try {
  let L; for (let i = 0; i < 60 && !L; i++) { await esp(250); L = await fetch(`http://127.0.0.1:${D}/json`).then(r => r.json()).catch(() => 0); }
  const ws = new WebSocket(L.find(x => x.type === 'page').webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let n = 0; const Q = new Map(); ws.onmessage = e => { const m = JSON.parse(e.data); if (Q.has(m.id)) { Q.get(m.id)(m); Q.delete(m.id); } };
  const cdp = (method, params = {}) => new Promise(r => { Q.set(++n, r); ws.send(JSON.stringify({ id: n, method, params })); });
  const js = async expression => { const m = await cdp('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }); if (m.result.exceptionDetails) throw new Error(JSON.stringify(m.result.exceptionDetails)); return m.result.result.value; };
  await cdp('Page.enable'); await cdp('Page.addScriptToEvaluateOnNewDocument', { source: 'window.__sinTrofeos=1;window.__sinVd=1;const A0=Audio;window.Audio=function(u){const a=new A0(u);if(/^blob:/.test(u)&&document.getElementById("l3")&&!window.__au)window.__au=a;return a}' });
  await cdp('Page.navigate', { url: `http://127.0.0.1:${P}/index.html` }); await esp(4000);
  ve('abre', await js(`LECCION.abrir('${id}')`)); await js(`document.querySelector('#l3 [data-a=ver]').click()`); await esp(2500);
  const est = () => js(`(()=>{const e=LECCION.motor().estado();return{...e,voz:__au.currentTime,sonando:!__au.paused,oculta:document.hidden,foco:document.activeElement.tagName}})()`);
  const a = await est(); ve('corre', a.modo === 'corre' && a.sonando, JSON.stringify(a));
  for (let i = 0; i < 3; i++) for (const type of ['keyDown', 'keyUp']) await cdp('Input.dispatchKeyEvent', { type, key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, modifiers: 8 });
  await esp(400); const k = await est(); ve('Mayús+Tab no la pausa', k.modo === 'corre' && k.sonando, JSON.stringify(k));
  const o = await fetch(`http://127.0.0.1:${D}/json/new?about:blank`, { method: 'PUT' }).then(r => r.json()); await esp(5000);
  const b = await est(); ve('la pestaña quedó escondida', b.oculta); ve(CEL ? 'en el celular se pausa' : 'sigue sonando escondida', CEL ? b.modo === 'pausa' && !b.sonando : b.modo === 'corre' && b.sonando && b.voz - k.voz > 4, JSON.stringify(b));
  if (!CEL) {
    await fetch(`http://127.0.0.1:${D}/json/close/${o.id}`); await esp(1500); const c = await est();
    ve('al volver, el tablero va con la voz', !c.oculta && c.modo === 'corre' && Math.abs(c.t - c.voz) < .25, JSON.stringify(c)); ve('no baja la definición', c.dpr === a.dpr);
    await js(`(()=>{const b=document.querySelector('#l3 .ct-pr').getBoundingClientRect(),y=b.top+b.height/2,e=t=>document.querySelector('#l3 .ct-pr').dispatchEvent(new PointerEvent(t,{clientX:b.right-1,clientY:y,pointerId:1,bubbles:true}));const s=Element.prototype.setPointerCapture;Element.prototype.setPointerCapture=()=>{};e('pointerdown');e('pointerup');Element.prototype.setPointerCapture=s})()`);
    await fetch(`http://127.0.0.1:${D}/json/new?about:blank`, { method: 'PUT' }); await esp(5000); const f = await est(); ve('si termina escondida, queda vista', f.oculta && f.modo === 'fin' && await js(`LECCION.vista('${id}')`), JSON.stringify(f));
  }
} catch (e) { mal++; console.log('FALLA', e.message); } finally { nav.kill(); srv.kill(); }
console.log(mal ? 'FALLA' : 'OK'); process.exit(mal ? 1 : 0);
