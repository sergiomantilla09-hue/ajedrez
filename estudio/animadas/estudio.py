# Fábrica del video de un ESTUDIO (DISENO 5.4q): un tema completo, con todos sus caminos, en un solo video con capítulos.
# Uso: python estudio.py [--jugadas|--armar] <id>   · lee guiones/<id>.txt y deja <id>.json y <id>.m4a en TRABAJO/salida
# --armar rehace audio y movimientos con las tomas ya grabadas (copiadas en TRABAJO/voces) y sin volver a pasar Stockfish
# Un ^ dentro de la frase marca el punto exacto en que cae la jugada (si no, cae al nombrar la casilla).
# Formato del guion: "# capítulo" · "= nombre del camino | posición de partida (SAN, fen:... o @base)" · "frase | jugadas con ! ? !! ?? !? (apuesta tuya: buena, pero no la más tranquila; el guion lo dice) | r:de a color, l:casilla color, gol"
import difflib,json,os,re,sys,wave,zlib,subprocess,base64,chess,chess.engine,numpy as np,soundfile as sf
from multiprocessing import Pool
import hacer as H
from mezcla import SR,res,pon,filt,knock,whoosh,vidrio,campana,boom,saw
# UNA SOLA VOZ por videoclase (regla de Sergio): todo se graba con 3.8, que mantiene la voz entre tomas; 2.5-flash-preview la cambia. Si se acaba el cupo se espera a mañana, no se mezcla otro modelo.
# 3.8 lee en voz alta las indicaciones escritas como frase: solo entiende etiquetas entre corchetes. Cupo: 10 tomas al día; con 2 capítulos por toma son 5.
GUIA={'gemini-3.8-flash-tts':'[calm] [slow] [warm teacher] '}
H.TTS=list(GUIA);POR=2
def lee(i):
    G={'caps':[]};B={};C=S=None
    for n,l in enumerate(open(f'{H.AQUI}/guiones/{i}.txt'),1):
        l=l.strip()
        if not l:continue
        if l[0]=='@':a,b=l[6:].split(':',1);B[a.strip()]=b.strip()
        elif l[0]=='#':C={'n':l[1:].strip(),'seg':[]};G['caps'].append(C)
        elif l[0]=='=':
            a,b=(l[1:].split('|')+[''])[:2];b=b.strip();S={'n':a.strip(),'base':B.get(b,b),'esc':[]};C['seg'].append(S)
        elif C is None:a,b=l.split(':',1);G[a]=b.strip()
        else:
            v,m,x=([p.strip() for p in l.split('|')]+['',''])[:3];i=[k-n for n,k in enumerate(k for k,c in enumerate(v) if c=='^')];v=v.replace('^','');E={'v':v,'pos':i,'m':[],'k':[],'r':[],'l':[],'n':n}
            for t in m.split():
                q=re.match(r'^([^!?]+)([!?]*)$',t);E['m'].append(q[1]);E['k'].append(q[2])
            for t in filter(None,(t.strip() for t in x.split(','))):
                if t=='gol':E['gol']=1;continue
                if t[:2]in('r:','l:'):tipo=t[0];t=t[2:]
                E[tipo].append(t)
            S['esc'].append(E)
    return G
