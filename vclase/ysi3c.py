# Búsqueda AMPLIA de cascaritas (mismas reglas de ysi3.py, más jugadas revisadas):
# tus 3 mejores jugadas sanas en cada posición y las 4 respuestas más naturales del rival.
import sys, json, os
src = open('ysi3.py').read(); src = src[:src.index("jobs = []")]
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2]]
exec(src)
jobs = []
for vi, v in enumerate(V):
    if v['k'].startswith('eco:'): continue
    for wi, var in enumerate(v['v']):
        if var.get('cur'): jobs.append((vi, wi))
jobs = jobs[part::nparts]
out = f'ysi3c_{part}.json'; res = json.load(open(out)) if os.path.exists(out) else {}
for vi, wi in jobs:
    key = f"{vi}:{wi}"
    if key in res: continue
    v = V[vi]; var = v['v'][wi]; tr = v['tr'].split() if v['tr'] else []; full = tr + var['m'].split()
    b = chess.Board(); casc = []
    for idx, u in enumerate(full):
        if 3 <= idx <= 18 and not b.is_game_over():
            line = chess.Move.from_uci(u)
            tops = top(b, 12, 3); best_long = tops[0][1]
            sanas = [line] + [m for m, _ in tops if m != line][:2]
            for m in sanas:
                b1 = after(b, m)
                if b1.is_game_over() or best_long + ev(b1, 14) > 40: continue
                rc = top(b1, 3, 4)
                bs = max(-ev(after(b1, x), 1) for x, _ in rc)
                t1 = top(b1, 15, 1); bl = t1[0][1]
                for rank, (rp, _) in enumerate(rc):
                    if not (b1.is_capture(rp) or b1.gives_check(rp) or b1.is_castling(rp) or rank <= 1): continue
                    r = castigo(b1, rp, bs, bl)
                    if not r or es_error_sin(b, rp): continue
                    r.update(at=idx, set=m.uci(), m=rp.uci(), rank=rank, enlinea=(m == line), cap=b1.is_capture(rp), best=t1[0][0].uci())
                    casc.append(r)
        b.push_uci(u)
    casc.sort(key=lambda f: (not f['cap'], f['rank'], not f['enlinea'], -f['gan']))
    pick = []
    for c in casc:
        bb = chess.Board()
        for x in full[:c['at']]: bb.push_uci(x)
        bb.push_uci(c['set'])
        k = confirmar(bb, chess.Move.from_uci(c['m']))
        if k: c.update(k); pick.append(c); break
    res[key] = dict(c=pick)
    print(v['k'], '/', var['n'], [(c['at'], c['set'], c['m'], c['gan']) for c in pick], flush=True)
    json.dump(res, open(out, 'w'))
E.quit(); L.quit(); print("listo")
