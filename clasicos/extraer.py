import chess, chess.engine, json, sys
from partidas import G
E=chess.engine.SimpleEngine.popen_uci("stockfish")
E.configure({"Threads":2,"Hash":256})
WIN=300
def sc(info,turn):
  s=info["score"].pow(turn) if hasattr(info["score"],"pow") else info["score"].pov(turn)
  return s.score(mate_score=100000)
def an(b,d=20,mp=2):
  r=E.analyse(b,chess.engine.Limit(depth=d),multipv=mp)
  return [(x["pv"][0],x["score"].pov(b.turn).score(mate_score=100000)) for x in r]
def unique(b,mv):
  q=E.analyse(b,chess.engine.Limit(depth=12))
  if q["score"].pov(b.turn).score(mate_score=100000)<WIN-100: return None
  r=an(b,18)
  if r[0][0]!=mv: return None
  best=r[0][1]; sec=r[1][1] if len(r)>1 else -100000
  if best<WIN: return None
  if best>=90000: ok = sec<90000 or len(r)==1  # mate: only one mating move? allow if second not mate
  else: ok = best-sec>=250 and sec<WIN+100
  return best if ok else None
def first_depth(b,mv):
  # depth at which engine first prefers the move and keeps it
  last=None
  for d in range(1,21):
    r=E.analyse(b,chess.engine.Limit(depth=d))
    if r["pv"][0]==mv:
      if last is None: last=d
    else: last=None
  return last or 21
out=[]
import os
for (wn,bn,ev,title,pgn) in G:
  moves=pgn.split(); b=chess.Board(); sans=[]; ucis=[]
  for m in moves: mv=b.parse_san(m); ucis.append(mv); b.push(mv)
  b=chess.Board(); i=1; used=-1
  boards=[]; bb=chess.Board()
  for mv in ucis: boards.append(bb.copy()); bb.push(mv)
  while i<len(ucis):
    if i<=used: i+=1; continue
    pb=boards[i]; mv=ucis[i]
    v=unique(pb,mv)
    if v is None: i+=1; continue
    # it must create the advantage: before the opponent's previous move, mover wasn't already winning big
    prev=an(boards[i-1],16,1)[0][1]  # from opponent's view
    if prev<-WIN*2 and v<90000: i+=1; continue
    sol=[mv]; j=i
    while j+2<len(ucis):
      nb=boards[j+2]
      if nb.is_game_over(): break
      w=unique(nb,ucis[j+2])
      if w is None: break
      sol+= [ucis[j+1],ucis[j+2]]; j+=2
    # end on mover move; drop lines where last position not clearly winning
    end=boards[j].copy(); end.push(ucis[j])
    fd=first_depth(pb,mv)
    out.append(dict(game=f"{wn} – {bn}",ev=ev,title=title,start=boards[i-1].fen(),pre=ucis[i-1].uci(),sol=[m.uci() for m in sol],depth=fd,mate=v>=90000,eval=v,ply=i,white=pb.turn))
    print(title,i,[m.uci() for m in sol],"d",fd,"v",v,flush=True)
    used=j; i=j+1
json.dump(out,open("extraidos.json","w"),ensure_ascii=False,indent=0)
E.quit()