def tramo(a):   # un camino con su propio motor; así los caminos se comprueban a la vez
    C,S,yo=a;e=chess.engine.SimpleEngine.popen_uci(['node',H.SFISH],timeout=60);lim=chess.engine.Limit(depth=17);hondo=chess.engine.Limit(depth=20);mal=[];V={};top=lambda v:max(-900,min(900,v))
    def val(b):
        f=b.fen()
        if f not in V:V[f]=(-10000 if b.turn else 10000) if b.is_checkmate() else 0 if b.is_stalemate() else e.analyse(b,lim)['score'].white().score(mate_score=10000)
        return V[f]*(1 if yo else -1)
    fen=S['base'][:4]=='fen:';b=chess.Board(S['base'][4:]) if fen else chess.Board();[b.push_san(s) for s in S['base'].split() if not fen];S['fen']=b.fen();o=[];malo=0
    for E in S['esc']:
        E['u']=[];E['san']=[];E['cap']=[]
        for s,k in zip(E['m'],E['k']):
            w=f"línea {E['n']} {s}{k}"
            try:m=b.parse_san(s)
            except ValueError:e.quit();return S,'',[f'{w}: ilegal en {b.fen()}']
            san=b.san(m)
            if san!=s:mal.append(f'{w}: se escribe {san}')
            mia=b.turn==yo;a=val(b);E['cap'].append(b.is_capture(m));f0=b.copy();b.push(m);d=top(val(b))-top(a)
            if 60<abs(d)<200 and not malo:   # en el límite manda una mirada más honda (a profundidad 17 un sacrificio bueno parece un error)
                for q in(f0,b):V.pop(q.fen(),None)
                lim,h0=hondo,lim;a=val(f0);d=top(val(b))-top(a);lim=h0
            if mia and '?' in k and k!='!?':malo=1
            if mia and not malo and d<-(150 if top(a)>550 else 130 if k=='!?' else 95 if '!' not in k else 75):mal.append(f'{w}: pierde {d}')
            if not mia and k=='??' and d<150 and a<9000 or not mia and k=='?' and d<40:mal.append(f'{w}: no es tan malo ({d})')
            if not mia and not k and d>130:mal.append(f'{w}: es un error sin marcar ({d})')
            E['u'].append(m.uci());E['san'].append(H.esp(san));o.append(s+k)
        if bool(E.get('gol'))!=('MATE' in E['v']):mal.append(f"línea {E['n']}: mate mal marcado")
    t=f"{C} / {S['n']}: {' '.join(o)}  → {val(b)/100:+.2f}";e.quit();return S,t,mal
def comprueba(G):   # cada jugada es legal; las tuyas son buenas salvo las marcadas ?; los errores del rival (? y ??) lo son de verdad
    T=[(C['n'],S,G['lado']=='w') for C in G['caps'] for S in C['seg']];mal=[]
    with Pool(4) as p:R=p.map(tramo,T,chunksize=1)
    for (S,t,m),(_,S0,_) in zip(R,T):S0.update(S);mal+=m;print(t)
    if mal:raise H.Mal('\n'.join(mal))
def frases(v):   # trozos cortos para los subtítulos
    o=[]
    for p in re.findall(r'[^,.:;?!]+[,.:;?!…]*\s*',v):
        p=p.strip()
        if o and len(o[-1])+len(p)<34 and not o[-1][-1]in'.?!':o[-1]+=' '+p
        elif len(p)>46:
            w=p.split();k=len(w)//2;o+=[' '.join(w[:k]),' '.join(w[k:])]
        else:o.append(p)
    return o
NOM={'K':'rey','Q':'dama','R':'torre','B':'alfil','N':'caballo'}
def cuando(E):   # letra del guion en la que la voz nombra cada jugada
    v=E['v'].lower();t=list(E['pos'][:len(E['m'])]);pos=t[-1]+1 if t else 0   # con ^ en el guion se fija a mano
    for s in E['m'][len(t):]:
        q='enroc' if s[0]=='O' else re.sub('[+#]','',s)[-2:];i=v.find(q,pos)
        if i<0 and s[0]!='O':i=v.find('toma',pos)
        t.append(i if i>=0 else None);pos=i+1 if i>=0 else pos
    n=len(t);o=[]
    for i,x in enumerate(t):
        if x is None:
            a=next((t[j] for j in range(i-1,-1,-1) if t[j] is not None),0);z=next((t[j] for j in range(i+1,n) if t[j] is not None),len(v)*.9);c=sum(1 for j in range(i,n) if t[j] is None and all(t[k] is None for k in range(i,j+1)));x=a+(z-a)/(c+1);t[i]=x
        o.append(x)
    return o
