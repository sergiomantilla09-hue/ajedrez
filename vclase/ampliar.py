# Videoclases para TODAS las aperturas: las 40 curadas (con ideas) + las 149 familias de la base ECO (3.865 líneas),
# hasta 20 variantes por video, cada una alargada con Stockfish hasta la jugada 10.
import chess, chess.engine, json, re, collections, sys
from lineas import F
CUT={("Holandesa","Clásica"):18,("Gambito de Rey","Aceptado, 3…d5"):18,("Siciliana Alapin","2…e6"):15,("Alekhine","Cambio"):18,
 ("Gambito Benko","5.Cf3"):15,("Sistema Londres","Contra …c5 y Db6"):14,("Ataque Trompowsky","2…Ce4"):12,("Ataque Trompowsky","2…e6"):14}
DB=json.load(open('openings.json'))
s=open('index.html',encoding='utf-8').read()
FAMES=json.loads(re.search(r'const FAMES=(\{.*?\});',s).group(1))
E=chess.engine.SimpleEngine.popen_uci("stockfish");E.configure({"Threads":2,"Hash":256})
W={"Variation":"Variante","Attack":"Ataque","Gambit":"Gambito","Defense":"Defensa","System":"Sistema","Line":"Línea","Countergambit":"Contragambito","Opening":"Apertura","Trap":"Trampa","Game":"Partida"}
ADJ={"Accepted":"aceptado","Declined":"declinado","Main Line":"línea principal","Exchange":"del Cambio","Advance":"del Avance","Classical":"clásica","Modern":"moderna","Closed":"cerrada","Open":"abierta","Normal":"normal","Two Knights":"Dos Caballos","Three Knights":"Tres Caballos","Four Knights":"Cuatro Caballos","Old":"antigua","Fianchetto":"Fianchetto","Deferred":"diferido","Reversed":"invertido","Symmetrical":"simétrica","Panov Attack":"Ataque Panov"}
def tr_es(n):
  n=n.strip()
  for a,b in [("Main Line","Línea principal"),("Exchange Variation","Variante del Cambio"),("Advance Variation","Variante del Avance"),("Classical Variation","Variante clásica"),("Closed Variation","Variante cerrada"),("Open Variation","Variante abierta"),("Modern Variation","Variante moderna"),("Normal Variation","Variante normal"),("Accepted","aceptado"),("Declined","declinado"),("Symmetrical Variation","Variante simétrica"),("Fianchetto Variation","Variante del fianchetto")]:
    n=n.replace(a,b)
  m=re.match(r"^(.*?)\s+(Variation|Attack|Gambit|Defense|System|Line|Countergambit|Trap)$",n)
  if m:
    base=m.group(1);w=W[m.group(2)]
    return f"{w} {base}"
  return n
def fam_es(f): return FAMES.get(f,f)
def ext(moves,target=20):
  b=chess.Board()
  for u in moves:b.push_uci(u)
  out=list(moves)
  while len(out)<target and not b.is_game_over():
    r=E.analyse(b,chess.engine.Limit(depth=10));mv=r["pv"][0];out.append(mv.uci());b.push(mv)
  sc=E.analyse(b,chess.engine.Limit(depth=12))["score"].white().score(mate_score=10000)
  return out,sc
def fin_auto(sc):
  if sc is None:return "Posición de juego para los dos."
  a=abs(sc);lado="el blanco" if sc>0 else "el negro"
  if a<35:return "Juego equilibrado: gana quien entienda mejor los planes."
  if a<110:return f"Posición sana; {lado} queda algo más cómodo."
  if a<250:return f"{lado.capitalize()} queda mejor."
  return f"{lado.capitalize()} tiene una ventaja clara."
def to_uci(san):
  b=chess.Board();o=[]
  for m in san.split():mv=b.parse_san(m);o.append(mv.uci());b.push(mv)
  return o
VIDS=[]
def prefix(a,b):
  return len(a)>=len(b) and a[:len(b)]==b
def common(lines):
  k=0
  while all(len(l)>k for l in lines) and len({l[k] for l in lines})==1:k+=1
  return lines[0][:k]
