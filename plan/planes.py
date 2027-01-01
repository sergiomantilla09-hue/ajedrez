# Las posiciones de «Planes» del examen y de la «Prueba del plan» de cada lección. Las preguntas las orientan los motores (DISENO.md 5.4p y 5.4w).
#   python3 plan/planes.py <nivel o lección> salida.jsonl segundos      busca posiciones que den para tres preguntas de cinco opciones buenas
# Lo que sirva se lee y se copia a plan/planes.json; plan/examen.py --comprobar lo vuelve a medir, más hondo y con los dos motores de la app, antes de usarlo.
# Con la variable STOCKFISH se busca con un Stockfish instalado, que es más rápido.
# De cada posición salen tres preguntas: qué busca tu rival (lo que jugaría si tú pasaras), cuál es tu plan y cuál es la mejor respuesta del rival.
# Una opción es una jugada con la que la sigue, según Stockfish. REGLAS de cada pregunta:
#   1. cinco opciones; 2. la correcta es la mejor de Stockfish, y Lozza también la pone por encima de las otras cuatro; 3. cada equivocada pierde al menos 4 puntos
#   de 100 (no se castiga una jugada buena) y como mucho 15 más que la segunda mejor, y nunca más de 22 (nada disparatado); 4. a primera vista (profundidad 1 a 3) está entre las que se miran.
import json, os, random, sys, time, chess
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from motores import Motor, STOCKFISH, LOZZA, gana
MIN, MAS, TOPE, N = 4, 15, 22, 5
BASE = {  # de qué aperturas salen las posiciones de cada nivel (las del plan) y de cada lección
 "1": "e4 e5 Bc4 Nf6 d3|e4 e5 Bc4 Nc6|e4 e5 Nf3 Nc6 Bc4 Nf6 d3|d4 d5 c4 e6 Nc3 Nf6|d4 d5 Nf3 Nf6 e3", "2": "e4 e5 Nf3 Nc6 Bc4 Bc5|e4 c6 d4 d5 e5|e4 e6 d4 d5 e5|d4 d5 Bf4 Nf6|d4 d5 Nf3 Nf6 e3 e6 Bd3",
 "3": "d4 d5 Bf4 Nf6 e3|e4 c5 c3|e4 d5 exd5 Qxd5 Nc3|e4 e5 Nf3 Nf6|e4 e5 Nf3 Nc6 Bb5 a6 Ba4|e4 e5 f4|e4 e5 Nf3 Nc6 d4 exd4 Nxd4", "4": "e4 c6 d4 d5 Nc3 dxe4 Nxe4|e4 d6 d4 Nf6 Nc3 g6|c4 e5 Nc3 Nf6|d4 d5 c4 e6 Nc3 Nf6 cxd5 exd5|e4 Nf6 e5 Nd5 d4 d6",
 "5": "d4 d5 c4 e6 Nc3 Nf6 Bg5 Be7|e4 e5 Nf3 Nc6 Bb5 a6 Ba4 Nf6 O-O|e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3|d4 Nf6 c4 g6 Nc3 Bg7 e4 d6", "6": "e4 e5 Nf3 Nc6 Bb5 a6 Ba4 Nf6 O-O Be7 Re1 b5 Bb3|e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 g6 Be3|d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O|d4 Nf6 c4 e6 Nc3 Bb4",
 "7": "e4 e5 Nf3 Nc6 Bb5 Nf6 O-O|d4 d5 c4 c6 Nf3 Nf6|e4 e5 Nf3 Nc6 Bb5 a6 Ba4 Nf6 O-O|e4 e6 d4 d5 Nc3 Nf6", "8": "e4 c5 Nf3 Nc6 d4 cxd4 Nxd4 g6 c4|d4 d5 c4 e6 Nf3 Nf6 Nc3 Be7 Bf4|e4 c5 Nf3 e6 d4 cxd4 Nxd4 Nc6|d4 Nf6 c4 e6 Nf3 b6",
 "9": "d4 Nf6 c4 g6 Nc3 d5|d4 Nf6 c4 e6 Nc3 Bb4 e3 O-O|e4 c5 Nf3 Nc6 Bb5|d4 Nf6 c4 c5 d5 e6", "10": "d4 Nf6 c4 e6 g3 d5|c4 e5 Nc3 Nf6 g3|Nf3 d5 g3 Nf6 Bg2|e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 Nc6", "11": "e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 a6|d4 d5 c4 c6 Nf3 Nf6 Nc3 dxc4|e4 e5 Nf3 Nc6 Bb5 a6 Ba4 Nf6 O-O Be7 Re1 b5 Bb3 O-O c3 d5|d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 f3",
 "pensar": "e4 e5 Nf3 Nc6|e4 e5 Nf3 Nc6 Bc4|e4 e5 Nc3 Nf6", "seguras": "e4 e5 Nf3 Nc6 Bc4 Bc5|d4 d5 c4 dxc4|e4 e5 Nf3 Nc6 Bb5 a6 Ba4 d6", "castiga": "e4 e5 Qh5 Nc6 Bc4 g6 Qf3 Nf6|e4 e5 Qf3|e4 e5 Nf3 Qf6|e4 e5 Nf3 f6|e4 e5 Nf3 d6 Bc4 Bg4", "alfil-ap": "e4 e5 Bc4 Nf6 d3|e4 e5 Bc4 Nc6 d3|e4 e5 Bc4 Bc5 d3",
 "analizar": "e4 e5 Nf3 Nc6 Bc4 h6|d4 d5 Nf3 Nf6 a3|e4 e5 Nf3 d6 Bc4", "negras-e4": "e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5 Na5|e4 e5 Nf3 Nc6 Bc4 Nf6 d4|e4 e5 Nf3 Nc6 Bc4 Nf6 d3", "negras-d4": "d4 d5 c4 e6 Nc3 Nf6 Bg5 Be7|d4 d5 c4 e6 Nc3 Nf6 Nf3 Be7|d4 d5 c4 e6 Nc3 Nf6 cxd5 exd5",
 "italiana": "e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6|e4 e5 Nf3 Nc6 Bc4 Nf6|e4 e5 Nf3 Nc6 Bc4 Bc5 d3", "colle": "d4 d5 Nf3 Nf6 e3 e6 Bd3 c5 b3|d4 d5 Nf3 Nf6 e3 e6 Bd3 c5 c3|d4 d5 Nf3 Nf6 e3 Nc6", "petrov-e": "e4 e5 Nf3 Nf6 Nxe5 d6 Nf3 Nxe4|e4 e5 Nf3 d6 d4|e4 e5 Nf3 Nf6 Nxe5 Nc6", "convertir": "", "rey-peon": ""}
