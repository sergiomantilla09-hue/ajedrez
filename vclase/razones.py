# Por qué se juega cada jugada + evaluación de cada posición (DISENO 5.4k). Entrada/salida vc8.json.
#   rz: razón corta en español para ALGUNAS jugadas (cada 2–3 jugadas, las más instructivas)
#   ev: evaluación de Stockfish (prof. 12) después de cada jugada, en centipeones desde las blancas (±999 = mate)
#   e0: evaluación al empezar la variante
import chess, chess.engine, json, logging, sys
logging.getLogger("chess.engine").setLevel(logging.CRITICAL)
E = chess.engine.SimpleEngine.popen_uci("/home/claude/clasicos/sf/src/stockfish"); E.configure({"Threads": 2, "Hash": 256})
PN = {1: "peón", 2: "caballo", 3: "alfil", 4: "torre", 5: "dama", 6: "rey"}
ART = {1: "el", 2: "el", 3: "el", 4: "la", 5: "la", 6: "el"}
VAL = {1: 1, 2: 3, 3: 3, 4: 5, 5: 9, 6: 100}
def nom(p, sq): return f"{ART[p.piece_type]} {PN[p.piece_type]} de {chess.square_name(sq)}" if p.piece_type != 6 else "el rey"
def al(t): return ("al " + t[3:]) if t.startswith("el ") else ("a " + t)
CACHE = {}
def ev(b):
    k = b.epd()
    if k not in CACHE:
        if b.is_checkmate(): CACHE[k] = -999 if b.turn else 999
        elif b.is_game_over(): CACHE[k] = 0
        else:
            s = E.analyse(b, chess.engine.Limit(depth=12))["score"].white().score(mate_score=100000)
            CACHE[k] = max(-999, min(999, s))
    return CACHE[k]
CENTRO = {chess.D4, chess.E4, chess.D5, chess.E5}
DESARR = {chess.C3, chess.F3, chess.C6, chess.F6, chess.D2, chess.D7, chess.E2, chess.E7}
def razon(b, m):
    """(puntaje, texto) de por qué la jugada es útil; puntaje 0 = nada que decir"""
    me = b.turn; p = b.piece_at(m.from_square); b2 = b.copy(); b2.push(m); to = m.to_square; extra = ""
    ata = [t for t in b2.attacks(to) if b2.piece_at(t) and b2.piece_at(t).color != me and (b2.piece_at(t).piece_type >= 3 or not b2.attackers(not me, t))]
    if ata:
        t = max(ata, key=lambda x: VAL[b2.piece_at(x).piece_type]); extra = " y ataca " + al(nom(b2.piece_at(t), t)).replace("a el ", "al ")
    if b.is_castling(m): return 5, "enroca: el rey queda a salvo y la torre entra en juego"
    if b.is_capture(m):
        c = b.piece_at(to) or chess.Piece(chess.PAWN, not me)
        if b.move_stack and b.peek().to_square == to: return 2, f"recupera {ART[c.piece_type]} {PN[c.piece_type]}"
        if not b2.attackers(not me, to) or VAL[c.piece_type] > VAL[p.piece_type]: return 5, f"gana {ART[c.piece_type]} {PN[c.piece_type]}"
        return 3, f"cambia {ART[p.piece_type]} {PN[p.piece_type]} por {ART[c.piece_type]} {PN[c.piece_type]}"
    for t in chess.SQUARES:
        v = b2.piece_at(t)
        if v and v.color != me and v.piece_type in (2, 3, 4, 5) and b2.is_pinned(not me, t) and t in b2.attacks(to):
            return 4, f"clava {ART[v.piece_type]} {PN[v.piece_type]} contra su rey"
    if ata and max(VAL[b2.piece_at(t).piece_type] for t in ata) >= 5: return 4, extra[3:]
    if p.piece_type in (2, 3) and chess.square_rank(m.from_square) in (0, 7):
        if p.piece_type == 3 and to in (chess.G2, chess.B2, chess.G7, chess.B7): return 4, "fianchetto: el alfil apunta por la diagonal larga"
        if p.piece_type == 2 and to in DESARR: return 3, "desarrolla el caballo hacia el centro" + extra
        return 3, f"desarrolla el {PN[p.piece_type]}" + extra
    if p.piece_type == 1:
        if to in CENTRO and chess.square_rank(m.from_square) in (1, 6): return 3, "toma el centro" + extra
        if chess.square_file(to) == 2 and chess.square_rank(m.from_square) in (1, 6): return 3, "pelea por el centro desde el flanco"
        if extra: return 4, "avanza el peón" + extra
        k = b2.king(me)
        if chess.square_file(to) in (3, 4) and chess.square_rank(m.from_square) in (1, 6): return 2, "abre paso al alfil"
    if p.piece_type == 4:
        f = chess.square_file(to)
        if not any(b2.piece_at(chess.square(f, r)) and b2.piece_at(chess.square(f, r)).piece_type == 1 for r in range(8)): return 3, "la torre ocupa la columna abierta"
    # prepara el enroque corto: ya no queda nada entre el rey y la torre
    k = b.king(me); r0 = 0 if me else 7
    if k == chess.square(4, r0) and b2.has_kingside_castling_rights(me):
        libre = lambda bb: all(not bb.piece_at(chess.square(f, r0)) for f in (5, 6))
        if libre(b2) and not libre(b): return 3, "deja listo el enroque"
    defi = [t for t in b2.attacks(to) if b2.piece_at(t) and b2.piece_at(t).color == me and b2.piece_at(t).piece_type != 6 and b2.attackers(not me, t) and not b.attackers(me, t)]
    if defi: return 2, "defiende " + al(nom(b2.piece_at(defi[0]), defi[0])).replace("a el ", "al ")
    if extra: return 3, extra[3:]
    return 0, ""

V = json.load(open('vc8.json')); nr = nm = 0
for v in V:
    tr = v['tr'].split() if v['tr'] else []
    for var in v['v']:
        b = chess.Board(); ok = True
        for u in tr: b.push_uci(u)
        e0 = ev(b); evs = []; rzs = []; last = -9
        caps_largas = var.get('i') or {}
        for i, u in enumerate(var['m'].split()):
            m = chess.Move.from_uci(u)
            if m not in b.legal_moves: break
            sc, tx = razon(b, m)
            ply = len(tr) + i
            if str(ply) in caps_largas or str(i) in caps_largas: sc = 0   # ya tiene comentario escrito a mano
            if tx and (sc >= 5 or (sc >= 3 and i - last >= 2)):
                rzs.append(tx[0].upper() + tx[1:] + "."); last = i; nr += 1
            else: rzs.append("")
            b.push(m); evs.append(ev(b)); nm += 1
        var['rz'] = rzs; var['ev'] = evs; var['e0'] = e0
json.dump(V, open('vc8.json', 'w'), ensure_ascii=False, separators=(",", ":"))
print(nr, "razones para", nm, "jugadas"); E.quit()
