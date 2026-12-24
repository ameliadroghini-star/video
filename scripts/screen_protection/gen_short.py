import sys, difflib, numpy as np, soundfile as sf
sys.path.insert(0,'.')
from voce_lib import t, r, norm, trim, proc, rec
JOBS=[(0,"Okay. Wenn deine Displayschutzfolie so aussieht, müssen wir reden.","Wenn deine Displayschutzfolie so aussieht, müssen wir reden."),
      (1,"In den Dschee Ei Zieh Stores wechselst du sie in unter fünf Minuten.","In den Stores wechselst du sie in unter fünf Minuten."),
      (2,"Verschiedene Folien, für jedes Büdschee.","Verschiedene Folien, für jedes Budget."),
      (3,"Unser Tiem bringt sie direkt vor deinen Augen an.","Unser Team bringt sie direkt vor deinen Augen an."),
      (4,"Perfekt ausgerichtet. Null Blasen. Wie neu.","Perfekt ausgerichtet, null Blasen, wie neu."),
      (5,"Dschast in Käis, falls dein Handy eine Rettung braucht.","falls dein Handy eine Rettung braucht.")]
for i,tts,ref in JOBS:
    best=None
    for k in range(14):
        g=t.generate(tts,sid=0,speed=1.0); sr=g.sample_rate
        a=proc(trim(np.array(g.samples,'float32'),sr),sr); txt=rec(a,sr)
        sc=difflib.SequenceMatcher(None,norm(ref),norm(txt)).ratio()
        if i in (1,5): sc=min(1,sc+0.2)   # brand words aren't German, ASR can't score them
        if best is None or sc>best[0]: best=(sc,a,txt)
        if sc>=1.0 and k>=1: break
    sc,a,txt=best; sf.write(f's{i}.wav',a,sr); print('>',i,round(len(a)/sr,2),round(sc,2),txt,flush=True)
