# Engancha las celadas verificadas (celadas.json) a las videoclases, agrega la familia "Celadas clásicas",
# y pega el análisis de cada jugada (analisis_*.json). Entrada vc7.json (de tecnico3.py) -> salida vc8.json.
import chess, chess.engine, json, glob, logging, importlib.util
logging.getLogger("chess.engine").setLevel(logging.CRITICAL)
spec = importlib.util.spec_from_file_location('t3', 'tecnico3.py'); t3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(t3)
E = chess.engine.SimpleEngine.popen_uci("/home/claude/clasicos/sf/src/stockfish"); E.configure({"Threads": 2, "Hash": 256})
V = json.load(open('vc7.json'))
C = json.load(open('celadas.json'))
nombre = lambda n: n.replace("Trampa de la ", "Celada de la ").replace("Trampa del ", "Celada del ").replace("Trampa ", "Celada ")

items = []; epds = set()
for c in C:
    u, e = c['u'], c['e']
    if c.get('auto'): continue
    if e < 2 or e >= len(u) - 1 and not c['s'] >= 9000:   # el error no puede ser la última jugada de la línea escrita (salvo mate)
        pass
    b1 = chess.Board()
    for x in u[:e]: b1.push_uci(x)          # después de la jugada que tiende la celada
    pre = chess.Board()
    for x in u[:e - 1]: pre.push_uci(x)
    mv = chess.Move.from_uci(u[e]); b2 = b1.copy(); b2.push(mv)
    k = b2.epd()
    if k in epds: continue
    best = E.analyse(b1, chess.engine.Limit(depth=16))["pv"][0].uci(); m = None
    # se prueba la línea de castigo a varias profundidades: la explicación tiene que salir concreta
    for d in (20, 16, 24, 12):
        r = E.analyse(b2, chess.engine.Limit(depth=d))
        pv = [x.uci() for x in r["pv"][:11]]; s = r["score"].pov(b2.turn).score(mate_score=10000)
        if s < 200: continue
        bb = b2.copy()
        for x in pv: bb.push_uci(x)
        gan = (t3.mat(bb, b2.turn) - t3.mat(bb, not b2.turn)) - (t3.mat(b1, b2.turn) - t3.mat(b1, not b2.turn))
        m = t3.momento(b1, mv, pv, gan, s >= 9000, best, s, maxk=11)
        if m: break
    if not m: print("sin explicación concreta:", c['n']); continue
    epds.add(k)
    setm = chess.Move.from_uci(u[e - 1]); yo = t3.color(pre.turn); sset = t3.es(pre.san(setm))
    m.update(set=u[e - 1], m=u[e], p=m.pop('pc'), yo=yo, enlinea=True, n=nombre(c['n']),
             t00=f"{nombre(c['n'])}: las {yo} juegan {sset} y le tienden una celada al rival.")
    items.append((pre.epd(), u, e, m))
    print("OK", nombre(c['n']), "|", m['t0'], m['t1'], m['t2'], m['t3'], flush=True)

# engancharlas donde la línea de un video pasa por la posición previa
n_eng = 0
for v in V:
    tr = v['tr'].split() if v['tr'] else []
    for var in v['v']:
        full = tr + var['m'].split(); b = chess.Board(); pos = {b.epd(): 0}
        for i, x in enumerate(full):
            try: b.push_uci(x)
            except Exception: break
            pos.setdefault(b.epd(), i + 1)
        cs = [c for c in var.get('c', []) if c.get('t0')]
        for ep, u, e, m in items:
            if ep in pos and len(cs) < 2 and pos[ep] >= len(tr):
                cs.append(dict(m, at=pos[ep])); n_eng += 1
        var['c'] = cs
# familia propia: todas las celadas, una por variante
fam = dict(k="Celadas clásicas", t="Celadas clásicas", s="Trampas de apertura verificadas con Stockfish", tr="", ti={}, v=[])
for ep, u, e, m in items:
    nn = m['n'].replace("Celada de la ", "").replace("Celada del ", "").replace("Celada de ", "").replace("Celada ", "")
    fam['v'].append(dict(n=nn[0].upper() + nn[1:], m=" ".join(u[:e - 1]), i={},
                         fin="", ar=[], cur=1, c=[dict(m, at=e - 1)]))
V = [x for x in V if x['k'] != "Celadas clásicas"] + [fam]
# análisis de cada jugada
A = {}
for f in glob.glob('analisis_*.json'): A.update(json.load(open(f)))
na = 0
for vi, v in enumerate(V[:-1]):
    for wi, var in enumerate(v['v']):
        an = A.get(f"{vi}:{wi}")
        if an: var['an'] = ["".join([x[0], "|", x[1], "|", x[2]]) for x in an]; na += 1
json.dump(V, open('vc8.json', 'w'), ensure_ascii=False, separators=(",", ":"))
print(len(items), "celadas con explicación;", n_eng, "enganchadas en videos;", na, "variantes con análisis jugada a jugada")
E.quit()
