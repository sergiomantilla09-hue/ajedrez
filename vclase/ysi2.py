# "¿Y si…?" y "cascaritas", versión 2.
# Idea central: una jugada es NATURAL si se ve bien a primera vista. Se mide con dos miradas de Stockfish:
#   - mirada corta (profundidad 2-3, como ve una persona en la partida): la jugada está entre las mejores y no pierde nada visible;
#   - mirada larga (profundidad 14): en realidad pierde (≥1,5 peones) y hay un castigo concreto.
# Así quedan fuera los regalos evidentes (la mirada corta ya los ve) y quedan los errores que de verdad se cometen.
# "Cascarita": una jugada SANA tuya (pierde ≤0,4 en la mirada larga) tras la cual la respuesta más natural del rival es uno de esos errores.
import chess, chess.engine, json, sys
part,nparts=int(sys.argv[1]),int(sys.argv[2])
V=json.load(open('vc5.json'))
E=chess.engine.SimpleEngine.popen_uci("/home/claude/clasicos/sf/src/stockfish");E.configure({"Threads":1,"Hash":128})
def ev(b,d):  # valoración para el que mueve
  return E.analyse(b,chess.engine.Limit(depth=d))["score"].pov(b.turn).score(mate_score=10000)
def top(b,d,n):
  r=E.analyse(b,chess.engine.Limit(depth=d),multipv=n)
  return [(x["pv"][0],x["score"].pov(b.turn).score(mate_score=10000)) for x in r]
def natural_error(b,mv,best_short,best_long):
  """¿mv parece bien pero es error? devuelve (loss, castigo pv, gap) o None"""
  b2=b.copy();b2.push(mv)
  short=-ev(b2,1)
  if best_short-short>80:return None           # la mirada corta ya ve que pierde: no es natural
  r=E.analyse(b2,chess.engine.Limit(depth=14),multipv=2)
  s1=r[0]["score"].pov(b2.turn).score(mate_score=10000);s2=r[1]["score"].pov(b2.turn).score(mate_score=10000) if len(r)>1 else -10000
  loss=best_long+s1
  if loss<110 or s1<90 or s1-s2<70:return None  # tiene que perder de verdad y con un castigo claro
  pv=[m.uci() for m in r[0]["pv"][:7]]
  if len(pv)%2==0:pv=pv[:-1]
  return loss,pv,s1
jobs=[]
for vi,v in enumerate(V):
  if v['k'].startswith('eco:'):continue
  for wi,var in enumerate(v['v']):
    if var.get('cur'):jobs.append((vi,wi))
jobs=jobs[part::nparts];res={}
for vi,wi in jobs:
  v=V[vi];var=v['v'][wi];tr=v['tr'].split() if v['tr'] else [];full=tr+var['m'].split()
  b=chess.Board();ysi=[];casc=[]
  for idx,u in enumerate(full):
    if 4<=idx<=18 and not b.is_game_over():
      line=chess.Move.from_uci(u)
      cands=top(b,3,5);best_short=max(-ev((lambda bb:(bb.push(mv),bb)[1])(b.copy()),1) for mv,_ in cands)
      best_long=ev(b,14)
      # 1) desvíos naturales que son errores
      for rank,(mv,_) in enumerate(cands):
        if mv==line:continue
        r=natural_error(b,mv,best_short,best_long)
        if r:ysi.append(dict(at=idx,m=mv.uci(),p=r[1],s=r[2],loss=r[0],rank=rank,obvio=r[1][0][2:4]==mv.uci()[2:4]))
      # 2) cascaritas: una jugada sana (la de la línea o la mejor) que deja al rival una respuesta natural que pierde
      if idx<=16:
        sanas=[line]+[mv for mv,_ in top(b,12,2) if mv!=line][:1]
        for m in sanas:
          b1=b.copy();b1.push(m)
          if best_long-(-ev(b1,12))>40:continue
          if b1.is_game_over():continue
          rc=top(b1,3,3);bs=max(-ev((lambda bb:(bb.push(mv),bb)[1])(b1.copy()),1) for mv,_ in rc);bl=ev(b1,14)
          for rank,(rp,_) in enumerate(rc):
            if rank>1:break   # solo las dos respuestas más naturales
            r=natural_error(b1,rp,bs,bl)
            if r:casc.append(dict(at=idx,set=m.uci(),m=rp.uci(),p=r[1],s=r[2],loss=r[0],rank=rank,enlinea=(m==line)))
    b.push_uci(u)
  ysi.sort(key=lambda f:(f['obvio'],f['rank'],-f['loss']));pick=[];ats=set()
  ms=set()
  for f in ysi:
    if f['at'] in ats or f['m'] in ms:continue
    ms.add(f['m'])
    pick.append(f);ats.add(f['at'])
    if len(pick)>=2:break
  casc.sort(key=lambda f:(f['rank'],not f['enlinea'],-f['loss']))
  cpick=[c for c in casc if c['at'] not in ats][:1]
  res[f"{vi}:{wi}"]=dict(x=sorted(pick,key=lambda f:f['at']),c=cpick)
  print(v['k'],'/',var['n'],'ysi',[(f['at'],f['m'],f['loss']) for f in pick],'casc',[(c['at'],c['set'],c['m'],c['loss']) for c in cpick],flush=True)
json.dump(res,open(f'ysi2_{part}.json','w'))
E.quit();print("listo")
