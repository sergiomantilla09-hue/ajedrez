// Cortos en 3D: un reproductor que dibuja la lección en vivo. Todo sale del segundo t del audio (nada se guarda entre cuadros),
// por eso se puede pausar, repetir y usar los mismos momentos para que la persona juegue el golpe.
import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

const COL = { cian: 0x19e3ff, rojo: 0xff2f45, rosa: 0xff3fb4, verde: 0x9be84a, oro: 0xffc23d, blanco: 0xffffff };
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k;
const suave = k => k * k * (3 - 2 * k), salto = k => k < .5 ? 4 * k * k * k : 1 - (-2 * k + 2) ** 3 / 2;
const azar = n => { let a = n | 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
const XZ = q => [q.charCodeAt(0) - 100.5, 4.5 - +q[1]];
const casilla = (x, z) => { const f = Math.round(x + 3.5), r = Math.round(4.5 - z); return f < 0 || f > 7 || r < 1 || r > 8 ? null : 'abcdefgh'[f] + r; };

// ---- piezas: torneadas, con el caballo recortado de perfil ----
function piezas() {
  const base = [[0, 0], [.36, 0], [.38, .04], [.37, .1], [.31, .14], [.3, .19]], torno = (p, n = 40) => new THREE.LatheGeometry(curva(p), n);
  const curva = p => p.map(([x, y]) => new THREE.Vector2(x, y));
  const bola = (r, y, s = 24) => new THREE.SphereGeometry(r, s, 16).translate(0, y, 0), limpia = g => { g = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(g.attributes)) if (k !== 'position' && k !== 'normal') g.deleteAttribute(k); return g; };
  const une = (...g) => mergeGeometries(g.map(limpia));
  const P = une(torno([...base, [.2, .24], [.14, .36], [.115, .5], [.21, .53], [.2, .57], [.1, .6], [0, .62]]), bola(.175, .71));
  const almenas = []; for (let i = 0; i < 6; i++) { const b = new THREE.BoxGeometry(.13, .13, .1).translate(0, .93, .235).rotateY(i * Math.PI / 3); almenas.push(b); }
  const R = une(torno([...base, [.25, .25], [.215, .4], [.21, .66], [.29, .73], [.3, .87], [.2, .87], [.19, .8], [0, .8]]), ...almenas);
  const B = une(torno([...base, [.21, .25], [.14, .42], [.115, .64], [.24, .68], [.22, .73], [.12, .76], [.2, .86], [.215, .95], [.16, 1.08], [.06, 1.17], [0, 1.18]]), bola(.06, 1.21, 14));
  const puntas = []; for (let i = 0; i < 8; i++) puntas.push(new THREE.SphereGeometry(.05, 12, 8).translate(0, 1.3, .235).rotateY(i * Math.PI / 4));
  const Q = une(torno([...base, [.24, .26], [.15, .48], [.12, .84], [.26, .89], [.24, .94], [.13, .98], [.17, 1.12], [.26, 1.29], [.2, 1.28], [.12, 1.24], [0, 1.26]]), ...puntas, bola(.075, 1.33, 14));
  const K = une(torno([...base, [.25, .26], [.16, .5], [.135, .9], [.27, .95], [.25, 1], [.14, 1.04], [.19, 1.2], [.23, 1.33], [.13, 1.4], [0, 1.42]]), new THREE.BoxGeometry(.075, .27, .07).translate(0, 1.53, 0), new THREE.BoxGeometry(.22, .075, .07).translate(0, 1.55, 0));
  const s = new THREE.Shape(); s.moveTo(-.25, .16);
  s.bezierCurveTo(-.27, .36, -.02, .5, -.05, .68); s.bezierCurveTo(-.14, .66, -.2, .58, -.28, .57); s.bezierCurveTo(-.4, .55, -.43, .64, -.39, .7); s.lineTo(-.18, .95);
  s.bezierCurveTo(-.15, 1.02, -.12, 1.05, -.08, 1.07); s.lineTo(-.05, 1.19); s.lineTo(.03, 1.08); s.bezierCurveTo(.25, 1.02, .35, .74, .31, .46); s.bezierCurveTo(.29, .32, .27, .24, .26, .16); s.closePath();
  const cab = new THREE.ExtrudeGeometry(s, { depth: .13, bevelEnabled: true, bevelThickness: .075, bevelSize: .05, bevelSegments: 5, curveSegments: 14 }).translate(0, 0, -.065);
  const ojo = d => new THREE.SphereGeometry(.03, 10, 8).translate(-.12, .88, d);
  const N = une(torno([...base, [.27, .2], [0, .21]]), cab.rotateY(-Math.PI / 2), ojo(.15).rotateY(-Math.PI / 2), ojo(-.15).rotateY(-Math.PI / 2));
  return { p: P, r: R, b: B, q: Q, k: K, n: N };
}
const ALTO = { p: .9, r: 1, b: 1.3, q: 1.45, k: 1.7, n: 1.25 };

