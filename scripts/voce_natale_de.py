import json, re, numpy as np, soundfile as sf
from scipy.signal import resample_poly
D='detts/'; PH=json.load(open(D+'phrases_de.json')); DU=json.load(open(D+'de_durs.json'))['durs']
PH[2]['start']=4.27
SR=44100; TOT=14.7
v=np.zeros(int(TOT*SR)+SR)
EMPH={'weihnachtsmotiv':'t','personalisiert':'a','baum':'t'}
caps=[]
for i,(p,d) in enumerate(zip(PH,DU)):
    a,sr=sf.read(f'{D}de{i}.wav',dtype='float32'); a=resample_poly(a,2,1) if sr==22050 else a
    s=int(p['start']*SR); v[s:s+len(a)]+=a
    words=p['text'].split()
    syl=[max(1,len(re.findall(r'[aeiouyäöü]+',w.lower())))+0.6 for w in words]
    t=p['start']; tot=sum(syl)
    for w,sy in zip(words,syl):
        dur=d*sy/tot; clean=re.sub(r"[^\wäöüßÄÖÜ]","",w); kind=EMPH.get(clean.lower(),'w')
        caps.append([round(t,3),round(t+dur,3),clean.upper() if kind=='t' else clean.lower(),kind]); t+=dur
for j,c in enumerate(caps):
    nxt=caps[j+1][0] if j+1<len(caps) else TOT
    c[1]=round(min(nxt,c[1]+(1.6 if c[3]!='w' else 0.35)),3)
caps[-1][1]=TOT
json.dump(caps,open('caps_de.json','w'),ensure_ascii=False)
sf.write('de/vo_de_raw.wav',v[:int(TOT*SR)].astype('float32'),SR)
for c in caps: print(c)
