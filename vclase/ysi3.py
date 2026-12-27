# "¿Y si…?" y "Cascaritas", versión 3 (reglas en DISENO.md 5.4d).
#
# ¿Y SI…?  Cualquiera de los dos lados juega algo que PARECE natural y es un error.
#   - Natural: está entre las 6 primeras de Stockfish a profundidad 3, o es una captura / un enroque;
#     y a primera vista (profundidad 1) no pierde más de 0,6 peones frente a lo mejor.
#   - Error con castigo claro: a profundidad 16 pierde al menos 1,5 peones; el castigo es único
#     (la mejor respuesta saca al menos 1 peón más que la segunda); y al final de la línea de castigo
#     el que castiga tiene MÁS MATERIAL que antes del error (o da mate).
#   - Confirmado a profundidad 22 con Stockfish y por el segundo motor (Lozza, profundidad 10).
#
# CASCARITA  Solo si TU jugada crea la tentación:
#   - tu jugada es sana (a profundidad 16 no pierde más de 0,4);
#   - la respuesta del rival es de las 2 más naturales y es un error como los de arriba;
#   - antes de tu jugada esa respuesta NO era un error (o ni siquiera se podía jugar);
#   - y es tentadora: captura algo, da jaque o es la primera opción a primera vista.
import chess, chess.engine, json, sys, logging
logging.getLogger("chess.engine").setLevel(logging.CRITICAL)
part, nparts = int(sys.argv[1]), int(sys.argv[2])
V = json.load(open('vc5.json'))
E = chess.engine.SimpleEngine.popen_uci("/home/claude/clasicos/sf/src/stockfish"); E.configure({"Threads": 1, "Hash": 128})
L = chess.engine.SimpleEngine.popen_uci(["node", "/home/claude/ajedrez/lozza.js"])
VAL = {1: 1, 2: 3, 3: 3, 4: 5, 5: 9, 6: 0}
def mat(b, c): return sum(VAL[p.piece_type] for p in b.piece_map().values() if p.color == c)
def sc(r, c): return r["score"].pov(c).score(mate_score=10000)
def ev(b, d): return sc(E.analyse(b, chess.engine.Limit(depth=d)), b.turn)
def top(b, d, n):
    return [(x["pv"][0], sc(x, b.turn)) for x in E.analyse(b, chess.engine.Limit(depth=d), multipv=n)]
def after(b, m): b2 = b.copy(); b2.push(m); return b2

def candidatos(b):
    c = [m for m, _ in top(b, 3, 6)]
    for m in b.legal_moves:
        if (b.is_capture(m) or b.is_castling(m)) and m not in c: c.append(m)
    return c

def castigo(b, mv, best_short, best_long, deep=16):
    """mv (del que mueve en b) parece bien y es error claro? -> dict o None"""
    me = b.turn; b2 = after(b, mv)
    if b2.is_game_over(): return None
    short = -ev(b2, 1)
    if best_short - short > 60: return None                       # la primera mirada ya lo ve: no es natural
    r = E.analyse(b2, chess.engine.Limit(depth=deep), multipv=2)
    s1 = sc(r[0], b2.turn); s2 = sc(r[1], b2.turn) if len(r) > 1 else -10000
    loss = best_long + s1
    if loss < 150 or s1 < 150 or s1 - s2 < 100: return None
    pv = r[0]["pv"][:9]
    # al final de la línea de castigo, el que castiga tiene más material que antes del error (o hay mate)
    b3 = b2.copy(); ok = True
    for m in pv:
        if m not in b3.legal_moves: ok = False; break
        b3.push(m)
    if not ok: return None
    gan = (mat(b3, not me) - mat(b3, me)) - (mat(b, not me) - mat(b, me))
    if not (b3.is_checkmate() or gan >= 1): return None
    if len(pv) % 2 == 0: pv = pv[:-1]
    return dict(loss=loss, s=s1, p=[m.uci() for m in pv], gan=gan, mate=b3.is_checkmate() or s1 >= 9000)

def confirmar(b, mv):
    """profundidad 22 con Stockfish y segunda opinión de Lozza"""
    b2 = after(b, mv)
    best = ev(b, 22); s = ev(b2, 22)
    if best + s < 150 or s < 150: return None
    try:
        L.send_line("ucinewgame") if hasattr(L, "send_line") else None
        lz = sc(L.analyse(b2, chess.engine.Limit(depth=10)), b2.turn)
    except Exception:
        lz = None
    if lz is not None and lz < 100: return None
    return dict(s22=s, lozza=lz)

