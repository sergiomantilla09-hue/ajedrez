# Arma camino.json (lo que usa la app) y la lista de lecciones para grabar, a partir de peldanos.txt y posiciones.py (DISENO.md 5.4p).
# Uso: python3 plan/construir.py [--comprobar] [--lista ruta/lecciones.json]      · necesita: pip install chess, y node para comprobar
import json, os, sys, chess
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path.insert(0, AQUI)
from posiciones import P
POR_DIA = 5
TEMAS = {"calculo": "long", "tactica": "mix", "mate": "kingsideAttack", "final": "endgame", "estrategia": "gui", "habito": "gui", "defensa": "defensiveMove", "apertura": "gui"}
# cuánto suele durar la lección, en segundos: de aquí a aquí. No es un tope: manda lo que pida el tema
DURA = {"calculo": (60, 150), "tactica": (40, 90), "mate": (45, 120), "final": (75, 240), "estrategia": (90, 300), "habito": (40, 90), "defensa": (60, 180), "apertura": (150, 600)}
# nombre con que se conoce el tema: los de aperturas salen de openings.json (código ECO); los de táctica, de los temas de ejercicios de Lichess
TEMA_N = dict(x.split("=") for x in """fork=Ataque doble;backRankMate=Mate del pasillo;pin=Clavada;deflection=Desviación;smotheredMate=Mate de la coz (Lucena);discoveredAttack=Ataque a la descubierta;capturingDefender=Eliminación del defensor;anastasiaMate=Mate de Anastasia;skewer=Ensarte (enfilada);attraction=Atracción;hangingPiece=Pieza colgada;intermezzo=Jugada intermedia (zwischenzug);xRayAttack=Rayos X;bodenMate=Mate de Boden;interference=Intercepción;clearance=Despeje;arabianMate=Mate árabe;attackingF2F7=Ataque a f2 y f7;zugzwang=Zugzwang;quietMove=Jugada tranquila;exposedKing=Rey expuesto;advancedPawn=Ruptura de peones;pawnEndgame=Final de peones;rookEndgame=Final de torres;queenEndgame=Final de damas;knightEndgame=Final de caballos;bishopEndgame=Final de alfiles;queenRookEndgame=Final de dama y torre;sacrifice=Sacrificio;defensiveMove=Jugada defensiva;kingsideAttack=Ataque al enroque corto;endgame=Técnica de finales""".split(";"))
NOMBRE = {"lucena": "Posición de Lucena (el puente)", "philidor": "Posición de Philidor (torres)", "philidor-2": "Defensa lateral en finales de torre", "vancura": "Posición de Vancura", "regalo-griego": "Sacrificio griego en h7", "damiano": "Mate de Damiano", "mate-morphy": "Mate de Morphy", "pillsbury": "Mate de Pillsbury", "greco": "Mate de Greco", "blackburne": "Mate de Blackburne", "molino": "El molino (Torre – Lasker, 1925)", "oposicion": "La oposición", "regla-cuadro": "Regla del cuadrado", "triangula": "Triangulación", "morphy-opera": "Partida de la Ópera (Morphy, 1858)", "obstruye": "Obstrucción", "sobrecarga": "Sobrecarga", "minoria": "Ataque de minorías", "peon-aislado": "Peón de dama aislado", "peon-colgante": "Peones colgantes", "gd-carlsbad": "Estructura Carlsbad", "erizo": "Estructura erizo", "profilaxis": "Profilaxis", "cadena": "Cadena de peones", "bloqueo": "Bloqueo", "opuesto": "Alfiles de distinto color", "opuestos-2": "Alfiles de distinto color con torres", "casilla-fuerte": "Puesto avanzado"}
# aperturas: con estas jugadas se busca el nombre y el código en openings.json
AP = {"italiana-idea": "e4 e5 Nf3 Nc6 Bc4 Bc5", "dos-caballos": "e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5", "gd-idea": "d4 d5 c4 e6 Nc3 Nf6 Bg5 Be7", "italiana-c3d3": "e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3", "siciliana-abta": "e4 c5", "francesa": "e4 e6 d4 d5 e5", "caro-kann": "e4 c6 d4 d5", "petrov": "e4 e5 Nf3 Nf6", "contra-gambito": "e4 e5 f4 exf4", "italiana-d5": "e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d4", "gd-carlsbad": "d4 d5 c4 e6 Nc3 Nf6 cxd5", "sicil-dragon": "e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 g6 Be3 Bg7 f3", "india-rey": "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6", "espanola": "e4 e5 Nf3 Nc6 Bb5", "najdorf-plan": "e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 a6", "catalana": "d4 Nf6 c4 e6 g3", "nimzo": "d4 Nf6 c4 e6 Nc3 Bb4", "gambito-real": "e4 e5 Nf3 Nc6 Bc4 Bc5 b4", "sorpresa": "e4 e5 Nf3 Nc6 d4", "gd-minoria": "d4 d5 c4 e6 Nc3 Nf6 cxd5", "repertorio-2": "e4 e5 Nf3 Nc6 Bb5"}
ECO = {m: (e, n) for e, n, m in json.load(open(os.path.join(RAIZ, "openings.json"), encoding="utf8"))}
def ucis(sans, fen=None):
    b = chess.Board(fen) if fen else chess.Board(); o = []
    for s in sans.split(): m = b.parse_san(s); o.append(m.uci()); b.push(m)
    return o
