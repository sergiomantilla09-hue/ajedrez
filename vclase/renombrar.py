# Corrige nombres (traducción por partes) y quita variantes repetidas, sin volver a calcular con Stockfish.
import json,re,collections,chess
import importlib.util
src=open('ampliar.py').read()
# reutiliza funciones de selección sin abrir el motor
src=src.split("E=chess.engine")[0]+"\n"+src[src.index("W={"):src.index("VIDS=[]")]+"\n"+src[src.index("def prefix"):src.index("done=0")]
ns={};exec(src,ns)
from lineas import F
CUT=ns['CUT'];DBN=ns['DBN'];pick_db=ns['pick_db'];common=ns['common'];prefix=ns['prefix'];to_uci=ns['to_uci']
V=json.load(open('vc2.json'))
P={"Variation":"Variante","Attack":"Ataque","Gambit":"Gambito","Defense":"Defensa","System":"Sistema","Line":"Línea","Countergambit":"Contragambito","Counterattack":"Contraataque","Opening":"Apertura","Trap":"Trampa","Deferred":"diferida"}
FIX={"Main Line":"Línea principal","Exchange":"del Cambio","Advance":"del Avance","Classical":"Clásica","Closed":"Cerrada","Open":"Abierta","Modern":"Moderna","Normal":"Normal","Accepted":"Aceptado","Declined":"Declinado","Symmetrical":"Simétrica","Fianchetto":"del fianchetto","Two Knights":"Dos Caballos","Three Knights":"Tres Caballos","Four Knights":"Cuatro Caballos","Old":"Antigua","Main line":"Línea principal"}
SOLO={"Exchange":"Cambio","Advance":"Avance","Fianchetto":"Fianchetto"}
def part(x):
  x=x.strip()
  if x in SOLO:return SOLO[x]
  if x in FIX:return FIX[x]
  m=re.match(r"^(.*?)\s+(Variation|Attack|Gambit|Defense|System|Line|Countergambit|Counterattack|Trap|Opening)(\s+Deferred)?$",x)
  if m:
    b=m.group(1);b=FIX.get(b,b);w=P[m.group(2)]
    return f"{w} {b}"+(" diferida" if m.group(3) else "")
  return FIX.get(x,x)
def nm(name):
  if ":" not in name:return "Línea principal"
  return " · ".join(part(p) for p in name.split(":",1)[1].split(","))
fams=collections.defaultdict(list)
for name,mv in DBN:fams[name.split(":")[0]].append((name,mv))
def fix(video,trunk,sel):
  # sel: lista (name, dbmoves) en el mismo orden que las variantes no curadas del video
  cur=[v for v in video['v'] if v.get('cur')];db=[v for v in video['v'] if not v.get('cur')]
  assert len(db)==len(sel),(video['k'],len(db),len(sel))
  keep=list(cur);full=[trunk+v['m'].split() for v in cur]
  for v,(name,mv) in zip(db,sel):
    if any(prefix(f,mv) for f in full):continue
    v['n']=nm(name);keep.append(v);full.append(trunk+v['m'].split())
  video['v']=keep
out=[];k=0
for f in F:
  lines=[]
  for (n,san,ideas,fin,arr) in f['v']:
    ms=san.split();c=CUT.get((f['k'],n))
    if c:ms=ms[:c]
    lines.append(to_uci(" ".join(ms)))
  trunk=common(lines);video=V[k];k+=1
  extra=pick_db(DBN,trunk,{},40);curfirst=[tuple(l[:len(trunk)+4]) for l in lines];sel=[]
  for sub,name,mv in extra:
    if len(sel)+3>=20:break
    if any(tuple(mv[:len(trunk)+4])==c for c in curfirst):continue
    sel.append((name,mv))
  fix(video,trunk,sel);out.append(video)
for fam,L in sorted(fams.items(),key=lambda x:-len(x[1])):
  lines=[mv for _,mv in L];base=min(L,key=lambda x:len(x[1]));trunk=base[1]
  if not all(prefix(mv,trunk) for mv in lines):trunk=common(lines)
  sel=[(name,mv) for sub,name,mv in pick_db(L,trunk,{},20)]
  video=V[k];k+=1
  if sel:fix(video,trunk,sel)
  out.append(video)
json.dump(out,open('vc3.json','w'),ensure_ascii=False,separators=(",",":"))
print(len(out),sum(len(v['v']) for v in out))
c=[v for v in out if v['k']=='Caro-Kann'][0];print([x['n'] for x in c['v']])