def legales(G):   # lo mismo que tramo, sin motor: para volver a armar un guion ya comprobado
    for C in G['caps']:
        for S in C['seg']:
            fen=S['base'][:4]=='fen:';b=chess.Board(S['base'][4:]) if fen else chess.Board();[b.push_san(s) for s in S['base'].split() if not fen];S['fen']=b.fen()
            for E in S['esc']:
                E.update(u=[],san=[],cap=[])
                for s in E['m']:m=b.parse_san(s);E['u'].append(m.uci());E['san'].append(H.esp(b.san(m)));E['cap'].append(b.is_capture(m));b.push(m)
def oraciones(base,L,seg):   # PRIMERO LA VOZ (regla de Sergio, 2-ene): la toma se separa en oraciones completas por sus silencios reales
    x,sr,T=H.trozos(base+'.wav');f=base+'-oido.json';O=json.load(open(f)) if os.path.exists(f) else None;q=lambda a,b:difflib.SequenceMatcher(None,a,b,autojunk=False).ratio()
    if not O or len(O)!=len(T):O=H.oido(x,sr,T);json.dump(O,open(f,'w'),ensure_ascii=False)
    O=[H.plano(o) for o in O];i0=next(i for i,t in enumerate(T) if t[1]>seg[0][0]+.02);V=[(E,v) for E in L for v in re.findall(r'[^.?!]+[.?!]*\s*',E['v'])];P=[H.plano(H.habla(v)) for _,v in V];n=len(P);hab=sum(b-a for a,b in T[i0:])/sum(map(len,P));C={(0,i0+j):.15*j for j in range(7)};B={}   # la voz a veces lee en alto la indicación del comienzo («calma, slow…»): esos trozos sueltos se saltan
    # el oído a veces corre la lista un puesto: además del texto cuentan cuánto debe durar cada oración y qué tan largo es el silencio que la sigue
    for k in range(1,n+1):
        for j in range(i0+k,len(T)+1):
            for i in range(max(i0+k-1,j-14),j):
                if (k-1,i) in C:
                    g=T[j][0]-T[j-1][1] if j<len(T) else .7;c=C[k-1,i]+abs(sum(b-a for a,b in T[i:j])-hab*len(P[k-1]))+1.5*(1-q(P[k-1],''.join(O[i:j])))-1.5*min(g,.7)+(1 if g<.25 else 0)
                    if c<C.get((k,j),1e9):C[k,j]=c;B[k,j]=i
    j=len(T);R=[]
    for k in range(n,0,-1):i=B[k,j];R.append((i,j));j=i
    R=R[::-1]
    if j>i0:print('  se quita del comienzo:',O[i0:j])
    for E in L:E['o']=[]
    G=[]
    for k,((E,v),(i,j)) in enumerate(zip(V,R)):
        a,b=T[i][0],T[j-1][1];pa=T[i-1][1] if i else 0;sb=T[j][0] if j<len(T) else b+.4;o={'v':v.strip(),'p':sum(len(y['v'])+1 for y in E['o']),'a':a,'b':b,'tr':T[i:j],'x0':a-min(.12,(a-pa)*.35),'x1':b+min(.3,(sb-b)*.6)}   # x0 y x1: se corta dentro del silencio, para no comerse el final de ninguna palabra
        if E['o'] and a-pa<.2:y=E['o'][-1];y.update(v=y['v']+' '+o['v'],b=b,x1=o['x1'],tr=y['tr']+o['tr']);G[-1]=(y,G[-1][1]+P[k]);print('  la voz no respira entre:',y['v'])
        else:E['o'].append(o);G.append((o,P[k]))
    def oye(G):
        r=[]
        for i in range(0,len(G),9):r+=[(q(p,H.plano(t)),o,p,t) for (o,p),t in zip(G[i:i+9],H.oido(x,sr,[(o['a'],o['b']) for o,_ in G[i:i+9]]))]
        return r
    m=[(o,p) for c,o,p,_ in oye(G) if c<.8];m=[(c,o['v'],t) for o1 in m for c,o,p,t in oye([o1]) if c<.8]   # las dudosas se oyen solas
    for c,v,t in m:print(f'  REVISAR {c:.2f}: «{v}» se oyó «{t}»')
