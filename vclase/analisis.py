# Análisis de CADA jugada de las videoclases (DISENO 5.4h), con Stockfish.
# Para cada jugada guarda: tipo (brillante, teoría, la mejor, buena, imprecisión, error, error grave),
# lo que queda ATACADO por la pieza que se movió y lo que queda DEFENDIDO por ella.
#   B brillante  = sacrificio de pieza (queda colgando o se entrega) y aun así es de las mejores (pierde ≤ 0,15)
#   L teoría     = la posición está en el libro de aperturas (3.865 líneas de la app) y no pierde más de 0,6
#   M la mejor   = la que elige Stockfish
#   G buena      = pierde ≤ 0,4
#   I imprecisión 0,4–1 · E error 1–2 · X error grave > 2
import chess, chess.engine, json, sys, logging, os
logging.getLogger("chess.engine").setLevel(logging.CRITICAL)
part, nparts = int(sys.argv[1]), int(sys.argv[2])
V = json.load(open('vc5.json'))
E = chess.engine.SimpleEngine.popen_uci("/home/claude/clasicos/sf/src/stockfish"); E.configure({"Threads": 1, "Hash": 64})
BOOK = set()
for _, _, line in json.load(open('/home/claude/ajedrez/openings.json')):
    b = chess.Board()
    for u in line.split():
        try: b.push_uci(u)
        except Exception: break
        BOOK.add(b.epd())
VAL = {1: 1, 2: 3, 3: 3, 4: 5, 5: 9, 6: 0}
CACHE = {}
def info(b):
    k = b.epd()
    if k not in CACHE:
        if b.is_game_over(): CACHE[k] = (None, -10000 if b.is_checkmate() else 0)
        else:
            r = E.analyse(b, chess.engine.Limit(depth=12))
            CACHE[k] = (r["pv"][0].uci() if r.get("pv") else None, r["score"].pov(b.turn).score(mate_score=10000))
    return CACHE[k]
def colgando(b, sq):
    """la pieza en sq (del que acaba de mover) se puede comer con ganancia"""
    p = b.piece_at(sq)
    att = [VAL[b.piece_at(a).piece_type] or 100 for a in b.attackers(not p.color, sq)]
    if not att: return False
    return not b.attackers(p.color, sq) or min(att) < VAL[p.piece_type]
def tipo(b, m):
    best, sc = info(b); b2 = b.copy(); b2.push(m); _, sc2 = info(b2)
    loss = sc + sc2  # sc2 es para el rival
    cap = b.piece_at(m.to_square) if b.is_capture(m) else None
    pz = b.piece_at(m.from_square)
    sac = pz.piece_type in (2, 3, 4, 5) and colgando(b2, m.to_square) and (not cap or VAL[cap.piece_type] < VAL[pz.piece_type])
    if sac and loss <= 15 and -sc2 >= -60: return "B", loss
    if b2.epd() in BOOK and loss <= 60: return "L", loss
    if best == m.uci() or loss <= 5: return "M", loss
    if loss <= 40: return "G", loss
    if loss <= 100: return "I", loss
    if loss <= 200: return "E", loss
    return "X", loss
def atq_def(b, m):
    b2 = b.copy(); b2.push(m); me = b.turn; sq = m.to_square; a, d = [], []
    for t in b2.attacks(sq):
        p = b2.piece_at(t)
        if not p: continue
        if p.color != me:
            if p.piece_type == 6 or VAL[p.piece_type] >= 3 or not b2.attackers(not me, t): a.append(chess.square_name(t))
        else:
            if p.piece_type != 6 and b2.attackers(not me, t) and t not in [x for x in b.attacks(m.from_square)] or (p.piece_type != 6 and b2.attackers(not me, t) and not b.attackers(me, t)):
                d.append(chess.square_name(t))
    return a[:3], sorted(set(d))[:3]
out = f'analisis_{part}.json'; res = json.load(open(out)) if os.path.exists(out) else {}
jobs = [(vi, wi) for vi, v in enumerate(V) for wi in range(len(v['v']))][part::nparts]
n = 0
for vi, wi in jobs:
    key = f"{vi}:{wi}"
    if key in res: continue
    v = V[vi]; var = v['v'][wi]; tr = v['tr'].split() if v['tr'] else []
    b = chess.Board(); ok = True
    for u in tr: b.push_uci(u)
    an = []
    for u in var['m'].split():
        m = chess.Move.from_uci(u)
        if m not in b.legal_moves: break
        t, loss = tipo(b, m); a, d = atq_def(b, m)
        an.append([t, ",".join(a), ",".join(d)]); b.push(m)
    res[key] = an; n += 1
    if n % 20 == 0:
        json.dump(res, open(out, 'w')); print(n, len(jobs), flush=True)
json.dump(res, open(out, 'w')); E.quit(); print("listo", flush=True)
