import chess,chess.engine,json
from nuevas import N
E=chess.engine.SimpleEngine.popen_uci("stockfish");E.configure({"Threads":2})
out=[]
for k,col,name,sub,err,san,idea,notes in N:
  b=chess.Board();u=[]
  try:
    for m in san.split():mv=b.parse_san(m);u.append(mv.uci()+("" if not mv.promotion else ""));b.push(mv)
  except Exception as e:print("ILEGAL",k,m,e);continue
  me=chess.WHITE if col=="w" else chess.BLACK
  sc=E.analyse(b,chess.engine.Limit(depth=16))["score"].pov(me).score(mate_score=10000)
  # eval before error (from punisher pov) and after error
  b2=chess.Board()
  for x in u[:err-1]:b2.push_uci(x)
  pre=E.analyse(b2,chess.engine.Limit(depth=16))["score"].pov(me).score(mate_score=10000)
  b2.push_uci(u[err-1]);post=E.analyse(b2,chess.engine.Limit(depth=16))["score"].pov(me).score(mate_score=10000)
  print(f"{k}: final {sc}, antes del error {pre}, después del error {post}, mate={b.is_checkmate()}")
  out.append([k,col,name,sub,err," ".join(u),idea,{str(a):t for a,t in notes.items()}])
json.dump(out,open('nuevas.json','w'),ensure_ascii=False)
E.quit()
