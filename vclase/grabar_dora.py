# Graba con Dora (Kokoro-82M, voz ef_dora, modelo completo) todos los textos fijos de las videoclases
# y los deja en voz/dora/<hash>.mp3 + voz/dora/indice.json (DISENO 5.4n). Se puede cortar y retomar.
# hash = FNV-1a de 32 bits sobre las unidades UTF-16 del texto, igual que doraHash() en la app.
import json, os, subprocess, sys, time, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
OUT = "/home/claude/ajedrez/voz/dora"; os.makedirs(OUT, exist_ok=True)
def fnv(t):
    h = 0x811c9dc5
    b = t.encode("utf-16-le")
    for i in range(0, len(b), 2):
        h ^= b[i] | (b[i + 1] << 8); h = (h * 0x01000193) & 0xffffffff
    return format(h, "08x")
R = json.load(open("/home/claude/vclase/textos_voz.json"))
cnt = {}; cur = set()
for k, L in R.items():
    for t in L:
        cnt[t] = cnt.get(t, 0) + 1
        if not k.startswith("eco:"): cur.add(t)
orden = sorted(cnt, key=lambda t: (0 if t in R.get("_fijas", []) else 1, 0 if t in cur else 1, -cnt[t], len(t)))
import onnxruntime as ort
part, npart = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 1)
so = ort.SessionOptions(); so.intra_op_num_threads = 1 if npart > 1 else 0
k = Kokoro.from_session(ort.InferenceSession("/home/claude/kok/kokoro-v1.0.onnx", so), "/home/claude/kok/voices-v1.0.bin")
idx_path = OUT + "/indice.json"
hechos = {f[:-4] for f in os.listdir(OUT) if f.endswith(".mp3")}
orden = orden[part::npart]
t0 = time.time(); n = 0
for t in orden:
    h = fnv(t)
    if h in hechos: continue
    try:
        a, sr = k.create(t, voice="ef_dora", lang="es", speed=1.0)
    except Exception as e:
        print("falló:", t[:60], e, flush=True); continue
    a = np.concatenate([a, np.zeros(int(sr * 0.12), dtype=a.dtype)])
    sf.write(f"/tmp/dora{part}.wav", a, sr)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"/tmp/dora{part}.wav", "-ac", "1", "-ar", "24000", "-b:a", "32k", f"{OUT}/{h}.mp3"], check=True)
    hechos.add(h); n += 1
    if n % 25 == 0:
        print(n, "grabados,", len(hechos), "de", len(orden), "·", round(time.time() - t0), "s", flush=True)
print("listo", len(hechos), "de", len(orden), flush=True)
