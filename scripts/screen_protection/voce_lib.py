import json, sys, re, difflib, numpy as np, soundfile as sf, parselmouth
from parselmouth.praat import call
sys.path.insert(0,'/tmp/claude-0/s/240825918804/scratchpad/detts')
from tts_de import asr, make
EXAG,SHIFT,N=1.45,1.0,8
t=make('vits-coqui-de-css10'); r=asr(); out=[]
norm=lambda s: re.sub(r'[^a-zäöüß ]','',s.lower()).split()
def trim(a,sr):
    i=np.where(np.abs(a)>0.03*np.abs(a).max())[0]; return a[max(0,i[0]-int(.01*sr)):i[-1]+int(.06*sr)]
def proc(a,sr):
    s=parselmouth.Sound(a.astype('float64'),sr); f=s.to_pitch().selected_array['frequency']; med=float(np.median(f[f>0]))
    m=call(s,'To Manipulation',0.01,75,500); pt=call(m,'Extract pitch tier')
    call(pt,'Formula',f'{med}*2^({SHIFT}/12)*(self/{med})^{EXAG}'); call([pt,m],'Replace pitch tier')
    return call(m,'Get resynthesis (overlap-add)').values[0].astype('float32')
def rec(a,sr):
    st=r.create_stream(); st.accept_waveform(sr,np.concatenate([a,np.zeros(sr//2,'float32')])); r.decode_stream(st); return st.result.text
