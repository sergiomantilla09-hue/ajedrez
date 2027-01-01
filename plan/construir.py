# Arma camino.json (lo que usa la app) a partir de estudios.txt, peldanos.txt y posiciones.py (DISENO.md 5.4p).
# Uso: python3 plan/construir.py [--comprobar] [--lista ruta/lecciones.json]      · necesita: pip install chess, y node para comprobar
import hashlib, json, os, sys, chess
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path.insert(0, AQUI)
from posiciones import P
from duelos import D
from trampas import TR
POR_DIA = 5
TEMAS = {"calculo": "long", "tactica": "mix", "mate": "kingsideAttack", "final": "endgame", "estrategia": "gui", "habito": "gui", "defensa": "defensiveMove", "apertura": "gui"}
# cuánto suele durar la lección, en segundos: de aquí a aquí. No es un tope: manda lo que pida el tema
DURA = {"calculo": (60, 150), "tactica": (40, 90), "mate": (45, 120), "final": (75, 240), "estrategia": (90, 300), "habito": (40, 90), "defensa": (60, 180), "apertura": (150, 600)}
# nombre con que se conoce el tema: los de aperturas salen de openings.json (código ECO); los de táctica, de los temas de ejercicios de Lichess
TEMA_N = dict(x.split("=") for x in """fork=Ataque doble;backRankMate=Mate del pasillo;pin=Clavada;deflection=Desviación;smotheredMate=Mate de la coz (Lucena);discoveredAttack=Ataque a la descubierta;capturingDefender=Eliminación del defensor;anastasiaMate=Mate de Anastasia;skewer=Ensarte (enfilada);attraction=Atracción;hangingPiece=Pieza colgada;intermezzo=Jugada intermedia (zwischenzug);xRayAttack=Rayos X;bodenMate=Mate de Boden;interference=Intercepción;clearance=Despeje;arabianMate=Mate árabe;attackingF2F7=Ataque a f2 y f7;zugzwang=Zugzwang;quietMove=Jugada tranquila;exposedKing=Rey expuesto;advancedPawn=Ruptura de peones;pawnEndgame=Final de peones;rookEndgame=Final de torres;queenEndgame=Final de damas;knightEndgame=Final de caballos;bishopEndgame=Final de alfiles;queenRookEndgame=Final de dama y torre;sacrifice=Sacrificio;defensiveMove=Jugada defensiva;kingsideAttack=Ataque al enroque corto;endgame=Técnica de finales""".split(";"))
NOMBRE = {"lucena": "Posición de Lucena (el puente)", "philidor": "Posición de Philidor (torres)", "philidor-2": "Defensa lateral en finales de torre", "vancura": "Posición de Vancura", "regalo-griego": "Sacrificio griego en h7", "damiano": "Mate de Damiano", "mate-morphy": "Mate de Morphy", "pillsbury": "Mate de Pillsbury", "greco": "Mate de Greco", "blackburne": "Mate de Blackburne", "molino": "El molino (Torre – Lasker, 1925)", "oposicion": "La oposición", "regla-cuadro": "Regla del cuadrado", "triangula": "Triangulación", "morphy-opera": "Partida de la Ópera (Morphy, 1858)", "obstruye": "Obstrucción", "sobrecarga": "Sobrecarga", "minoria": "Ataque de minorías", "peon-aislado": "Peón de dama aislado", "peon-colgante": "Peones colgantes", "gd-carlsbad": "Estructura Carlsbad", "erizo": "Estructura erizo", "profilaxis": "Profilaxis", "cadena": "Cadena de peones", "bloqueo": "Bloqueo", "opuesto": "Alfiles de distinto color", "opuestos-2": "Alfiles de distinto color con torres", "casilla-fuerte": "Puesto avanzado"}
NOMBRE.update({"italiana-idea": "Apertura Italiana, Giuoco Piano", "dos-caballos": "Dos Caballos, ataque con Cg5", "gd-idea": "Gambito de Dama Rehusado, ortodoxa", "italiana-c3d3": "Italiana, Giuoco Pianissimo", "siciliana-abta": "Defensa Siciliana", "francesa": "Defensa Francesa, variante del avance", "caro-kann": "Defensa Caro-Kann", "petrov": "Defensa Petrov", "contra-gambito": "Gambito de Rey aceptado", "italiana-d5": "Italiana con c3 y d4", "gd-carlsbad": "Gambito de Dama, variante del cambio", "sicil-dragon": "Siciliana Dragón, ataque yugoslavo", "india-rey": "Defensa India de Rey", "espanola": "Apertura Española (Ruy López)", "najdorf-plan": "Siciliana Najdorf", "catalana": "Apertura Catalana", "nimzo": "Defensa Nimzo-India", "gambito-real": "Gambito Evans", "sorpresa": "Apertura Escocesa", "gd-minoria": "Gambito de Dama, ataque de minorías", "repertorio-2": "Española, líneas principales"})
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
NEGRAS = {"gd-idea", "dos-caballos", "nimzo", "repertorio-n", "contra-gambito"}  # aperturas que Sergio juega con negras
AP.update({"repertorio-b": "e4 e5 Nf3 Nc6 Bc4", "repertorio-n": "d4 d5 c4 e6"})
T = []; ids = set(); n = 0
for l in open(os.path.join(AQUI, "peldanos.txt"), encoding="utf8"):
    l = l.strip()
    if not l or l[0] == "#": continue
    if l.startswith("=="):
        k, e, nom, pa, ej, obj = [x.strip() for x in l[2:].split("|")]; T.append({"n": int(k), "elo": e, "nombre": nom, "pa": int(pa), "nz": int(ej), "obj": obj, "l": []}); continue  # pa y nz: partidas lentas y ejercicios que pide el nivel; obj: su objetivo, sale en el panel de Estudiar
    i, t, a, tema, pr, pag, mat = ([x.strip() for x in l.split("|")] + [""] * 4)[:7]; n += 1
    assert i not in ids, "id repetido: " + i; assert len(t) <= 16, f"título largo ({len(t)}): {t}"; assert tema in TEMAS, f"{i}: tema desconocido {tema}"
    ids.add(i); pr = pr or TEMAS[tema]; x = {"n": n, "dia": (n - 1) // POR_DIA + 1, "id": i, "titulo": t, "nombre": None, "eco": None, "nombre_eco": None, "aprende": a, "tema": tema, "bloque": T[-1]["n"], "practica": pr, "pagina": int(pag) if pag else None, "fen": None, "linea": None, "dura": list(DURA[tema]), "material": mat or None}
    if i in AP: x["eco"], x["nombre_eco"] = apertura(i); x["linea"] = " ".join(ucis(AP[i]))
    x["nombre"] = NOMBRE.get(i) or TEMA_N.get(pr) or t
    if i in P: x["fen"] = P[i][0]; x["linea"] = " ".join(ucis(P[i][1], P[i][0]))
    T[-1]["l"].append(x)
sobran = (set(P) | set(NOMBRE) | set(AP) | set(D) | set(TR)) - ids; assert not sobran, f"hay datos de peldaños que ya no existen: {sobran}"
REV = os.path.join(AQUI, "revisado.json")  # lo que Stockfish ya aprobó: huella de cada dato: [id, jugadas aceptadas en «cuídate»]. Solo se vuelve a revisar lo que cambia
HU = lambda x: hashlib.sha1(json.dumps(x).encode()).hexdigest()[:12]; YA = json.load(open(REV)) if os.path.exists(REV) else {}
if "--comprobar" in sys.argv:
    import chess.engine
    from concurrent.futures import ThreadPoolExecutor
    LIM = lambda s, d: chess.engine.Limit(time=s, depth=d); CP = lambda r, c: r["score"].pov(c).score(mate_score=10000)
    def posicion(e, i, f, s):
        b = chess.Board(f); mal = []; v = lambda b: 10000 if b.is_checkmate() else CP(e.analyse(b, LIM(2, 16)), yo); yo = b.turn
        for k, m in enumerate(s.split()):
            x = v(b) if k % 2 == 0 else 0; b.push_san(m)
            if k % 2 == 0 and min(x, 900) - min(v(b), 900) > 150: mal.append(f"{i}: {m} no es de las buenas")
        fin = v(b); return mal + ([f"{i}: termina en {fin}"] if fin < 250 and i != "philidor" else []), None
    def final(e, i, f, meta):
        b = chess.Board(f)
        if not b.is_valid(): return [f"{i}: posición imposible {f}"], None
        c = CP(e.analyse(b, LIM(3, 34)), b.turn); return [f"{i}: se pide {meta} y Stockfish da {c}: {f}"] if (c < 250 if meta == "gana" else abs(c) > 130) else [], None
    def trampa(e, i, cas, cui):
        mal = []; b = chess.Board(); [b.push_san(m) for m in cas[1].split()]; yo = b.turn
        for k, m in enumerate(cas[2].split()):
            if k % 2 == 0:
                x = CP(e.analyse(b, LIM(3, 20)), yo); b.push_san(m); y = 10000 if b.is_checkmate() else CP(e.analyse(b, LIM(3, 20)), yo)
                if min(x, 900) - min(y, 900) > 60 or y < 120: mal.append(f"{i}: castigar con {m} no convence ({x} a {y})")
            else: b.push_san(m)
        b = chess.Board(); [b.push_san(m) for m in cui[1].split()]; yo = b.turn; R = e.analyse(b, LIM(5, 20), multipv=8); top = CP(R[0], yo); mala = b.parse_san(cui[2])
        vale = [r["pv"][0].uci() for r in R if CP(r, yo) >= top - 70 and r["pv"][0] != mala]; q = b.copy(); q.push(mala); y = CP(e.analyse(q, LIM(3, 20)), yo); [q.push_san(m) for m in cui[3].split()]
        if top - y < 90 or not vale: mal.append(f"{i}: {cui[2]} no pierde lo suficiente ({top} a {y})")
        return mal, (i, vale)
    J = [(posicion, i, f, s) for i, (f, s) in P.items()] + [(final, i, f, m) for i, l in D.items() for f, m in l] + [(trampa, i, a, c) for i, (a, c, _) in TR.items()]; N = os.cpu_count() or 4
    huella = lambda j: HU([j[0].__name__, *j[1:]]); YA = {h: v for h, v in YA.items() if h in {huella(j) for j in J}}; J = [j for j in J if huella(j) not in YA]
    def corre(k):
        e = chess.engine.SimpleEngine.popen_uci(["node", os.path.join(RAIZ, "stockfish-19-lite-single.js")], timeout=60)
        try: return [(j, *j[0](e, *j[1:])) for j in J[k::N]]
        finally: e.quit()
    R = [x for l in ThreadPoolExecutor(N).map(corre, range(N)) for x in l]; mal = [m for r in R for m in r[1]]
    YA.update({huella(j): [j[1], v[1] if v else None] for j, m, v in R if not m}); json.dump(YA, open(REV, "w"), indent=0)
    print("\n".join(mal) or f"Stockfish está de acuerdo con {len(P)} posiciones, {sum(map(len, D.values()))} finales y {len(TR)} parejas de trampas ({len(J)} revisadas ahora)"); assert not mal
OKT = {}
for i, (a, c, _) in TR.items():
    h = HU(["trampa", i, a, c]); assert h in YA, f"trampa sin revisar: {i}. Corre con --comprobar"; OKT[i] = YA[h][1]
def par(i):  # [jugadas hasta el reto, solución o jugadas buenas, nombre, (jugada que pierde, cómo la castigan)]
    a, c, cas = TR[i]; ap = lambda s: ucis(s); u, v = ap(a[1]), ap(c[1]); m = ap(c[1] + " " + c[2] + " " + c[3])
    return {"cas": cas, "a": [" ".join(u), " ".join(ap(a[1] + " " + a[2])[len(u):]), a[0]], "c": [" ".join(v), OKT[i], c[0], " ".join(m[len(v):])]}
# estudios: cada uno junta sus prácticas; las que piden el mismo reto (misma partida comentada o mismo tema de ejercicios) quedan en una
TODO = {x["id"]: x for t in T for x in t["l"]}; EST = []; usados = set()
datos = lambda x: [[" ".join(f.split()[:4]), int(m == "gana")] for f, m in D.get(x["id"], [])] or (par(x["id"]) if x["id"] in TR else [("b" if x["id"] in NEGRAS else "w"), x["linea"]] if x["id"] in AP else 0)
fila = lambda x, junta=(), ti=None: [x["id"], ti or x["titulo"], x["aprende"], x["tema"], x["pagina"] or 0, x["practica"], (x["eco"] + " · " if x["eco"] else "") + x["nombre"], datos(x), list(junta)]
for l in open(os.path.join(AQUI, "estudios.txt"), encoding="utf8"):
    if not l.strip() or l[0] == "#": continue
    t, i, ti, k, pl, pag, hijos, est = [x.strip() for x in l.split("|")]; hijos = hijos.split()
    assert len(ti) <= 21, f"título largo ({len(ti)}): {ti}"; assert i not in TODO and i not in [e["id"] for e in EST], "id repetido: " + i
    mal = [h for h in hijos if h not in TODO or h in usados]; assert not mal, f"{i}: prácticas que no existen o ya están en otro estudio: {mal}"; usados |= set(hijos)
    G = {}
    for h in hijos: G.setdefault(h if datos(TODO[h]) else TODO[h]["practica"], []).append(h)
    EST.append({"t": int(t), "id": i, "ti": ti, "k": k, "pl": pl, "pag": pag, **({"lab": 1} if k.startswith("Laboratorio") else {}), "est": est, "p": [fila(TODO[g[0]], g[1:], None if len(g) == 1 else "Partida comentada" if c == "gui" else "Cálculo largo" if c == "long" else TEMA_N[c]) for c, g in G.items()]})
assert not [t["l"][-1]["id"] for t in T if t["l"][-1]["id"] in usados], "el último de cada tramo es el examen y va suelto"
ACT = json.load(open(os.path.join(AQUI, "actividades.json"), encoding="utf8")); sobra = set(ACT) - {e["id"] for e in EST}; assert not sobra, f"actividades de lecciones que no existen: {sobra}"
for e in EST:  # la «Prueba del plan», última práctica de la lección (actividades.txt, la revisa examen.py)
    if e["id"] in ACT: e["pa"] = ACT[e["id"]]
SUELTOS = [x for x in TODO if x not in usados]
json.dump([{**{k: t[k] for k in ("n", "elo", "nombre", "pa", "nz", "obj")}, "e": [{k: v for k, v in e.items() if k != "t"} for e in EST if e["t"] == t["n"]], "l": [fila(x) for x in t["l"] if x["id"] not in usados]} for t in T], open(os.path.join(RAIZ, "camino.json"), "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
if "--lista" in sys.argv: json.dump([x for t in T for x in t["l"]], open(sys.argv[sys.argv.index("--lista") + 1], "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(len(EST), "estudios,", len(SUELTOS) - len(T), "temas de ejercicio y", len(T), "exámenes")
