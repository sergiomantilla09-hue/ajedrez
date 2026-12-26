# "¿Y si…?": en cada variante curada, jugadas que PARECEN naturales (el motor a profundidad baja las ve entre las primeras)
# pero que son errores (a profundidad 14 pierden ≥1,5 peones) y tienen un castigo claro (la mejor respuesta es única).
import chess, chess.engine, json
V=json.load(open('vc3.json'))
E=chess.engine.SimpleEngine.popen_uci("stockfish");E.configure({"Threads":2,"Hash":256})
VAL={1:1,2:3,3:3,4:5,5:9,6:0}
NOM={1:"un peón",2:"un caballo",3:"un alfil",4:"la calidad",5:"la dama"}
def mat(b,c):return sum(VAL[p.piece_type] for p in b.piece_map().values() if p.color==c)
def sc(b,d):
  r=E.analyse(b,chess.engine.Limit(depth=d),multipv=2)
  return r
done=0
for v in V:
  if v['k'].startswith('eco:'):continue
  tr=v['tr'].split() if v['tr'] else []
  for var in v['v']:
    if not var.get('cur'):continue
    ms=tr+var['m'].split();found=[]
    b=chess.Board();seen=set()
    for idx,u in enumerate(ms):
      if 3<=idx<=17:
        # candidatas "naturales": primeras 5 a profundidad 4, distintas de la jugada de la línea
        low=E.analyse(b,chess.engine.Limit(depth=4),multipv=5)
        base=E.analyse(b,chess.engine.Limit(depth=13))["score"].pov(b.turn).score(mate_score=10000)
        cands=[(rank,l["pv"][0]) for rank,l in enumerate(low)]
        # también las tentadoras: capturas y jaques (el error típico es comerse algo o dar un jaque sin pensar)
        for mv in b.legal_moves:
          if (b.is_capture(mv) or b.gives_check(mv)) and all(mv!=c[1] for c in cands):cands.append((3,mv))
        for rank,mv in cands:
          if mv.uci()==u or mv.uci() in seen:continue
          b2=b.copy();b2.push(mv)
          r=E.analyse(b2,chess.engine.Limit(depth=14),multipv=2)
          s1=r[0]["score"].pov(b2.turn).score(mate_score=10000);s2=r[1]["score"].pov(b2.turn).score(mate_score=10000) if len(r)>1 else -10000
          loss=base+s1  # cuánto pierde quien cometió el error
          if loss>=170 and s1>=150 and s1-s2>=120:
            pv=[m.uci() for m in r[0]["pv"][:5]]
            if len(pv)%2==0:pv=pv[:-1]
            # material ganado tras el castigo
            b3=b2.copy();me=b2.turn
            for x in pv:b3.push_uci(x)
            dm=(mat(b3,me)-mat(b3,not me))-(mat(b2,me)-mat(b2,not me))
            if b3.is_checkmate():res="mate"
            elif dm>=8:res="la dama"
            elif dm>=5:res="una torre" if dm==5 else "mucho material"
            elif dm>=3:res="una pieza"
            elif dm>=2:res="la calidad"
            elif dm>=1:res="un peón"
            else:res=None
            found.append(dict(at=idx,m=mv.uci(),p=pv,s=s1,rank=rank,res=res,loss=loss))
            seen.add(mv.uci())
      b.push_uci(u)
    # se eligen hasta 2: las más "naturales" (rango bajo) y con castigo concreto (gana material o mate)
    # lo más instructivo: el castigo NO es solo retomar en la misma casilla (eso es "regalar una pieza"), y gana algo concreto
    for f in found:f['obvio']=f['p'][0][2:4]==f['m'][2:4]
    found.sort(key=lambda f:(f['obvio'],f['res'] is None,f['rank'],-f['loss']))
    pick=[];ats=set()
    for f in found:
      if f['at'] in ats:continue
      pick.append(f);ats.add(f['at'])
      if len(pick)>=2:break
    var['x']=[dict(at=f['at'],m=f['m'],p=f['p'],res=f['res'],s=f['s']) for f in sorted(pick,key=lambda f:f['at'])]
    done+=1;print(v['k'],'/',var['n'],[(f['at'],f['m'],f['res'],f['s']) for f in var['x']],flush=True)
json.dump(V,open('vc4.json','w'),ensure_ascii=False,separators=(",",":"))
E.quit();print("listo",done)
