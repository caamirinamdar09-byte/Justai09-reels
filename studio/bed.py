"""python3 bed.py <reel>: music and effects, already lowered under the speech. Settings in reels/<reel>/music.json"""
import numpy as np,json,subprocess,sys,pathlib
from scipy.signal import butter,sosfilt,fftconvolve
O=pathlib.Path(__file__).resolve().parent/'reels'/sys.argv[1];T=json.load(open(O/'timeline.json'));M=json.load(open(O/'music.json'));S=T['S'];sr=48000;n=int(S[-1]*sr);R=np.random.default_rng(M.get('seed',1))
f=lambda s,k,c:sosfilt(butter(2,c,k,fs=sr,output='sos'),s);A=lambda d:np.arange(int(d*sr))/sr
o=np.zeros((n,2));fx=np.zeros((n,2))
def add(b,s,t,g=1,p=0):
    i=int(t*sr)
    if i<0:s=s[-i:];i=0
    s=s[:max(0,n-i)]
    if len(s):b[i:i+len(s),0]+=s*g*(1-max(0,p));b[i:i+len(s),1]+=s*g*(1+min(0,p))
def pluck(q,d=2.4,b=.9):t=A(d);return sum(np.sin(2*np.pi*q*h*(1+.0004*h*h)*t)*np.exp(-t*(1.3+h*b))/h**1.35 for h in range(1,8))*np.minimum(1,t/.004)
def pad(q,d):t=A(d);return sum(np.sin(2*np.pi*q*h*t*(1+e)+R.random()*6)/h**1.6 for h in range(1,6) for e in(-.004,0,.004))*np.minimum(1,t/.5)*np.minimum(1,(d-t)/.5)
def boom(d=1.5):t=A(d);return np.sin(2*np.pi*(40*t+4*(1-np.exp(-t*26))))*np.exp(-t*3.2)+.3*f(R.normal(size=len(t)),'low',700)*np.exp(-t*14)
def whoosh(d=.5):t=A(d);return f(f(R.normal(size=len(t)),'high',600),'low',6000)*np.sin(np.pi*(t/d)**1.8)**2
def rise(d=1.5):t=A(d);k=t/d;return(f(R.normal(size=len(t)),'high',2500)*.4+np.sin(2*np.pi*(140*t+120*t*k))*.3)*k**2.4
def tick(q=1800):t=A(.06);return np.sin(2*np.pi*q*t)*np.exp(-t*95)+.3*R.normal(size=len(t))*np.exp(-t*220)
def bell(q=1200):t=A(1.6);return(np.sin(2*np.pi*q*t)+.5*np.sin(2*np.pi*q*2.76*t))*np.exp(-t*3)
FX=dict(boom=boom,whoosh=whoosh,rise=rise,tick=tick,bell=bell)
b=60/M['bpm'];t=0;i=0
while t<S[-1]-.3:
    B,*N=M['chords'][i%len(M['chords'])];d=min(4*b,S[-1]-t);quiet=any(x<=t<y for x,y in M.get('quiet',[]))
    if not quiet:
        for j,k in enumerate(M['pattern']):
            u=t+j*4*b/len(M['pattern'])
            if k is not None and u<S[-1]-.4:add(o,pluck(N[k%len(N)]*(2 if k>=len(N) else 1),b=M.get('damp',.9)),u,.055,(-1)**j*.3)
        for q in N[:3]:add(o,pad(q,d+.3),t,.018)
    add(o,pad(B,d+.2),t,.05)
    if t>=M['drums_from'] and not quiet:
        for j in range(4):
            if t+j*b<S[-1]-1.4:add(o,boom(.35)*np.exp(-A(.35)*9),t+j*b,.42 if j%2==0 else .2);add(o,f(R.normal(size=int(.06*sr)),'high',7500)*np.exp(-A(.06)*75),t+j*b+b/2,.06,.3)
    t+=4*b;i+=1
for q in S[1:-1]:add(fx,whoosh(),q-.3,.26);add(fx,boom(),q+.03,.38)
for e in M['fx']:add(fx,FX[e[0]](*e[3:]),e[1],e[2])
ir=R.normal(size=(int(1.8*sr),2))*np.exp(-np.arange(int(1.8*sr))/sr*3.4)[:,None]
o+=np.stack([fftconvolve(o[:,c],ir[:,c])[:n] for c in(0,1)],1)*.022
talk=np.zeros(n)
for a,c,q in T['seg']:talk[int(max(0,q-.06)*sr):int((q+c-a)*sr)]=1
talk=np.clip(fftconvolve(talk,np.ones(int(.12*sr))/int(.12*sr),'same'),0,1);e=np.ones(n);k=int(.9*sr);e[-k:]=np.linspace(1,0,k)**1.5
y=(o*.30*(1-.68*talk)[:,None]+fx*.17*(1-.72*talk)[:,None])*e[:,None];y=np.tanh(y*1.1)
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','2','-i','-','-c:a','aac','-b:a','192k',str(O/'bed.m4a')],input=y.astype('f4').tobytes(),check=True);print('bed',n/sr,'s')