YO = {"alfil-ap": "w", "negras-e4": "b", "negras-d4": "b", "italiana": "w", "colle": "w", "petrov-e": "w", "castiga": None}  # de qué lado juega en esa lección
S = Z = None
def motores(): return Motor(os.environ.get("STOCKFISH", STOCKFISH)), Motor(LOZZA)
def abre():
    global S, Z; S, Z = motores()
def tabla(b, hondo, seg):  # [(uci, puntos que pierde, línea, cp)] de todas las jugadas
    T = S.mira(b, hondo, 60, seg); t = gana(T[0][1]); return [(u, t - gana(c), pv, c) for u, c, pv in T]
def vista(b):  # en qué puesto queda cada jugada a primera vista
    r = {}
    for d in (1, 2, 3):
        for i, (u, _, _) in enumerate(S.mira(b, d, 60, 1)): r[u] = min(r.get(u, 99), i)
    return r
def lozza(b, L, hondo=12, seg=5, Z=None):  # lo que le da Lozza a cada opción, en puntos de 100
    Z = Z or globals()["Z"]
    o = []
    for u in L:
        q = b.copy(stack=False); q.push_uci(u)
        if q.is_game_over(): o.append(100 if q.is_checkmate() else 50); continue
        o.append(100 - gana(Z.mira(q, hondo, 1, seg)[0][1]))
    return o
VAL = {1: 1, 2: 3, 3: 3, 4: 5, 5: 9, 6: 99}
def rara(b, u, pv):  # jugadas que nadie consideraría, aunque pierdan poco
    m = chess.Move.from_uci(u); p = b.piece_type_at(m.from_square); f, r = chess.square_file(m.to_square), chess.square_rank(m.to_square); toma = b.is_capture(m); jaque = b.gives_check(m); ini = len(b.piece_map()) > 24
    if len(pv) > 1:  # se deja tomar la pieza que mueve
        q = b.copy(stack=False); q.push(m); x = chess.Move.from_uci(pv[1])
        if x.to_square == m.to_square and q.is_capture(x) and p != 1 and not toma and (VAL[q.piece_type_at(x.from_square)] < VAL[p] or not q.attackers(b.turn, m.to_square)): return True
    if toma or jaque: return False
    atras = r == (0 if b.turn else 7)
    return p == 2 and (f in (0, 7) or atras) or ini and (p == 6 and not b.is_castling(m) or p == 3 and atras or p == 4 and b.has_castling_rights(b.turn) or p == 1 and f in (0, 7) and abs(r - chess.square_rank(m.from_square)) == 2 and f == 7)
