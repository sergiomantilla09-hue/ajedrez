// Voz natural para la app de ajedrez: Piper (red neuronal abierta, proyecto rhasspy/piper)
// corriendo dentro del navegador con onnxruntime-web. El modelo se descarga una sola vez y queda guardado.
import * as ort from "onnxruntime-web/wasm";
import { createPiperPhonemize } from "./node_modules/@diffusionstudio/vits-web/dist/piper-DeOu3H9E.js";

const HF = "https://huggingface.co/diffusionstudio/piper-voices/resolve/main";
const HFO = "https://huggingface.co/rhasspy/piper-voices/resolve/main"; // repositorio oficial de Piper
const ORT = "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.18.0/dist/";
const PH = "https://cdn.jsdelivr.net/npm/@diffusionstudio/piper-wasm@1.0.0/build/piper_phonemize";
const VOICES = {
  "es_MX-claude-high": "es/es_MX/claude/high/es_MX-claude-high.onnx",
  "es_MX-ald-medium": "es/es_MX/ald/medium/es_MX-ald-medium.onnx",
  "es_ES-davefx-medium": "es/es_ES/davefx/medium/es_ES-davefx-medium.onnx",
  "es_ES-sharvard-medium": "es/es_ES/sharvard/medium/es_ES-sharvard-medium.onnx",
  "es_ES-mls_9972-low": "es/es_ES/mls_9972/low/es_ES-mls_9972-low.onnx",
  "es_AR-daniela-high": HFO + "/es/es_AR/daniela/high/es_AR-daniela-high.onnx"
};
const url = id => { const p = VOICES[id]; if (!p) throw new Error("Voz desconocida: " + id); return p.startsWith("http") ? p : `${HF}/${p}`; };
const CACHE = "voz-piper";

ort.env.wasm.numThreads = 1; // GitHub Pages no permite hilos compartidos
ort.env.wasm.wasmPaths = ORT;
ort.env.wasm.proxy = false;

