# Preguntas dentro de la videoclase (DISENO 5.4w), sin tocar la voz: la clase se detiene justo antes de la frase que dice la jugada.
# Uso: python estudio/preguntas.py <id> -> animadas/preguntas-<id>.json   (--ver: lo que dice Stockfish de cada opción)
# Se corre después de publicar.py. Textos: preguntas/<id>.txt («= variante | jugada | paso | pregunta | n»: con n, se detiene n frases antes, si la voz ya da pistas). «?» en vez de «-» marca la tentación: el error que la gente sí comete. Stockfish mira TODAS las jugadas posibles: así la clase puede contestar a cualquiera que se toque o se escriba.
#  j = {jugada: [nombre, puntos de 100 que pierde frente a la mejor, mejor respuesta del rival, su nombre]}
import glob, json, math, os, re, subprocess, sys, chess, chess.engine
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); HONDO = 14; IGUAL = 5
ESP = str.maketrans("KQRBN", "RDTAC"); esp = lambda s: s if s[0] == "O" else s.translate(ESP)
gana = lambda v: 100 / (1 + math.exp(-0.00368208 * max(-1000, min(1000, v))))
def lee(f):
    P, Q = {}, []
    for l in open(f, encoding="utf8"):
        l = l.strip()
        if not l or l[0] == "#": continue
        if l.startswith("pasos "): k, *p = [x.strip() for x in l[6:].split("|")]; P[k] = p
        elif l[0] == "=": n, m, p, t, *x = [x.strip() for x in l[1:].split("|")]; Q.append({"x": int(x[0]) if x else 0, "n": n, "m": m, "p": p, "q": t, "o": []})
        else:
            if l[0] == "?": Q[-1]["te"] = Q[-1].get("te", []) + [l[1:].split("|")[0].strip()]
            Q[-1]["o"].append([x.strip() for x in l[1:].split("|", 1)])
    return P, Q
