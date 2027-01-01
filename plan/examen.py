# Arma examen.json (lo que usa la app en el examen de cada nivel) y plan/actividades.json a partir de planes.json, actividades.txt, aperturas y finales (DISENO.md 5.4p).
# Uso: python3 plan/examen.py [--comprobar]      · necesita: pip install chess, y node para comprobar
# --comprobar: Stockfish y Lozza revisan cada pregunta de los planes (las reglas están en planes.py) y Stockfish, cada apertura (se sale sin estar peor) y cada
# final. Lo revisado queda en plan/examen-revisado.json: solo se vuelve a mirar lo que cambia.
import hashlib, json, os, sys, chess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import planes
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); REV = os.path.join(AQUI, "examen-revisado.json")
YA = json.load(open(REV)) if os.path.exists(REV) else {}
H = lambda x: hashlib.sha1(x.encode()).hexdigest()[:10]
# aperturas que se juegan en «Rival que se desvía»: nivel | nombre | tu color | jugadas ya hechas. En cada examen salen primero las del nivel y luego las anteriores
AP = """1|Apertura del Alfil|w|e4 e5 Bc4
1|Alfil con d3|w|e4 e5 Bc4 Nf6 d3
1|Dos Caballos|b|e4 e5 Nf3 Nc6 Bc4 Nf6
1|Defensa Ortodoxa|b|d4 d5 c4 e6
1|Peón de dama, sin c4|b|d4 d5 Nf3 Nf6
1|Italiana, caballo de rey|b|e4 e5 Nf3 Nc6
2|Apertura Italiana|w|e4 e5 Nf3 Nc6 Bc4 Bc5
2|Contra la Caro-Kann|w|e4 c6 d4 d5 e5
2|Contra la Francesa|w|e4 e6 d4 d5 e5
2|Contra el Londres|b|d4 d5 Bf4 Nf6
2|Sistema Colle|w|d4 d5 Nf3 Nf6 e3
3|Sistema Londres|w|d4 d5 Bf4
3|Siciliana con c3|w|e4 c5 c3
3|Contra la Escandinava|w|e4 d5 exd5 Qxd5 Nc3
3|Contra la Petrov|w|e4 e5 Nf3 Nf6
3|Contra la Española|b|e4 e5 Nf3 Nc6 Bb5
3|Contra el Gambito de Rey|b|e4 e5 f4
4|Defensa Caro-Kann|b|e4 c6 d4 d5
4|Contra la Pirc|w|e4 d6 d4 Nf6 Nc3
4|Contra la Inglesa|b|c4 e5
4|Estructura Carlsbad|w|d4 d5 c4 e6 Nc3 Nf6 cxd5 exd5
4|Contra la Alekhine|w|e4 Nf6 e5 Nd5
5|Gambito de Dama|w|d4 d5 c4
5|La Española|w|e4 e5 Nf3 Nc6 Bb5 a6
5|Siciliana abierta|w|e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3
5|Contra la India de Rey|w|d4 Nf6 c4 g6 Nc3 Bg7 e4
6|Española cerrada|w|e4 e5 Nf3 Nc6 Bb5 a6 Ba4 Nf6 O-O Be7
6|Contra el Dragón|w|e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 g6
6|India de Rey|b|d4 Nf6 c4 g6 Nc3 Bg7
6|Nimzo-India|b|d4 Nf6 c4 e6 Nc3 Bb4
7|Contra la Berlinesa|w|e4 e5 Nf3 Nc6 Bb5 Nf6
7|Contra la Eslava|w|d4 d5 c4 c6
7|Española con negras|b|e4 e5 Nf3 Nc6 Bb5 a6 Ba4 Nf6
8|Maróczy|w|e4 c5 Nf3 Nc6 d4 cxd4 Nxd4 g6 c4
8|Gambito Rehusado con Af4|b|d4 d5 c4 e6 Nf3 Nf6 Nc3 Be7 Bf4
9|Contra la Grünfeld|w|d4 Nf6 c4 g6 Nc3 d5
9|Contra la Nimzo-India|w|d4 Nf6 c4 e6 Nc3 Bb4
10|Apertura Catalana|w|d4 Nf6 c4 e6 g3
10|Apertura Inglesa|w|c4 e5 Nc3
11|Siciliana Najdorf|b|e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 a6
11|Defensa Eslava|b|d4 d5 c4 c6"""
def tablero(s):
    if s.startswith("F "): return chess.Board(s[2:]), []
    b = chess.Board(); u = []
    for m in s.split(): x = b.parse_san(m); u.append(x.uci()); b.push(x)
    return b, u
