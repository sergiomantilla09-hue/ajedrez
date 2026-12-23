import chess, chess.engine
E=chess.engine.SimpleEngine.popen_uci("stockfish");E.configure({"Threads":2,"Hash":256})
ST=[("Saavedra","Estudio de Saavedra","Fernando Saavedra","1895","8/8/1KP5/3r4/8/8/8/k7 w - - 0 1","c6c7 d5d6 b6b5 d6d5 b5b4 d5d4 b4b3 d4d3 b3c2 d3d4 c7c8r d4a4 c2b3"),
    ("Reti","Estudio de Réti","Richard Réti","1921","7K/8/k1P5/7p/8/8/8/8 w - - 0 1","h8g7")]
for k,t,a,y,fen,sol in ST:
  b=chess.Board(fen)
  for i,u in enumerate(sol.split()):
    mv=chess.Move.from_uci(u)
    if i%2==0:
      r=E.analyse(b,chess.engine.Limit(depth=30),multipv=3)
      print(t,i,u,[(x["pv"][0].uci(),x["score"].pov(b.turn).score(mate_score=100000)) for x in r])
    b.push(mv)
E.quit()