def puede(b):  # una mirada rápida: ¿hay bastantes jugadas que pierdan lo justo?
    if b.legal_moves.count() < 9: return False
    T = tabla(b, 7, .6); return sum(MIN <= x[1] <= MAS + T[1][1] + 3 for x in T) >= 4
def opciones(b, hondo=10, seg=1, otra=1.6):
    """[correcta, cuatro equivocadas] como (uci, línea, puntos que pierde), o None si la posición no da"""
    if b.legal_moves.count() < 9: return None
    T = tabla(b, hondo, seg); v = vista(b); ok = lambda x: x[0][4:] in ("", "q"); top = min(MAS + T[1][1], TOPE)
    if abs(T[0][3]) > 9000 or not ok(T[0]): return None
    C = sorted((x for x in T[1:] if MIN <= x[1] <= top and ok(x) and v.get(x[0], 99) < 28), key=lambda x: v.get(x[0], 99))[:9]
    if len(C) < 4: return None
    # las candidatas se vuelven a medir más hondo, y de ahí salen las cuatro
    U = S.mira(b, 16, 12, otra, [x[0] for x in T[:3] if x not in C] + [x[0] for x in C]); t = gana(U[0][1]); seg2 = t - gana(U[1][1]); E = []; ds = {x[0] for x in C}
    if not ok(U[0]): return None
    for u, c, pv in sorted(U[1:], key=lambda x: v.get(x[0], 99)):  # variedad: no más de dos de la misma pieza, salvo en los finales
        d = t - gana(c)
        if u in ds and MIN + 1.5 <= d <= min(MAS + seg2, TOPE) - 1 and not rara(b, u, pv) and sum(y[0][:2] == u[:2] for y in E) < (2 if len(b.piece_map()) > 16 else 4): E.append((u, pv[:6], round(d, 1)))
    if len(E) < 4: return None
    E = E[:6]; z = lozza(b, [U[0][0]] + [x[0] for x in E], 8, .7); E = [x for x, w in zip(E, z[1:]) if z[0] - w >= 2][:4]
    return [(U[0][0], U[0][2][:6], 0.0)] + E if len(E) == 4 else None
PZ = {1: "Peón", 2: "Caballo", 3: "Alfil", 4: "Torre", 5: "Dama", 6: "Rey"}; ES = str.maketrans("KQRBN", "RDTAC")
def san(b, m): return b.san(m).translate(ES).rstrip("+#").replace("O-O-O", "enroque largo").replace("O-O", "enroque corto")
def frase(b, m):
    p = b.piece_type_at(m.from_square); a = chess.square_name(m.to_square); de = chess.square_name(m.from_square); toma = b.is_capture(m)
    if b.is_castling(m): t = "Enroque corto" if chess.square_file(m.to_square) == 6 else "Enroque largo"
    elif p == 1: t = f"Peón de {de[0]} toma {a}" if toma else f"Peón a {a}"
    else:
        otra = [x for x in b.legal_moves if x.to_square == m.to_square and x.from_square != m.from_square and b.piece_type_at(x.from_square) == p]
        t = PZ[p] + (f" de {de}" if otra else "") + (f" toma {a}" if toma else f" a {a}")
    return t + (" y corona" if m.promotion else "") + ("+" if b.gives_check(m) else "")
def texto(b, pv, sigue=True):  # «Caballo a g5, luego Dh5»
    q = b.copy(stack=False); m = chess.Move.from_uci(pv[0]); t = frase(q, m)
    if sigue and len(pv) > 2:
        q.push(m); q.push_uci(pv[1]); t += ", luego " + san(q, chess.Move.from_uci(pv[2]))
    return t
def pasa(b):  # el tablero si el que mueve pasara
    if b.is_check(): return None
    q = b.copy(stack=False); q.push(chess.Move.null()); q.ep_square = None; return q if q.is_valid() else None