PL = []; DS = []; vistas = set()
# planes.json: [{de: nivel o lección, f, su, tu, re}], y en cada pregunta cinco [jugada, cómo sigue, puntos que pierde], la correcta de primera
for x in json.load(open(os.path.join(AQUI, "planes.json"))):
    T = planes.tableros(x); O = {k: [planes.texto(T[k], o[1], k != "re") for o in x[k]] for k in ("su", "tu", "re")}; n = int(x["de"]) if x["de"].isdigit() else x["de"]
    for k, L in O.items(): assert len(L) == len(set(L)) == planes.N and max(map(len, L)) <= 48, (x["f"], k, L)
    assert x["f"] not in vistas, "posición repetida: " + x["f"]; vistas.add(x["f"]); PL.append({"n": n, "id": "p" + H(json.dumps([x[k] for k in ("f", "su", "tu", "re")])), "f": x["f"], "x": x, **O})
def desvio(n, l):
    nom, c, s = [x.strip() for x in l.split("|")]; b, u = tablero(s); DS.append({"n": n, "id": "d" + H(" ".join(u)), "t": nom, "c": c, "m": u, "b": b})
for l in AP.splitlines(): n, r = l.split("|", 1); desvio(int(n), r)
# la «Prueba del plan» de cada lección: sus tres planes y lo que se juega (actividades.txt): n es el id de la lección. Lo que arma va a plan/actividades.json, y construir.py lo pone en camino.json
AC = {}; FA = []
for l in open(os.path.join(AQUI, "actividades.txt"), encoding="utf8"):
    l = l.strip()
    if not l or l[0] == "#": continue
    if l.startswith("=="): i = l[2:].strip(); assert i not in AC, "lección repetida: " + i; AC[i] = [("pn", x) for x in PL if x["n"] == i]; continue
    k, r = [x.strip() for x in l.split("|", 1)]; assert k in ("desvio", "gana", "salva"), l
    if k == "desvio": desvio(i, r); AC[i].append(("dv", DS[-1]))
    else: b = chess.Board(r); assert b.is_valid(), r; FA.append({"n": i, "id": ("g" if k == "gana" else "s") + H(" ".join(r.split()[:4])), "f": " ".join(r.split()[:4]), "g": k == "gana"}); AC[i].append(("fn" if k == "gana" else "tb", FA[-1]))
