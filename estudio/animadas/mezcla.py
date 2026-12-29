# Mezcla de una lección: voz + música y efectos hechos aquí mismo (nada con derechos de otros)
import subprocess,os,zlib,numpy as np,soundfile as sf
SR=44100;rng=np.random.default_rng(5);N=0
def res(a,sr):return np.interp(np.arange(0,len(a)*SR/sr)*sr/SR,np.arange(len(a)),a)
def pon(b,t,s,g=1,pan=0):
    i=int(t*SR);s=np.asarray(s)[:max(0,N-i)];
    if i<0 or not len(s):return
    b[i:i+len(s),0]+=s*g*np.sqrt((1-pan)/2)*1.41;b[i:i+len(s),1]+=s*g*np.sqrt((1+pan)/2)*1.41
T=lambda d:np.arange(int(d*SR))/SR
def filt(x,lo=None,hi=None):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR)
    if lo:F*=1/(1+(lo/np.maximum(f,1))**4)
    if hi:F*=1/(1+(f/hi)**4)
    return np.fft.irfft(F,len(x))
R=lambda d:rng.standard_normal(int(d*SR))
def kick():t=T(.32);return np.sin(2*np.pi*(46*t+18*(1-np.exp(-t*38))/3.8))*np.exp(-t*11)
def clap():t=T(.2);return filt(R(.2),900,6000)*np.exp(-t*24)*1.3
def hat(d=.05):t=T(d);return filt(R(d),7000)*np.exp(-t*70)
def saw(f,d,hi):t=T(d);x=sum(((f*k*t+p)%1-.5) for k,p in((1,0),(1.006,.3),(.995,.7)));e=np.minimum(t*200,1)*np.minimum((d-t)*30,1);return filt(x*e,None,hi)*.4
def knock():t=T(.16);return (np.sin(2*np.pi*310*t)*np.exp(-t*60)+.6*np.sin(2*np.pi*720*t)*np.exp(-t*95)+.5*filt(R(.16),1500,7000)*np.exp(-t*160))
def boom():t=T(1.3);return np.tanh(2.2*np.sin(2*np.pi*(38*t+16*(1-np.exp(-t*14))/1.4))*np.exp(-t*3.6))
def vidrio(n=26,d=.9):
    o=filt(R(d),2500)*np.exp(-T(d)*16)*.7
    for _ in range(n):
        f=rng.uniform(2200,8200);t0=rng.exponential(.12);q=T(.25);s=np.sin(2*np.pi*f*q)*np.exp(-q*rng.uniform(18,50))*rng.uniform(.05,.2);i=int(t0*SR);m=min(len(s),len(o)-i)
        if m>0:o[i:i+m]+=s[:m]
    return o
def campana(fs,d=1.4):t=T(d);return sum(np.sin(2*np.pi*f*t+.8*np.sin(2*np.pi*f*2.01*t)*np.exp(-t*6))*np.exp(-t*(3+k)) for k,f in enumerate(fs))/len(fs)
def sube(d,a=400,b=7000):t=T(d);x=R(d);k=int(.03*SR);o=np.zeros_like(x);
def riser(d):
    t=T(d);n=8;o=np.zeros(len(t));x=R(d)
    for k in range(n):
        lo=300*1.5**k;c=np.exp(-((t/d*n-k-.5)/1.1)**2);o+=filt(x,lo,lo*2.2)*c
    s=np.sin(2*np.pi*np.cumsum(180*2**(t/d*2.2))/SR)*.25
    return (o+s)*(t/d)**2
