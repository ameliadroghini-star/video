import sys, re, difflib, json, numpy as np, soundfile as sf
sys.path.insert(0,'.'); sys.path.insert(0,'/home/user/video/scripts/multilingua')
from tts_zh import synth
from tts_multi import rec
from opencc import OpenCC
PH=["好吧，如果你的保护贴长这样，我们得聊聊。",
    "在 gik 门市，五分钟就能换好。",
    "不同款式，不同价格。",
    "选你喜欢的，店员当着你的面帮你贴好。",
    "完美对齐，零气泡，像新的一样。",
    "Just in case，手机需要救援，就找我们。"]
cc=OpenCC('t2s')
norm=lambda s: re.sub(r'[^\u4e00-\u9fff]','',cc.convert(s).replace('5','五'))
def trim(a,sr):
    i=np.where(np.abs(a)>0.02*np.abs(a).max())[0]; return a[max(0,i[0]-int(.01*sr)):i[-1]+int(.08*sr)]
for i,p in enumerate(PH):
    if i not in (0,1,3): continue
    best=None
    for k in range(6):
        a,sr=synth(p,1.0 if k<3 else 1.05); a=trim(a,sr)
        txt=rec('zh',np.concatenate([a,np.zeros(sr//2,'float32')]),sr)
        sc=difflib.SequenceMatcher(None,norm(p),norm(txt)).ratio()
        if best is None or sc>best[0]: best=(sc,a,txt)
        if sc>=0.97: break
    sc,a,txt=best; sf.write(f'z{i}.wav',a,sr); print('>',i,round(len(a)/sr,2),round(sc,2),txt,flush=True)