def apertura(i):
    u = ucis(AP[i])
    for k in range(len(u), 0, -1):  # el nombre más preciso que cubre esas jugadas
        if " ".join(u[:k]) in ECO: return ECO[" ".join(u[:k])]
T = []; ids = set(); n = 0
for l in open(os.path.join(AQUI, "peldanos.txt"), encoding="utf8"):
    l = l.strip()
    if not l or l[0] == "#": continue
    if l.startswith("=="):
        k, f, e, nom = [x.strip() for x in l[2:].split("|")]; T.append({"n": int(k), "filas": f, "elo": e, "nombre": nom, "l": []}); continue
    i, t, a, tema, pr, pag, mat = ([x.strip() for x in l.split("|")] + [""] * 4)[:7]; n += 1
    assert i not in ids, "id repetido: " + i; assert len(t) <= 16, f"título largo ({len(t)}): {t}"; assert tema in TEMAS, f"{i}: tema desconocido {tema}"
    ids.add(i); pr = pr or TEMAS[tema]; x = {"n": n, "dia": (n - 1) // POR_DIA + 1, "id": i, "titulo": t, "nombre": None, "eco": None, "nombre_eco": None, "aprende": a, "tema": tema, "bloque": T[-1]["n"], "practica": pr, "pagina": int(pag) if pag else None, "fen": None, "linea": None, "dura": list(DURA[tema]), "material": mat or None}
    if i in AP: x["eco"], x["nombre_eco"] = apertura(i); x["linea"] = " ".join(ucis(AP[i]))
    x["nombre"] = NOMBRE.get(i) or TEMA_N.get(pr) or t
    if i in P: x["fen"] = P[i][0]; x["linea"] = " ".join(ucis(P[i][1], P[i][0]))
    T[-1]["l"].append(x)
sobran = (set(P) | set(NOMBRE) | set(AP)) - ids; assert not sobran, f"hay datos de peldaños que ya no existen: {sobran}"
if "--comprobar" in sys.argv:
    import chess.engine
    e = chess.engine.SimpleEngine.popen_uci(["node", os.path.join(RAIZ, "stockfish-19-lite-single.js")], timeout=60); mal = []; L = chess.engine.Limit(depth=16, time=1.5)
    v = lambda b: e.analyse(b, L)["score"].pov(yo).score(mate_score=10000) if not b.is_game_over() else (10000 if b.is_checkmate() and b.turn != yo else 0)
    for i, (f, s) in P.items():
        b = chess.Board(f); yo = b.turn
        for k, m in enumerate(s.split()):
            a = v(b); b.push_san(m)
            if k % 2 == 0 and min(a, 900) - min(v(b), 900) > 150: mal.append(f"{i}: {m} no es de las buenas")
        fin = v(b)
        if fin < 250 and i != "philidor": mal.append(f"{i}: termina en {fin}")
    e.quit(); print("\n".join(mal) or f"{len(P)} posiciones comprobadas"); assert not mal
json.dump([{**{k: t[k] for k in ("n", "filas", "elo", "nombre")}, "l": [[x["id"], x["titulo"], x["aprende"], x["tema"], x["pagina"] or 0, x["practica"], (x["eco"] + " · " if x["eco"] else "") + (x["nombre_eco"] or x["nombre"])] for x in t["l"]]} for t in T], open(os.path.join(RAIZ, "camino.json"), "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
if "--lista" in sys.argv: json.dump([x for t in T for x in t["l"]], open(sys.argv[sys.argv.index("--lista") + 1], "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(n, "peldaños en", len(T), "tramos ·", -(-n // POR_DIA), "días de lecciones")
