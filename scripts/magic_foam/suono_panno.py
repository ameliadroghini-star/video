# Cloth-wipe sound driven by the hand's own motion (optical flow on the source clip).
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
from scipy.ndimage import uniform_filter1d
SR=44100; rng=np.random.default_rng(11)
o=np.load('src_flow.npy')                     # per source frame: hand vx, vy (camera removed), skin pixels
sp=np.nan_to_num(np.hypot(o[:,0],o[:,1])); sp[o[:,2]<5000]=0  # no hand in the zone -> silence
src_t=8.0+(np.arange(len(sp))+0.5)/30
out_t=6.733+(src_t-8.0)/1.6                   # segment 8.0-15.5 s played at 1.6x
amp=np.clip((sp-4)/20,0,1)                    # slow drift / reversals -> quiet, fast strokes -> loud
T0,T1=6.9,11.42
t=np.arange(int((T1-T0)*SR))/SR+T0
env=np.interp(t,out_t,amp,left=0,right=0)
env=np.clip(uniform_filter1d(env,int(0.02*SR)),0,1)  # 20 ms smoothing only, keeps every stroke
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'bandpass',fs=SR,output='sos'),x)
chans=[]
for ch in range(2):
    n=len(t)
    body=bp(rng.standard_normal(n),350,2500)
    air=bp(rng.standard_normal(n),2500,6000)
    x=body*env*0.8+air*env**1.6*0.25           # faster stroke = a bit brighter
    chans.append(x)
x=np.stack(chans,1)
fade=np.clip((T1-t)/0.05,0,1)[:,None]           # cut cleanly at the scene change
x=x*fade
np.save('wipe3_meta.npy',np.array([T0]))
sf.write('wipe3.wav',(x/np.abs(x).max()).astype('float32'),SR)
on=t[env>0.05]; print('sound from',round(on[0],2),'to',round(on[-1],2))