def es_error_sin(b, rp):
    """antes de tu jugada (si pasaras el turno), ¿esa respuesta ya era un error? (o no se podía jugar)"""
    if b.is_check(): return False
    nb = b.copy(); nb.push(chess.Move.null())
    if rp not in nb.legal_moves: return False
    best = ev(nb, 14); s = ev(after(nb, rp), 14)
    return best + s >= 120

jobs = []
for vi, v in enumerate(V):
    if v['k'].startswith('eco:'): continue
    for wi, var in enumerate(v['v']):
        if var.get('cur'): jobs.append((vi, wi))
jobs = jobs[part::nparts]
import os
res = json.load(open(f'ysi3_{part}.json')) if os.path.exists(f'ysi3_{part}.json') else {}
for vi, wi in jobs:
    if f"{vi}:{wi}" in res: continue
    v = V[vi]; var = v['v'][wi]; tr = v['tr'].split() if v['tr'] else []; full = tr + var['m'].split()
    b = chess.Board(); ysi = []; casc = []
    for idx, u in enumerate(full):
        if 4 <= idx <= 18 and not b.is_game_over():
            line = chess.Move.from_uci(u)
            cands = candidatos(b)
            best_short = max(-ev(after(b, m), 1) for m in cands)
            tops = top(b, 15, 1); best_long = tops[0][1]; bestmv = tops[0][0]
            for rank, mv in enumerate(cands):
                if mv == line or mv == bestmv: continue
                r = castigo(b, mv, best_short, best_long)
                if r: r.update(at=idx, m=mv.uci(), rank=rank, cap=b.is_capture(mv), best=bestmv.uci()); ysi.append(r)
            if idx <= 16:
                sanas = [line] + [m for m, _ in top(b, 14, 2) if m != line][:1]
                for m in sanas:
                    b1 = after(b, m)
                    if b1.is_game_over() or best_long + ev(b1, 16) > 40: continue
                    rc = top(b1, 3, 3)
                    bs = max(-ev(after(b1, x), 1) for x, _ in rc)
                    t1 = top(b1, 15, 1); bl = t1[0][1]
                    for rank, (rp, _) in enumerate(rc[:2]):
                        if not (b1.is_capture(rp) or b1.gives_check(rp) or rank == 0): continue
                        r = castigo(b1, rp, bs, bl)
                        if not r or es_error_sin(b, rp): continue
                        r.update(at=idx, set=m.uci(), m=rp.uci(), rank=rank, enlinea=(m == line), cap=b1.is_capture(rp), best=t1[0][0].uci())
                        casc.append(r)
        b.push_uci(u)
    # elegir: lo más natural primero (capturas tentadoras y primeras opciones), luego lo que más gana
    def board_at(at):
        bb = chess.Board()
        for x in full[:at]: bb.push_uci(x)
        return bb
    ysi.sort(key=lambda f: (f['rank'] > 2 and not f['cap'], -f['gan'], -f['loss']))
    pick = []; ats = set(); ms = set()
    for f in ysi:
        if f['at'] in ats or f['m'] in ms: continue
        c = confirmar(board_at(f['at']), chess.Move.from_uci(f['m']))
        if not c: continue
        f.update(c); ms.add(f['m']); pick.append(f); ats.add(f['at'])
        if len(pick) >= 2: break
    casc.sort(key=lambda f: (not f['cap'], f['rank'], not f['enlinea'], -f['gan']))
    cpick = []
    for c in casc:
        if c['at'] in ats: continue
        b1 = board_at(c['at']); b1.push_uci(c['set'])
        k = confirmar(b1, chess.Move.from_uci(c['m']))
        if k: c.update(k); cpick.append(c); break
    res[f"{vi}:{wi}"] = dict(x=sorted(pick, key=lambda f: f['at']), c=cpick)
    print(v['k'], '/', var['n'], 'ysi', [(f['at'], f['m'], f['gan']) for f in pick], 'casc', [(c['at'], c['set'], c['m'], c['gan']) for c in cpick], flush=True)
    json.dump(res, open(f'ysi3_{part}.json', 'w'))
E.quit(); L.quit(); print("listo")
