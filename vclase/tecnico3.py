# Textos de los "¿Y si…?" y "Cascaritas" versión 3 (ysi3_*.json sobre vc5.json -> vc7.json).
# Cada momento se explica en tres partes, y si no hay una explicación concreta, el momento se descarta:
#   t0 = por qué PARECE buena (la tentación)       -> flecha amarilla de la jugada
#   t1 = qué falla (lo que deja)                    -> se juega en rojo con "??"
#   t2 = el castigo y su golpe (ataque doble, etc.) -> se juega con "!", zoom y casillas rojas
#   t3 = qué se gana al final + lo correcto era…
import chess, json, glob, sys
VAL = {1: 1, 2: 3, 3: 3, 4: 5, 5: 9, 6: 100}
PN = {1: "peón", 2: "caballo", 3: "alfil", 4: "torre", 5: "dama", 6: "rey"}
ART = {1: "el", 2: "el", 3: "el", 4: "la", 5: "la", 6: "el"}
ES = str.maketrans({"N": "C", "B": "A", "R": "T", "Q": "D", "K": "R"})
def es(s): return s if s.startswith("O-O") else s.translate(ES)
def nom(p, sq): return f"{ART[p.piece_type]} {PN[p.piece_type]} de {chess.square_name(sq)}"
def corto(p): return f"{ART[p.piece_type]} {PN[p.piece_type]}"
def color(c): return "blancas" if c else "negras"
def ag(p, mas, fem): return fem if ART[p.piece_type] == "la" else mas
PL = {1: "peones", 2: "caballos", 3: "alfiles", 4: "torres", 5: "damas"}
def lista(tipos):
    from collections import Counter
    c = Counter(tipos); out = []
    for t in sorted(c, key=lambda t: -VAL[t]):
        n = c[t]; out.append((f"{ART[t]} {PN[t]}" if t != 1 else "un peón") if n == 1 else f"{['','','dos','tres','cuatro'][min(n,4)]} {PL[t]}")
    return " y ".join([", ".join(out[:-1]), out[-1]] if len(out) > 1 else out)
M2 = {1: 1, 2: 3, 3: 3, 4: 5, 5: 9, 6: 0}
def mat(b, c): return sum(M2[p.piece_type] for p in b.piece_map().values() if p.color == c)
def defendida(b, sq): p = b.piece_at(sq); return bool(b.attackers(p.color, sq))

def tentacion(b, mv):
    """por qué la jugada parece buena"""
    s = es(b.san(mv)); p = b.piece_at(mv.from_square)
    if b.is_castling(mv): return f"{s}: enrocar parece lo más normal"
    if b.is_capture(mv):
        cap = b.piece_at(mv.to_square) or chess.Piece(chess.PAWN, not b.turn)
        if b.move_stack and b.peek().to_square == mv.to_square: return f"{s} se come {corto(cap)} que le entregaron: parece lo obvio"
        return f"{s} parece que gana {corto(cap)}"
    if b.gives_check(mv): return f"{s} da jaque y parece fuerte"
    if p.piece_type in (2, 3) and chess.square_rank(mv.from_square) in (0, 7): return f"{s} desarrolla {corto(p)}, como manda la teoría"
    b2 = b.copy(); b2.push(mv)
    ataca = [sq for sq in b2.attacks(mv.to_square) if b2.piece_at(sq) and b2.piece_at(sq).color != b.turn and b2.piece_at(sq).piece_type in (2, 3, 4, 5)]
    if ataca: return f"{s} ataca {nom(b2.piece_at(ataca[0]), ataca[0])}"
    if p.piece_type == 1 and chess.square_file(mv.to_square) in (2, 3, 4, 5): return f"{s} gana espacio en el centro"
    if p.piece_type == 5: return f"{s} saca la dama a una casilla activa"
    if p.piece_type == 1: return f"{s} parece un avance útil"
    return f"{s} parece una jugada normal"

def golpe(b2, p0, pv, gan, maxk=7):
    """b2: después del error; p0: primera jugada del castigo. Devuelve (falla, castigo, rojas, flechas) o None"""
    pun = b2.turn; s0 = es(b2.san(p0)); b3 = b2.copy(); b3.push(p0)
    # mate en la línea
    bb = b2.copy()
    for m in pv: bb.push(m)
    if bb.is_checkmate():
        k = bb.king(not pun)
        return ("deja a su rey sin defensa", f"{s0}: empieza un ataque que termina en mate", [k] if k is not None else [], [])
    for j in range(0, min(len(pv), maxk), 2):
        if j >= len(pv): break
        bj = b2.copy()
        for m in pv[:j]: bj.push(m)
        r = nucleo(bj, pv[j], pv[j:])
        if r:
            if j: r = (r[0], f"{s0} y luego {r[1]}", r[2], r[3])
            return r
    return None