def pick_db(lines_named,trunk,skip_first,maxn):
  # agrupa por la primera jugada distinta tras el tronco y por el nombre de primer nivel; elige representantes
  groups=collections.OrderedDict()
  for name,mv in lines_named:
    if not prefix(mv,trunk) or len(mv)<=len(trunk):continue
    first=mv[len(trunk)]
    sub=name.split(":",1)[1].split(",")[0].strip() if ":" in name else "Línea principal"
    groups.setdefault((first,sub),[]).append((name,mv))
  cand=[]
  for (first,sub),L in groups.items():
    if first in skip_first and len(skip_first[first])>0 and sub in skip_first[first]:continue
    L.sort(key=lambda x:(len(x[1])<len(trunk)+4, len(x[1])))
    cand.append((len(L),sub,first,L[0]))
  cand.sort(key=lambda c:-c[0])
  seen=set();out=[]
  for n,sub,first,(name,mv) in cand:
    key=tuple(mv[:len(trunk)+3])
    if key in seen:continue
    seen.add(key);out.append((sub,name,mv))
    if len(out)>=maxn:break
  return out
DBN=[(name,mv.split()) for eco,name,mv in DB]
fams=collections.defaultdict(list)
for name,mv in DBN:fams[name.split(":")[0]].append((name,mv))
done=0
# 1) curadas
for f in F:
  V=[];lines=[]
  for (n,san,ideas,fin,arr) in f['v']:
    ms=san.split();c=CUT.get((f['k'],n))
    if c:ms=ms[:c]
    u=to_uci(" ".join(ms));lines.append(u)
  trunk=common(lines)
  for (n,san,ideas,fin,arr),u in zip(f['v'],lines):
    loc={str(p-1-len(trunk)):t for p,t in ideas.items() if p-1>=len(trunk) and p-1<len(u)}
    b=chess.Board()
    for x in u:b.push_uci(x)
    ar=[a for a in arr if b.piece_at(chess.parse_square(a[:2]))]
    V.append(dict(n=n,m=" ".join(u[len(trunk):]),i=loc,fin=fin,ar=ar,cur=1))
  tid={str(p-1):t for p,t in f['ti'].items()}
  # variantes extra de la base que salen del mismo tronco
  firsts={}
  for v in V:firsts.setdefault(v['m'].split()[0],set()).add("*")
  extra=pick_db(DBN,trunk,{},40)
  curfirst=[tuple((trunk+v['m'].split())[:len(trunk)+4]) for v in V]
  for sub,name,mv in extra:
    if len(V)>=20:break
    if any(tuple(mv[:len(trunk)+4])==c for c in curfirst):continue
    if len(mv)>len(trunk)+20:mv=mv[:len(trunk)+20]
    full,sc=ext(mv,max(20,len(mv)))
    V.append(dict(n=tr_es(name.split(":",1)[1].strip()) if ":" in name else "Línea principal",m=" ".join(full[len(trunk):]),i={},fin=fin_auto(sc),ar=[],db=len(mv)))
  VIDS.append(dict(k=f['k'],t=f['t'],s=f['s'],tr=" ".join(trunk),ti=tid,v=V))
  done+=1;print("curada",f['k'],len(V),flush=True)
# 2) todas las familias ECO
for fam,L in sorted(fams.items(),key=lambda x:-len(x[1])):
  lines=[mv for _,mv in L]
  base=min(L,key=lambda x:len(x[1]))  # la línea más corta es la definición de la familia
  trunk=base[1]
  if not all(prefix(mv,trunk) for mv in lines):trunk=common(lines)
  sel=pick_db(L,trunk,{},20)
  V=[]
  for sub,name,mv in sel:
    if len(mv)>len(trunk)+20:mv=mv[:len(trunk)+20]
    full,sc=ext(mv,max(20,len(mv)))
    nm=tr_es(name.split(":",1)[1].strip()) if ":" in name else "Línea principal"
    V.append(dict(n=nm,m=" ".join(full[len(trunk):]),i={},fin=fin_auto(sc),ar=[],db=len(mv)))
  if not V:
    full,sc=ext(trunk,20);V.append(dict(n="Línea principal",m=" ".join(full[len(trunk):]),i={},fin=fin_auto(sc),ar=[],db=len(trunk)))
  t=fam_es(fam)
  VIDS.append(dict(k="eco:"+fam,t=t,s=f"{len(L)} líneas en la base de aperturas",tr=" ".join(trunk),ti={},v=V))
  print("eco",fam,len(V),flush=True)
E.quit()
json.dump(VIDS,open('vc2.json','w'),ensure_ascii=False,separators=(",",":"))
print("total videos",len(VIDS),"variantes",sum(len(v['v']) for v in VIDS))
