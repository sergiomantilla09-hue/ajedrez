# fotos completas simuladas: página con texto o pantalla, perspectiva, inclinación y sombra
import gen,cv2,numpy as np,random,struct,json,sys
random.seed(77);np.random.seed(77);U=random.uniform;C=gen.C;P='.PNBRQKpnbrqk'
import os;os.makedirs('e2e',exist_ok=True);T={}
for n in range(60):
    im,lab,book=gen.board(list(gen.SP));W,H=random.choice([(1100,1400),(1400,1100),(900,1600)]);
    pg=np.full((H,W),250 if book else random.choice([20,40,245]),np.uint8);col=20 if pg[0,0]>100 else 220
    k=U(.45,.95)*min(W,H)/400;b=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC);s=b.shape[0]
    x,y=int(U(0,max(1,W-s))),int(U(0,max(1,H-s)))
    for ty in range(20,H,random.choice([26,34])):
        cv2.putText(pg,' '.join(''.join(random.choice('abcdefghilmnoprstuxA8') for _ in range(random.randint(2,9))) for _ in range(22)),(random.choice([5,40]),ty),0,.6,col,1,cv2.LINE_AA)
    h,w=min(s,H-y),min(s,W-x);pg[y:y+h,x:x+w]=b[:h,:w]
    m=min(W,H)*.045;src=np.float32([[0,0],[W,0],[W,H],[0,H]]);dst=(src*.92+[W*.04,H*.04]+np.random.uniform(-m,m,(4,2))*(book or n%3==0)).astype(np.float32);M=cv2.getPerspectiveTransform(src,dst)
    if book: a=U(-6,6);R=np.vstack([cv2.getRotationMatrix2D((W/2,H/2),a,1),[0,0,1]]);M=R@M
    f=cv2.warpPerspective(pg,M,(W,H),borderValue=90).astype(np.float32);f=cv2.GaussianBlur(f,(0,0),U(.3,1.4))*cv2.resize(np.random.uniform(.6,1.,(3,3)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)+np.random.randn(H,W)*U(0,6)
    f=np.clip(f,0,255).astype(np.uint8);k2=C*k;q=cv2.perspectiveTransform(np.float32([[[x+k2,y+k2],[x+9*k2,y+k2],[x+9*k2,y+9*k2],[x+k2,y+9*k2]]]),M)[0]
    if (q<-5).any() or (q[:,0]>W+5).any() or (q[:,1]>H+5).any(): continue
    fn=f'e2e/{n}.raw';open(fn,'wb').write(struct.pack('<II',W,H)+f.tobytes());cv2.imwrite(f'e2e/{n}.jpg',f);T[fn]=dict(b=''.join(P[i] for i in lab),q=q.tolist(),book=book)
json.dump(T,open('e2e/t.json','w'));print(len(T))
