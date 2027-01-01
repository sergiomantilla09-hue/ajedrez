import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { monta } from "../animadas/preguntas.js";

// Usa las funciones reales con botones, reloj y almacenamiento simulados.
const lee = nombre => readFileSync(new URL("../" + nombre, import.meta.url), "utf8");
const html = lee("index.html"), motor = lee("animadas/motor.js");
function tramo(a, b = "\n", s = html) {
  const i = s.indexOf(a), j = s.indexOf(b, i + a.length);
  assert(i >= 0 && j > i, a);
  return s.slice(i, j);
}
const botones = { cmLec: {}, cmRinde: {} }, CM = {}, s = { t: 1 }, nada = () => {};
let acepta = false, avisos = 0, esperas = 0, negadas = 0, datos = { e: { 1: { pz: 1, pn: [0] } } };
const entorno = {
  CM, CMX: [{ g: [3, 2] }], $: k => botones[k], cmPlanBind: nada, cmPon: nada, cmExLv: nada,
  cmGet: () => structuredClone(datos), cmPut: c => datos = c, exData: () => ({ pn: [] }), cmExToma: () => [1,"a"],
  preguntar: () => { avisos++; return acepta; }, cmCierra: () => CM.run = null,
  cmMeta: () => ["",1], MDN: [], setTimeout: () => esperas++,
  openCam: assert.fail, cmData: assert.fail, toast: m => { if (CM.run?.ex) { if (/^Primero termina la prueba/.test(m)) return; assert.match(m, /^La ficha se abre al terminar/); negadas++; } }
};
function aparato() {
  const local = {}, store = { get: (k,d) => local[k] ?? d, set: (k,v) => local[k] = v };
  return Function("store", ...Object.keys(entorno), [
    tramo("const CMEP=", "async function cmReto"), tramo("async function cmExJuega", "const cmQuieto="),
    tramo("function cmDueloFin", "// --"), tramo("async function cmExDeja", '$("bEst")'),
    tramo("const fiBloqueada=", "async function openEst"), tramo("const rfAbre="),
    'return {cmExJuega,cmExLimpia,cmBind,cmDueloFin,fiAbre,rfAbre}'
  ].join("\n"))(store, ...Object.values(entorno));
}
const a = aparato(), b = aparato();
await a.cmExJuega(s);
const actual = CM.run;
CM.run = null;
b.cmExLimpia(s);
assert.deepEqual(datos.e[1].pn, [0]);
CM.run = actual;
a.cmBind();
await botones.cmLec.onclick();
assert.equal(avisos, 1);
assert.equal(CM.run, actual);
await a.fiAbre("pensar");
assert.equal(negadas, 1); // no abre y lo dice
await a.rfAbre();
await Function("fiAbre","fiMias","k",tramo('if(k==="fi")return','if(k==="rep")'))(a.fiAbre,() => ["pensar"],"fi");
assert.equal(negadas, 2); // «Tus fichas» pasa por el mismo control
acepta = true;
await botones.cmLec.onclick();
assert.equal(CM.run, null);
assert.equal(datos.e[1].n, 1);
datos.e[1] = { pz: 1 };
await a.cmExJuega(s);
CM.run = null; // cierre de la app
a.cmExLimpia(s);
a.cmExLimpia(s);
assert.deepEqual(datos.e[1].pn, [0]);
for (const pa of [true,false]) {
  CM.run = { k: "du", pa, e: 0 };
  a.cmBind();
  botones.cmRinde.onclick();
  botones.cmRinde.onclick();
  a.cmDueloFin(false);
  assert.equal(CM.run.e, 1);
}
assert.equal(esperas, 2);
console.log("ok examen, salida, fichas y doble toque");

const mem = new Map();
Object.defineProperty(globalThis, "localStorage", { value: { getItem: k => mem.get(k), setItem: (k,v) => mem.set(k,v) } });
let clic, tiempo;
const el = { querySelector: () => el, classList: { add: nada, remove: nada }, addEventListener: (_,f) => clic = f };
const Q = { pasos: [], q: [10,20,30].map(t => ({ t, p:[0,1], u:"a", o:[["a"],["b"]], j:{a:["a"],b:["b",50]} })) };
const abre = () => monta({ el, D:{id:"test"}, dib:{}, quieto:t => tiempo=t, corre:nada }, Q);
const toca = u => clic({ target:{ closest: () => ({ dataset:{u} }) } });
let pq = abre();
for (const [i,u] of ["b","a","a"].entries()) { pq.pregunta(i); toca(u); pq.cierra(); }
pq = abre();
assert.deepEqual(pq.final(), { n:3, ok:2, mal:[0] });
pq.repasa();
assert.equal(tiempo,10);
pq.cierra();
const acc = Function("PQ","op","corre", tramo("const empieza =", "el.addEventListener", motor) + "return acc")(pq,{desde:23},t => tiempo=t);
acc.sigue();
assert.equal(pq.final().n,3);
acc.otra();
assert.equal(tiempo,0);
assert.equal(abre().final().n,0);
assert.equal(JSON.parse(mem.get("ajedrez-video-preguntas")).test.n,1);
console.log("ok retomar, repasar y empezar otra vuelta sin perder el nivel");
