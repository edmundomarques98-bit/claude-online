import numpy as np, wave, subprocess, os, sys, json
PL=json.load(open('/tmp/sp/v3/plan.json'));AN=np.array(PL['anchors'])
def M(old): return float(np.interp(old,AN[:,1],AN[:,0]))
SR=44100; DUR=PL['end']; N=int(SR*DUR)
L=np.zeros(N); rng=np.random.default_rng(3)
def put(sig,t,g=1.0,raw=False):
    if not raw: t=M(t)
    i=int(t*SR); j=min(N,i+len(sig))
    if i<N: L[i:j]+=sig[:j-i]*g
def env(n,a=.002,d=.2):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def kick():
    n=int(.45*SR);t=np.arange(n)/SR;f=45+120*np.exp(-t*28);ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*env(n,.001,.18)*1.0
def hat(o=False):
    n=int((.25 if o else .06)*SR);x=rng.standard_normal(n);x=np.diff(np.r_[0,x]);return x*env(n,.0005,.08 if o else .02)*.25
def clap():
    n=int(.25*SR);x=rng.standard_normal(n);return x*env(n,.001,.07)*.35
def bass(f,dur):
    n=int(dur*SR);t=np.arange(n)/SR;s=np.tanh(2.2*np.sin(2*np.pi*f*t))*.5+np.sin(2*np.pi*f/2*t)*.5
    return s*np.minimum(1,t/.01)*np.exp(-t/.35)*.38
def beep(f,d,g=.35):
    n=int(d*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*f*t)*np.minimum(1,t/.003)*np.exp(-t/(d/3))*g
def whoosh(d=.7,rev=False,g=.45):
    n=int(d*SR);x=rng.standard_normal(n);
    # band sweep via moving average differences
    out=np.zeros(n);w=np.hanning(n)
    k=np.linspace(40,4,n).astype(int)
    c=np.cumsum(np.r_[0,x]); 
    for i in range(0,n,256):
        kk=k[i];seg=slice(i,min(n,i+256));idx=np.arange(seg.start,seg.stop)
        lo=np.maximum(0,idx-kk);out[idx]=(c[idx]-c[lo])/kk
    out=out/np.abs(out).max()*w
    return (out[::-1] if rev else out)*g
def impact(g=.9):
    n=int(1.6*SR);t=np.arange(n)/SR;f=38+60*np.exp(-t*10)
    s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.6)+rng.standard_normal(n)*np.exp(-t/.08)*.3
    return s*g
def shutter():
    n=int(.18*SR);x=rng.standard_normal(n);t=np.arange(n)/SR
    e=np.exp(-t/.008)+0.8*np.exp(-np.maximum(0,t-.07)/.01)*(t>.07)
    return x*e*.55
BPM=120;b=60/BPM
# intro pad 0-3.2 : low drone
t=np.arange(int(M(3.2)*SR))/SR;pad=(np.sin(2*np.pi*55*t)+.5*np.sin(2*np.pi*110.3*t))*np.minimum(1,t/1.5)*.12
put(pad,0)
def sq(f,d,g):
    n=int(d*SR);t=np.arange(n)/SR;x=np.sign(np.sin(2*np.pi*f*t))*.6+np.sin(2*np.pi*f*2*t)*.25
    return x*np.minimum(1,t/.002)*np.minimum(1,(d-t)/.01)*g
for tt in [.44,1.29,2.43]: put(sq(1000,.16,.32),tt); put(kick(),tt,.7)
put(sq(2000,.42,.30),1.9,raw=True)

put(impact(),3.2)
# groove 3.2 -> 42.6
notes=[55,55,65.4,49]
start=M(3.2);end=DUR-1.0
k=0;tb=start
while tb<end:
    beat=k%4;bar=k//4
    put(kick(),tb, .9,raw=True)
    put(hat(),tb+b/2,raw=True)
    if beat in(1,3): put(clap(),tb,.8,raw=True)
    if k%2==0: put(bass(notes[(bar)%4],b*.9),tb+b/2,raw=True)
    put(hat(),tb+b*.75,.5,raw=True)
    k+=1;tb+=b
# risers/whooshes at scene changes
for s in [6.2,10.25,14.1,18.0,22.1,27.45,32.65,37.6]:
    put(whoosh(.8,rev=True,g=.3),s-.75);put(whoosh(.6,g=.25),s)
# card pops
for a,n in [(10.25,4),(14.1,4),(18.0,5)]:
    for i in range(n): put(beep(1200+150*i,.12,.12),a+.35+i*.28);put(kick()[:4000],a+.35+i*.28,.4)
# drone buzz
t0,t1=M(22.2),M(27.4);n=int((t1-t0)*SR);t=np.arange(n)/SR
f=190+12*np.sin(2*np.pi*.7*t);ph=2*np.pi*np.cumsum(f)/SR
saw=(ph/(2*np.pi))%1*2-1; saw2=((ph*1.51)/(2*np.pi))%1*2-1
vol=np.minimum(1,t/1.2)*np.minimum(1,(t1-t0-t)/0.8)*(.6+.4*np.sin(2*np.pi*9*t))
bz=(saw+saw2*.6)*vol*.07
bz=np.convolve(bz,np.ones(6)/6,'same'); put(bz,t0,raw=True)
# polaroids + shutters
for tt in [27.9,28.4]: put(whoosh(.35,g=.25),tt)
for tt in [28.62,29.57,30.88]: put(shutter(),tt)
put(impact(.6),34.5)
put(impact(.9),38.2)
# outro shimmer
t=np.arange(int(1.6*SR))/SR;put(np.sin(2*np.pi*1760*t)*np.exp(-t/.5)*.08,41.1)
music=L.copy()
# fade out end
fo=int(1.0*SR);music[-fo:]*=np.linspace(1,0,fo)
def wr(fn,x):
    x=np.clip(x,-1,1);d=(x*32767).astype('<i2')
    with wave.open(fn,'w') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(d.tobytes())
music=music/np.abs(music).max()*.9
wr('/tmp/sp/v3/music.wav',music)
print('ok')
