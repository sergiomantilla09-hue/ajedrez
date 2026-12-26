import chess, chess.engine, json, sys
from lineas import F
E=chess.engine.SimpleEngine.popen_uci("stockfish");E.configure({"Threads":2,"Hash":128})
bad=0
for f in F:
  for (n,san,ideas,fin,arr) in f['v']:
    b=chess.Board();prev=None
    try:
      ms=[]
      for i,m in enumerate(san.split()):
        mv=b.parse_san(m);ms.append(mv)
        if '--eval' in sys.argv:
          before=E.analyse(b,chess.engine.Limit(depth=13))['score'].pov(b.turn).score(mate_score=10000)
          b2=b.copy();b2.push(mv)
          after=-E.analyse(b2,chess.engine.Limit(depth=13))['score'].pov(b2.turn).score(mate_score=10000)
          if before-after>130: print(f"  ?? {f['k']} / {n}: {i+1}.{m} pierde {before-after} (antes {before}, después {after})")
        b.push(mv)
    except Exception as e:
      print("ILEGAL",f['k'],n,i+1,m,e);bad+=1;continue
    if len(ms)>20:print("LARGA",f['k'],n,len(ms))
    for k in ideas:
      if k>len(ms):print("IDEA fuera",f['k'],n,k)
    for a in arr:
      try: chess.Move.from_uci(a)
      except: print("FLECHA mala",f['k'],n,a)
      if len(a)==4 and a[:2]==a[2:]:print("FLECHA nula",f['k'],n,a)
print("ilegales",bad)
E.quit()