assert {x["n"] for x in PL if isinstance(x["n"], str)} <= set(AC), "hay planes de una lección que no está en actividades.txt"
for i, L in AC.items(): assert sum(k == "pn" for k, _ in L) == 3 and 4 <= len(L) <= 5, f"{i}: van tres planes y una o dos pruebas para jugar"
if "--comprobar" in sys.argv:
    import chess.engine
    from concurrent.futures import ThreadPoolExecutor
    LIM = lambda s, d: chess.engine.Limit(time=s, depth=d)
    def plan(M, x):
        mal = [f"{x['n']} {x['f']} {m}" for k, b in planes.tableros(x["x"]).items() for m in planes.revisa(b, x["x"][k], k, M)]; b = chess.Board(x["f"] + " 0 1"); u, c, pv = M[0].mira(b, 16, 1, 5, [x["x"]["tu"][0][0]])[0]
        return mal, [c if b.turn else -c, " ".join(pv[:5])]  # lo que se enseña al final: cómo sigue Stockfish después de la correcta
    def apert(e, x):
        b = x["b"]; c = e.analyse(b, LIM(4, 18))["score"].pov(x["c"] == "w").score(mate_score=10000); return ([f"{x['t']}: empieza en {c}"] if c < -75 else []), [c]
    def final(e, x):
        c = e.analyse(chess.Board(x["f"] + " 0 1"), LIM(6, 24))["score"].relative.score(mate_score=10000); return ([f"{x['n']}: se pide {'ganar' if x['g'] else 'salvar'} y Stockfish da {c}"] if (c < 250 if x["g"] else abs(c) > 130) else []), [c]
    J = [(final, x) for x in FA if x["id"] not in YA] + [(plan, x) for x in PL if x["id"] not in YA] + [(apert, x) for x in DS if x["id"] not in YA]; N = max(1, min(3, (os.cpu_count() or 4) - 1)); print(len(J), "por revisar")
    def corre(k):
        e = chess.engine.SimpleEngine.popen_uci(["node", os.path.join(RAIZ, "stockfish-19-lite-single.js")], timeout=60)
        M = planes.motores()
        try: return [(x, *f(M if f is plan else e, x)) for f, x in J[k::N]]
        finally: e.quit(); [m.fin() for m in M]
    R = [r for l in ThreadPoolExecutor(N).map(corre, range(N)) for r in l]; mal = [m for r in R for m in r[1]]
    YA.update({x["id"]: v for x, m, v in R if not m}); ids = {x["id"] for x in PL + DS + FA}; YA = {k: v for k, v in YA.items() if k in ids}
    json.dump(YA, open(REV, "w"), separators=(",", ":")); print("\n".join(mal) or "Los motores están de acuerdo con todo"); assert not mal
falta = [x["id"] for x in PL + DS + FA if x["id"] not in YA]; assert not falta, f"sin revisar: {falta}. Corre con --comprobar"
# finales: los saca plan/finales.js de partidas de verdad entre niveles, y los reparte por dificultad. g: para ganar; s: para salvar
FN = json.load(open(os.path.join(AQUI, "finales-examen.json")))
ENL = {H(x["f"]) for x in FA}; FN = {k: [x for x in L if H(x[1]) not in ENL] for k, L in FN.items()}  # lo que ya está en una lección no sale en el examen
PN = lambda x, n: [n, x["id"], x["f"], x["su"], x["tu"], x["re"], *YA[x["id"]]]; DV = lambda x, n: [n, x["id"], x["t"], x["c"], " ".join(x["m"])]
json.dump({i: [PN(x, k) if k == "pn" else DV(x, k) if k == "dv" else [k, x["id"], x["f"]] for k, x in L] for i, L in AC.items()}, open(os.path.join(AQUI, "actividades.json"), "w", encoding="utf8"), ensure_ascii=False, indent=0)
PL = [x for x in PL if isinstance(x["n"], int)]; DS = [x for x in DS if isinstance(x["n"], int)]
SAL = {"pn": [PN(x, x["n"]) for x in PL], "dv": [DV(x, x["n"]) for x in DS],
       "fn": [[n, "g" + H(f), f] for n, f in FN["g"]], "tb": [[n, "s" + H(f), f] for n, f in FN["s"]]}
# planes y aperturas: si faltan del nivel, la app completa con los de niveles anteriores (cmExToma)
for k, m in (("pn", 5), ("dv", 5), ("fn", 5), ("tb", 5)):
    for n in range(1, 12): c = sum(x[0] == n if k in ("fn", "tb") else x[0] <= n for x in SAL[k]); assert c >= m, f"nivel {n}: solo {c} de {k}"
json.dump(SAL, open(os.path.join(RAIZ, "examen.json"), "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
print({k: len(v) for k, v in SAL.items()})
