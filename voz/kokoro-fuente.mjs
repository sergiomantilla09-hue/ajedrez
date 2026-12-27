// Voz natural "Dora" para la app de ajedrez: Kokoro-82M (modelo abierto, licencia Apache 2.0),
// corriendo dentro del navegador con onnxruntime-web. Todo se sirve desde esta misma página
// (voz/kokoro/), se descarga una sola vez y queda guardado en el teléfono. Funciona sin internet.
// Se compila con:  npx esbuild kokoro-fuente.mjs --bundle --format=esm --outfile=kokoro-worker.js
import * as ort from "onnxruntime-web/wasm";
import { createPiperPhonemize } from "./node_modules/@diffusionstudio/vits-web/dist/piper-DeOu3H9E.js";

const BASE = new URL("kokoro/", self.location.href).href;
const FILES = { model: BASE + "kokoro-int8.onnx", vocab: BASE + "vocab.json", wasm: BASE + "ort-wasm-simd-threaded.wasm", phw: BASE + "piper_phonemize.wasm", phd: BASE + "piper_phonemize.data" };
const VOICES = { "kokoro-dora": BASE + "ef_dora.bin" };
const CACHE = "voz-kokoro-v1";
const RATE = 24000;

ort.env.wasm.numThreads = 1; // GitHub Pages no permite hilos compartidos
ort.env.wasm.proxy = false;
ort.env.wasm.wasmPaths = BASE;

async function fetchAll(u, onProg) {
  let last;
  for (let intento = 0; intento < 4; intento++) {
    const ctl = new AbortController(); let quieto = setTimeout(() => ctl.abort(), 25000);
    try {
      const res = await fetch(u, { signal: ctl.signal, cache: "no-store" });
      if (!res.ok) throw new Error("No se pudo descargar la voz (" + res.status + ")");
      const total = +res.headers.get("content-length") || 0, rd = res.body.getReader(), parts = [];
      let got = 0;
      for (;;) {
        const { done, value } = await rd.read(); if (done) break;
        clearTimeout(quieto); quieto = setTimeout(() => ctl.abort(), 25000);
        parts.push(value); got += value.length; onProg && onProg(got, total);
      }
      clearTimeout(quieto);
      if (total && got < total) throw new Error("La descarga quedó incompleta");
      return new Blob(parts);
    } catch (e) { clearTimeout(quieto); last = e; await new Promise(r => setTimeout(r, 1500 * (intento + 1))); }
  }
  throw last || new Error("No se pudo descargar la voz");
}
async function getBuf(u, onProg) {
  const c = await caches.open(CACHE);
  const hit = await c.match(u);
  if (hit) return hit.arrayBuffer();
  const blob = await fetchAll(u, onProg);
  try { await c.put(u, new Response(blob)); } catch (e) {}
  return blob.arrayBuffer();
}

let eng = null; // {sess, vocab, voices:{}}
async function load(onProg) {
  if (eng) return eng;
  const vocab = JSON.parse(new TextDecoder().decode(await getBuf(FILES.vocab)));
  const wasm = await getBuf(FILES.wasm);
  ort.env.wasm.wasmBinary = wasm;
  const model = await getBuf(FILES.model, onProg);
  const sess = await ort.InferenceSession.create(model, { executionProviders: ["wasm"], graphOptimizationLevel: "all" });
  eng = { sess, vocab, voices: {} };
  return eng;
}
async function voice(id) {
  const e = await load();
  if (!e.voices[id]) { const u = VOICES[id]; if (!u) throw new Error("Voz desconocida: " + id); e.voices[id] = new Float32Array(await getBuf(u)); }
  return e.voices[id];
}

// texto → fonemas IPA con espeak-ng en español (el mismo fonetizador de las voces Piper, servido desde aquí)
let phMod = null, phOut = null;
const urlDe = async (u, type) => URL.createObjectURL(new Blob([await getBuf(u)], { type }));
function phLoad() {
  return phMod || (phMod = Promise.all([urlDe(FILES.phw, "application/wasm"), urlDe(FILES.phd, "application/octet-stream")])
    .then(([w, d]) => createPiperPhonemize({
      print: l => { if (phOut) phOut.push(l); }, printErr: () => {},
      locateFile: f => f.endsWith(".wasm") ? w : f.endsWith(".data") ? d : f
    })).catch(e => { phMod = null; throw e; }));
}
const flat = x => Array.isArray(x) ? x.map(flat).join(Array.isArray(x[0]) ? " " : "") : String(x);
async function fonemas(t) {
  const m = await phLoad(); phOut = [];
  m.callMain(["-l", "es", "--input", JSON.stringify([{ text: t }]), "--espeak_data", "/espeak-ng-data"]);
  const out = phOut; phOut = null;
  if (!out.length) throw new Error("fonetización vacía");
  const j = JSON.parse(out[0]);
  return flat(j.phonemes || []).replace(/\s+/g, " ").trim();
}
self.__fon = fonemas;

