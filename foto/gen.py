import cairosvg,cv2,numpy as np,glob,os,sys,io,random
from multiprocessing import Pool
R='/home/claude/sets/lila/public/piece';P='PNBRQKpnbrqk';C=40;SZ=96
SKIP={'mono','shahi-ivory-brown','disguised','letter','horsey','pixel','shapes','kiwen-suwi','xkcd','totoy','anarcandy'}
BOOK=['merida','alpha','leipzig','cburnett','companion','chess7','chessnut','merida','merida','leipzig','cburnett','alpha']
def load():
    f='sprites.npz'
    if os.path.exists(f): return dict(np.load(f))
    o={}
    for s in sorted(os.listdir(R)):
        if s in SKIP: continue
        try:
            a=[]
            for p in P:
                fn=f"{R}/{s}/{'w' if p.isupper() else 'b'}{p.upper()}.svg"
                d=open(fn,encoding='utf8').read()
                im=cv2.imdecode(np.frombuffer(cairosvg.svg2png(bytestring=d.encode(),output_width=SZ,output_height=SZ),np.uint8),-1)
                g=cv2.cvtColor(im[:,:,:3],cv2.COLOR_BGR2GRAY);a.append(np.stack([g,im[:,:,3]],-1))
            o[s]=np.stack(a)
        except Exception as e: print('skip',s,str(e)[:80])
    np.savez(f,**o);return o
SP=load()
HOLD=['maestro','fresca','riohacha','companion','staunty']
rnd=random.random;U=random.uniform
def hatch(n,cell):
    # tramado de libro: líneas diagonales, dibujado a 3x y reducido
    k=3;im=np.full((n*k,n*k),255,np.uint8);sp=U(3.2,9)*k*cell/40;w=max(1,int(sp*U(.18,.5)))
    a=np.deg2rad(random.choice([45,45,45,-45,U(35,55),0,90]));dx,dy=np.cos(a),-np.sin(a);L=n*k*2
    for t in np.arange(-L,L,sp):
        cx,cy=n*k/2-dy*t,n*k/2+dx*t
        cv2.line(im,(int(cx-dx*L),int(cy-dy*L)),(int(cx+dx*L),int(cy+dy*L)),0,w,cv2.LINE_AA)
    return cv2.resize(im,(n,n),interpolation=cv2.INTER_AREA)
