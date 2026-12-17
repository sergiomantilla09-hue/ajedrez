// Voz natural para la app de ajedrez: Piper (red neuronal abierta, proyecto rhasspy/piper)
// corriendo dentro del navegador con onnxruntime-web. El modelo se descarga una sola vez y queda guardado.
import * as ort from "onnxruntime-web/wasm";
import { createPiperPhonemize } from "./node_modules/@diffusionstudio/vits-web/dist/piper-DeOu3H9E.js";

const HF = "https://huggingface.co/diffusionstudio/piper-voices/resolve/main";
const ORT = "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.18.0/dist/";
const PH = "https://cdn.jsdelivr.net/npm/@diffusionstudio/piper-wasm@1.0.0/build/piper_phonemize";
const VOICES = {
  "es_MX-claude-high": "es/es_MX/claude/high/es_MX-claude-high.onnx",
  "es_MX-ald-medium": "es/es_MX/ald/medium/es_MX-ald-medium.onnx",
  "es_ES-davefx-medium": "es/es_ES/davefx/medium/es_ES-davefx-medium.onnx",
  "es_ES-sharvard-medium": "es/es_ES/sharvard/medium/es_ES-sharvard-medium.onnx"
};
const CACHE = "voz-piper";

ort.env.wasm.numThreads = 1; // GitHub Pages no permite hilos compartidos
ort.env.wasm.wasmPaths = ORT;

async function getBuf(url, onProg) {
  const c = await caches.open(CACHE);
  const hit = await c.match(url);
  if (hit) return hit.arrayBuffer();
  const res = await fetch(url);
  if (!res.ok) throw new Error("No se pudo descargar la voz (" + res.status + ")");
  const total = +res.headers.get("content-length") || 0, rd = res.body.getReader(), parts = [];
  let got = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); got += value.length; onProg && onProg(got, total); }
  const blob = new Blob(parts);
  try { await c.put(url, new Response(blob)); } catch (e) {}
  return blob.arrayBuffer();
}

let cur = null; // {id, cfg, sess}
async function load(id, onProg) {
  if (cur && cur.id === id) return cur;
  const p = VOICES[id];
  const cfg = JSON.parse(new TextDecoder().decode(await getBuf(`${HF}/${p}.json`)));
  const model = await getBuf(`${HF}/${p}`, onProg);
  const sess = await ort.InferenceSession.create(model, { executionProviders: ["wasm"] });
  cur = { id, cfg, sess };
  return cur;
}

async function phonemes(text, voice) {
  return new Promise(async (ok, bad) => {
    try {
      const m = await createPiperPhonemize({
        print: l => { try { ok(JSON.parse(l).phoneme_ids); } catch (e) { bad(e); } },
        printErr: l => bad(new Error(l)),
        locateFile: f => f.endsWith(".wasm") ? PH + ".wasm" : f.endsWith(".data") ? PH + ".data" : f
      });
      m.callMain(["-l", voice, "--input", JSON.stringify([{ text }]), "--espeak_data", "/espeak-ng-data"]);
    } catch (e) { bad(e); }
  });
}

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
async function say1(text, id, onProg) {
  const v = await load(id, onProg), cfg = v.cfg;
  const ids = await phonemes(text.trim(), cfg.espeak.voice);
  const inp = {
    input: new ort.Tensor("int64", BigInt64Array.from(ids.map(BigInt)), [1, ids.length]),
    input_lengths: new ort.Tensor("int64", BigInt64Array.from([BigInt(ids.length)]), [1]),
    scales: new ort.Tensor("float32", Float32Array.from([cfg.inference.noise_scale, cfg.inference.length_scale, cfg.inference.noise_w]), [3])
  };
  if (Object.keys(cfg.speaker_id_map || {}).length) inp.sid = new ort.Tensor("int64", BigInt64Array.from([0n]), [1]);
  const out = await v.sess.run(inp);
  return wav(out.output.data, cfg.audio.sample_rate);
}

async function ready(id = "es_MX-claude-high") {
  const c = await caches.open(CACHE);
  return !!(await c.match(`${HF}/${VOICES[id]}`));
}

window.Voz = { say, load, ready, VOICES };
