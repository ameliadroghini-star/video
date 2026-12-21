import json, sys, numpy as np, soundfile as sf, parselmouth
from parselmouth.praat import call
from kokoro_onnx import Kokoro
D='/tmp/claude-0/s/240825918804/scratchpad/tts/'
k=Kokoro(D+'kokoro-v1.0.onnx',D+'voices-v1.0.bin')
voice,speed,EXAG,SHIFT=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4])
PH=json.load(open(D+'phrases2.json')); out=[]
for i,p in enumerate(PH):
    a,sr=k.create(p['text'],voice=voice,speed=speed,lang='en-us')
    idx=np.where(np.abs(a)>0.01)[0]; a=a[max(0,idx[0]-240):idx[-1]+2400]
    if EXAG!=1 or SHIFT!=0:
        s=parselmouth.Sound(a.astype('float64'),sr)
        m=call(s,'To Manipulation',0.01,75,500)
        pt=call(m,'Extract pitch tier')
        med=200.0
        call(pt,'Formula',f'{med}*2^({SHIFT}/12)*(self/{med})^{EXAG}')
        call([pt,m],'Replace pitch tier')
        a=call(m,'Get resynthesis (overlap-add)').values[0].astype('float32')
    sf.write(f'{D}q{i}.wav',a,sr); out.append(len(a)/sr); print(i,round(len(a)/sr,2),p['text'])
json.dump(out,open(D+'durs2.json','w'))