function wav(f, rate) {
  const n = f.length, b = new DataView(new ArrayBuffer(44 + n * 2));
  const s = (o, t) => { for (let i = 0; i < t.length; i++) b.setUint8(o + i, t.charCodeAt(i)); };
  s(0, "RIFF"); b.setUint32(4, 36 + n * 2, true); s(8, "WAVE"); s(12, "fmt "); b.setUint32(16, 16, true); b.setUint16(20, 1, true); b.setUint16(22, 1, true);
  b.setUint32(24, rate, true); b.setUint32(28, rate * 2, true); b.setUint16(32, 2, true); b.setUint16(34, 16, true); s(36, "data"); b.setUint32(40, n * 2, true);
  for (let i = 0, o = 44; i < n; i++, o += 2) { const v = Math.max(-1, Math.min(1, f[i])); b.setInt16(o, v * 32767, true); }
  return new Blob([b.buffer], { type: "audio/wav" });
}

function pieces(text) {
  return text.replace(/\s+/g, " ").replace(/([.:;!?])\s+/g, "$1\n").split("\n").map(t => t.trim()).filter(Boolean);
}
async function synth(text, id) {
  const e = await load(), V = await voice(id);
  const ph = await fonemas(text);
  const toks = [...ph].map(c => e.vocab[c]).filter(x => x != null).slice(0, 500);
  if (!toks.length) return new Float32Array(0);
  const row = Math.min(toks.length, 510) - 1, style = V.slice(row * 256, row * 256 + 256);
  const out = await e.sess.run({
    tokens: new ort.Tensor("int64", BigInt64Array.from([0, ...toks, 0].map(BigInt)), [1, toks.length + 2]),
    style: new ort.Tensor("float32", style, [1, 256]),
    speed: new ort.Tensor("float32", Float32Array.from([1]), [1])
  });
  return out[e.sess.outputNames[0]].data;
}
let chain = Promise.resolve();
function say(text, id, onProg) { const r = chain.then(() => say1(text, id, onProg)); chain = r.catch(() => {}); return r; }
async function say1(text, id = "kokoro-dora", onProg) {
  await load(onProg);
  const ps = pieces(text), parts = [];
  for (let j = 0; j < ps.length; j++) { parts.push(await synth(ps[j], id)); if (j < ps.length - 1) parts.push(new Float32Array(Math.round(RATE * (/:$/.test(ps[j]) ? .18 : .28)))); }
  const n = parts.reduce((a, p) => a + p.length, 0), all = new Float32Array(n);
  let o = 0; for (const p of parts) { all.set(p, o); o += p.length; }
  return wav(all, RATE);
}
async function ready(id = "kokoro-dora") { const c = await caches.open(CACHE); return !!(await c.match(FILES.model)) && !!(await c.match(VOICES[id] || "")); }
async function download(id = "kokoro-dora", onProg) { await Promise.all([getBuf(FILES.vocab), getBuf(FILES.wasm), getBuf(FILES.phw), getBuf(FILES.phd), getBuf(VOICES[id])]); await getBuf(FILES.model, onProg); return true; }
async function forget() { await caches.delete(CACHE); if (eng) { try { await eng.sess.release(); } catch (e) {} eng = null; } return true; }
async function warm(id = "kokoro-dora") { await voice(id); await synth("Hola.", id); }

self.onmessage = async e => {
  const { id, op, text, voice: v } = e.data;
  const prog = (got, tot) => self.postMessage({ id, prog: [got, tot] });
  try {
    if (op === "say") { const b = await say(text, v, prog); const buf = await b.arrayBuffer(); self.postMessage({ id, ok: buf }, [buf]); }
    else if (op === "ready") self.postMessage({ id, ok: await ready(v) });
    else if (op === "warm") { await warm(v); self.postMessage({ id, ok: true }); }
    else if (op === "download") self.postMessage({ id, ok: await download(v, prog) });
    else if (op === "fon") self.postMessage({ id, ok: await fonemas(text) });
    else if (op === "forget") self.postMessage({ id, ok: await forget(v) });
  } catch (err) { self.postMessage({ id, err: String(err && err.message || err) }); }
};