def posicion(b, i, pasos=7):  # sigue la partida con las mejores jugadas hasta dar con una posición que sirva: lo medido en una jugada vale para la siguiente
    y = YO.get(i); ant = None
    for _ in range(pasos):
        if not b or b.is_game_over(): return None
        P = puede(b) and opciones(b)
        if ant and P:
            a, A = ant; r = pasa(a)
            if r and (not y or (y == "w") == a.turn) and (not y and not i.isdigit() and i in ("convertir", "rey-peon") or abs(S.mira(a, 12, 1, .5)[0][1]) <= 220) and puede(r):
                R = opciones(r)
                if R:
                    x = {"f": " ".join(a.fen().split()[:4]), "de": i, "su": R, "tu": A, "re": P}
                    if not any(revisa(B, x[k], k, hz=9) for k, B in tableros(x).items()): return x
        ant = P and (b.copy(stack=False), P); u = P[0][0] if P else S.mira(b, 10, 1, .3)[0][0]; b.push_uci(u)
def juega(b, k):  # sigue la partida con jugadas naturales, sin errores gordos
    for _ in range(k):
        L = S.mira(b, 8, 5, 1)
        if not L or b.is_game_over(): return None
        L = [x for x in L if gana(L[0][1]) - gana(x[1]) <= 6]; b.push_uci(random.choice(L)[0])
    return b
def azar(i):
    if i == "rey-peon":  # finales de peones con un peón por columna y los reyes cerca del centro, como salen en las partidas
        while True:
            b = chess.Board(None); n = random.randint(4, 7); k = random.choice((n, n, n - 1))
            for w, c, L in ((True, n, (1, 1, 2, 2, 3, 4)), (False, k, (6, 6, 5, 5, 4, 3))):
                for f in random.sample(range(8), c):
                    r = random.choice(L)
                    if not b.piece_at(chess.square(f, r)): b.set_piece_at(chess.square(f, r), chess.Piece(1, w))
            for w, L in ((True, (1, 2, 3)), (False, (6, 5, 4))):
                q = chess.square(random.randint(1, 6), random.choice(L))
                if not b.piece_at(q): b.set_piece_at(q, chess.Piece(6, w))
            b.turn = random.random() < .5
            if b.king(True) and b.king(False) and b.is_valid() and not b.is_check() and b.legal_moves.count() >= 9: return b
    if i == "convertir":  # una partida natural a la que el rival le falta un caballo o un alfil
        b = azar(random.choice("1234567"))
        if not b or b.is_check(): return None
        L = [q for p in (2, 3) for q in b.pieces(p, not b.turn)]
        if L: b.remove_piece_at(random.choice(L))
        b = chess.Board(b.fen()); return b if L and b.is_valid() and S.mira(b, 10, 1, 1)[0][1] > 250 else None
    b = chess.Board()
    for m in random.choice(BASE[i].split("|")).split(): b.push_san(m)
    b = juega(b, random.randint(1, 16))
    return b if b else None
def revisa(b, O, que, M=None, hz=10):  # al volver a medir, los números bailan un poco: se admite 1 punto menos y 3 más  # más hondo que al buscar, y solo sobre lo que se pregunta
    S, Z = M or (globals()["S"], globals()["Z"]); u = [x[0] for x in O]; T = S.mira(b, hz + 4, 2, hz * .4); t = gana(T[0][1]); D = {m: t - gana(c) for m, c, _ in S.mira(b, hz + 4, N, hz * .6, u)}; mal = []; seg = t - gana(T[1][1])
    if len(set(u)) != N: mal.append("no son cinco opciones")
    if D[u[0]] > MIN + 1: mal.append(f"la correcta {u[0]} pierde {D[u[0]]:.1f}")
    for m in u[1:]:
        if D[m] - D[u[0]] < MIN - 1: mal.append(f"{m} también es buena ({D[m]:.1f})")
        if D[m] > min(seg + MAS, TOPE) + 3: mal.append(f"{m} es disparatada ({D[m]:.1f})")
    if not mal: z = lozza(b, u, hz, hz / 3.5, Z); mal = [f"Lozza prefiere {m}" for m, w in zip(u[1:], z[1:]) if z[0] <= w]
    return [que + ": " + x for x in mal]
def tableros(x):
    b = chess.Board(x["f"] + " 0 1"); q = b.copy(stack=False); q.push_uci(x["tu"][0][0]); return {"su": pasa(b), "tu": b, "re": q}
if __name__ == "__main__":
    abre(); i, out, fin = sys.argv[1], sys.argv[2], time.time() + float(sys.argv[3])
    while time.time() < fin:
        x = posicion(azar(i), i)
        if x: open(out, "a").write(json.dumps(x) + "\n")
    S.fin(); Z.fin()
