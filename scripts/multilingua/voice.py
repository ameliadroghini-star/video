import json, sys, re, difflib, numpy as np, soundfile as sf, parselmouth
from parselmouth.praat import call
sys.path.insert(0,'/tmp/claude-0/s/240825918804/scratchpad/detts')
from tts_multi import synth, rec
L=sys.argv[1]; C=json.load(open('langs.json'))[L]
STARTS=[0.12,2.1,4.2,8.0,9.3,10.55,12.0]; END=14.55; EXAG,SHIFT=1.45,1.0
plain=lambda s: re.sub(r'[*~|]','',s)
def tts_text(s):
    t=plain(s)
    return t
if C['backend'].startswith('piper:'):
    from piper import PiperVoice, SynthesisConfig
    name=C['backend'][6:]; pv=PiperVoice.load(f'/tmp/claude-0/s/240825918804/scratchpad/detts/vits-piper-{name}/{name}.onnx')
    def gen(text,speed):
        ch=list(pv.synthesize(text,syn_config=SynthesisConfig(length_scale=1/speed,noise_scale=0.667)))
        return np.concatenate([c.audio_float_array for c in ch]).astype('float32'),ch[0].sample_rate
elif C['backend']=='ja':
    from ja_g2p import G2P
    from kokoro_onnx import Kokoro
    K='/tmp/claude-0/s/240825918804/scratchpad/tts/'; kk=Kokoro(K+'kokoro-v1.0.onnx',K+'voices-v1.0.bin'); g2p=G2P()
    def gen(text,speed):
        a,sr=kk.create(g2p(text),voice='jf_alpha',speed=speed,is_phonemes=True); return np.asarray(a,dtype='float32'),sr
else:
    def gen(text,speed): return synth(C['backend'],text,speed,C.get('sid',0))
def trim(a,sr):
    i=np.where(np.abs(a)>0.03*np.abs(a).max())[0]; return a[max(0,i[0]-int(.01*sr)):i[-1]+int(.06*sr)]
def proc(a,sr):
    s=parselmouth.Sound(a.astype('float64'),sr); f=s.to_pitch().selected_array['frequency']; f=f[f>0]
    if len(f)<5: return a
    med=float(np.median(f)); m=call(s,'To Manipulation',0.01,75,600); pt=call(m,'Extract pitch tier')
    call(pt,'Formula',f'{med}*2^({SHIFT}/12)*(self/{med})^{EXAG}'); call([pt,m],'Replace pitch tier')
    return call(m,'Get resynthesis (overlap-add)').values[0].astype('float32')
def toks(s):
    s=re.sub(r'[^\w]','',s.lower()) if C['script']=='cjk' else s
    return list(s) if C['script']=='cjk' else re.sub(r'[^\w ]','',s.lower()).split()
import os
ONLY=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None
prev=json.load(open(f'{L}_durs.json'))['durs'] if ONLY and os.path.exists(f'{L}_durs.json') else None
out=[]
for i,ch in enumerate(C['chunks']):
    if ONLY is not None and i not in ONLY:
        out.append(prev[i]); continue
    text=tts_text(ch); maxd=(STARTS[i+1] if i+1<len(STARTS) else END)-STARTS[i]-0.08
    best=None; speed=1.1
    for k in range(14):
        a,sr=gen(text,speed); a=proc(trim(a,sr),sr); d=len(a)/sr
        p=np.zeros(int(0.6*sr),'float32'); sc=-1
        for aa in (a,np.concatenate([p,a,p])):
            tx=rec(C['asr'],aa,sr); s2=difflib.SequenceMatcher(None,toks(text),toks(tx)).ratio()
            if s2>sc: sc,txt=s2,tx
        fits=d<=maxd
        key=(fits,sc,-d)
        if best is None or key>best[0]: best=(key,a,txt,speed,d)
        if not fits: speed=min(1.6,speed*d/maxd*1.03)
        elif sc>=0.99: break
        elif C['backend'] in ('ja','kokoro-zh') or C['backend'].startswith('piper'): speed=speed*0.97 if speed>1.0 else speed*1.02
    (fits,sc,_),a,txt,sp,d=best
    sf.write(f'{L}_{i}.wav',a,sr); out.append(d)
    print(i,'speed',round(sp,2),'dur',round(d,2),'max',round(maxd,2),'fit',fits,'score',round(sc,2),'|',text,'=>',txt,flush=True)
json.dump({'durs':out,'sr':sr,'starts':STARTS},open(f'{L}_durs.json','w'))
