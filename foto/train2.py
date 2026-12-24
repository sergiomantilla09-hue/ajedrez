import os,sys,time,numpy as np,jax,jax.numpy as jnp,optax,gen
sets=list(gen.SP)+['app']*3;final='final' in sys.argv;tr=sets if final else [s for s in sets if s not in gen.HOLD]
C1,C2,C3,D=20,40,72,128
def conv(x,w,b,s=1): return jax.lax.conv_general_dilated(x,w,(s,s),'SAME',dimension_numbers=('NHWC','HWIO','NHWC'))+b
def mp(x): return jax.lax.reduce_window(x,-jnp.inf,jax.lax.max,(1,2,2,1),(1,2,2,1),'VALID')
def fwd(p,x,key=None):
    x=jax.nn.relu(conv(x,p['w1'],p['b1'],2));x=mp(jax.nn.relu(conv(x,p['w2'],p['b2'])));x=mp(jax.nn.relu(conv(x,p['w3'],p['b3'])))
    x=x.reshape(x.shape[0],-1)
    if key is not None: x=x*jax.random.bernoulli(key,.75,x.shape)/.75
    x=jax.nn.relu(x@p['w4']+p['b4']);return x@p['w5']+p['b5']
r=np.random.default_rng(0)
he=lambda *s:jnp.asarray(r.normal(0,np.sqrt(2/np.prod(s[:-1])),s),jnp.float32);z=lambda n:jnp.zeros(n)
p=dict(w1=he(5,5,1,C1),b1=z(C1),w2=he(3,3,C1,C2),b2=z(C2),w3=he(3,3,C2,C3),b3=z(C3),w4=he(16*C3,D),b4=z(D),w5=he(D,13)*.3,b5=z(13))
if final:
    import subprocess
    q=np.load('m_final.npz');p={k:jnp.asarray(q[k]) for k in p}
    def mk(seed,n,st):
        subprocess.run([sys.executable,'-c',f"import gen,numpy as np;x,y=gen.make({seed},{n},{st!r});np.save('X.npy',x);np.save('Y.npy',y)"],check=True);return np.load('X.npy'),np.load('Y.npy')
    gen.make=mk
B=256;NB=int(os.environ.get('NB',3000));EP=int(os.environ.get('EP',7));steps=EP*(NB*64*5//8//B)
opt=optax.adamw(optax.warmup_cosine_decay_schedule(1e-4,5e-4,100,steps,2e-5),weight_decay=1e-3);st=opt.init(p)
@jax.jit
def step(p,st,x,y,k):
    def L(p): return optax.softmax_cross_entropy(fwd(p,x,k),jax.nn.one_hot(y,13)*.97+.03/13).mean()
    l,g=jax.value_and_grad(L)(p);u,st=opt.update(g,st,p);return optax.apply_updates(p,u),st,l
pred=jax.jit(lambda p,x:fwd(p,x).argmax(1))
dec=lambda x:(x.astype(np.float32)/127.5-.7)[...,None]
def ev(p,X,Y): 
    q=np.concatenate([np.asarray(pred(p,dec(X[i:i+1024]))) for i in range(0,len(X),1024)]);b=(q==Y).reshape(-1,64);return b.mean(),b.all(1).mean()
Vb=gen.make(9001,300,gen.HOLD);V=gen.make(9002,300,tr)
key=jax.random.PRNGKey(0);t=time.time();n=0
for e in range(EP):
    X,Y=gen.make(10+e+(900 if final else 0),NB,tr);keep=np.where((Y>0)|(r.random(len(Y))<.35))[0];r.shuffle(keep)
    ls=0;m=0
    for i in range(0,len(keep)-B,B):
        j=np.sort(keep[i:i+B]);key,k=jax.random.split(key);p,st,l=step(p,st,dec(X[j]),Y[j],k);ls+=l;m+=1
    n+=m;print(e,'steps',n,'/',steps,'loss %.3f'%(ls/m),'val',ev(p,*V),'hold',ev(p,*Vb),'%.0fs'%(time.time()-t),flush=True)
    np.savez('m_final.npz' if final else 'm_val.npz',**{k:np.asarray(v) for k,v in p.items()})
