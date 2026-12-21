import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR=48000; TOT=14.433; rng=np.random.default_rng(3)
mix=np.zeros(int((TOT+1)*SR))
def bp(x,lo,hi,o=4): return sosfilt(butter(o,[lo,hi],'bandpass',fs=SR,output='sos'),x)
def hp(x,f): return sosfilt(butter(4,f,'highpass',fs=SR,output='sos'),x)
def put(x,t,g=1.0):
    s=int(t*SR); n=min(len(x),len(mix)-s); mix[s:s+n]+=x[:n]*g
def env_adsr(n,a,r):
    t=np.arange(n)/SR; e=np.minimum(1,t/a); e*=np.minimum(1,(n/SR-t)/r).clip(0,1); return e
def norm(x): return x/np.abs(x).max()
def pop():
    n=int(0.14*SR); t=np.arange(n)/SR; f=260+900*np.exp(-t/0.018)
    a=np.sin(2*np.pi*np.cumsum(f)/SR)*np.minimum(1,t/0.002)*np.exp(-t/0.035)
    a[:480]+=bp(rng.standard_normal(480),1500,8000)*np.exp(-np.arange(480)/70)*0.4; return norm(a)
def small_pop(f0):
    n=int(0.05*SR); t=np.arange(n)/SR; f=f0*(1+1.5*np.exp(-t/0.006))
    return norm(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.012))
def hiss(d):
    n=int(d*SR); x=hp(rng.standard_normal(n),3500)
    am=1+0.15*np.sin(2*np.pi*23*np.arange(n)/SR)
    return norm(x*env_adsr(n,0.025,0.12)*am)
def whoosh(d,up=True):
    n=int(d*SR); t=np.arange(n)/SR; x=rng.standard_normal(n); out=np.zeros(n)
    seg=n//12
    for k in range(12):
        c=(400+3200*(k/11 if up else 1-k/11)); s=slice(k*seg,(k+1)*seg if k<11 else n)
        out[s]=bp(x,c*0.6,min(c*1.6,20000),2)[s]
    e=np.sin(np.pi*t/d)**2; return norm(out*e)
def bling():
    n=int(1.3*SR); t=np.arange(n)/SR; a=np.zeros(n)
    for i,f in enumerate([2093,2637,3136,4186,5274]):
        d=int(i*0.035*SR); tt=t[:n-d]
        a[d:]+=np.sin(2*np.pi*f*tt*(1+0.002*np.sin(2*np.pi*6*tt)))*np.exp(-tt/0.35)*(0.9**i)
    return norm(a)
def crackle(d,rate):
    n=int(d*SR); x=np.zeros(n); k=rng.poisson(rate*d)
    for p in rng.uniform(0,d-0.01,k):
        s=int(p*SR); L=int(0.003*SR); x[s:s+L]+=bp(rng.standard_normal(L),2000,9000,2)*np.exp(-np.arange(L)/40)*rng.uniform(0.2,1)
    return norm(x)
# --- timeline (seconds in the edited video) ---
put(whoosh(0.45),0.0,0.25)
for t in [1.0,4.6,9.0,11.7]: put(pop(),t,0.55)
put(hiss(0.35),2.9,0.35)                      # short "psst" test press
put(hiss(1.25),3.31,0.45)                     # foam coming out
put(crackle(2.6,30),3.4,0.25)                 # foam fizz
put(whoosh(0.5),6.0,0.35); put(whoosh(0.4,False),7.3,0.25)
for i in range(22):                           # bubble burst transition
    put(small_pop(rng.uniform(500,1400)),8.5+rng.uniform(0,0.55),rng.uniform(0.15,0.35))
put(bling(),9.02,0.32); put(bling(),11.72,0.22)
for i in range(10):                           # finale bubbles popping softly
    put(small_pop(rng.uniform(700,1500)),12.0+rng.uniform(0,2.3),rng.uniform(0.08,0.16))
mix=mix[:int(TOT*SR)]; mix=mix/np.abs(mix).max()*0.85
sf.write('sfx_track.wav',np.stack([mix,mix],1).astype('float32'),SR)
print('ok', round(20*np.log10(np.sqrt((mix**2).mean())),1))
