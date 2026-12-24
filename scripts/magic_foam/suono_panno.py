import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
from scipy.ndimage import uniform_filter1d
SR=44100; rng=np.random.default_rng(5)
m=np.load('motion.npy'); T0=6.4+1/30           # motion[i] = change between frames i and i+1
fr_t=T0+np.arange(len(m))/30
sp=np.clip((uniform_filter1d(m,3)-8)/28,0,1)    # 0..1 hand speed
sp[fr_t<6.78]=0
dur=fr_t[-1]-6.7+0.3; t=np.arange(int(dur*SR))/SR+6.7
env=np.interp(t,fr_t,sp)
env=uniform_filter1d(env,int(0.03*SR))**0.8     # smooth attack/release
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'bandpass',fs=SR,output='sos'),x)
def lp(x,f): return sosfilt(butter(2,f,'lowpass',fs=SR,output='sos'),x)
out=[]
for ch in range(2):
    n=len(t); w=rng.standard_normal(n)
    pink=lp(np.cumsum(w)*0.02-uniform_filter1d(np.cumsum(w)*0.02,2000),6000)   # soft, darker noise
    swish=bp(rng.standard_normal(n),250,3500)*0.8+pink*0.6                       # cloth sliding on glass
    # brightness follows speed: faster strokes = brighter
    bright=bp(rng.standard_normal(n),2500,7000)*env*0.12
    # fine fibre "grit": tiny impulses, density proportional to speed
    grit=np.zeros(n); k=int(env.sum()/SR*260)
    pos=rng.choice(n,size=k,p=env/env.sum())
    for p in pos:
        L=min(90,n-p); grit[p:p+L]+=rng.uniform(0.2,1)*np.exp(-np.arange(L)/12)*rng.choice([-1,1])
    grit=bp(grit,1500,9000)*0.15
    # light hand-pressure thumps at stroke direction changes (low end)
    body=lp(rng.standard_normal(n),180)*0.1
    x=(swish*env+bright+grit+body*env)
    out.append(x)
x=np.stack(out,1); x=x/np.abs(x).max()
sf.write('wipe_soft.wav',x.astype('float32'),SR)
print('dur',round(dur,2),'start 6.7')
