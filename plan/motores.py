# Los dos motores de la app (Stockfish y Lozza) listos para revisar preguntas desde Python. Lo usa plan/examen.py (DISENO.md 5.4p y 5.4w).
import math, os, subprocess, chess
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# de centésimas de peón a puntos de 100 (probabilidad de ganar), la misma cuenta que usa la app
gana = lambda cp: 100 / (1 + math.exp(-0.00368208 * max(-1500, min(1500, cp))))
class Motor:  # archivo: uno de los dos de la app o, para buscar más rápido, la ruta de un Stockfish instalado
    def __init__(s, archivo):
        s.p = subprocess.Popen([archivo] if archivo[0] == "/" else ["node", os.path.join(RAIZ, archivo)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1); s.di("uci"); s.di("ucinewgame"); s.di("isready"); s.hasta("readyok")
    def di(s, x): s.p.stdin.write(x + "\n")
    def hasta(s, t):
        L = []
        while True:
            l = s.p.stdout.readline()
            if not l: raise RuntimeError("el motor se cerró")
            L.append(l.strip())
            if L[-1].startswith(t): return L
    def mira(s, b, hondo, multi=60, seg=12, solo=()):
        """[(jugada uci, centésimas para el que mueve, línea)] de mejor a peor, todas las jugadas que alcance (o solo las que se piden)"""
        n = min(multi, len(solo) or b.legal_moves.count()); s.di("ucinewgame"); s.di(f"setoption name MultiPV value {n}"); s.di("position fen " + b.fen()); s.di(f"go depth {hondo} movetime {int(seg * 1000)}" + (" searchmoves " + " ".join(solo) if solo else "")); R = {}
        for l in s.hasta("bestmove"):
            x = l.split()
            if "pv" not in x or "score" not in x or "upperbound" in x or "lowerbound" in x: continue
            i = x.index("score"); v = int(x[i + 2]); cp = v if x[i + 1] == "cp" else (10000 - abs(v)) * (1 if v > 0 else -1); R[x[x.index("pv") + 1]] = (cp, x[x.index("pv") + 1:], int(x[x.index("depth") + 1]))
        return sorted(((u, c, pv) for u, (c, pv, _) in R.items()), key=lambda r: -r[1])
    def fin(s): s.p.kill()
STOCKFISH = "stockfish-19-lite-single.js"; LOZZA = "lozza.js"