def aire(i, D):
    """Dónde respira la clase (DISENO 5.4w): [segundo, pausa que se agrega]. La voz va a su velocidad; la clase se detiene dentro del silencio real del audio, entre una frase y la siguiente."""
    if D.get("calma"): return [] # los silencios ya van dentro de la voz (estudio.py): el reproductor no se detiene
    import numpy as np
    f = glob.glob(os.path.join(RAIZ, "voz", "lecciones", i + "-??????????.m4a"))
    if not f: return None # el audio ya solo está en Cloudflare: se conserva lo medido antes
    a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f[0], "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True, check=True).stdout, "<i2") / 32768
    db = 20 * np.log10(np.sqrt((a[:len(a) // 80 * 80].reshape(-1, 80) ** 2).mean(1)) + 1e-6); V = D["voz"]; M = [m[0] for s in D["seg"] for m in s["mov"]]; G = [s["t"] for s in D["seg"][1:]]; R = []
    for v, w in zip(V, V[1:]):
        x = v[2].rstrip()
        if x[-1:] not in ".?!:": continue
        c = (v[1] + w[0]) / 2; k0 = int((c - .35) * 100); q = db[k0:int((c + .5) * 100)] < -28; mejor = (0, 0); n = 0 # bajo el acorde de fondo no hay voz
        for k, z in enumerate(q):
            n = n + 1 if z else 0
            if n > mejor[0]: mejor = (n, k + 1)
        d = mejor[0] / 100; p = (k0 + mejor[1]) / 100 - min(.2, d * .6)
        if d < .14 or any(p - .4 < m <= p + .05 for m in M): continue # sin silencio, o con una pieza en el aire
        quiero = 2.2 if any(abs(g - c) < 1.2 for g in G) else 1.7 if x[-1] == "?" else 1.4 if any(v[0] - .1 <= m <= w[0] + .1 for m in M) else 1.0
        if quiero - d < .25: continue
        r = [round(p, 2), round(quiero - d, 2)]
        if R and p - R[-1][0] < .6: R[-1] = max(R[-1], r, key=lambda x: x[1]) # dos frases cortas comparten el mismo silencio
        else: R.append(r)
    return R
def antes_de(i, D):
    """Las jugadas que llevan a cada variante, del guion: así el hilo de jugadas empieza siempre en la primera."""
    B, H = {}, []
    for l in open(os.path.join(AQUI, "animadas", "guiones", i + ".txt"), encoding="utf8"):
        l = l.strip()
        if l.startswith("@base "): k, m = l[6:].split(":", 1); B[k.strip()] = [] if m.strip().startswith("fen:") else m.split()
        elif l.startswith("= "): x = (l[2:].split("|") + [""])[1].strip(); H.append(B[x] if x in B else [] if x.startswith("fen:") else x.split())
    R = []; assert len(H) == len(D["seg"]), "el guion y la videoclase no tienen las mismas variantes"
    for s, m in zip(D["seg"], H):
        b = chess.Board(); L = []
        for x in m: L.append(esp(b.san(b.parse_san(x)))); b.push_san(x)
        R.append(L if b.board_fen() == chess.Board(s["fen"]).board_fen() else [])
    return R
def mira(x):
    f, u = x; b = chess.Board(f); y = 1 if b.turn else -1; e = chess.engine.SimpleEngine.popen_uci(["node", os.path.join(RAIZ, "stockfish-19-lite-single.js")], timeout=60)
    R = e.analyse(b, chess.engine.Limit(depth=HONDO), multipv=b.legal_moves.count()); e.quit(); V = {r["pv"][0]: (y * r["score"].white().score(mate_score=10000), r["pv"]) for r in R}; top = max(v for v, _ in V.values()); J = {}
    for m, (v, pv) in V.items():
        s = b.san(m); b.push(m); J[m.uci()] = [esp(s), round(gana(top) - gana(v)), pv[1].uci() if len(pv) > 1 else "", esp(b.san(pv[1])) if len(pv) > 1 else ""]; b.pop()
    return J
def lozza(x):
    """Segunda opinión: cuántos puntos de 100 pierde cada opción frente a la mejor de las cinco, según Lozza."""
    f, L = x; b = chess.Board(f); V = {}
    def vale(b): # para quien mueve
        if b.is_game_over(): return 0 if b.is_checkmate() else 50
        if b.legal_moves.count() == 1: b.push(next(iter(b.legal_moves))); v = 100 - vale(b); b.pop(); return v # Lozza no da nota si solo hay una jugada
        r = subprocess.run(["node", os.path.join(RAIZ, "lozza.js"), "ucinewgame", "position fen " + b.fen(), "go depth 13"], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60).stdout
        k, v = (re.findall(r"score (cp|mate) (-?\d+)", r) or [("cp", re.findall(r"bound (-?\d+)", r)[-1])])[-1]; v = int(v); return gana((1 if v >= 0 else -1) * (10000 - abs(v)) if k == "mate" else v)
    for u in L: b.push_uci(u); V[u] = 100 - vale(b); b.pop()
    return {u: round(max(V.values()) - v) for u, v in V.items()}
def raras(f, J, plan, tenta, opciones, Z):
    """Ninguna opción absurda (DISENO 5.4w): cerca de la segunda mejor o entre las ocho mejores; una sola «tentación» (línea con ?) puede perder más."""
    O = sorted(J, key=lambda u: J[u][1]); otra = min(J[u][1] for u in J if u != plan); M = []
    if len(tenta) > 1: M.append("una sola tentación por pregunta")
    for u in opciones:
        if u == plan: continue
        if u not in tenta and J[u][1] > otra + 15 and O.index(u) >= 8: M.append(f"{J[u][0]} es una opción rara: pierde {J[u][1]} y es la número {O.index(u) + 1} de {len(O)}")
        if u not in tenta and Z[u] > J[u][1] + 40: M.append(f"a Lozza {J[u][0]} le parece mucho peor: pierde {Z[u]}, y {J[u][1]} según Stockfish")
    if Z[plan] > 8: # los dos motores no coinciden: decide Stockfish, mirando mucho más lejos
        b = chess.Board(f); y = b.turn; e = chess.engine.SimpleEngine.popen_uci(["node", os.path.join(RAIZ, "stockfish-19-lite-single.js")], timeout=60); v = [e.analyse(b, chess.engine.Limit(depth=18), root_moves=m)["score"].pov(y).score(mate_score=10000) for m in (None, [chess.Move.from_uci(plan)])]; e.quit(); d = round(gana(v[0]) - gana(v[1]))
        if d > IGUAL: M.append(f"ni a Lozza ni a Stockfish les convence la del plan, {J[plan][0]}: pierde {Z[plan]} y {d}")
        else: print(f"  nota: Lozza prefiere otra en vez de {J[plan][0]} (-{Z[plan]}); Stockfish, a 18 de profundidad, la da por buena (-{d})")
    return M
def main(i, ver):
    P, Q = lee(os.path.join(AQUI, "preguntas", i + ".txt")); f = [x for x in glob.glob(os.path.join(RAIZ, "animadas", i + "-*.json"))]; D = json.load(open(f[0])); mal = []; S = []
    for q in Q:
        for s in [s for s in D["seg"] if s["n"] == q["n"]]:
            b = chess.Board(s["fen"]); hay = False
            for k, (t, u, *_) in enumerate(s["mov"]):
                if b.san(chess.Move.from_uci(u)).rstrip("+#") == q["m"].rstrip("+#"):
                    hay = True; break
                b.push(chess.Move.from_uci(u))
            if hay: break
        else: mal.append(f"no encuentro {q['m']} en «{q['n']}»"); continue
        ok = True
        for o in q["o"]:
            try: b.parse_san(o[0])
            except ValueError as x: mal.append(f"{q['n']}: {x}"); ok = False
        if not ok: continue
        if len({b.parse_san(o[0]) for o in q["o"]}) != 5: mal.append(f"{q['n']}: deben ser cinco opciones distintas")
        antes = s["mov"][k - 1][0] if k else s["t"]; V = D["voz"]; w = max(i for i, v in enumerate(V) if v[0] <= t) - q["x"]; c = V[w][0] - .04
        if c < antes + .01: mal.append(f"{q['n']} {q['m']}: la voz dice esta jugada en la misma frase que la anterior; hay que elegir otra")
        if ver: print(f"{q['n']} {q['m']}: … {V[w-2][2]} {V[w-1][2]} ‖ {V[w][2]} {V[w + 1][2] if w + 1 < len(V) else ''}")
        S.append({"t": round(c, 2), "u": u, "s": q["n"], "p": q["p"], "q": q["q"], "f": b.fen(), "te": [b.parse_san(a).uci() for a in q.get("te", [])], "o": [[b.parse_san(a).uci(), x] for a, x in q["o"]]})
    F = os.path.join(RAIZ, "animadas", f"preguntas-{i}.json"); viejo = json.load(open(F)) if os.path.exists(F) else {}; ya = {q["f"]: q["j"] for q in viejo.get("q", [])}; falta = [(q["f"], q["u"]) for q in S if q["f"] not in ya] # solo se mira lo nuevo
    with ThreadPoolExecutor(os.cpu_count() or 2) as p:
        ya.update(zip([f for f, _ in falta], p.map(mira, falta)))
    with ThreadPoolExecutor(os.cpu_count() or 2) as p: ZZ = list(p.map(lozza, [(q["f"], [o[0] for o in q["o"]]) for q in S]))
    for q, Z in zip(S, ZZ):
            mal += [f"{q['s']}: {m}" for m in raras(q["f"], ya[q["f"]], q["u"], q.pop("te"), [o[0] for o in q["o"]], Z)]; q["j"] = J = ya[q["f"]]; f0 = q["f"]; base = J[q["u"]][1]
            if base > IGUAL: mal.append(f"{q['s']}: la jugada del plan {J[q['u']][0]} pierde {base}")
            if ver: print(f"\n{q['t']:7.2f} {q['s']} · {f0}\n  mejores: " + ", ".join(f"{v[0]} {v[1]}" for v in sorted(J.values(), key=lambda v: v[1])[:5]))
            for u, x in q["o"]:
                if ver: print(f"  {J[u][0]:7} -{J[u][1]:3} {J[u][3]:7} L-{Z[u]:3} | {x}")
    S.sort(key=lambda q: q["t"])
    if mal: print("\n".join(mal)); sys.exit(1)
    X = antes_de(i, D); A = aire(i, D); A = viejo.get("aire", []) if A is None else A; I = os.path.join(RAIZ, "animadas", "indice.json"); N = json.load(open(I))
    for n in N:
        if n["id"] == i: n["pr"] = 1 # con esto la app la abre con preguntas; publicar.py lo quita al regrabar, hasta correr esto otra vez
    open(I, "w").write("[\n" + ",\n".join(json.dumps(n, ensure_ascii=False, separators=(",", ":")) for n in N) + "\n]\n")
    json.dump({"pasos": P, "pre": X, "aire": A, "q": S}, open(F, "w"), ensure_ascii=False, separators=(",", ":")); print(len(S), "preguntas,", len(A), "pausas para respirar,", round(sum(x[1] for x in A)), "s más")
if __name__ == "__main__": main(sys.argv[1], "--ver" in sys.argv)
