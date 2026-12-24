import numpy as np, subprocess, scipy.io.wavfile as w
from scipy.signal import butter,sosfiltfilt,stft,istft,resample_poly
R=48000
def load(p):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(b,np.float32).astype(float)
def bp(x,lo,hi): return sosfiltfilt(butter(3,[lo,hi],'bp',fs=R,output='sos'),x)
def norm(x,db): return x/abs(x).max()*10**(db/20)
def fade(x,a,b):
    x=x.copy();a=int(a*R);b=int(b*R);x[:a]*=np.linspace(0,1,a)**.5;x[-b:]*=np.linspace(1,0,b);return x
src=load('src.mp4')[:int(2.66*R)]
# --- unghie: riduzione spettrale del rumore, profilo preso dalle pause fra un colpo e l'altro
N=1024;H=128
f,t,Z=stft(sosfiltfilt(butter(2,250,'hp',fs=R,output='sos'),src),R,nperseg=N,noverlap=N-H)
P=abs(Z)**2
quiet=((t>.17)&(t<.31))|((t>.62)&(t<.85))|((t>1.03)&(t<1.28))|((t>1.9)&(t<2.2))
n=np.quantile(P[:,quiet],.8,axis=1)[:,None]
G=np.clip(1-2.5*n/np.maximum(P,1e-20),0,1)**.75
from scipy.ndimage import gaussian_filter,maximum_filter1d
G=gaussian_filter(G,(1.0,.8))
_,y=istft(Z*G,R,nperseg=N,noverlap=N-H);y=y[:len(src)]
# espansore: silenzio vero fra i tocchi
hp=sosfiltfilt(butter(4,2000,'hp',fs=R,output='sos'),y);k=int(.004*R)
e=np.sqrt(np.convolve(hp**2,np.ones(k)/k,'same'));pk=e.max()
on=(e>pk*.10).astype(float); on=maximum_filter1d(on,int(.05*R)); 
on=np.roll(on,int(.018*R)); on=np.convolve(on,np.hanning(int(.012*R))/np.hanning(int(.012*R)).sum(),'same')
nails=y*on
g=10**(-7/20)/np.sort(abs(nails))[-20]; nails=np.tanh(nails*g/.9)*.9
def rms(x):return 20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
q=slice(int(.65*R),int(.8*R)); print('pausa prima/dopo dB (stesso guadagno):',rms(src[q]*g),rms(nails[q]))
T=int(34.434*R);tracks={}
def put(name,x,at,db=0):
    tr=tracks.setdefault(name,np.zeros(T));i=int(at*R);m=min(len(x),T-i);tr[i:i+m]+=x[:m]*10**(db/20)
put('unghie',fade(nails[:int(1.75*R)],.002,.08),0)
# scatola: gli stessi tocchi veri, ogni gruppo sul momento in cui il dito batte
for a,b,hit,at in [(0.0,.20,.085,17.69),(.44,.62,.525,18.10),(.89,1.05,.95,18.57)]:
    put('scatola',fade(nails[int(a*R):int(b*R)],.001,.02),at-(hit-a),-1)
# --- panno: registrazione vera di tessuto, un gesto = un fruscio
g_='npm/game-sound-effects/package/public/sounds/';f_='npm/_fastmotion_sfx/package/sounds/'
slide=load(f_+'foley/foley-fabric-slide.flac');wipe=load(f_+'writing-and-drawing/writing-wipe.flac');c3=load(g_+'rpg-audio/cloth3.mp3')
def fit(x,d):
    from math import gcd
    a=int(d*1000);b=int(len(x)/R*1000);k=gcd(a,b);return resample_poly(x,a//k,b//k)
rng=np.random.default_rng(3)
half=len(wipe)//2;w1,w2=fade(wipe[:half],.01,.03),fade(wipe[half:],.01,.03)
src3=[norm(bp(slide,250,9000),-9),norm(bp(w1,350,8000),-14),norm(bp(w2,350,8000),-14)]
# inversioni della mano misurate sul video
turns=[4.47,4.61,4.85,5.02,5.15,5.31,5.45,5.60,5.72,5.93,6.05,6.32]
for i,(a,b) in enumerate(zip(turns,turns[1:])):
    d=b-a+.06
    put('panno',fade(fit(src3[0],max(d,.2)),.02,.05),a,rng.uniform(-2.5,0)-(5 if i%2 else 7))
    put('panno',fade(fit(src3[1+i%2],d),.02,.05),a,rng.uniform(-3,0)-4)
# --- spruzzino
sp=load(g_+'opengameart/spray-1.mp3'); np.save('sp.npy',sp)
sp=fade(norm(bp(sp,500,13000),-9),.004,.05); pk=np.argmax(np.convolve(sp**2,np.ones(2400),'same'))/R; print('picco spray',pk)
SPR=10.45; put('spruzzino',sp,max(SPR-pk,10.30),0)
# --- passate sullo schermo
sw=[(10.92,11.12),(11.12,11.36),(11.38,11.63),(11.63,11.86),(11.86,12.12),(12.12,12.33),(12.34,12.49)]
for i,(a,b) in enumerate(sw):
    x=fit([w1,w2][i%2],b-a+.05);put('passate',fade(norm(bp(x,400,9000),-15),.025,.05),a,rng.uniform(-2,0)-(i%2)*1.5)
tracks={k:v for k,v in tracks.items() if k in('unghie','scatola','spruzzino')}  # solo dita e spruzzino
mix=sum(tracks.values())
print({k:round(20*np.log10(abs(v).max()+1e-9),1) for k,v in tracks.items()},'mix',20*np.log10(abs(mix).max()))
mix=np.clip(mix,-.94,.94)
w.write('mix.wav',R,(np.stack([mix,mix],1)*32767).astype(np.int16))
