# Comentarios técnicos: por qué la jugada es un error, qué motivo táctico la castiga (ataque doble, clavada, descubierta,
# pieza sin defensa, ataque al rey) y la valoración de Stockfish en palabras. También enriquece la frase final de las
# variantes automáticas con datos de la estructura (pareja de alfiles, peones aislados/doblados, columnas, enroques).
import chess, json, sys
V=json.load(open(sys.argv[1]))
PN={1:"peón",2:"caballo",3:"alfil",4:"torre",5:"dama",6:"rey"}
ART={1:"el",2:"el",3:"el",4:"la",5:"la",6:"el"}
VAL={1:1,2:3,3:3,4:5,5:9,6:100}
ES=str.maketrans({"N":"C","B":"A","R":"T","Q":"D","K":"R"})
def es(s):return s if s.startswith("O-O") else s.translate(ES)
def nom(p,sq):return f"{ART[p.piece_type]} {PN[p.piece_type]} de {chess.square_name(sq)}"
def color(c):return "blancas" if c else "negras"
def undefended_attacked(b,side):
  out=[]
  for sq,p in b.piece_map().items():
    if p.color!=side or p.piece_type==6:continue
    if b.attackers(not side,sq) and not b.attackers(side,sq):out.append((sq,p))
  return out
def motif(b1,mv):
  """b1: posición antes del castigo (le toca a quien castiga); mv: primera jugada del castigo"""
  me=b1.turn;b2=b1.copy();b2.push(mv);txt=[]
  if b2.is_checkmate():return "es mate"
  tgt=[]
  for sq in b2.attacks(mv.to_square):
    p=b2.piece_at(sq)
    if p and p.color!=me and (p.piece_type==6 or VAL[p.piece_type]>=3):tgt.append((sq,p))
  chk=b2.is_check()
  if len(tgt)>=2:
    names=[("al rey" if p.piece_type==6 else "a "+nom(p,sq)) for sq,p in tgt[:2]]
    return f"ataque doble: {PN[b1.piece_at(mv.from_square).piece_type]} contra {names[0]} y {names[1]}"
  # descubierta: alguna pieza mía de largo alcance ahora ataca algo que antes no
  for sq,p in b2.piece_map().items():
    if p.color==me and p.piece_type in (3,4,5) and sq!=mv.to_square:
      new=set(b2.attacks(sq))-set(b1.attacks(sq))
      for t in new:
        q=b2.piece_at(t)
        if q and q.color!=me and (q.piece_type==6 or VAL[q.piece_type]>=3):
          return f"ataque descubierto: al moverse, {nom(p,sq)} queda atacando {'al rey' if q.piece_type==6 else 'a '+nom(q,t)}"
  for sq,p in b2.piece_map().items():
    if p.color!=me and p.piece_type!=6 and b2.is_pinned(not me,sq):
      return f"clavada: {nom(p,sq)} no se puede mover sin dejar al rey en jaque"
  if b1.is_capture(mv):
    q=b1.piece_at(mv.to_square)
    if q and not b1.attackers(not me,mv.to_square):return f"{nom(q,mv.to_square)} estaba sin defensa"
    if q:return f"se gana {nom(q,mv.to_square)}"
  if chk:return "jaque que gana tiempo y deja al rey rival expuesto"
  if tgt:sq,p=tgt[0];return f"amenaza directa a {nom(p,sq)}"
  return "amenaza que no tiene buena defensa"
def why(b0,mv,pun=None):
  """b0: antes del error. Qué deja el error."""
  side=b0.turn;b1=b0.copy();b1.push(mv)
  before={sq for sq,_ in undefended_attacked(b0,side)};hang=[(sq,p) for sq,p in undefended_attacked(b1,side) if sq not in before]
  if b0.is_capture(mv) and b1.attackers(not side,mv.to_square) and (pun is None or pun.to_square==mv.to_square):
    p=b1.piece_at(mv.to_square);cap=b0.piece_at(mv.to_square)
    if p and cap and VAL[p.piece_type]>VAL[cap.piece_type]:return f"se lleva {ART[cap.piece_type]} {PN[cap.piece_type]}, pero {ART[p.piece_type]} {PN[p.piece_type]} queda donde lo pueden tomar"
    return f"come material, pero abre líneas para el rival"
  if hang and pun is not None:hang=[h for h in hang if h[0]==pun.to_square]
  if hang:sq,p=hang[0];return f"deja sin defensa {nom(p,sq)}"
  k=b1.king(side)
  if k is not None and len(b1.attackers(not side,k))==0:
    zone=[s for s in chess.SquareSet(chess.BB_KING_ATTACKS[k]) if b1.attackers(not side,s) and not b0.attackers(not side,s)]
    if zone:return "debilita las casillas alrededor de su rey"
  return "descuida una amenaza concreta del rival"