def nucleo(b2, p0, pv):
    pun = b2.turn; s0 = es(b2.san(p0)); b3 = b2.copy(); b3.push(p0)
    rojas, fl = [], []
    # pieza sin defensa que se come
    if b2.is_capture(p0):
        v = b2.piece_at(p0.to_square)
        if v and not defendida(b2, p0.to_square):
            return (f"deja {nom(v, p0.to_square)} sin defensa", f"{s0}: {corto(v)} no tenía quién {ag(v,'lo','la')} defendiera", [p0.to_square], [])
    # ataque doble desde la pieza que mueve
    blancos = []
    for sq in b3.attacks(p0.to_square):
        v = b3.piece_at(sq)
        if v and v.color != pun and (v.piece_type == 6 or VAL[v.piece_type] > VAL[b3.piece_at(p0.to_square).piece_type] or not defendida(b3, sq)) and v.piece_type != 1:
            blancos.append(sq)
    if len(blancos) >= 2:
        a, c = blancos[0], blancos[1]
        na, nc = nom(b3.piece_at(a), a), nom(b3.piece_at(c), c)
        if b3.piece_at(c).piece_type == 6: na, nc = nc, na
        va = b3.piece_at(a) if b3.piece_at(a).piece_type != 6 else b3.piece_at(c)
        return (f"deja {na if 'rey' not in na else nc} {ag(va,'expuesto','expuesta')} a un ataque doble", f"{s0}: ataque doble contra {na} y {nc}", blancos[:2],
                [chess.Move(p0.to_square, x).uci() for x in blancos[:2]])
    # ataque descubierto: otra pieza del que castiga ataca ahora algo valioso
    for sq in chess.SQUARES:
        q = b3.piece_at(sq)
        if not q or q.color != pun or sq == p0.to_square or q.piece_type not in (3, 4, 5): continue
        nuevos = [t for t in b3.attacks(sq) if t not in b2.attacks(sq) and b3.piece_at(t) and b3.piece_at(t).color != pun and b3.piece_at(t).piece_type >= 3]
        if nuevos:
            t = nuevos[0]
            return (f"deja {nom(b3.piece_at(t), t)} en una línea abierta", f"{s0}: ataque descubierto; {nom(q, sq)} queda atacando {nom(b3.piece_at(t), t)}", [t], [chess.Move(sq, t).uci()])
    # clavada
    for sq in chess.SQUARES:
        v = b3.piece_at(sq)
        if v and v.color != pun and v.piece_type in (2, 3, 4, 5) and b3.is_pinned(not pun, sq) and sq in b3.attacks(p0.to_square):
            return (f"deja {nom(v, sq)} {ag(v,'clavado','clavada')} contra su rey", f"{s0}: clava {corto(v)} y no se puede mover", [sq], [chess.Move(p0.to_square, sq).uci()])
    # pieza atrapada: la atacan y no tiene casillas seguras
    for sq in b3.attacks(p0.to_square):
        v = b3.piece_at(sq)
        if not v or v.color == pun or v.piece_type not in (2, 3, 4, 5): continue
        nb = b3.copy(); nb.push(chess.Move.null()) if not nb.is_check() else None
        if nb.turn == pun: continue
        salidas = [m for m in nb.legal_moves if m.from_square == sq and not nb.is_attacked_by(pun, m.to_square)]
        if not salidas:
            return (f"deja {nom(v, sq)} sin casillas", f"{s0}: {corto(v)} queda {ag(v,'atrapado','atrapada')}", [sq], [chess.Move(p0.to_square, sq).uci()])
    # amenaza directa sobre algo que se termina ganando
    for sq in b3.attacks(p0.to_square):
        v = b3.piece_at(sq)
        if v and v.color != pun and v.piece_type in (2, 3, 4, 5) and any(m.to_square == sq for m in pv[1:]):
            return (f"no ve la amenaza contra {nom(v, sq)}", f"{s0}: amenaza {corto(v)}, y no hay buena manera de {ag(v,'salvarlo','salvarla')}", [sq], [chess.Move(p0.to_square, sq).uci()])
    return None

def ganancia(gan, mate):
    if mate: return "mate"
    return {1: "un peón", 2: "dos peones", 3: "una pieza", 4: "una pieza y un peón", 5: "una torre", 6: "una torre y un peón", 7: "una torre y dos peones"}.get(gan, "la dama" if gan >= 8 else None)

def pvtxt(b, pv):
    bb = b.copy(); out = []
    for k, m in enumerate(pv):
        n = bb.fullmove_number; out.append((f"{n}." if bb.turn else (f"{n}…" if k == 0 else "")) + es(bb.san(m))); bb.push(m)
    return " ".join(out)

