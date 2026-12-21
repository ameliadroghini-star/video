import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR=48000; rng=np.random.default_rng(7)
def bp(x,lo,hi): return sosfilt(butter(4,[lo,hi],'bandpass',fs=SR,output='sos'),x)
def burst(dur,tau,lo,hi,amp):
    n=int(dur*SR); t=np.arange(n)/SR
    return bp(rng.standard_normal(n),lo,hi)*np.exp(-t/tau)*amp
def shutter():
    a=np.zeros(int(0.16*SR))
    c1=burst(0.03,0.004,2500,9000,1.0); a[:len(c1)]+=c1           # trigger click
    c2=burst(0.06,0.010,900,6000,0.9); o=int(0.045*SR); a[o:o+len(c2)]+=c2  # mirror clack
    th=burst(0.05,0.012,80,400,0.8); a[o:o+len(th)]+=th            # body thump
    return a/np.abs(a).max()
def pop():
    n=int(0.14*SR); t=np.arange(n)/SR
    f=260+900*np.exp(-t/0.018); ph=2*np.pi*np.cumsum(f)/SR
    env=np.minimum(1,t/0.002)*np.exp(-t/0.035)
    a=np.sin(ph)*env
    cl=burst(0.01,0.0015,1500,8000,0.4); a[:len(cl)]+=cl
    return a/np.abs(a).max()
try:
    import scipy
except: pass
sh,pp=shutter(),pop()
sf.write('sfx_shutter.wav',sh,SR); sf.write('sfx_pop.wav',pp,SR)
TOT=14.733
vo,sr=sf.read('vo_en2.wav',dtype='float32'); assert sr==SR
mix=np.zeros(max(len(vo),int(TOT*SR))+SR); mix[:len(vo)]+=vo
def put(x,t,g):
    s=int(t*SR); mix[s:s+len(x)]+=x*g
for t in [1.2,1.467,1.7,2.033,2.3,2.6]: put(sh,t-0.01,0.42)
for t in [2.427,9.3,13.579]: put(pp,t,0.55)
mix=mix[:int(TOT*SR)]
pk=np.abs(mix).max(); print('peak',pk)
if pk>0.95: mix*=0.95/pk
sf.write('mix_v3.wav',mix.astype('float32'),SR)