def dentro(o,f):   # segundo en que la voz va por la fracción f de la oración, sin contar los silencios de las comas
    q=f*sum(b-a for a,b in o['tr'])
    for a,b in o['tr']:
        if q<=b-a+1e-6:return a+q-o['a']
        q-=b-a
    return o['b']-o['a']
RESPIRO={'':1.0,'jugada':1.4,'pregunta':1.7,'camino':2.2}   # segundos de silencio de verdad después de cada oración
def voces(G):   # POR capítulos en cada toma
    for i in range(0,len(G['caps']),POR):
        CC=G['caps'][i:i+POR];N=[sum(len(S['esc']) for S in C['seg']) for C in CC];x,sr,seg=H.voz({'id':f"{G['id']}-t{i//POR+1}",'esc':[E for C in CC for S in C['seg'] for E in S['esc']]});oraciones(f"{H.VOCES}/{G['id']}-t{i//POR+1}",[E for C in CC for S in C['seg'] for E in S['esc']],seg)
        for C,n in zip(CC,N):C['voz']=(x,sr,seg[:n]);seg=seg[n:]
        print('toma',i//POR+1,' + '.join(C['n'] for C in CC),round(len(x)/sr),'s',flush=True)
def arma(G):
    D={'calma':1,**{k:G[k] for k in('id','titulo','lado','intro','patron','cierre')}};D.update(audio=G['id']+'.m4a',caps=[],seg=[],rayos=[],luz=[],voz=[],paradas=[]);cor=[];T=.5;tm=0
    for ci,C in enumerate(G['caps']):
        x,sr,seg=C['voz'];seg=iter(seg);D['caps'].append({'t':round(max(0,T-.4),2),'n':C['n']})
        for S in C['seg']:
            t0=round(max(0,T-.4),2);Z={'t':t0,'n':S['n'],'fen':S['fen'],'mov':[],'san':[]};D['seg'].append(Z);tm=t0
            for E in S['esc']:
                next(seg)
                if E.get('gol'):T=max(T,tm+.7)
                J=[[x,u,k if k!='?' else '??',san] for x,u,k,san in zip(cuando(E),E['u'],E['k'],E['san'])];fin=ult=T;T0=T
                for n,o in enumerate(E['o']):
                    L=o['b']-o['a'];lim=E['o'][n+1]['p'] if n+1<len(E['o']) else 1e9;M=[j for j in J if o['p']<=j[0]<lim];F=frases(o['v']);tot=sum(len(f)+2 for f in F);y=0;cor.append((ci,o,T))
                    for f in F:D['voz'].append([round(T+dentro(o,y/tot+(.004 if y else 0)),2),round(T+dentro(o,(y+len(f)+2)/tot-.004),2),f]);y+=len(f)+2
                    t=[T+dentro(o,min(1,(j[0]-o['p'])/max(1,len(o['v']))))+.15 for j in M]
                    for i in range(len(t)-1,-1,-1):t[i]=min(t[i],(T+L if i==len(t)-1 else t[i+1]-.62))   # la pieza llega a su casilla antes del silencio
                    for i,(x,u,k,san) in enumerate(M):
                        t[i]=round(max(t[i],T+.55,tm+.62),2);tm=t[i];k='#' if '#' in san else k or('+' if '+' in san else '');Z['mov'].append([t[i],u,k]);Z['san'].append(san)
                    ult=max(T+L,tm if M else 0);fin=ult+RESPIRO['pregunta' if o['v'][-1]=='?' else 'jugada' if M else ''];T=fin
                T=T0
                r0=(tm+.15 if E['u'] else T+.25)
                if E['r']:fin=max(fin,r0+1.5)
                for r in E['r']:de,a2,c=r.split();D['rayos'].append({'t0':round(r0,2),'t1':round(fin,2),'de':de,'a':a2,'c':c})
                for l in E['l']:s,c=l.split();D['luz'].append([round(T+.1,2),round(fin,2),s,c,1.1])
                T=fin
                if E.get('gol'):T=max(T,tm+2.8)
            T=max(T,ult+RESPIRO['camino'])
        T+=.3
    D['dur']=round(T+.4,2);return D,cor
def mezcla(G,D,cor,out):   # voz al frente, piezas de madera y un acorde muy suave de fondo
    import mezcla as M
    M.N=N=int(D['dur']*SR);fx=np.zeros((N,2));mus=np.zeros((N,2));voz=np.zeros(N)
    for ci,o,t in cor:
        x,sr,_=G['caps'][ci]['voz'];c=x[int(o['a']*sr):int(o['b']*sr)];s=res(x[int(o['x0']*sr):int(o['x1']*sr)],sr)*.15/np.sqrt((c**2).mean()+1e-9);n=int(.012*SR);z=max(n,int((o['x1']-o['b'])*.6*SR));s[:n]*=np.linspace(0,1,n);s[-z:]*=np.linspace(1,0,z);i=int((t-(o['a']-o['x0']))*SR);s=s[:N-i];voz[i:i+len(s)]+=s
    voz=np.tanh(voz*1.05);ac=[(1,1.25,1.5),(.8333,1.0417,1.25),(.75,.9375,1.125),(.8333,1.0417,1.25)];tt=np.arange(int(8.5*SR))/SR;env=np.minimum(tt/2.5,1)*np.minimum((8.5-tt)/2.5,1)
    PAD=[sum(np.sin(2*np.pi*f*r*tt+p)*g for r in q for f,g,p in((130.8,.5,0),(131.3,.4,1),(261.6,.18,2)))*env/3 for q in ac]
    for k in range(int(D['dur']//7)+1):pon(mus,k*7,PAD[k%4],.05)
    caps=[c for C in G['caps'] for S in C['seg'] for E in S['esc'] for c in E['cap']];KN=knock();VI=vidrio()
    for (t,u,k),cap in zip([m for S in D['seg'] for m in S['mov']],caps):
        p=('abcdefgh'.index(u[2])-3.5)/7;pon(fx,t,KN,.5,p)
        if cap:pon(fx,t+.02,KN,.3,p)
        if k=='??':pon(fx,t+.4,saw(82,.45,320),.2)
        if k=='!!':pon(fx,t,campana([880,1318.5,1760]),.22,p)
        elif '!' in k:pon(fx,t,campana([987,1480],.7),.07,p)
        if k=='#':pon(fx,t+.7,campana([440,554,659,880],2.2),.32);pon(fx,t+.7,boom(),.35)
    for C in D['caps'][1:]:pon(fx,C['t'],campana([523,659,784],1.1),.12)
    y=mus+fx*.6+voz[:,None];y[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None];y=np.tanh(y*1.1);t='/tmp/mix_%d.wav'%os.getpid();sf.write(t,y*.95/max(1,abs(y).max()),SR);subprocess.run(['ffmpeg','-loglevel','error','-y','-i',t,'-ac','1','-c:a','aac','-b:a','56k','-movflags','+faststart',out],check=True);os.remove(t)
def main(i,solo,armar=0):
    G=lee(i);legales(G) if armar else comprueba(G);print(sum(len(E['v'].split()) for C in G['caps'] for S in C['seg'] for E in S['esc']),'palabras')
    if solo:return
    H.GUIA=GUIA;voces(G);D,cor=arma(G);mezcla(G,D,cor,f'{H.SALIDA}/{i}.m4a');json.dump(D,open(f'{H.SALIDA}/{i}.json','w'),ensure_ascii=False,separators=(',',':'));print(i,'listo:',D['dur'],'s,',os.path.getsize(f'{H.SALIDA}/{i}.m4a')//1024,'KB')
if __name__=='__main__':
    try:main([a for a in sys.argv[1:] if a[0]!='-'][0],'--jugadas' in sys.argv,'--armar' in sys.argv)
    except H.Mal as e:print('NO QUEDÓ:\n',e);sys.exit(1)