def whoosh(d=.45):t=T(d);return filt(R(d),350,2600)*np.sin(np.pi*t/d)**2
def mezcla(D,x,sr,cor,out,G):
    global N,rng
    N=int(D['dur']*SR);sem=zlib.crc32(D['id'].encode());rng=np.random.default_rng(sem);mus=np.zeros((N,2));fx=np.zeros((N,2));voz=np.zeros(N);dur=D['dur']
    for a,b,t in cor:
        s=res(x[int(max(0,a-.04)*sr):int((b+.07)*sr)],sr);n=int(.012*SR);s[:n]*=np.linspace(0,1,n);s[-n*3:]*=np.linspace(1,0,n*3);s=s/np.sqrt((s**2).mean()+1e-9)*.15;i=int((t-min(.04,a))*SR);s=s[:N-i];voz[i:i+len(s)]+=s
    voz=np.tanh(filt(voz,90)*1.05);cola=np.zeros(N)
    for d,g in((.031,.1),(.053,.08),(.083,.06),(.127,.04),(.19,.025)):k=int(d*SR);cola[k:]+=voz[:-k]*g
    voz=voz+filt(cola,250,5000)
    M=D['mov'];gol=next((m[0] for m in M if m[2]=='!!'),D['paradas'][0]['va']+.5);mate=M[-1][0]+.75 if D['mate'] else None;corta=mate-1.25 if mate else dur-1.2
    A=[55.0,49.0,51.91,58.27,46.25][sem%5];seq=[[1,1,2**(3/12),2**(-2/12)],[1,2**(-4/12),2**(3/12),2**(-2/12)],[1,2**(5/12),2**(3/12),2**(-2/12)]][sem//7%3];arp=[[0,3,7,10,7,3,12,7],[0,7,3,10,12,7,10,3],[12,7,3,0,7,10,7,3]][sem//31%3]
    for k in range(int(dur*4)):
        t=k*.25;full=gol<=t<corta;fin=mate is not None and t>=mate and t<dur-.5;intro=.75<=t<gol-.4;root=A*seq[(k//8)%4]
        if full or fin:
            if k%2==0:pon(mus,t,kick(),.58)
            if k%4==2:pon(mus,t,clap(),.24)
            pon(mus,t,hat(),.12,.3 if k%2 else -.3);pon(mus,t+.125,hat(.04),.065,-.4)
            if k%2:pon(mus,t,saw(root,.22,420+260*(k%8)/8),.6)
            else:pon(mus,t+.125,saw(root,.11,380),.4)
            pon(mus,t,saw(root*8*2**(arp[k%8]/12),.12,2600),.085,.5*(-1)**k)
        elif intro:
            if k%4==0:pon(mus,t,kick(),.28)
            pon(mus,t,saw(root,.2,min(420,170+25*t)),.38);pon(mus,t,hat(.03),.05,.4*(-1)**k)
        if k%8==0 and (full or intro):
            for q in(1,2**(3/12),2**(7/12)):pon(mus,t,filt(saw(root*4*q,2.0,900 if full else 500),200),.08)
    e=np.convolve(np.abs(voz)>.02,np.ones(int(.12*SR))/int(.12*SR),'same');mus*=(1-.6*np.clip(e*1.5,0,1))[:,None]
    Z=-1 if D['lado']=='b' else 1;pan=lambda q:Z*('abcdefgh'.index(q[0])-3.5)/7;ncap=0
    caps=[c for E in G['esc'] for c in E['cap']]
    for (t,u,k),cap in zip(M,caps):
        p=pan(u[2:]);pon(fx,t-.24,whoosh(.26),.1,p);pon(fx,t,knock(),.55,p)
        if cap:pon(fx,t,vidrio(),.4,p)
        if k=='!!':pon(fx,t-1.4,riser(1.4),.24);pon(fx,t,campana([880,1318.5,1760,2637]),.28,p);pon(fx,t,boom(),.48)
        if k=='??':pon(fx,t+.5,boom(),.48);pon(fx,t+.5,saw(82,.5,320),.28)
        if k=='+':pon(fx,t,campana([1174,1568,2349],.8),.2,p)
        if k=='!':pon(fx,t,campana([987,1480],.8),.18,p)
        if k=='#':pon(fx,t-1.2,riser(1.2),.26);pon(fx,t,boom(),.65)
    for f in D['fantasma']:pon(fx,f['t'],knock(),.3);pon(fx,f['t']+.5,boom(),.45);pon(fx,f['t']+.5,saw(82,.45,320),.28)
    if mate:pon(fx,mate,boom(),.85);pon(fx,mate,campana([440,554,659,880,1318],2.4),.4);pon(fx,mate+.4,vidrio(60,1.6),.48)
    pon(fx,0,whoosh(.8),.2);
    for k in range(16):pon(fx,k*.055+.1,knock(),.09,(-1)**k*.6)
    y=mus*.36+fx*.62+voz[:,None];y[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None];y=np.tanh(y*1.1);tmp='/tmp/mix_%d.wav'%os.getpid();sf.write(tmp,y*.95/max(1,abs(y).max()),SR);subprocess.run(['ffmpeg','-loglevel','error','-y','-i',tmp,'-ac','1','-c:a','aac','-b:a','56k','-movflags','+faststart',out],check=True)