def momento(b, mv, pvu, gan, mate, best, s, quien_pone=None, setm=None, maxk=7):
    """b: posición antes de la jugada natural; mv la jugada natural; pvu castigo"""
    t = tentacion(b, mv)
    if not t: return None
    b2 = b.copy(); b2.push(mv); pv = [chess.Move.from_uci(u) for u in pvu]
    g = golpe(b2, pv[0], pv, gan, maxk)
    if not g: return None
    falla, cast, rojas, fl = g
    # qué gana cada lado: desde la jugada natural hasta que la ganancia se concreta
    seq = [mv] + pv; bb = b.copy(); pun_c = not b.turn; d0 = mat(b, pun_c) - mat(b, not pun_c); gs = []; caps = []
    for m in seq:
        v = bb.piece_at(m.to_square) if bb.is_capture(m) else None
        if bb.is_en_passant(m): v = chess.Piece(chess.PAWN, not bb.turn)
        caps.append((bb.turn, v.piece_type if v else None)); bb.push(m); gs.append(mat(bb, pun_c) - mat(bb, not pun_c) - d0)
    if bb.is_checkmate(): res = "mate"
    else:
        # ganancia ESTABLE: la que queda después de la respuesta del rival (no la de un momento, antes de que recapture)
        st = [(i, min(gs[i], gs[i + 1]) if i + 1 < len(gs) else gs[i]) for i in range(1, len(gs), 2)]
        best_g = max(g for _, g in st); k = next(i for i, g in st if g == best_g)
        if best_g < 2 or k > maxk: return None   # la ganancia tiene que verse pronto: líneas largas no se entienden
        gano = [t for (turn, t) in caps[:k + 1] if t and turn == pun_c]
        dio = [t for (turn, t) in caps[:k + 1] if t and turn != pun_c]
        for tt in list(gano):
            if tt in dio: gano.remove(tt); dio.remove(tt)
        if not gano: return None
        res = (lista(gano) + (f" a cambio de {lista(dio)}" if dio else "")).replace(" de el ", " del ")
        pv = pv[:max(1, k)]
    bestsan = es(b.san(chess.Move.from_uci(best))) if best and chess.Move.from_uci(best) in b.legal_moves else None
    pun = color(b2.turn)
    t3 = (f"Las {pun} dan mate." if res == "mate" else f"Al final las {pun} se quedan con {res}.") + (f" Lo correcto era {bestsan}." if bestsan else "")
    return dict(t0=t + ".", t1=f"Pero {falla}.", t2=cast + ".", t3=t3, res=res,
                tent=mv.uci(), rz=[chess.square_name(x) for x in rojas], fl=fl, pvt=pvtxt(b2, pv), s=s, pc=[m.uci() for m in pv])

if __name__ == "__main__":
    V = json.load(open('vc5.json'))
    R = {}
    for f in glob.glob('ysi3_*.json'): R.update(json.load(open(f)))
    RC = {}
    for f in glob.glob('ysi3c_*.json'): RC.update(json.load(open(f)))
    nx = nc = drop = 0; vistos = set()
    for key, r in R.items():
        vi, wi = map(int, key.split(":")); v = V[vi]; var = v['v'][wi]; tr = v['tr'].split() if v['tr'] else []; full = tr + var['m'].split()
        X = []
        for x in r['x']:
            b = chess.Board()
            for u in full[:x['at']]: b.push_uci(u)
            m = momento(b, chess.Move.from_uci(x['m']), x['p'], x['gan'], x.get('mate'), x.get('best'), x.get('s22', x['s']))
            if not m: drop += 1; continue
            kk = (b.board_fen(), x['m'])
            if kk in vistos: continue
            vistos.add(kk); quien = color(b.turn)
            m.update(at=x['at'], m=x['m'], p=m.pop('pc'), quien=quien); X.append(m); nx += 1
        C = []
        for c in r['c'] + RC.get(key, {}).get('c', []):
            if C: break
            b = chess.Board()
            for u in full[:c['at']]: b.push_uci(u)
            setm = chess.Move.from_uci(c['set']); yo = color(b.turn); sset = es(b.san(setm)); b1 = b.copy(); b1.push(setm)
            m = momento(b1, chess.Move.from_uci(c['m']), c['p'], c['gan'], c.get('mate'), c.get('best'), c.get('s22', c['s']))
            if not m: drop += 1; continue
            kk = (b.board_fen(), c['set'], c['m'])
            if kk in vistos: continue
            vistos.add(kk)
            m.update(at=c['at'], set=c['set'], m=c['m'], p=m.pop('pc'), enlinea=c['enlinea'], yo=yo,
                     t00=f"Celada para las {yo}: juegas {sset}, una jugada sana{' (la de la línea)' if c['enlinea'] else ''}, y le tiendes una celada al rival.")
            C.append(m); nc += 1
        var['x'] = X; var['c'] = C
    for v in V:
        for wi, var in enumerate(v['v']):
            if f"{V.index(v)}:{wi}" not in R: var.pop('x', None); var.pop('c', None)
    json.dump(V, open('vc7.json', 'w'), ensure_ascii=False, separators=(",", ":"))
    print("¿y si?", nx, "cascaritas", nc, "descartados por no tener explicación concreta", drop)
