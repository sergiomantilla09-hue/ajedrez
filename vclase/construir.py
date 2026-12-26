import chess, json
from lineas import F
CUT={("Holandesa","Clásica"):18,("Gambito de Rey","Aceptado, 3…d5"):18,("Siciliana Alapin","2…e6"):15,("Alekhine","Cambio"):18,
 ("Gambito Benko","5.Cf3"):15,("Sistema Londres","Contra …c5 y Db6"):14,("Ataque Trompowsky","2…Ce4"):12,("Ataque Trompowsky","2…e6"):14}
PN={chess.PAWN:"Peón",chess.KNIGHT:"Caballo",chess.BISHOP:"Alfil",chess.ROOK:"Torre",chess.QUEEN:"Dama",chess.KING:"Rey"}
ES=str.maketrans({"N":"C","B":"A","R":"T","Q":"D","K":"R"})
def es_san(s): return s if s.startswith("O-O") else s.translate(ES)
def caption(b,mv,prevcap):
  p=b.piece_at(mv.from_square)
  if b.is_castling(mv): t="Enroque corto" if chess.square_file(mv.to_square)==6 else "Enroque largo"
  else:
    cap=b.is_capture(mv);sq=chess.square_name(mv.to_square)
    if cap and prevcap==mv.to_square: t=f"{PN[p.piece_type]} retoma"
    elif cap: t=f"{PN[p.piece_type]} toma {sq}"
    else: t=f"{PN[p.piece_type]} {sq}"
    if mv.promotion: t+=" y corona"
  if b.gives_check(mv): t+=" con jaque"
  return t
out=[];W=[]
for f in F:
  vs=[]
  for (n,san,ideas,fin,arr) in f['v']:
    ms=san.split();c=CUT.get((f['k'],n))
    if c: ms=ms[:c]
    vs.append((n,ms,ideas,fin,arr))
  # tronco común
  k=0
  while all(len(v[1])>k for v in vs) and len({v[1][k] for v in vs})==1: k+=1
  trunk=vs[0][1][:k]
  b=chess.Board();cap=None;tr=[];tc=[];tn=[]
  for i,s in enumerate(trunk):
    mv=b.parse_san(s);t=caption(b,mv,cap);idea=f['ti'].get(i+1)
    if idea:t+=", "+idea
    num=(f"{b.fullmove_number}. " if b.turn else f"{b.fullmove_number}… ")+es_san(b.san(mv))
    cap=mv.to_square if b.is_capture(mv) else None
    tr.append(mv.uci());tc.append(t);tn.append(num);b.push(mv)
  who="el blanco" if b.turn else "el negro"
  V=[]
  for (n,ms,ideas,fin,arr) in vs:
    bb=b.copy();cp=cap;m=[];c=[];nn=[]
    for i,s in enumerate(ms[k:],start=k+1):
      mv=bb.parse_san(s);t=caption(bb,mv,cp)
      if i in ideas:t+=", "+ideas[i]
      num=(f"{bb.fullmove_number}. " if bb.turn else f"{bb.fullmove_number}… ")+es_san(bb.san(mv))
      cp=mv.to_square if bb.is_capture(mv) else None
      m.append(mv.uci());c.append(t);nn.append(num);bb.push(mv)
    ar=[a for a in arr if bb.piece_at(chess.parse_square(a[:2]))]
    if len(ar)<len(arr):W.append(f"flechas quitadas {f['k']}/{n}: {set(arr)-set(ar)}")
    first=nn[0].replace("… ","…").replace(". ",".")
    V.append(dict(n=n,m=" ".join(m),c=c,nn=nn,fin=fin,ar=ar,first=first,u0=m[0]))
  out.append(dict(k=f['k'],t=f['t'],s=f['s'],tr=" ".join(tr),tc=tc,tn=tn,who=who,v=V))
open('vc.json','w').write(json.dumps(out,ensure_ascii=False,separators=(",",":")))
print(len(out),len(json.dumps(out,ensure_ascii=False))//1024,"KB");print("\n".join(W))
print(out[0]['tc'],out[0]['v'][0]['c'][:4],out[0]['v'][0]['nn'][:3])
