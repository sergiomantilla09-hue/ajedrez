# Arma los textos de los nuevos "¿Y si…?" y "cascaritas" (ysi2_*.json) sobre vc5.json -> vc6.json
import chess, json, glob
src=open('tecnico.py').read();defs=src[:src.index("nx=0;nf=0")]
ns={};exec(defs.replace("V=json.load(open(sys.argv[1]))",""),ns)
why,motif,ev,es=ns['why'],ns['motif'],ns['ev'],ns['es']
V=json.load(open('vc5.json'))
R={}
for f in glob.glob('ysi2_*.json'):R.update(json.load(open(f)))
V2={1:1,2:3,3:3,4:5,5:9,6:0};mat=lambda b,c:sum(V2[p.piece_type] for p in b.piece_map().values() if p.color==c)
def color(c):return "blancas" if c else "negras"
def castigo(b1,p):
  """recorta el castigo hasta que se concreta la ganancia; devuelve pv recortado, notación y lo ganado"""
  pun=b1.turn;d0=mat(b1,pun)-mat(b1,not pun);bb=b1.copy();g=[]
  for u in p:bb.push_uci(u);g.append(mat(bb,pun)-mat(bb,not pun)-d0)
  keep=len(p)
  if not bb.is_checkmate():
    for k,x in enumerate(g):
      if x>=g[-1] and k%2==0:keep=k+1;break
  p=p[:max(1,keep)];bb=b1.copy();pv=[]
  for k,u in enumerate(p):
    mm=chess.Move.from_uci(u);n=bb.fullmove_number;pv.append((f"{n}." if bb.turn else (f"{n}…" if k==0 else ""))+es(bb.san(mm)));bb.push(mm)
  dm=mat(bb,pun)-mat(bb,not pun)-d0
  res="mate" if bb.is_checkmate() else {1:"un peón",2:"una pieza a cambio de un peón",3:"una pieza",4:"una pieza y un peón",5:"una torre",6:"una torre y un peón"}.get(dm,"la dama" if dm>=8 else ("material" if dm>=7 else None))
  return p," ".join(pv),res
def fix(t):return t.replace(" a el "," al ").replace("Amenaza directa a el","Amenaza directa al")
def low(t):return t[0].lower()+t[1:]
n1=n2=0
for key,r in R.items():
  vi,wi=map(int,key.split(":"));v=V[vi];var=v['v'][wi];tr=v['tr'].split() if v['tr'] else [];full=tr+var['m'].split()
  X=[]
  for x in r['x']:
    b0=chess.Board()
    for u in full[:x['at']]:b0.push_uci(u)
    m=chess.Move.from_uci(x['m']);sanm=es(b0.san(m));b1=b0.copy();b1.push(m)
    p,pv,res=castigo(b1,x['p']);p0=chess.Move.from_uci(p[0]);sanp=es(b1.san(p0));mot=motif(b1,p0)
    otro=color(not b0.turn);gana=("dan mate" if res=="mate" else f"ganan {res}" if res else "quedan claramente mejor")
    X.append(dict(at=x['at'],m=x['m'],p=p,res=res,s=x['s'],pv=pv,
      t1=fix(f"{sanm} {why(b0,m,p0)}: a primera vista parece bien, pero falla."),t2=fix(f"{sanp}: {low(mot)}."),
      t3=f"Stockfish: {ev(x['s'])} para las {otro}, que {gana}. Si el rival se sale de la línea así, ya sabes cómo aprovecharlo."));n1+=1
  var['x']=X;C=[]
  for c in r['c']:
    b0=chess.Board()
    for u in full[:c['at']]:b0.push_uci(u)
    sm=chess.Move.from_uci(c['set']);sans=es(b0.san(sm));b1=b0.copy();b1.push(sm)
    m=chess.Move.from_uci(c['m']);sanm=es(b1.san(m));b2=b1.copy();b2.push(m)
    p,pv,res=castigo(b2,c['p']);p0=chess.Move.from_uci(p[0]);sanp=es(b2.san(p0));mot=motif(b2,p0)
    yo=color(b0.turn);gana=("das mate" if res=="mate" else f"ganas {res}" if res else "quedas claramente mejor")
    C.append(dict(at=c['at'],set=c['set'],m=c['m'],p=p,res=res,s=c['s'],pv=pv,enlinea=c['enlinea'],
      t0=f"Cascarita para las {yo}: {sans} es una jugada sana{' (la de la línea)' if c['enlinea'] else ''} y deja una trampa.",
      t1=fix(f"Si el rival responde {sanm}, que parece lo más natural, {why(b1,m,p0)}."),t2=fix(f"{sanp}: {low(mot)}."),
      t3=f"Stockfish: {ev(c['s'])}; {gana}. Juega {sans} y espera: muchos rivales caen."));n2+=1
  var['c']=C
json.dump(V,open('vc6.json','w'),ensure_ascii=False,separators=(",",":"))
print("¿y si?",n1,"cascaritas",n2)
