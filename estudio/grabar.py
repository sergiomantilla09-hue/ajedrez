# Graba con Dora (el modelo que ya trae la app, voz/kokoro) los textos de estudio/textos.py que falten en voz/dora y actualiza el índice (DISENO 5.4n y 5.4o).
# Uso: python3 estudio/grabar.py textos.json [procesos]   · necesita kokoro-onnx, soundfile y ffmpeg
import json, os, subprocess, sys, tempfile, numpy as np
from concurrent.futures import ProcessPoolExecutor
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = RAIZ + "/voz/dora"; MOD = RAIZ + "/voz/kokoro"
def fnv(t):  # igual que doraHash() en la app
    h, b = 0x811c9dc5, t.encode("utf-16-le")
    for i in range(0, len(b), 2): h = ((h ^ (b[i] | b[i + 1] << 8)) * 0x01000193) & 0xffffffff
    return format(h, "08x")
def graba(tt):
    import onnxruntime as ort, soundfile as sf
    from kokoro_onnx import Kokoro
    so = ort.SessionOptions(); so.intra_op_num_threads = 1; voz = np.fromfile(MOD + "/ef_dora.bin", dtype=np.float32).reshape(510, 1, 256)
    with tempfile.TemporaryDirectory() as d:
        np.savez(d + "/v.npz", ef_dora=voz); k = Kokoro.from_session(ort.InferenceSession(MOD + "/kokoro-int8.onnx", so), d + "/v.npz")
        for t in tt:
            a, sr = k.create(t, voice="ef_dora", lang="es", speed=1.0); a = np.concatenate([a, np.zeros(int(sr * .12), dtype=a.dtype)]); sf.write(d + "/a.wav", a, sr)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", d + "/a.wav", "-ac", "1", "-ar", "24000", "-b:a", "32k", d + "/a.mp3"], check=True); os.replace(d + "/a.mp3", f"{OUT}/{fnv(t)}.mp3") if os.stat(d).st_dev == os.stat(OUT).st_dev else subprocess.run(["cp", d + "/a.mp3", f"{OUT}/{fnv(t)}.mp3"], check=True)
    return len(tt)
if __name__ == "__main__":
    ya = set(json.load(open(OUT + "/indice.json"))); T = json.load(open(sys.argv[1])); n = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    F = [t for t in T if fnv(t) not in ya and not os.path.exists(f"{OUT}/{fnv(t)}.mp3")]; print("faltan", len(F), "de", len(T), flush=True)
    with ProcessPoolExecutor(n) as ex: print("grabados", sum(ex.map(graba, [F[i::n] for i in range(n) if F[i::n]])))
    ix = sorted(ya | {fnv(t) for t in T if os.path.exists(f"{OUT}/{fnv(t)}.mp3")}); json.dump(ix, open(OUT + "/indice.json", "w")); print("índice", len(ix))