def ev(s):
  return "ventaja decisiva" if s>=500 else "ventaja clara" if s>=250 else "ventaja"
def estructura(b):
  f=[]
  for c in (True,False):
    if len(b.pieces(chess.BISHOP,c))==2 and len(b.pieces(chess.BISHOP,not c))<2:f.append(f"las {color(c)} tienen la pareja de alfiles")
  for c in (True,False):
    files=[chess.square_file(s) for s in b.pieces(chess.PAWN,c)]
    iso=[x for x in set(files) if x-1 not in files and x+1 not in files]
    dob=[x for x in set(files) if files.count(x)>1]
    if iso:f.append(f"peón aislado {('de las '+color(c))} en la columna {'abcdefgh'[iso[0]]}")
    if dob:f.append(f"peones doblados de las {color(c)} en la columna {'abcdefgh'[dob[0]]}")
  wk,bk=b.king(True),b.king(False)
  if wk is not None and bk is not None and abs(chess.square_file(wk)-chess.square_file(bk))>=4:f.append("enroques opuestos: carrera de ataques a los reyes")
  op=[ "abcdefgh"[x] for x in range(8) if not any(chess.square_file(s)==x for s in b.pieces(chess.PAWN,True)|b.pieces(chess.PAWN,False))]
  if op:f.append(f"columna {op[0]} abierta para las torres" if len(op)==1 else f"columnas {', '.join(op[:2])} abiertas para las torres")
  return f[:2]
nx=0;nf=0
for v in V:
  tr=v['tr'].split() if v['tr'] else []
  for var in v['v']:
    full=tr+var['m'].split()
    for x in var.get('x',[]):
      b0=chess.Board()
      for u in full[:x['at']]:b0.push_uci(u)
      m=chess.Move.from_uci(x['m']);b1=b0.copy();sanm=es(b0.san(m));b1.push(m)
      p0=chess.Move.from_uci(x['p'][0]);sanp=es(b1.san(p0));mot=motif(b1,p0)
      pv=[];bb=b1.copy()
      for k,u in enumerate(x['p']):
        mm=chess.Move.from_uci(u);n=bb.fullmove_number
        pv.append((f"{n}." if bb.turn else (f"{n}…" if k==0 else ""))+es(bb.san(mm)));bb.push(mm)
      # material de verdad ganado con el castigo (en peones)
      V2={1:1,2:3,3:3,4:5,5:9,6:0};mat=lambda b,c:sum(V2[p.piece_type] for p in b.piece_map().values() if p.color==c)
      pun=b1.turn;dm=(mat(bb,pun)-mat(bb,not pun))-(mat(b1,pun)-mat(b1,not pun))
      x['res']="mate" if bb.is_checkmate() else {1:"un peón",2:"una pieza a cambio de un peón",3:"una pieza",4:"una pieza y un peón",5:"una torre",6:"una torre y un peón"}.get(dm,"la dama" if dm>=8 else ("material" if dm>=7 else None))
      quien=color(b0.turn);otro=color(not b0.turn)
      x['t1']=f"{sanm} {why(b0,m)}."
      x['t2']=f"¡{sanp}! {mot[0].upper()+mot[1:]}."
      gana=("dan mate" if x['res']=="mate" else f"ganan {x['res']}" if x['res'] else "quedan mucho mejor")
      x['t3']=f"Stockfish: {ev(x['s'])} para las {otro}, que {gana}. Por eso, en esta posición las {quien} no deben jugar {sanm}."
      x['pv']=" ".join(pv);nx+=1
    if not var.get('cur'):
      R={"Juego equilibrado: gana quien entienda mejor los planes.":"Stockfish lo valora como igualdad.",
         "Posición sana; el blanco queda algo más cómodo.":"Stockfish ve una pequeña ventaja de las blancas.",
         "Posición sana; el negro queda algo más cómodo.":"Stockfish ve una pequeña ventaja de las negras.",
         "El blanco queda mejor.":"Stockfish: ventaja de las blancas.","El negro queda mejor.":"Stockfish: ventaja de las negras.",
         "El blanco tiene una ventaja clara.":"Stockfish: ventaja clara de las blancas.","El negro tiene una ventaja clara.":"Stockfish: ventaja clara de las negras."}
      var['fin']=R.get(var['fin'],var['fin'])
      b=chess.Board()
      for u in full:b.push_uci(u)
      e=estructura(b)
      if e:var['fin']=var['fin'].rstrip('.')+". Además: "+"; ".join(e)+".";nf+=1
json.dump(V,open(sys.argv[2],'w'),ensure_ascii=False,separators=(",",":"))
print("errores comentados",nx,"finales enriquecidos",nf)
