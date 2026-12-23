import chess, json
from partidas import G
X=json.load(open('extraidos.json'))
games={g[3]:g for g in G}
def mk(title,ply,sol):
  g=games[title];b=chess.Board();mv=[b.parse_san(m) for m in []]
  b=chess.Board();ms=[]
  for m in g[4].split(): x=b.parse_san(m);ms.append(x);b.push(x)
  b=chess.Board()
  for x in ms[:ply-1]: b.push(x)
  return dict(game=f"{g[0]} – {g[1]}",ev=g[2],title=title,start=b.fen(),pre=ms[ply-1].uci(),sol=sol)
X=[x for x in X if not (x['title']=="La combinación de Zukertort" and x['ply']==58) and not (x['title']=="El doble sacrificio de alfiles" and x['ply']==30)]
X.append(mk("La combinación de Zukertort",56,['f1f8','h8h7','b4e4']))
X.append(mk("El doble sacrificio de alfiles",28,['d3h7','g8h7','e2h5','h7g8','e5g7','g8g7','h5g4']))
# estudios
b=chess.Board("8/8/1KP5/3r4/8/8/8/k7 w - - 0 1")
for u in "c6c7 d5d6 b6b5 d6d5 b5b4 d5d4 b4b3 d4d3 b3c2".split(): b.push_uci(u)
X.append(dict(game="Fernando Saavedra",ev="1895",title="Estudio de Saavedra: juegan blancas y ganan",start=b.fen(),pre="d3d4",sol="c7c8r d4a4 c2b3".split(),study=1))
X.append(dict(game="Richard Réti",ev="1921",title="Estudio de Réti: juegan blancas y hacen tablas",start="7K/8/k1P5/7p/8/8/8/8 w - - 0 1",pre=None,sol=["h8g7"],study=1))
V={chess.PAWN:1,chess.KNIGHT:3,chess.BISHOP:3,chess.ROOK:5,chess.QUEEN:9,chess.KING:0}
out=[]
for x in X:
  b=chess.Board(x['start'])
  if x['pre']: b.push_uci(x['pre'])
  m=chess.Move.from_uci(x['sol'][0])
  if b.piece_at(m.from_square).piece_type==chess.KING and not x.get('study'): continue
  n=(len(x['sol'])+1)//2
  pv=V[b.piece_at(m.from_square).piece_type]; cap=b.piece_at(m.to_square); cv=V[cap.piece_type] if cap else 0
  chk=b.gives_check(m); 
  b2=b.copy();b2.push(m); attacked=b2.is_attacked_by(b2.turn,m.to_square)
  sac= attacked and pv>cv+1
  quiet= not chk and not cap and not b.is_en_passant(m)
  mate1= b2.is_checkmate()
  r=1000+220*(n-1)+(350 if sac else 0)+(200 if quiet else 0)-(250 if mate1 else 0)-(150 if (cap and not sac and not chk and n==1) else 0)
  if x.get('study'): r=2100 if 'Saavedra' in x['title'] else 2300
  r=max(700,min(2600,r))
  # final must end on solver's move
  assert len(x['sol'])%2==1
  out.append([x['title'],x['game'],x['ev'],x['start'],x['pre'],x['sol'],r])
# ids & unique titles
out.sort(key=lambda o:o[6])
from collections import Counter
js=[]
for i,o in enumerate(out):
  fen=" ".join(o[3].split()[:4])
  js.append([f"c{i+1:02d}",o[0],o[1],o[2],fen,o[4] or "", " ".join(o[5]),o[6]])
for j in js: print(j[7],j[1],len(j[6].split()))
print(len(js),Counter((j[7]//400) for j in js))
open('clas.js','w').write("const CLAS="+json.dumps(js,ensure_ascii=False,separators=(",",":"))+";\n")