function lienzo(w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
const TX = {
  punto: () => lienzo(64, 64, (g) => { const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, '#fff'); r.addColorStop(.25, 'rgba(255,255,255,.55)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); }),
  marco: () => lienzo(256, 256, (g) => { g.shadowColor = '#fff'; for (const [b, w, a] of [[34, 10, .55], [14, 8, .8], [0, 5, 1]]) { g.globalAlpha = a; g.shadowBlur = b; g.strokeStyle = '#fff'; g.lineWidth = w; g.beginPath(); g.roundRect(44, 44, 168, 168, 16); g.stroke(); } }),
  onda: () => lienzo(256, 256, (g) => { const r = g.createRadialGradient(128, 128, 70, 128, 128, 126); r.addColorStop(0, 'rgba(255,255,255,0)'); r.addColorStop(.75, 'rgba(255,255,255,.9)'); r.addColorStop(.86, 'rgba(255,255,255,.35)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 256, 256); }),
  sello: (s, c) => lienzo(192, 192, (g) => { g.fillStyle = c; g.beginPath(); g.arc(96, 96, 84, 0, 7); g.fill(); g.lineWidth = 9; g.strokeStyle = '#fff'; g.stroke(); g.fillStyle = '#fff'; g.font = '900 108px Manrope,Inter,system-ui,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 96, 104); })
};

const CSS = `.ct{position:absolute;inset:0;overflow:hidden;background:#07090c;color:#fff;font-family:Manrope,Inter,system-ui,sans-serif;user-select:none;-webkit-user-select:none;-webkit-tap-highlight-color:transparent}
.ct [hidden]{display:none!important}.ct canvas{position:absolute;inset:0;width:100%;height:100%;display:block;touch-action:manipulation}
.ct .ct-v{position:absolute;inset:0;pointer-events:none;background:radial-gradient(ellipse at 50% 45%,transparent 52%,rgba(0,0,0,.62) 100%)}
.ct-top{position:absolute;left:16px;right:16px;top:calc(12px + env(safe-area-inset-top));display:flex;align-items:center;gap:10px;pointer-events:none}
.ct-top>*{pointer-events:auto}.ct-t{flex:1;font-weight:800;font-size:16px;line-height:1.2;text-shadow:0 2px 8px #000}
.ct button{font:inherit;color:#fff;border:0;cursor:pointer}.ct-b{width:44px;height:44px;border-radius:50%;background:rgba(20,26,32,.72);display:grid;place-items:center;flex:none}.ct-b svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.ct button:focus-visible{outline:3px solid #19e3ff;outline-offset:2px}
.ct-pr{position:absolute;left:16px;right:16px;top:calc(56px + env(safe-area-inset-top));height:28px;cursor:pointer;touch-action:none}.ct-pr::before{content:'';position:absolute;left:0;right:0;top:12px;height:4px;border-radius:2px;background:rgba(255,255,255,.22)}.ct-pr:focus-visible{outline:3px solid #19e3ff}.ct-pr u{position:absolute;top:7px;width:14px;height:14px;margin-left:-7px;border-radius:50%;background:#fff}.ct-pr i{position:absolute;top:12px;border-radius:2px;display:block;height:4px;width:100%;transform-origin:0 50%;background:#9be84a}
.ct-j{position:absolute;left:0;right:0;top:calc(84px + env(safe-area-inset-top));text-align:center;font-weight:800;font-size:22px;text-shadow:0 2px 10px #000;opacity:.92}
.ct-c{position:absolute;left:20px;right:20px;bottom:calc(84px + env(safe-area-inset-bottom));min-height:2.3em;display:flex;align-items:center;justify-content:center;flex-wrap:wrap;text-align:center;font-weight:800;font-size:clamp(27px,8.2vw,44px);line-height:1.12;text-wrap:balance;pointer-events:none;text-shadow:0 0 2px #000,0 3px 0 #000,0 4px 18px rgba(0,0,0,.9)}
.ct-c span{display:inline-block;opacity:.34;margin:0 .13em;transition:transform .12s}.ct-c .on{opacity:1}.ct-c .ya{color:#ffe14a;transform:scale(1.08)}.ct-c.gol{font-size:clamp(42px,14vw,80px)}.ct-c.gol .on{color:#ffe14a}
.ct-k{position:absolute;left:0;right:0;bottom:calc(14px + env(safe-area-inset-bottom));display:none;justify-content:center;gap:14px;pointer-events:none}.ct-k.on{display:flex}.ct-k button{pointer-events:auto;width:50px;height:50px;background:rgba(20,26,32,.82)}
.ct-f{position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none}
.ct-i,.ct-fin{position:absolute;inset:0;display:none;flex-direction:column;align-items:center;justify-content:flex-end;gap:12px;padding:0 24px calc(9% + env(safe-area-inset-bottom));text-align:center;background:linear-gradient(transparent 35%,rgba(4,6,9,.86) 78%)}
.ct-i.on,.ct-fin.on{display:flex}.ct-i h1{margin:0;font-size:clamp(32px,9.4vw,60px);line-height:1;font-weight:800;text-wrap:balance}.ct-i p,.ct-fin p{margin:0;text-wrap:balance;font-size:16px;line-height:1.4;color:#d5dde3;max-width:34ch}.ct-fin h2{margin:0;text-wrap:balance;font-size:32px;line-height:1.1;font-weight:800}
.ct-i em{font-style:normal;font-weight:700;font-size:15px;color:#ffe14a}.ct-i small{font-size:14px;font-weight:700;color:#9be84a}.ct-g{min-height:54px;padding:0 28px;border-radius:27px;background:#81b64c;font-weight:800!important;font-size:18px!important;width:min(100%,340px)}.ct-g.s{background:rgba(255,255,255,.15)}.ct-g:disabled{opacity:.7}
.ct-r{position:absolute;left:16px;right:16px;bottom:calc(5% + env(safe-area-inset-bottom));display:none;flex-direction:column;align-items:center;gap:10px;text-align:center}.ct-r.on{display:flex}.ct-r b{font-size:14px;color:#9be84a}.ct-r span{font-size:20px;line-height:1.25;font-weight:700;max-width:26ch;text-shadow:0 2px 10px #000}.ct-r div{display:flex;flex-wrap:wrap;justify-content:center;gap:8px}.ct-r button{background:rgba(20,26,32,.8);border-radius:22px;min-height:44px;padding:0 18px;font-weight:700;font-size:15px}
@media (orientation:portrait) and (max-height:760px){.ct-r{gap:8px}.ct-r button{padding:0 11px;font-size:14px}.ct-r div{gap:6px}}
@media (orientation:landscape) and (max-height:560px){.ct-t{visibility:hidden}.ct-pr{left:55%}.ct-c{left:52%;right:24px;bottom:30%;font-size:28px}.ct-k{left:52%;bottom:16px}.ct-c.gol{font-size:46px}.ct-j{left:52%;top:84px}.ct-i,.ct-fin{left:50%;background:linear-gradient(90deg,transparent,rgba(4,6,9,.88) 30%);justify-content:center;padding-bottom:0;padding-top:50px}.ct-i h1{font-size:36px}.ct-r{left:54%;bottom:6%}.ct:has(.ct-r.on) .ct-j{display:none}}
@media (min-aspect-ratio:13/10) and (min-height:561px){.ct-pr{left:66%;right:24px}.ct-r{left:66%;right:24px;bottom:auto;top:38%}.ct-c{left:66%;right:24px;bottom:42%;font-size:clamp(28px,3vw,46px)}.ct-c.gol{font-size:clamp(44px,5vw,76px)}.ct-j{left:66%;right:24px;top:26%}.ct-k{left:66%;right:24px;bottom:12%}.ct-i,.ct-fin{left:62%;padding:0 24px;justify-content:center;background:linear-gradient(90deg,transparent,rgba(4,6,9,.9) 22%)}.ct-i h1{font-size:clamp(34px,3.6vw,56px)}}`;
const IC = { otra: '<path d="M4 12a8 8 0 108-8 8 8 0 00-6 2.700L4 9M4 4v5h5"/>', atras: '<path d="M15 5l-7 7 7 7"/>', adel: '<path d="M9 5l7 7-7 7"/>', casa: '<path d="M4 11l8-7 8 7M6 9.500V20h12V9.500"/>', x: '<path d="M6 6l12 12M18 6L6 18"/>', pausa: '<path d="M8 5v14M16 5v14"/>', play: '<path d="M7 4.5v15l12-7.5z"/>', son: '<path d="M4 9.5v5h3.5L12 18.5v-13L7.500 9.500zM15.500 9a4 4 0 010 6M18 6.500a8 8 0 010 11"/>', mudo: '<path d="M4 9.500v5h3.500L12 18.500v-13L7.500 9.500zM16 9.500l5 5M21 9.500l-5 5"/>' };
const ic = n => `<svg viewBox="0 0 24 24" aria-hidden="true">${IC[n]}</svg>`;

export async function abrir(caja, D, op = {}) {
  const quieto = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const el = document.createElement('div'); el.className = 'ct';
  el.innerHTML = `<style>${CSS}</style><canvas aria-label="Tablero en tres dimensiones"></canvas><div class="ct-v"></div><div class="ct-f"></div><div class="ct-j"></div><div class="ct-c" aria-live="off"></div>
<div class="ct-r"><b>Tu turno · juegas con ${D.lado === 'w' ? 'blancas' : 'negras'}</b><span></span><div><button data-a="atras">Volver atrás</button><button data-a="pista">Ver pista</button><button data-a="otra">Ver la lección</button></div></div>
<div class="ct-k">${[['otra', 'Ver desde el principio', 'otra'], ['atras', 'Jugada anterior', 'atras'], ['pausa', 'Pausar', 'pausa'], ['adel', 'Jugada siguiente', 'adel']].map(([a, l, i]) => `<button class="ct-b" data-a="${a}" aria-label="${l}" title="${l}">${ic(i)}</button>`).join('')}</div>
<div class="ct-fin"><h2></h2><p></p><button class="ct-g" data-a="reto">Ahora hazlo tú</button><button class="ct-g s" data-a="otra">Ver de nuevo</button></div>
<div class="ct-i on"><h1></h1>${D.apertura ? `<em>${D.apertura}</em>` : ''}<p>${D.intro}</p>${D.pagina ? `<small>En tu libro: página ${D.pagina}</small>` : ''}<button class="ct-g" data-a="ver" disabled>Cargando…</button></div>
<div class="ct-top"><div class="ct-t"></div><button class="ct-b" data-a="son" aria-label="Silenciar">${ic('son')}</button><button class="ct-b" data-a="casa" aria-label="Volver al inicio" title="Volver al inicio" hidden>${ic('casa')}</button>${op.cerrar ? `<button class="ct-b" data-a="x" aria-label="Cerrar">${ic('x')}</button>` : ''}</div><div class="ct-pr" role="slider" tabindex="0" aria-label="Momento de la lección" aria-valuemin="0" aria-valuemax="${D.dur}" aria-valuenow="0" hidden><i></i><u></u></div>`;
  caja.appendChild(el); const $ = s => el.querySelector(s); $('.ct-t').textContent = D.titulo; $('.ct-i h1').textContent = D.titulo;
  const cv = $('canvas'), movil = Math.min(innerWidth, innerHeight) < 700;

  // ---- escena ----
  const rd = new THREE.WebGLRenderer({ canvas: cv, antialias: false, powerPreference: 'high-performance' });
  rd.toneMapping = THREE.ACESFilmicToneMapping; rd.toneMappingExposure = 1.02; rd.shadowMap.enabled = true; rd.shadowMap.type = THREE.PCFSoftShadowMap;
  const Z = D.lado === 'w' ? -1 : 1, S = new THREE.Scene(); S.background = lienzo(512, 512, (g) => { const r = g.createRadialGradient(256, 190, 0, 256, 190, 400); r.addColorStop(0, '#1d2f38'); r.addColorStop(.5, '#0f171d'); r.addColorStop(1, '#07090c'); g.fillStyle = r; g.fillRect(0, 0, 512, 512); }); S.fog = new THREE.Fog(0x07090c, 26, 60);
  const pm = new THREE.PMREMGenerator(rd); S.environment = pm.fromScene(new RoomEnvironment(), .04).texture; S.environmentIntensity = .3;
  const cam = new THREE.PerspectiveCamera(38, 1, .1, 120);
  const sol = new THREE.DirectionalLight(0xfff1dc, 1.75); sol.position.set(-5, 10, -3.5 * Z); sol.castShadow = true; sol.shadow.mapSize.setScalar(movil ? 1024 : 2048); Object.assign(sol.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 24 }); sol.shadow.bias = -.0006; sol.shadow.normalBias = .03; S.add(sol);
  const c1 = new THREE.DirectionalLight(0x47b8ff, 1.5); c1.position.set(8, 4, 6 * Z); const c2 = new THREE.DirectionalLight(0xff4fa8, .8); c2.position.set(-8, 3, 7 * Z); S.add(c1, c2);
  const foco = [0, 1].map(() => { const l = new THREE.PointLight(0xffffff, 0, 6, 1.6); S.add(l); return l; });
  // tablero
  const m4 = new THREE.Matrix4(), losa = new RoundedBoxGeometry(.97, .2, .97, 3, .035);
  for (const [k, c] of [[0, 0x2f5a3d], [1, 0xa9b09c]]) { const I = new THREE.InstancedMesh(losa, new THREE.MeshStandardMaterial({ color: c, roughness: k ? .46 : .38, metalness: .05 }), 32); let n = 0; for (let f = 0; f < 8; f++) for (let r = 0; r < 8; r++) if ((f + r) % 2 === k) I.setMatrixAt(n++, m4.makeTranslation(f - 3.5, -.1, 3.5 - r)); I.receiveShadow = true; S.add(I); }
  const marco = new THREE.Mesh(new RoundedBoxGeometry(8.9, .34, 8.9, 4, .1), new THREE.MeshStandardMaterial({ color: 0x14191b, roughness: .32, metalness: .55 })); marco.position.y = -.235; marco.receiveShadow = true; S.add(marco);
  const letras = lienzo(1024, 1024, (g, w) => { const u = w / 8.9; g.fillStyle = '#c7d0c8'; g.font = `700 ${u * .22}px Manrope,Inter,system-ui,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; for (let i = 0; i < 8; i++) { const p = (i + .95) * u; if (Z < 0) { g.fillText('abcdefgh'[i], p, w - u * .215); g.fillText(8 - i, u * .215, p); continue; } g.save(); g.translate(p, u * .215); g.rotate(Math.PI); g.fillText('abcdefgh'[i], 0, 0); g.restore(); g.save(); g.translate(w - u * .215, p); g.rotate(Math.PI); g.fillText(8 - i, 0, 0); g.restore(); } });
  const lt = new THREE.Mesh(new THREE.PlaneGeometry(8.9, 8.9).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: letras, transparent: true, opacity: .75, depthWrite: false })); lt.position.y = -.06; S.add(lt);
  // piezas
  const G = piezas(), MAT = { w: () => new THREE.MeshPhysicalMaterial({ color: 0xe2d3b4, roughness: .38, clearcoat: .35, clearcoatRoughness: .3 }), b: () => new THREE.MeshPhysicalMaterial({ color: 0x23272d, roughness: .3, metalness: .25, clearcoat: .7, clearcoatRoughness: .25 }) };
  const P = []; const FEN = (D.fen || 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1').split(' ');
  const pon = (t, c, q) => { const m = new THREE.Mesh(G[t], MAT[c]()); m.castShadow = m.receiveShadow = true; m.rotation.order = 'YXZ'; const g = new THREE.Group(); g.add(m); S.add(g); P.push({ t, c, q0: q, g, m, mv: [], muere: 1e9 }); };
  FEN[0].split('/').forEach((fila, i) => { let f = 0; for (const x of fila) { if (+x) { f += +x; continue; } pon(x.toLowerCase(), x === x.toLowerCase() ? 'b' : 'w', 'abcdefgh'[f++] + (8 - i)); } });
  // la partida: a cada pieza se le anotan sus viajes; las que caen, su final; enroque, al paso y coronación incluidos
  const oc = {}; P.forEach(p => oc[p.q0] = p); const base2 = FEN[1] === 'b' ? 1 : 0, num0 = +(FEN[5] || 1);
  const MV = D.mov.map(([t, u, k = ''], i) => { const de = u.slice(0, 2), a = u.slice(2, 4), p = oc[de]; let v = oc[a], qv = a; if (p.t === 'p' && !v && de[0] !== a[0]) { qv = a[0] + de[1]; v = oc[qv]; delete oc[qv]; } if (v) { v.muere = t; v.golpe = i; } delete oc[de]; oc[a] = p; p.mv.push({ t, de, a, k }); if (u[4]) p.prom = { t, tipo: u[4] };
    if (p.t === 'k' && Math.abs(de.charCodeAt(0) - a.charCodeAt(0)) === 2) { const c = a[0] === 'g', h = (c ? 'h' : 'a') + de[1], d = (c ? 'f' : 'd') + de[1], r = oc[h]; delete oc[h]; oc[d] = r; r.mv.push({ t: t + .16, de: h, a: d, k: '' }); }
    const san = D.san[i], rey = P.find(x => x.t === 'k' && x.c !== p.c), qr = Object.keys(oc).find(q => oc[q] === rey); return { t, de, a, k, p, v, qv, san, jaque: /[+#]/.test(san) ? qr : null }; });
  const ult = MV.at(-1), mate = /#/.test(ult.san), reyB = mate ? P.find(p => p.t === 'k' && p.c !== ult.p.c) : null, tMate = mate ? ult.t + .75 : 1e9, tRota = tMate + .55;
  // capas que brillan
  const tx = { punto: TX.punto(), marco: TX.marco(), onda: TX.onda() }, brillo = (map, o = {}) => new THREE.MeshBasicMaterial({ map, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: true, side: THREE.DoubleSide, ...o });
  const plano = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), hz = (n, map) => Array.from({ length: n }, () => { const m = new THREE.Mesh(plano, brillo(map)); m.visible = false; S.add(m); return m; });
  const marcos = hz(14, tx.marco), ondas = hz(8, tx.onda), pisos = hz(10, tx.punto);
  const estela = Array.from({ length: 26 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tx.punto, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); s.visible = false; S.add(s); return s; });
  const rayos = (D.rayos || []).map(r => { const [x0, z0] = XZ(r.de), [x1, z1] = XZ(r.a), L = Math.hypot(x1 - x0, z1 - z0), g = new THREE.Group(), c = new THREE.Color(COL[r.c]);
    const n = new THREE.Mesh(new THREE.BoxGeometry(1, .02, .055).translate(.5, 0, 0), new THREE.MeshBasicMaterial({ color: c.clone().multiplyScalar(3), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })), h = new THREE.Mesh(new THREE.PlaneGeometry(1, .5).rotateX(-Math.PI / 2).translate(.5, 0, 0), brillo(tx.punto, { color: c }));
    g.add(n, h); g.position.set(x0, .09, z0); g.rotation.y = -Math.atan2(z1 - z0, x1 - x0); g.visible = false; S.add(g); return { ...r, g, n, h, L }; });
  const sellos = {}; for (const [k, s, c] of [['!!', '!!', '#12b9d6'], ['??', '??', '#e5293f'], ['!', '!', '#3f8fe0'], ['#', '#', '#5fa52c']]) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: TX.sello(s, c), depthTest: false, transparent: true })); sp.renderOrder = 9; sp.visible = false; S.add(sp); sellos[k] = sp; }
  // pedazos: salen de la superficie real de la pieza que cae
  const NF = movil ? 70 : 110, trozo = new THREE.TetrahedronGeometry(1, 0), roturas = MV.filter(m => m.v).map(m => ({ t: m.t, p: m.v, q: m.qv, de: m.de, lento: m.k.includes('!!') })); if (mate) roturas.push({ t: tRota, p: reyB, q: ult.jaque, de: ult.a === ult.jaque ? ult.de : ult.a, lento: true, fin: true });
  roturas.forEach((r, i) => { const z = azar(77 + i), A = G[r.p.t].attributes.position, [x, zz] = XZ(r.q), [dx, dz] = XZ(r.de), L = Math.hypot(x - dx, zz - dz) || 1, n = r.fin ? NF * 2 : NF, col = new THREE.Color(r.p.c === 'w' ? 0xf1e6cf : 0x2b3036), neon = new THREE.Color(r.fin ? COL.oro : r.lento ? COL.cian : r.p.c === 'w' ? COL.cian : COL.rojo).multiplyScalar(3.2);
    r.I = new THREE.InstancedMesh(trozo, new THREE.MeshStandardMaterial({ roughness: .4, metalness: .1 }), n); r.I.castShadow = true; r.I.frustumCulled = false; r.I.visible = false; r.B = new THREE.InstancedMesh(trozo, new THREE.MeshBasicMaterial({ blending: THREE.AdditiveBlending, transparent: true, depthWrite: false }), 46); r.B.frustumCulled = false; r.B.visible = false; S.add(r.I, r.B);
    const hace = (n, chispa) => Array.from({ length: n }, () => { const k = Math.floor(z() * A.count), o = new THREE.Vector3(A.getX(k), A.getY(k), A.getZ(k)).multiplyScalar(.85), a = z() * 6.283, f = (chispa ? 3.4 : 1.7) * (.35 + z() * z()) * (r.fin ? 1.5 : 1); return { o, v: new THREE.Vector3(o.x * 3 + Math.cos(a) * f + (x - dx) / L * 1.5, 1.6 + z() * (chispa ? 5 : 3.8), o.z * 3 + Math.sin(a) * f + (zz - dz) / L * 1.5), e: new THREE.Vector3(z(), z(), z()).normalize(), w: 5 + z() * 14, s: chispa ? .018 + z() * .03 : .035 + z() * z() * .1, d: chispa ? .5 + z() * .7 : .9 + z() * .9 }; });
    r.F = hace(n, false); r.C = hace(46, true); r.x = x; r.z = zz; for (let k = 0; k < n; k++) r.I.setColorAt(k, z() < .16 ? neon.clone().multiplyScalar(.45) : col.clone().multiplyScalar(.75 + z() * .5)); for (let k = 0; k < 46; k++) r.B.setColorAt(k, neon); });
  // polvo
  const zp = azar(9), PN = 90, pg = new THREE.BufferGeometry(), pa = new Float32Array(PN * 3); for (let i = 0; i < PN; i++) { pa[i * 3] = (zp() - .5) * 15; pa[i * 3 + 1] = zp() * 7; pa[i * 3 + 2] = (zp() - .5) * 15; } pg.setAttribute('position', new THREE.BufferAttribute(pa, 3)); const polvo = new THREE.Points(pg, new THREE.PointsMaterial({ map: tx.punto, size: .075, transparent: true, opacity: .55, depthWrite: false, blending: THREE.AdditiveBlending, color: 0xcfe8ff })); S.add(polvo);
  const fant = new THREE.Mesh(G[(D.fantasma || [{}])[0]?.tipo || 'n'], new THREE.MeshStandardMaterial({ color: 0xff3346, emissive: 0xff1530, emissiveIntensity: .9, transparent: true, opacity: .5, depthWrite: false })); fant.visible = false; S.add(fant);

  const rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 }), ec = new EffectComposer(rd, rt), bl = new UnrealBloomPass(new THREE.Vector2(4, 4), .45, .42, 1.25); ec.addPass(new RenderPass(S, cam)); ec.addPass(bl); ec.addPass(new OutputPass());
  let W = 1, H = 1, dpr = Math.min(devicePixelRatio || 1, movil ? 2 : 1.75);
  const mide = () => { W = el.clientWidth || 1; H = el.clientHeight || 1; rd.setPixelRatio(dpr); rd.setSize(W, H, false); ec.setPixelRatio(dpr); ec.setSize(W, H); cam.aspect = W / H; pide(); };

  // ---- dónde está cada cosa en el segundo t ----
  const v3 = new THREE.Vector3(), qt = new THREE.Quaternion(), es = new THREE.Vector3(), cc = new THREE.Color();
  function lugar(p, t, o) { let [x, z] = XZ(p.q0), y = 0, inc = 0, ap = 0;
    for (const m of p.mv) { const d = m.k.includes('!!') ? .42 : p.t === 'n' ? .36 : .3, k = (t - m.t + d) / d; if (k <= 0) break; const [a, b] = XZ(m.de), [c, e] = XZ(m.a);
      if (k < 1) { const s = salto(k); x = mix(a, c, s); z = mix(b, e, s); y = (p.t === 'n' ? 1.25 : m.k.includes('!!') ? 1.15 : .5) * Math.sin(Math.PI * Math.pow(k, .85)); inc = Math.sin(Math.PI * k) * .3; ap = 0; o.dx = c - a; o.dz = e - b; }
      else { x = c; z = e; y = 0; inc = 0; const q = t - m.t; ap = .2 * Math.exp(-9 * q) * Math.cos(30 * q); } }
    o.x = x; o.y = y; o.z = z; o.inc = inc; o.ap = ap; return o; }
  const Q = {}; const vis = (m, a) => { m.visible = a > .004; if (m.visible) m.material.opacity = Math.min(1, a); };
  // brillos de casilla: [desde, hasta, casilla, color, fuerza]
  const LUZ = [], ONDA = []; for (const m of MV) { const c = m.k.includes('!!') ? COL.cian : m.k === '??' ? COL.oro : m.k === '#' ? COL.oro : m.k === '!' || m.k === '+' ? COL.rosa : COL.verde, f = m.k && m.k !== 'x' ? 1 : .42, d = m.k && m.k !== 'x' ? 1.5 : .65; LUZ.push([m.t - .3, m.t + .25, m.de, c, f * .5], [m.t - .03, m.t + d, m.a, c, f]); if (m.v || f === 1) ONDA.push([m.t, m.a, c, m.k.includes('!!') ? 5.5 : 3]); if (m.k === '??') { LUZ.push([m.t + .5, m.t + 1.9, m.a, COL.rojo, 1.1]); ONDA.push([m.t + .5, m.a, COL.rojo, 4]); } }
  for (const m of MV) if (m.jaque) LUZ.push([m.t + .05, m.t + (/#/.test(m.san) ? 1.7 : .95), m.jaque, COL.rojo, 1.2]);
  const FANT = D.fantasma || []; for (const [a, b, q, c, f] of D.luz || []) LUZ.push([a, b, q, COL[c], f]); for (const f of FANT) { LUZ.push([f.t, f.t1, f.a, COL.rojo, 1.1]); ONDA.push([f.t + .5, f.a, COL.rojo, 4]); } if (mate) ONDA.push([tMate, ult.jaque, COL.oro, 9], [tMate + .12, ult.jaque, COL.rosa, 7]);
  const SELLO = MV.filter(m => /!|\?|#/.test(m.k)).map(m => ({ k: m.k.replace('x', ''), t: m.t + (m.k === '??' ? .5 : .02), t1: m.t + (m.k === '#' ? 1.2 : 1.75), p: m.p })).concat(FANT.map(f => ({ k: '??', t: f.t + .5, t1: f.t1, q: f.a })));
  let mal = null, elegida = null, pista = null;

  function dibuja(t, real) {
    const vivo = t > .02;
    for (const p of P) { lugar(p, t, Q); const g = p.g; g.visible = t < p.muere && !(p === reyB && t >= tRota); if (!g.visible) continue;
      p.m.geometry = G[p.prom && t >= p.prom.t ? p.prom.tipo : p.t]; const i = P.indexOf(p); let y = Q.y; if (!op.sinEntrada && t < 1.4) { const k = clamp((t - i * .009) / .42); y += (1 - k) * (1 - k) * 5 * (t > 0 ? 1 : 0); }
      if (elegida === p) y += .22 + Math.sin(real * 5) * .05;
      g.position.set(Q.x, y, Q.z); p.m.scale.set(1 + Q.ap * .5, 1 - Q.ap, 1 + Q.ap * .5); p.m.rotation.set(0, (p.c === 'w' ? 0 : Math.PI) + (p.t === 'n' ? (p.c === 'w' ? -1 : 1) * 1.3 : 0), 0); g.rotation.set(Q.inc ? Math.sign(Q.dz || 0) * Q.inc * Math.min(1, Math.abs(Q.dz)) : 0, 0, Q.inc ? -Math.sign(Q.dx || 0) * Q.inc * Math.min(1, Math.abs(Q.dx)) : 0);
      const lz = vivo && (D.luz || []).find(l => l[2] === p.q0 && !(p.mv[0] && p.mv[0].t - .5 < t) && t >= l[0] && t < l[1]), kz = lz ? Math.sin(Math.PI * clamp((t - lz[0]) / (lz[1] - lz[0]))) : 0; g.position.y += kz * .45; if (kz) g.rotation.y = kz * 2.2; const em = elegida === p ? .3 : kz * .22; p.m.material.emissive.setHex(COL.cian); p.m.material.emissiveIntensity = em;
      if (p === reyB && t > tMate) { const q = clamp((t - tMate) / .5), c = q * q * 1.45; g.rotation.set(0, 0, -c); g.position.y = Math.sin(c) * .3; p.m.material.emissive.setHex(COL.oro); p.m.material.emissiveIntensity = q * 1.4; } }
    // pedazos
    for (const r of roturas) { let s = t - r.t; const on = s >= 0 && s < 2.6 && vivo; r.I.visible = on; r.B.visible = on && s < 1.6; if (!on) continue; if (r.lento) s = s < .55 ? s * .42 : .231 + (s - .55) * 1.05;
      for (const [I, F, ch] of [[r.I, r.F, 0], [r.B, r.C, 1]]) { F.forEach((f, k) => { const dr = (1 - Math.exp(-1.7 * s)) / 1.7; let x = f.o.x + f.v.x * dr, z = f.o.z + f.v.z * dr, y = f.o.y + f.v.y * s - 5.2 * s * s; if (y < .03 && Math.abs(r.x + x) < 4.4 && Math.abs(r.z + z) < 4.4) { const w = Math.abs(y); y = .03 + .14 * Math.abs(Math.sin(w * 3)) * Math.exp(-w * 1.6); }
          const v = clamp(1 - (s - f.d * .55) / (f.d * .6)); qt.setFromAxisAngle(f.e, f.w * s); es.setScalar(f.s * v * (r.fin ? 1.15 : 1)); if (ch) es.set(es.x * .5, es.y * 2.4, es.z * .5); m4.compose(v3.set(r.x + x, y, r.z + z), qt, es); I.setMatrixAt(k, m4); }); I.instanceMatrix.needsUpdate = true; } }
    // casillas encendidas
    let n = 0, luces = []; for (const m of marcos) m.visible = false; for (const m of pisos) m.visible = false;
    const enciende = (q, c, a) => { const [x, z] = XZ(q), m = marcos[n], s = pisos[n % pisos.length]; if (!m) return; n++; m.visible = true; m.position.set(x, .018 + n * .0008, z); m.scale.setScalar(1.52); m.material.color.setHex(c).multiplyScalar(2.1 * a); s.visible = true; s.position.set(x, .012, z); s.scale.setScalar(2.1); s.material.color.setHex(c).multiplyScalar(.3 * a); luces.push([a, x, z, c]); };
    if (vivo) for (const [a, b, q, c, f] of LUZ) if (t >= a && t < b) enciende(q, c, f * clamp((t - a) / .08) * clamp((b - t) / .3) * (.86 + .14 * Math.sin(t * 16)));
    if (mal && real < mal[1]) enciende(mal[0], COL.rojo, 1.1); if (elegida) enciende(casilla(elegida.g.position.x, elegida.g.position.z), COL.cian, .9); if (pista) enciende(pista, COL.oro, .7 + .3 * Math.sin(real * 6));
    luces.sort((a, b) => b[0] - a[0]); foco.forEach((l, i) => { const e = luces[i]; l.intensity = e ? e[0] * 3.2 : 0; if (e) { l.position.set(e[1], .7, e[2]); l.color.setHex(e[3]); } });
    n = 0; for (const o of ondas) o.visible = false; if (vivo) for (const [a, q, c, r] of ONDA) { const k = (t - a) / .62; if (k < 0 || k > 1 || !ondas[n]) continue; const [x, z] = XZ(q), o = ondas[n++]; o.visible = true; o.position.set(x, .03, z); o.scale.setScalar(.6 + r * (1 - (1 - k) ** 3)); o.material.color.setHex(c).multiplyScalar(1.3 * (1 - k) ** 1.5); }
    // estela de la pieza que viaja
    n = 0; for (const e of estela) e.visible = false; if (vivo) for (const m of MV) if (t > m.t - .42 && t < m.t + .3) { const f = m.k && m.k !== 'x' ? 1 : .4; cc.setHex(m.k.includes('!!') ? COL.cian : m.k === '??' ? COL.oro : m.k ? COL.rosa : COL.verde); for (let i = 0; i < 13 && n < 26; i++) { const u = t - i * .021; if (u < m.t - .4 || u > m.t) continue; lugar(m.p, u, Q); const e = estela[n++], a = (1 - i / 13) * f; e.visible = true; e.position.set(Q.x, Q.y + .4, Q.z); e.scale.setScalar(.75 * (1 - i / 17)); e.material.color.copy(cc).multiplyScalar(.5 * a); } }
    for (const r of rayos) { const k = clamp((t - r.t0) / .22), f = clamp((r.t1 - t) / .25) * (vivo ? 1 : 0); r.g.visible = k > 0 && f > 0; if (!r.g.visible) continue; r.n.scale.x = r.h.scale.x = r.L * suave(k); const p = .75 + .25 * Math.sin(t * 22); r.n.material.opacity = f * p; r.h.material.opacity = f * .7 * p; }
    for (const k in sellos) sellos[k].visible = false; if (vivo) for (const s of SELLO) if (t >= s.t && t < s.t1 && !(s.p && t >= s.p.muere)) { const u = t - s.t, e = 1 + Math.exp(-7 * u) * Math.sin(24 * u) * .55, sp = sellos[s.k]; let x, y, z; if (s.p) { lugar(s.p, t, Q); [x, y, z] = [Q.x, Q.y + ALTO[s.p.t] + .42, Q.z]; } else { [x, z] = XZ(s.q); y = 1.65; } sp.visible = true; sp.position.set(x, y, z); sp.scale.setScalar(.72 * clamp(u / .07) * e * clamp((s.t1 - t) / .12)); }
    fant.visible = false; if (vivo) for (const f of FANT) if (t > f.t0 && t < f.t1) { const k = salto(clamp((t - f.t0) / (f.t - f.t0))), [a, b] = XZ(f.de), [c, e] = XZ(f.a); fant.visible = true; const ft = f.tipo || 'n'; fant.geometry = G[ft]; fant.rotation.y = (Z > 0 ? Math.PI : 0) + (ft === 'n' ? 1.3 * Z : 0); fant.position.set(mix(a, c, k), Math.sin(Math.PI * k) * 1.2, mix(b, e, k)); fant.material.opacity = .62 * clamp((f.t1 - t) / .2); }
    polvo.position.y = -((real * .1) % .6); polvo.rotation.y = real * .012;
    // cámara
    // la cámara no se mueve: el tablero entero, siempre desde el mismo sitio
        const as = W / H, chico = as > 1.3 && H < 561, ancho = Math.min(as, chico ? 1.12 : as > 1.3 ? .98 : 1.05), d = 9.9 / 2 / (Math.tan(cam.fov * Math.PI / 360) * ancho) * (as < .75 ? .95 : 1), pz = 59 * Math.PI / 180;
    cam.position.set(0, d * Math.sin(pz), -Z * d * Math.cos(pz)); cam.up.set(0, 1, 0); cam.lookAt(0, 0, 0);
    if (as > 1.3) cam.setViewOffset(W, H, W * (chico ? .2 : .17), chico ? 8 : 0, W, H); else cam.setViewOffset(W, H, 0, as < .75 ? H * .075 : H * .06, W, H);
    let fl = vivo ? clamp(1 - Math.abs(t - tMate) / .16) * .3 : 0; if (vivo) for (const m of MV) if (m.k.includes('!!') && t >= m.t) fl = Math.max(fl, clamp(1 - (t - m.t) / .12) * .12); $('.ct-f').style.opacity = quieto ? 0 : fl.toFixed(3);
    bl.strength = .42 + .45 * (vivo ? Math.exp(-4 * Math.abs(t - tMate)) : 0); ec.render(); textos(t);
  }
  // ---- textos ----
  let lin = -1; const J = $('.ct-j'), C = $('.ct-c'); let jv = '';
  function textos(t) {
    let i = -1; D.voz.forEach((v, k) => { if (t >= v[0] - .03) i = k; }); if (i >= 0 && t > D.voz[i][1] + (i === D.voz.length - 2 ? 1 : .45) || modo === 'espera' || modo === 'inicio' || modo === 'fin') i = -1;
    if (i !== lin) { lin = i; C.innerHTML = ''; C.classList.toggle('gol', i >= 0 && /MATE/.test(D.voz[i][2])); if (i >= 0) for (const w of D.voz[i][2].split(' ')) { const s = document.createElement('span'); s.textContent = w; C.appendChild(s); } }
    if (i >= 0) { const v = D.voz[i], k = clamp((t - v[0]) / (v[1] - v[0])), L = v[2].length; let n = 0; [...C.children].forEach(s => { const a = n / L; n += s.textContent.length + 1; s.className = k >= a - .02 ? (k < n / L || t < v[0] + .1 ? 'on ya' : 'on') : ''; }); }
    let m = -1; MV.forEach((x, k) => { if (t >= x.t - .1) m = k; }); const s = modo === 'inicio' || m < 0 ? '' : (num0 + Math.floor((m + base2) / 2)) + ((m + base2) % 2 ? '… ' : '. ') + MV[m].san; if (s !== jv) { jv = s; J.textContent = s; }
    const kp = clamp(t / D.dur); $('.ct-pr i').style.transform = `scaleX(${kp})`; $('.ct-pr u').style.left = kp * 100 + '%'; $('.ct-pr').setAttribute('aria-valuenow', Math.round(t));
  }

  // ---- reproducción: manda el audio ----
  // entero en memoria: así se puede saltar a cualquier segundo aunque el servidor no lo permita
  const url = URL.createObjectURL(await fetch(op.audio || D.audio).then(r => { if (!r.ok) throw new Error('audio ' + r.status); return r.blob(); })); const au = new Audio(url); au.preload = 'auto'; au.playsInline = true; let modo = 'inicio', T0 = 0, ref = 0, base = 0, par = -1, raf = 0, fallos = 0, muerto = false;
  // si el navegador deja el audio pegado, la lección sigue con el reloj y vuelve a buscar el sonido
  let aU = 0, aT = 0, aR = 0; const ahora = () => { if (modo !== 'corre') return T0; const p = performance.now() / 1000, e = base + (p - ref), a = au.currentTime; if (a !== aU) { aU = a; aT = p; } const atascado = !au.paused && p - aT > .6; if (atascado) { if (p - aR > 1.5) { aR = p; try { au.currentTime = Math.min(e, D.dur - .1); } catch (x) {} } return Math.min(e, D.dur); } if (!au.paused && a > 0 && Math.abs(a - e) > .09) { base = a; ref = p; return a; } if (au.paused && !op.reloj) return T0; return Math.min(e, D.dur); };
  const corre = t => { T0 = base = t; aT = ref = performance.now() / 1000; aU = -1; au.currentTime = t; modo = 'corre'; const p = au.play(); if (p) p.catch(() => { modo = 'pausa'; bot(); }); bot(); pide(); };
  const para = () => { T0 = ahora(); au.pause(); };
  const bot = () => { const b = $('.ct-k [data-a=pausa]'); $('.ct-k').classList.toggle('on', modo === 'corre' || modo === 'pausa'); $('[data-a=casa]').hidden = $('.ct-pr').hidden = modo === 'inicio'; b.innerHTML = ic(modo === 'pausa' ? 'play' : 'pausa'); b.setAttribute('aria-label', modo === 'pausa' ? 'Seguir' : 'Pausar'); $('.ct-i').classList.toggle('on', modo === 'inicio'); $('.ct-fin').classList.toggle('on', modo === 'fin'); $('.ct-r').classList.toggle('on', modo === 'espera'); };
  const espera = i => { par = i; T0 = D.paradas[i].t; au.pause(); modo = 'espera'; fallos = 0; pista = elegida = null; $('.ct-r span').textContent = D.paradas[i].p; bot(); };
  const fin = () => { const gano = par >= 0; T0 = D.dur; au.pause(); modo = 'fin'; $('.ct-fin h2').textContent = gano ? '¡Lo encontraste!' : 'Ahora te toca a ti'; $('.ct-fin p').textContent = gano ? D.patron : D.cierre; $('.ct-fin .ct-g').textContent = gano ? 'Jugarlo otra vez' : 'Ahora hazlo tú'; bot(); if (op.alTerminar) op.alTerminar(gano); };
  let ant = 0, ncu = 0; function cuadro(ms) { raf = 0; ncu++; if (muerto) return; const real = ms / 1000, dt = Math.min(.1, real - ant); ant = real; let t = ahora();
    if (modo === 'corre') { if (par >= 0 && par + 1 < D.paradas.length && t >= D.paradas[par + 1].t) { espera(par + 1); t = T0; } else if (t >= D.dur - .06) { fin(); t = T0; } }
    dibuja(modo === 'inicio' ? 0 : t, real); if (!document.hidden && !op.manual) pide(); }
  function pide() { if (!raf && !muerto && !op.manual) raf = requestAnimationFrame(cuadro); }
  // ir a otro momento: si estaba corriendo sigue corriendo; en pausa, queda quieto en la jugada
  const salta = (t, sigue) => { par = -1; elegida = pista = null; t = clamp(t, 0, D.dur - .1); if (sigue) corre(t); else { T0 = t; au.pause(); modo = 'pausa'; bot(); } };
  const paso = d => { const t = ahora(), q = modo === 'pausa'; if (par >= 0) { if (modo !== 'espera') return espera(d < 0 ? par : Math.min(par + 1, D.paradas.length - 1)); if (d < 0 && par === 0) return salta(Math.max(0, D.paradas[0].t - 1.6), true); return espera(clamp(par + d, 0, D.paradas.length - 1)); }
    const L = MV.map(m => m.t); let g; if (d < 0) g = L.filter(x => x < t - (q ? .35 : 1)).at(-1); else g = L.find(x => x > t + (q ? .05 : .5)); if (g == null) return d < 0 ? salta(q ? .03 : 0, !q) : fin(); salta(q ? g + .2 : g - .45, !q); };
  const acc = { atras: () => paso(-1), adel: () => paso(1), casa: () => { par = -1; elegida = pista = null; T0 = 0; au.pause(); modo = 'inicio'; bot(); }, ver: () => { par = -1; corre(0); }, otra: () => { par = -1; corre(0); }, reto: () => espera(0), pausa: () => { if (modo === 'corre') { para(); modo = 'pausa'; bot(); } else if (modo === 'pausa') corre(T0); }, son: () => { au.muted = !au.muted; const b = $('[data-a=son]'); b.innerHTML = ic(au.muted ? 'mudo' : 'son'); b.setAttribute('aria-label', au.muted ? 'Activar sonido' : 'Silenciar'); }, pista: () => { pista = D.paradas[par].u.slice(elegida ? 2 : 0).slice(0, 2); }, x: () => { cierra(); op.cerrar(); } };
  el.addEventListener('click', e => { const b = e.target.closest('[data-a]'); if (b) acc[b.dataset.a](); });
  // jugar tocando el tablero: se busca la pieza y, si no, la casilla
  const rc = new THREE.Raycaster(), pt = new THREE.Vector2(), suelo = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);
  cv.addEventListener('click', e => { if (modo === 'corre' || modo === 'pausa') return acc.pausa(); if (modo !== 'espera') return; const b = cv.getBoundingClientRect(); pt.set((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2); rc.setFromCamera(pt, cam); const S0 = D.paradas[par], pz = q => P.find(p => p.g.visible && q && casilla(p.g.position.x, p.g.position.z) === q);
    const h = rc.intersectObjects(P.filter(p => p.g.visible).map(p => p.m))[0], pi = h && P.find(p => p.m === h.object), s = rc.ray.intersectPlane(suelo, v3), qs = s && casilla(s.x, s.z);
    if (!elegida) { const p = pi && pi.c === D.lado ? pi : pz(qs); if (p && p.c === D.lado) { elegida = p; if (pista) pista = pista === S0.u.slice(0, 2) && casilla(p.g.position.x, p.g.position.z) === pista ? S0.u.slice(2, 4) : pista; } return; }
    const de = casilla(elegida.g.position.x, elegida.g.position.z), a = [qs, pi && casilla(pi.g.position.x, pi.g.position.z)]; if (a.includes(de)) { elegida = null; return; }
    if (de === S0.u.slice(0, 2) && a.includes(S0.u.slice(2, 4))) { elegida = pista = null; corre(S0.va); return; }
    const otra = pi && pi.c === D.lado ? pi : pz(qs); if (otra && otra.c === D.lado) { elegida = otra; return; } elegida = null; mal = [qs || de, performance.now() / 1000 + .7]; fallos++; $('.ct-r span').textContent = fallos > 1 ? 'Todavía no. Mira la casilla que brilla.' : 'Esa no es. Busca un golpe más fuerte.'; if (fallos > 1) pista = S0.u.slice(0, 2); });
  // la barra se puede arrastrar; con el teclado: flechas, espacio y Escape
  const br = $('.ct-pr'); let arr = null; const aBarra = e => { const b = br.getBoundingClientRect(); salta(clamp((e.clientX - b.left) / b.width) * D.dur, false); };
  br.addEventListener('pointerdown', e => { arr = modo !== 'pausa'; br.setPointerCapture(e.pointerId); aBarra(e); }); br.addEventListener('pointermove', e => { if (arr !== null) aBarra(e); }); const suelta = () => { if (arr) corre(T0); arr = null; }; br.addEventListener('pointerup', suelta); br.addEventListener('pointercancel', suelta);
  const tecla = e => { if (e.ctrlKey || e.metaKey || e.altKey || modo === 'inicio') return; const k = e.key; if (k === 'ArrowLeft') { if (modo === 'fin') salta(D.paradas.at(-1).t, true); else paso(-1); } else if (k === 'ArrowRight' && modo !== 'fin') paso(1); else if (k === ' ' && !(e.target.closest && e.target.closest('button')) && (modo === 'corre' || modo === 'pausa')) acc.pausa(); else if (k === 'Escape') acc.casa(); else return; e.preventDefault(); }; document.addEventListener('keydown', tecla);
  const ro = new ResizeObserver(mide); ro.observe(el); const alVer = () => { if (document.hidden) { if (modo === 'corre') { para(); modo = 'pausa'; bot(); } } else pide(); }; document.addEventListener('visibilitychange', alVer);
  function cierra() { muerto = true; au.pause(); URL.revokeObjectURL(url); ro.disconnect(); document.removeEventListener('visibilitychange', alVer); document.removeEventListener('keydown', tecla); cancelAnimationFrame(raf); S.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) [].concat(o.material).forEach(m => { m.map && m.map.dispose(); m.dispose(); }); }); rt.dispose(); ec.dispose(); pm.dispose(); rd.dispose(); el.remove(); }
  mide(); dibuja(0, 0); const ver = $('[data-a=ver]'); ver.disabled = false; ver.textContent = 'Ver la lección';
  // si el equipo no alcanza, baja la definición antes que los cuadros
  let nf = 0, tf = 0; const vig = setInterval(() => { if (muerto) return clearInterval(vig); const f = ncu; if (modo === 'corre' && nf && performance.now() - tf < 1600) { const fps = (f - nf) / (performance.now() - tf) * 1000; if (fps < 28 && dpr > 1) { dpr = Math.max(1, dpr - .35); mide(); } } nf = f; tf = performance.now(); }, 1000);
  return { cierra, cuadro: (t, real = t) => { modo = t > 0 ? 'corre' : 'inicio'; $('.ct-i').classList.toggle('on', t <= 0); dibuja(t, real); }, reto: i => espera(i), estado: () => ({ modo, t: ahora(), par, dpr }), pantalla: q => { const [x, z] = XZ(q); const v = new THREE.Vector3(x, 0, z).project(cam), b = cv.getBoundingClientRect(); return [b.left + (v.x + 1) / 2 * b.width, b.top + (1 - v.y) / 2 * b.height]; } };
}
