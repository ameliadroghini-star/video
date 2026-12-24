import sys, re, difflib, numpy as np, soundfile as sf
sys.path.insert(0,'/home/user/video/scripts/multilingua')
from ja_g2p import G2P
from kokoro_onnx import Kokoro
from tts_multi import rec
K='/tmp/claude-0/s/240825918804/scratchpad/tts/'; kk=Kokoro(K+'kokoro-v1.0.onnx',K+'voices-v1.0.bin'); g2p=G2P()
# (text for the voice, reference for the ASR check)
PH=[("はたちの、晴れの日。","はたちの晴れの日"),
    ("振袖みたいな、特別なデザイン。","振袖みたいな特別なデザイン"),
    ("スマホにも、晴れ着を。","スマホにも晴れ着を"),
    ("こうべ、さんのみやの、ジックで。","神戸三宮のジックで"),
    ("成人、おめでとう。","成人おめでとう")]
import pyopenjtalk
kana=lambda s: pyopenjtalk.g2p(re.sub(r'[、。！!？?\s]','',s),kana=True)
def trim(a,sr):
    i=np.where(np.abs(a)>0.03*np.abs(a).max())[0]; return a[max(0,i[0]-int(.01*sr)):i[-1]+int(.08*sr)]
for i,(t,ref) in enumerate(PH):
    if len(sys.argv)>1 and str(i) not in sys.argv[1:]: continue
    print('phon',g2p(t))
    best=None
    for sp in (0.95,0.9,1.0):
        a,sr=kk.create(g2p(t),voice='jf_alpha',speed=sp,is_phonemes=True); a=trim(np.asarray(a,'float32'),sr)
        txt=rec('ja',np.concatenate([a,np.zeros(sr//2,'float32')]),sr)
        sc=difflib.SequenceMatcher(None,kana(ref),kana(txt)).ratio()
        if best is None or sc>best[0]: best=(sc,a,txt,sp)
    sc,a,txt,sp=best; sf.write(f'j{i}.wav',a,sr); print('>',i,sp,round(len(a)/sr,2),round(sc,2),t,'=>',txt,flush=True)
