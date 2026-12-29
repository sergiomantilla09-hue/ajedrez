# Comprueba con Stockfish cada jugada de lecciones.py y escribe ../estudios.json (DISENO 5.4o).
# Uso: python3 estudio/construir.py [profundidad] [id ...]   · necesita: pip install chess, y node para el Stockfish de la app
# Falla si: una jugada es ilegal, una jugada TUYA pierde más de lo permitido, el "error" del rival no lo es, o el final no te favorece.
import json, os, sys, chess, chess.engine
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path.insert(0, AQUI)
from lecciones import LECCIONES
D = int(sys.argv[1]) if len(sys.argv) > 1 else 18
if len(sys.argv) > 2: LECCIONES = [L for L in LECCIONES if L["id"] in sys.argv[2:]]  # solo esas; las demás quedan como estaban
def motor(fens):
    e = chess.engine.SimpleEngine.popen_uci(["node", os.path.join(RAIZ, "stockfish-19-lite-single.js")], timeout=60); r = {}
    for f in fens:
        b = chess.Board(f)
        if b.is_checkmate(): r[f] = (-10000 if b.turn else 10000, None, []); continue
        x = e.analyse(b, chess.engine.Limit(depth=D), multipv=4); v = [(y["score"].white().score(mate_score=10000), y["pv"][0].uci()) for y in x]; r[f] = (*v[0], v)
    e.quit(); return r
def camino(sans, b=None):
    b = b or chess.Board(); out = []
    for s in sans.split():
        m = b.parse_san(s); f0 = b.fen(); b.push(m); out.append((m.uci(), f0, b.fen(), s))
    return out, b
fens = set()
for L in LECCIONES:
    for l in L["l"]:
        for u, a, z, s in camino(L["tr"] + " " + l["m"])[0]: fens |= {a, z}
fens = sorted(fens); N = os.cpu_count() or 2
EV = {}
with ThreadPoolExecutor(N) as p:
    for r in p.map(motor, [fens[i::N] for i in range(N)]): EV.update(r)
tope = lambda v: max(-900, min(900, v)); mal = []; sal = []
for L in LECCIONES:
    nt = len(L["tr"].split()); yo = L["c"] == "w"; TR, bt = camino(L["tr"])
    def nota(k, u, a, z, nombre):
        w = chess.Board(a).turn; loss = (1 if w else -1) * (tope(EV[a][0]) - tope(EV[z][0])) if EV[a][1] != u else 0
        if w == yo and loss > (200 if k in L.get("apuesta", ()) else 90): mal.append(f"{nombre}: tu jugada {k} ({u}) pierde {loss}; mejor {EV[a][1]}")
        return loss
    o = {k: L[k] for k in ("id", "t", "s", "c", "nivel", "gancho", "porque", "clave", "pista")}
    o["tr"] = " ".join(x[0] for x in TR); o["ti"] = {str(k): v for k, v in L["ti"].items()}; o["ev0"] = [EV[x[2]][0] for x in TR]
    if L.get("video"): o["video"] = 1
    o["no"] = {}
    for k, d in L["no"].items():
        b = chess.Board(TR[k][1]); o["no"][str(k)] = {b.parse_san(s).uci(): t for s, t in d.items()}
    if "error" in L:
        E = L["error"]; b = chess.Board(TR[E["at"]][1]); o["error"] = {"at": E["at"], "m": " ".join(x[0] for x in camino(E["m"], b)[0]), "i": E["i"], "t0": E["t0"], "fin": E["fin"]}
    o["l"] = []
    for l in L["l"]:
        n = f'{L["id"]}/{l["n"]}'; C, fin = camino(L["tr"] + " " + l["m"]); an = []; ev = []
        for k, (u, a, z, s) in enumerate(C):
            loss = nota(k, u, a, z, n)
            if k < nt: continue
            an.append("M" if loss <= 10 else "G" if loss <= 40 else "I" if loss <= 100 else "E" if loss <= 200 else "X"); ev.append(max(-999, min(999, EV[z][0])))
            if l["x"] == k - nt and loss < 100: mal.append(f"{n}: el error del rival ({u}) solo pierde {loss}")
        f = EV[C[-1][2]][0] * (1 if yo else -1)
        if f < (200 if l["x"] is not None else -60): mal.append(f"{n}: el final queda en {f}")
        if chess.Board(C[l["q"] + nt][1]).turn != yo: mal.append(f"{n}: la pregunta no es jugada tuya")
        if chess.Board(C[-1][1]).turn != yo: mal.append(f"{n}: la línea no termina con jugada tuya")
        if s.endswith("#") != fin.is_checkmate(): mal.append(f"{n}: mate mal anotado")
        o["l"].append({"n": l["n"], "p": l["p"], "m": " ".join(x[0] for x in C[nt:]), "i": {str(k): v for k, v in l["i"].items()}, "q": l["q"], "x": l["x"], "fin": l["fin"], "an": an, "ev": ev})
        if L.get("video"):  # otras jugadas tuyas casi igual de buenas: se avisa que también valen
            tb = {}
            for k, (u, a, z, s2) in enumerate(C):
                if chess.Board(a).turn == yo and (t2 := [w for v, w in EV[a][2] if w != u and abs(v) < 9000 and (1 if yo else -1) * (v - EV[z][0]) > -25]): tb[str(k)] = t2
            o["l"][-1]["tb"] = tb
        print(f'{n}: final {f:+d} {"mate" if fin.is_checkmate() else ""} · {"".join(an)}')
    sal.append(o)
print("\n".join(mal) or "todo comprobado")
if mal: sys.exit(1)
F = os.path.join(RAIZ, "estudios.json")
if len(sys.argv) > 2: ya = json.load(open(F)); N = {x["id"]: x for x in sal}; sal = [N.pop(x["id"], x) for x in ya] + list(N.values())
json.dump(sal, open(os.path.join(RAIZ, "estudios.json"), "w"), ensure_ascii=False, separators=(",", ":"))
