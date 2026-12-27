# CELADAS (antes "cascaritas"): repertorio de trampas clásicas de apertura, verificadas con Stockfish,
# y enganchadas a las videoclases donde la línea pasa por la misma posición. Reglas en DISENO.md 5.4d.
# Fuentes: las 20 trampas de Castígalos (castigalos/) + celadas clásicas conocidas de la teoría.
# Cada celada: (nombre, jugadas en notación inglesa, índice de la jugada-error (0 = primera jugada)).
import chess, chess.engine, json, re, logging, importlib.util
logging.getLogger("chess.engine").setLevel(logging.CRITICAL)
spec = importlib.util.spec_from_file_location('t3', 'tecnico3.py'); t3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(t3)
E = chess.engine.SimpleEngine.popen_uci("/home/claude/clasicos/sf/src/stockfish"); E.configure({"Threads": 2, "Hash": 256})

CLASICAS = [
 ("Mate del Pastor", "e4 e5 Bc4 Nc6 Qh5 Nf6 Qxf7#", 5),
 ("Mate de Légal", "e4 e5 Nf3 d6 Bc4 Bg4 Nc3 g6 Nxe5 Bxd1 Bxf7+ Ke7 Nd5#", 9),
 ("Celada del Elefante", "d4 d5 c4 e6 Nc3 Nf6 Bg5 Nbd7 cxd5 exd5 Nxd5 Nxd5 Bxd8 Bb4+ Qd2 Bxd2+ Kxd2 Kxd8", 10),
 ("Celada siberiana", "e4 c5 d4 cxd4 c3 dxc3 Nxc3 Nc6 Nf3 e6 Bc4 Qc7 O-O Nf6 Qe2 Ng4 h3 Nd4 Nxd4 Qh2#", 16),
 ("Arca de Noé", "e4 e5 Nf3 Nc6 Bb5 a6 Ba4 d6 d4 b5 Bb3 Nxd4 Nxd4 exd4 Qxd4 c5 Qd5 Be6 Qc6+ Bd7 Qd5 c4", 14),
 ("Celada de Lasker (Albin)", "d4 d5 c4 e5 dxe5 d4 e3 Bb4+ Bd2 dxe3 Bxb4 exf2+ Ke2 fxg1=N+ Ke1 Qh4+", 10),
 ("Celada de Blackburne (Shilling)", "e4 e5 Nf3 Nc6 Bc4 Nd4 Nxe5 Qg5 Nxf7 Qxg2 Rf1 Qxe4+ Be2 Nf3#", 6),
 ("Celada de la caña de pescar", "e4 e5 Nf3 Nc6 Bb5 Nf6 O-O Ng4 h3 h5 hxg4 hxg4 Ne1 Qh4 f3 g3", 10),
 ("Celada de Englund", "d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Bc3 Bb4 Qd2 Bxc3 Qxc3 Qc1#", 10),
 ("Celada de Mortimer", "e4 e5 Nf3 Nc6 Bb5 Nf6 d3 Ne7 Nxe5 c6 Ba4 Qa5+ Nc3 Qxe5", 8),
 ("Celada de Kieninger (Budapest)", "d4 Nf6 c4 e5 dxe5 Ng4 Bf4 Nc6 Nf3 Bb4+ Nbd2 Qe7 a3 Ngxe5 axb4 Nd3#", 14),
 ("Celada de la Petrov", "e4 e5 Nf3 Nf6 Nxe5 Nxe4 Qe2 Nf6 Nc6+", 7),
 ("Mate ahogado de la Caro-Kann", "e4 c6 d4 d5 Nc3 dxe4 Nxe4 Nd7 Qe2 Ngf6 Nd6#", 9),
 ("Celada del Gambito de Dama aceptado", "d4 d5 c4 dxc4 e3 b5 a4 c6 axb5 cxb5 Qf3", 5),
 ("Celada de la Francesa (avance)", "e4 e6 d4 d5 e5 c5 c3 Nc6 Nf3 Qb6 Bd3 cxd4 cxd4 Nxd4 Nxd4 Qxd4 Bb5+", 13),
 ("Celada de la Damiano", "e4 e5 Nf3 f6 Nxe5 fxe5 Qh5+ Ke7 Qxe5+ Kf7 Bc4+", 5),
 ("Celada de la Philidor", "e4 e5 Nf3 d6 d4 Nd7 Bc4 Be7 dxe5 dxe5 Qd5", 9),
 ("Celada del Gambito de Rey rehusado", "e4 e5 f4 Bc5 fxe5 Qh4+ g3 Qxe4+", 4),
 ("Celada de From (Bird)", "f4 e5 fxe5 d6 exd6 Bxd6 Nc3 Qh4+ g3 Qxg3+ hxg3 Bxg3#", 6),
 ("Celada de la Holandesa", "d4 f5 Bg5 h6 Bh4 g5 Bg3 f4 e3 h5 Bd3 Rh6 Qxh5+ Rxh5 Bg6#", 11),
 ("Celada de la Owen", "e4 b6 d4 Bb7 Bd3 f5 exf5 Bxg2 Qh5+ g6 fxg6 Nf6 gxh7+ Nxh5 Bg6#", 11),
 ("Celada de Stafford", "e4 e5 Nf3 Nf6 Nxe5 Nc6 Nxc6 dxc6 d3 Bc5 Bg5 Nxe4 Bxd8 Bxf2+ Ke2 Bg4#", 10),
 ("Celada de Tarrasch (Española abierta)", "e4 e5 Nf3 Nc6 Bb5 a6 Ba4 Nf6 O-O Nxe4 d4 b5 Bb3 d5 dxe5 Be6 c3 Be7 Re1 O-O Nd4 Qd7 Nxe6 fxe6 Rxe4 dxe4 Qxd7", 21),
 ("Celada de Würzburger (Vienesa)", "e4 e5 Nc3 Nf6 f4 d5 d3 dxe4 fxe5 Ng4 d4 e3 Bc4 Nf2 Qf3 Nxh1", 13),
 ("Celada de Fajarowicz", "d4 Nf6 c4 e5 dxe5 Ne4 Qc2 Bb4+ Nd2 d5 exd6 Bf5 Qa4+ Nc6 dxc7 Qxc7", 99),
 ("Celada Magnus Smith", "e4 c5 Nf3 Nc6 d4 cxd4 Nxd4 Nf6 Nc3 d6 Bc4 g6 Nxc6 bxc6 e5 Ng4 exd6 Bg7 Bxf7+", 99),
 ("Celada de Rubinstein", "d4 d5 c4 e6 Nc3 Nf6 Bg5 Be7 e3 O-O Nf3 Nbd7 Rc1 c6 Bd3 dxc4 Bxc4 Nd5 Bxe7 Qxe7 Ne4 N5f6 Nxf6+ Nxf6 O-O e5", 99),
 ("Celada del Gambito Escocés", "e4 e5 Nf3 Nc6 d4 exd4 Bc4 Bc5 c3 dxc3 Bxf7+ Kxf7 Qd5+ Kf8 Qxc5+", 99),
 ("Celada del Alfil envenenado (Siciliana)", "e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 a6 Bg5 e6 f4 Qb6 Qd2 Qxb2 Rb1 Qa3 e5 dxe5 fxe5 Nfd7 Ne4 Qxa2 Rd1", 99),
 ("Celada de la Escandinava", "e4 d5 exd5 Qxd5 Nc3 Qa5 d4 Nf6 Nf3 Bg4 h3 Bh5 g4 Bg6 Ne5 e6 h4 Bb4 Bd2 Ne4 Nxe4 Qxe5", 99),
 ("Celada de la Eslava", "d4 d5 c4 c6 Nf3 Nf6 Nc3 dxc4 e4 b5 e5 Nd5 a4 e6 axb5 Nxc3 bxc3 cxb5 Ng5 Bb7 Qh5 g6 Qg4 Be7 Nxe6", 99),
 ("Celada de la Alekhine", "e4 Nf6 e5 Nd5 c4 Nb6 c5 Nd5 Bc4 e6 Nc3 d6 Nxd5 exd5 Bxd5 c6 Bxf7+ Kxf7 Qf3+", 99),
 ("Celada del Gambito Budapest (Rubinstein)", "d4 Nf6 c4 e5 dxe5 Ng4 Bf4 Nc6 Nf3 Bb4+ Nc3 Qe7 Qd5 f6 exf6 Nxf6 Qd3 d5", 99),
 ("Celada de la Inglesa", "c4 e5 Nc3 Nf6 g3 d5 cxd5 Nxd5 Bg2 Nb6 d3 Be7 Nf3 Nc6 O-O O-O Be3 f5 Rc1 Kh8 Na4 Nxa4 Qxa4", 99),
 ("Celada de la Italiana (Greco)", "e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d4 exd4 cxd4 Bb4+ Nc3 Nxe4 O-O Nxc3 bxc3 Bxc3 Qb3 Bxa1 Bxf7+ Kf8 Bg5 Ne7 Ne5 Bxd4 Bg6 d5 Qf3+ Bf5 Bxf5 Bxe5 Be6+ Bf6 Bxf6 gxf6 Qxf6+ Ke8 Qf7#", 99),
 ("Celada de Monticelli", "d4 Nf6 c4 e6 Nf3 b6 g3 Bb7 Bg2 Bb4+ Bd2 Bxd2+ Qxd2 O-O Nc3 Ne4 Qc2 Nxc3 Ng5 Ne4 Bxe4 Bxe4 Qxe4 Qxg5 Qxa8", 17),
 ("Celada de la Siciliana Dragón", "e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 g6 Be3 Bg7 f3 O-O Qd2 Nc6 Bc4 Bd7 O-O-O Qa5 Bb3 Rfc8 h4 Ne5 Kb1 Nc4 Bxc4 Rxc4 Nb3 Qc7 Bd4 b5 h5 b4 Nd5 Nxd5 Bxg7 Kxg7 exd5", 99),
 ("Celada del Gambito Evans", "e4 e5 Nf3 Nc6 Bc4 Bc5 b4 Bxb4 c3 Ba5 d4 exd4 O-O dxc3 Qb3 Qf6 e5 Qg6 Nxc3 Nge7 Ba3 O-O Rad1", 99),
 ("Celada de la Londres", "d4 d5 Bf4 c5 e3 Nc6 c3 Qb6 Qb3 c4 Qc2 Bf5 Qxf5", 11),
 ("Celada de la Pirc", "e4 d6 d4 Nf6 Nc3 g6 Bc4 Bg7 Qe2 Nc6 e5 Nxd4 exf6 Nxe2 fxg7 Rg8 Ngxe2", 99),
 ("Celada de Halosar (Blackmar-Diemer)", "d4 d5 e4 dxe4 Nc3 Nf6 f3 exf3 Qxf3 Bg4 Qxb7 Nbd7 Qxa8", 99),
 ("Mate del Loco", "f3 e5 g4 Qh4#", 2),
 ("Mate del Pastor con Df3", "e4 e5 Qh5 Nc6 Bc4 g6 Qf3 Nd4 Qxf7#", 7),
 ("Celada de Blackburne (Nxf7)", "e4 e5 Nf3 Nc6 Bc4 Nd4 Nxe5 Qg5 Nxf7 Qxg2 Rf1 Qxe4+ Be2 Nf3#", 8),
 ("Celada de Rubinstein (Cuatro Caballos)", "e4 e5 Nf3 Nc6 Nc3 Nf6 Bb5 Nd4 Nxe5 Qe7 Nf3 Nxb5 Nxb5 Qxe4+", 10),
 ("Celada de la Grob", "g4 d5 Bg2 Bxg4 c4 dxc4 Bxb7 Nd7 Bxa8 Qxa8", 5),
 ("Celada de la Catalana", "d4 Nf6 c4 e6 g3 d5 Bg2 dxc4 Nf3 b5 a4 c6 axb5 cxb5 Ne5 Nd5 Nxc4", 9),
 ("Celada de la Holandesa (Dh5)", "d4 f5 Nc3 Nf6 Bg5 e6 e4 fxe4 Nxe4 Be7 Bxf6 Bxf6 Nf3 b6 Bd3 Bb7 Ne5 O-O Qh5 g6 Nxg6 hxg6 Qxg6", 17),
 ("Celada de la Nimzo-India", "d4 Nf6 c4 e6 Nc3 Bb4 Qc2 O-O a3 Bxc3+ Qxc3 b6 Bg5 Bb7 f3 h6 Bh4 d5 e3 Nbd7 cxd5 Nxd5 Bxd8 Nxc3", 99),
]
# Las marcadas con 99 aún no tienen el error ubicado: se busca automáticamente la jugada del bando que cae.