// Descarga con paciencia pero sin quedarse colgada: si la red deja de mandar datos 25 s,
// se corta y se reintenta (hasta 4 veces). Solo se guarda si llegó completa.
async function fetchAll(u, onProg) {
  let last;
  for (let intento = 0; intento < 4; intento++) {
    const ctl = new AbortController(); let quieto = setTimeout(() => ctl.abort(), 25000);
    try {
      const res = await fetch(u, { signal: ctl.signal });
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

// los motores (onnxruntime y el fonetizador) también se guardan en el teléfono:
// así no se vuelven a bajar cada vez que se abre la app (eran ~25 MB por vez)
const urlDe = async (u, type, onProg) => URL.createObjectURL(new Blob([await getBuf(u, onProg)], { type }));
let ortListo = null;
const ortPrep = () => ortListo || (ortListo = urlDe(ORT + "ort-wasm-simd.wasm", "application/wasm")
  .then(simd => { ort.env.wasm.wasmPaths = { "ort-wasm-simd.wasm": simd, "ort-wasm.wasm": ORT + "ort-wasm.wasm" }; })
  .catch(e => { ortListo = null; throw e; }));
let cur = null; // {id, cfg, sess}
async function load(id, onProg) {
  if (cur && cur.id === id) return cur;
  const u = url(id);
  const cfg = JSON.parse(new TextDecoder().decode(await getBuf(`${u}.json`)));
  const model = await getBuf(u, onProg);
  if (cur) { try { await cur.sess.release(); } catch (e) {} cur = null; } // libera la voz anterior: el iPhone tiene poca memoria
  await ortPrep();
  const sess = await ort.InferenceSession.create(model, { executionProviders: ["wasm"] });
  cur = { id, cfg, sess };
  return cur;
}

// el fonetizador (espeak) se carga una sola vez y se reutiliza para todas las frases
let phMod = null, phOut = null;
function phLoad() {
  return phMod || (phMod = Promise.all([urlDe(PH + ".wasm", "application/wasm"), urlDe(PH + ".data", "application/octet-stream")])
    .then(([w, d]) => createPiperPhonemize({
      print: l => { if (phOut) phOut.push(l); },
      printErr: () => {},
      locateFile: f => f.endsWith(".wasm") ? w : f.endsWith(".data") ? d : f
    })).catch(e => { phMod = null; throw e; }));
}
async function phonemesMany(texts, voice) {
  const m = await phLoad();
  phOut = [];
  m.callMain(["-l", voice, "--input", JSON.stringify(texts.map(text => ({ text }))), "--espeak_data", "/espeak-ng-data"]);
  const out = phOut; phOut = null;
  if (out.length < texts.length) throw new Error("fonetización incompleta");
  return out.map(l => JSON.parse(l).phoneme_ids);
}
async function phonemes(text, voice) { return (await phonemesMany([text], voice))[0]; }

function wav(f, rate) {
  const n = f.length, b = new DataView(new ArrayBuffer(44 + n * 2));
  const s = (o, t) => { for (let i = 0; i < t.length; i++) b.setUint8(o + i, t.charCodeAt(i)); };
  s(0, "RIFF"); b.setUint32(4, 36 + n * 2, true); s(8, "WAVE"); s(12, "fmt "); b.setUint32(16, 16, true); b.setUint16(20, 1, true); b.setUint16(22, 1, true);
  b.setUint32(24, rate, true); b.setUint32(28, rate * 2, true); b.setUint16(32, 2, true); b.setUint16(34, 16, true); s(36, "data"); b.setUint32(40, n * 2, true);
  for (let i = 0, o = 44; i < n; i++, o += 2) { const v = Math.max(-1, Math.min(1, f[i])); b.setInt16(o, v * 32767, true); }
  return new Blob([b.buffer], { type: "audio/wav" });
}

// Devuelve un Blob WAV con la frase dicha por la voz elegida.
let chain = Promise.resolve();
function say(text, id = "es_MX-claude-high", onProg) {
  const r = chain.then(() => say1(text, id, onProg));
  chain = r.catch(() => {});
  return r;
}
// Divide en frases y las une con silencios cortos: suena menos plano que leerlo todo de un tirón.
function pieces(text) {
  return text.replace(/\s+/g, " ").replace(/([.:;!?])\s+/g, "$1\n").split("\n").map(t => t.trim()).filter(Boolean);
}
async function synth(v, text, pre) {
  const cfg = v.cfg, ids = pre || await phonemes(text, cfg.espeak.voice);
  const inp = {
    input: new ort.Tensor("int64", BigInt64Array.from(ids.map(BigInt)), [1, ids.length]),
    input_lengths: new ort.Tensor("int64", BigInt64Array.from([BigInt(ids.length)]), [1]),
    scales: new ort.Tensor("float32", Float32Array.from([0.72, cfg.inference.length_scale * 1.06, 0.9]), [3])
  };
  if (Object.keys(cfg.speaker_id_map || {}).length) inp.sid = new ort.Tensor("int64", BigInt64Array.from([BigInt(v.sid || 0)]), [1]);
  return (await v.sess.run(inp)).output.data;
}
async function say1(text, id, onProg) {
  const [vid, sid] = id.split("#"), v = await load(vid, onProg); v.sid = +sid || 0;
  const rate = v.cfg.audio.sample_rate, parts = [];
  const ps = pieces(text), ids = await phonemesMany(ps, v.cfg.espeak.voice);
  for (let j = 0; j < ps.length; j++) { parts.push(await synth(v, ps[j], ids[j])); if (j < ps.length - 1) parts.push(new Float32Array(Math.round(rate * (/:$/.test(ps[j]) ? .22 : .34)))); }
  const n = parts.reduce((a, p) => a + p.length, 0), all = new Float32Array(n);
  let o = 0; for (const p of parts) { all.set(p, o); o += p.length; }
  return wav(all, rate);
}

async function ready(id = "es_MX-claude-high") {
  id = id.split("#")[0];
  const c = await caches.open(CACHE);
  return !!(await c.match(url(id))) && !!(await c.match(url(id) + ".json"));
}
// solo descarga y guarda (sin cargarla en memoria): para el botón "Descargar"
async function download(id, onProg) {
  id = id.split("#")[0];
  await Promise.all([getBuf(url(id) + ".json"), getBuf(ORT + "ort-wasm-simd.wasm"), getBuf(PH + ".wasm"), getBuf(PH + ".data")]);
  await getBuf(url(id), onProg); return true;
}
async function forget(id) { id = id.split("#")[0]; const c = await caches.open(CACHE); await c.delete(url(id)); await c.delete(url(id) + ".json"); if (cur && cur.id === id) { try { await cur.sess.release(); } catch (e) {} cur = null; } return true; }

async function warm(id = "es_MX-claude-high") { await load(id.split("#")[0]); await phLoad(); }

// --- proceso aparte: la app nunca se traba mientras se genera la voz ---
self.onmessage = async e => {
  const { id, op, text, voice } = e.data;
  const prog = (got, tot) => self.postMessage({ id, prog: [got, tot] });
  try {
    if (op === "say") { const b = await say(text, voice, prog); const buf = await b.arrayBuffer(); self.postMessage({ id, ok: buf }, [buf]); }
    else if (op === "ready") self.postMessage({ id, ok: await ready(voice) });
    else if (op === "warm") { await warm(voice); self.postMessage({ id, ok: true }); }
    else if (op === "download") self.postMessage({ id, ok: await download(voice, prog) });
    else if (op === "forget") self.postMessage({ id, ok: await forget(voice) });
  } catch (err) { self.postMessage({ id, err: String(err && err.message || err) }); }
};