def board(sets):
    """tablero 10x10 celdas (1 de margen) de C px; devuelve imagen y etiquetas"""
    n=10*C;book=rnd()<.6;paper=255
    s=random.choice([b for b in BOOK if b in sets]) if book and rnd()<.85 else random.choice(sets)
    im=np.full((n,n),255.,np.float32)
    if not book: im[:]=U(20,255)
    if book:
        light=255.
        if rnd()<.75: dark=hatch(n,C).astype(np.float32)*1.
        else: dark=np.full((n,n),U(110,215),np.float32)
        ink=U(0,60);dark=ink+(255-ink)*dark/255
    else:
        light=U(150,255);dark=np.full((n,n),U(60,min(light-25,205)),np.float32);light=np.full((n,n),light,np.float32)
        if rnd()<.15: g=cv2.resize(np.random.randn(20,60).astype(np.float32),(n,n))*U(2,9);dark+=g;light+=g
    lab=np.zeros(64,np.int64);inv=set()
    dens=U(.15,.75);sc=U(.8,1.02) if book else U(.85,1.);halo=book and rnd()<.35
    psz=int(C*sc);sp=SP[s]
    if rnd()<.7: # deformar un poco el dibujo: así reconoce estilos de pieza que no ha visto
        A=np.float32([[U(.9,1.1),U(-.07,.07),0],[U(-.05,.05),U(.9,1.1),0]]);A[:,2]=SZ/2-A[:,:2]@np.float32([SZ/2,SZ/2]);er=rnd();k3=np.ones((3,3),np.uint8);o=[]
        for q in sp:
            q=cv2.warpAffine(q,A,(SZ,SZ),flags=cv2.INTER_LINEAR)
            if er<.2: q=np.stack([cv2.erode(q[:,:,0],k3),q[:,:,1]],-1)
            elif er<.35: q=np.stack([cv2.dilate(q[:,:,0],k3),q[:,:,1]],-1)
            o.append(q)
        sp=o
    hl=set(random.sample(range(64),2)) if (not book and rnd()<.4) else set()
    clear=book and rnd()<.25  # algunos libros limpian el fondo alrededor de la pieza
    dy=U(-.04,.04)*C
    for r in range(8):
        for c in range(8):
            y,x=(r+1)*C,(c+1)*C
            sq=dark if (r+c)%2 else light
            cell=np.full((C,C),light,np.float32) if np.isscalar(sq) else sq[y:y+C,x:x+C].copy()
            if r*8+c in hl: cell=cell*U(.8,1.1)+U(-10,10)
            im[y:y+C,x:x+C]=cell
    for i in range(64):
        if rnd()>dens: continue
        k=random.randrange(12);lab[i]=k+1;r,c=divmod(i,8)
        a=cv2.resize(sp[k],(psz,psz),interpolation=cv2.INTER_AREA).astype(np.float32)
        y=int((r+1)*C+(C-psz)/2+dy);x=int((c+1)*C+(C-psz)/2)
        al=a[:,:,1]/255.
        g=a[:,:,0]
        if halo:
            h=cv2.GaussianBlur(cv2.dilate(al,np.ones((5,5))),(3,3),0);im[y:y+psz,x:x+psz]=im[y:y+psz,x:x+psz]*(1-h)+255*h
        im[y:y+psz,x:x+psz]=im[y:y+psz,x:x+psz]*(1-al)+g*al
    im=np.ascontiguousarray(np.clip(im,0,255).astype(np.uint8))
    if rnd()<.7 or book:
        w=random.choice([1,1,2,3]);cv2.rectangle(im,(C-w//2-1,C-w//2-1),(9*C+w//2,9*C+w//2),int(U(0,60)),w)
    if not book and rnd()<.5: # coordenadas dentro de la casilla
        for i in range(8):
            col=U(30,230);cv2.putText(im,'87654321'[i],(C+1,(i+1)*C+10),0,.3,col,1,cv2.LINE_AA);cv2.putText(im,'abcdefgh'[i],((i+2)*C-8,9*C-2),0,.3,col,1,cv2.LINE_AA)
    elif rnd()<.6:
        for i in range(8):
            cv2.putText(im,'87654321'[i],(C-18,(i+1)*C+27),0,.55,20,1,cv2.LINE_AA);cv2.putText(im,'abcdefgh'[i],((i+1)*C+14,9*C+22),0,.55,20,1,cv2.LINE_AA)
    return im,lab,book
OUT=32;MG=.12
def cells(im,H):
    """im gris; H: coordenadas de tablero (0..8) -> px. Igual que en la app: 32x32 por casilla con 12% de margen, promedio 2x2"""
    q=(np.arange(64)+.5)/64*(1+2*MG)-MG
    X=(np.arange(8)[:,None]+q[None]).ravel()
    gx,gy=np.meshgrid(X,X);w=H[2,0]*gx+H[2,1]*gy+H[2,2]
    mx=((H[0,0]*gx+H[0,1]*gy+H[0,2])/w).astype(np.float32);my=((H[1,0]*gx+H[1,1]*gy+H[1,2])/w).astype(np.float32)
    a=cv2.remap(im.astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    a=a.reshape(256,2,256,2).mean((1,3)).reshape(8,32,8,32).transpose(0,2,1,3).reshape(64,32,32)
    return norm(a)
def norm(a):
    f=np.sort(a.reshape(64,-1),1);hi=f[:,972].reshape(8,8);lo=np.sort(a.ravel())[int(65536*.02)]
    h=np.zeros((8,8))
    for r in range(8):
        for c in range(8): h[r,c]=np.max(hi[max(0,r-1):r+2,max(0,c-1):c+2])
    h=np.maximum(h.reshape(64,1,1),lo+20)
    return np.clip((a-lo)/(h-lo),-.2,1.3)-.5
def sample(sets):
    im,lab,book=board(sets);n=im.shape[0]
    src=np.float32([[C,C],[9*C,C],[9*C,9*C],[C,9*C]])
    S=U(.42,1.15) # resolución de la foto: 17 a 46 px por casilla
    dst=(src*S+np.random.uniform(-.09,.09,(4,2)).astype(np.float32)*C*S*4*(rnd()<.6)).astype(np.float32)
    M=cv2.getPerspectiveTransform(src,dst);m=int(n*S)
    im=cv2.warpPerspective(im,M,(m,m),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
    if rnd()<.8:
        s=U(.2,1.5)*S; im=cv2.GaussianBlur(im,(0,0),max(.15,s))
    if rnd()<.15: k=np.zeros((5,5),np.float32);k[2,:]=.2;im=cv2.filter2D(im,-1,k if rnd()<.5 else k.T)
    im=im.astype(np.float32)
    if rnd()<.8:
        lo,hi=U(0,70),U(150,255);im=lo+(hi-lo)*im/255
        g=cv2.resize(np.random.uniform(.6,1.1,(3,3)).astype(np.float32),(m,m),interpolation=cv2.INTER_CUBIC) if rnd()<.7 else 1.
        im=im*g
    im=np.clip(im,0,255)
    if rnd()<.4: im=255*(im/255)**U(.6,1.6)
    im=im+np.random.randn(m,m)*U(0,9)*(rnd()<.7);im=np.clip(im,0,255).astype(np.uint8)
    if rnd()<.5: im=cv2.imdecode(cv2.imencode('.jpg',im,[1,random.randint(35,95)])[1],0)
    # error residual al encontrar las esquinas
    e=dst+np.random.normal(0,.05,(4,2)).astype(np.float32)*C*S
    H=cv2.getPerspectiveTransform(np.float32([[0,0],[8,0],[8,8],[0,8]]),e.astype(np.float32))
    return cells(im,H),lab
def job(a):
    seed,n,sets=a;random.seed(seed);np.random.seed(seed);X=[];Y=[]
    cv2.setNumThreads(1)
    for _ in range(n):
        x,y=sample(sets);X.append(np.clip((x+.7)*127.5,0,255).astype(np.uint8));Y.append(y)
    return np.concatenate(X),np.concatenate(Y)
def make(seed,n,sets):
    with Pool(2) as p: r=p.map(job,[(seed*1000+i,50,sets) for i in range(n//50)])
    return np.concatenate([a for a,_ in r]),np.concatenate([b for _,b in r]).astype(np.uint8)
if __name__=='__main__':
    import time
    print(len(SP),list(SP));t=time.time();x,y=make(1,200,list(SP));print(x.shape,time.time()-t)
    cv2.imwrite('mon.png',np.vstack([np.hstack([np.vstack([np.hstack(list(x[b*64+r*8:b*64+r*8+8])) for r in range(8)]) for b in range(k,k+5)]) for k in(0,55,110)]))