def san_a_uci(s):
    b = chess.Board(); out = []
    for t in s.split():
        try: m = b.parse_san(t)
        except Exception: return None
        out.append(m.uci()); b.push(m)
    return out

def ev(b, d):
    r = E.analyse(b, chess.engine.Limit(depth=d)); return r["score"].pov(b.turn).score(mate_score=10000), r

def ubicar(ucis):
    """busca la jugada-error: la primera jugada después de la cual el rival queda +2 o más (y antes estaba parejo)"""
    b = chess.Board(); prev = 0
    for i, u in enumerate(ucis):
        b0 = b.copy(); b.push_uci(u)
        if i < 4: continue
        s, _ = ev(b, 14)     # para el que mueve ahora (el que castiga)
        before, _ = ev(b0, 14)
        if s >= 200 and before > -120: return i
    return None

def verificar(ucis, e):
    """la celada vale si tras el error el que castiga queda +2 (profundidad 20) y la línea se juega entera"""
    b = chess.Board()
    for u in ucis[:e + 1]: b.push_uci(u)
    s, r = ev(b, 20)
    return s >= 200, s, (r["pv"][0].uci() if r.get("pv") else None)

def cargar_castigalos():
    src = open('/home/claude/ajedrez/index.html', encoding='utf-8').read()
    i = src.index("const CAS=") + len("const CAS="); j = src.index("];", i) + 1
    return [(r[2], r[5], r[4] - 1) for r in json.loads(src[i:j])]

def principal():
    todas = []
    for nombre, mov, e in cargar_castigalos():
        todas.append((nombre, mov.split(), e))
    for nombre, san, e in CLASICAS:
        u = san_a_uci(san)
        if not u: print("ILEGAL", nombre); continue
        todas.append((nombre, u, e))
    vistos = set(); buenas = []
    for nombre, u, e in todas:
        auto = False
        if e == 98 or e >= len(u) - 1:
            e = ubicar(u); auto = True
            if e is None: print("sin error claro:", nombre); continue
        k = (tuple(u[:e + 1]))
        if k in vistos: continue
        vistos.add(k)
        ok, s, best = verificar(u, e)
        if not ok: print("NO se sostiene con Stockfish:", nombre, s); continue
        buenas.append(dict(n=nombre, u=u, e=e, s=s, auto=auto))
        print("OK", nombre, "error en", e, chess.Board().variation_san([chess.Move.from_uci(x) for x in u[:e + 1]])[-25:], s, flush=True)
    json.dump(buenas, open('celadas.json', 'w'), ensure_ascii=False)
    print(len(buenas), "celadas verificadas")

if __name__ == "__main__":
    principal(); E.quit()
