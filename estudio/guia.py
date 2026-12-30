# Dos cosas para jugar cada lección en el tablero (DISENO 5.4p), escritas en estudios.json:
#  g  = qué busca el plan en cada jugada tuya, sin nombrar la jugada. Sale siempre en el reto y NO cuenta como pista. Textos: guias/<id>.txt ("jugadas > la del plan | texto").
#  tb = otras jugadas buenas según Stockfish: las que quitan 5 puntos de 100 o menos a tus posibilidades de ganar. NO cuentan como error.
# construir.py lo llama solo. Para rehacer solo esto: python estudio/guia.py [id ...]
import json, math, os, re, sys, chess, chess.engine
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); HONDO = 14
PIEZA = {"K": "rey", "Q": "dama", "R": "torre", "B": "alfil", "N": "caballo"}
gana = lambda v: 100 / (1 + math.exp(-0.00368208 * max(-1000, min(1000, v))))
def guia(i):
    f = os.path.join(AQUI, "guias", i + ".txt")
    return dict([x.strip() for x in l.split("|", 1)] for l in open(f, encoding="utf8") if l.strip()) if os.path.exists(f) else {}
def busca(T):
    e = chess.engine.SimpleEngine.popen_uci(["node", os.path.join(RAIZ, "stockfish-19-lite-single.js")], timeout=60); r = {}
    for f, u in T:
        b = chess.Board(f); y = 1 if b.turn else -1; q = lambda x: y * x["score"].white().score(mate_score=10000); V = {x["pv"][0].uci(): q(x) for x in e.analyse(b, chess.engine.Limit(depth=HONDO), multipv=min(14, b.legal_moves.count()))}
        if u not in V: V[u] = q(e.analyse(b, chess.engine.Limit(depth=HONDO), root_moves=[chess.Move.from_uci(u)]))
        r[f, u] = [m for m, v in V.items() if m != u and gana(v) >= gana(V[u]) - 5]
    e.quit(); return r
def mias(L, l):
    b = chess.Board(); H = []
    for k, u in enumerate((L["tr"] + " " + l["m"]).split()):
        m = chess.Move.from_uci(u); s = b.san(m)
        if b.turn == (L["c"] == "w"): yield k, b.fen(), u, (" ".join(H) + " > " + s).strip(), s
        H.append(s); b.push(m)
def pon(LL):
    """Agrega g y tb a cada camino; devuelve lo que está mal."""
    T = sorted({(f, u) for L in LL for l in L["l"] for _, f, u, _, _ in mias(L, l)}); N = os.cpu_count() or 2; TB = {}; mal = []
    with ThreadPoolExecutor(N) as p:
        for r in p.map(busca, [T[i::N] for i in range(N)]): TB.update(r)
    for L in LL:
        G = guia(L["id"])
        for l in L["l"]:
            l["g"] = {}; l["tb"] = {}
            for k, f, u, c, s in mias(L, l):
                if TB[f, u]: l["tb"][str(k)] = TB[f, u]
                q = G.get(c)
                if not q: mal.append(f'{L["id"]}/{l["n"]}: falta la guía de «{c}»'); continue
                if re.search(r"\b[a-h][1-8]\b", q) or s[0] in PIEZA and re.search(r"\b(con|mueve|lleva|juega|saca|entre|acerca a) (tu |el |la )?" + PIEZA[s[0]], q, re.I): mal.append(f'{L["id"]}: la guía «{q}» regala la jugada {s}')
                l["g"][str(k)] = q
    return mal
if __name__ == "__main__":
    F = os.path.join(RAIZ, "estudios.json"); D = json.load(open(F)); mal = pon([L for L in D if not sys.argv[1:] or L["id"] in sys.argv[1:]]); print("\n".join(sorted(set(mal))) or "guías y otras jugadas buenas: listo")
    if mal: sys.exit(1)
    json.dump(D, open(F, "w"), ensure_ascii=False, separators=(",", ":"))
