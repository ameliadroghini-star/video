import json, sys, re, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from math import gcd
L=sys.argv[1]; C=json.load(open('langs.json'))[L]; I=json.load(open(f'{L}_durs.json'))
SR=44100; TOT=14.7; cjk=C['script']=='cjk'
v=np.zeros(int(TOT*SR)+SR); caps=[]
def syl(w):
    if cjk: return sum(0.5 if c in 'ゃゅょぁぃぅぇぉっャュョァィゥェォッー' else 1 for c in w)+0.3
    return max(1,len(re.findall(r'[aeiouyäöüõáéíóú]+',w.lower())))+0.6
def clean(w): return re.sub(r'[^\w ]','',w).strip()
for i,ch in enumerate(C['chunks']):
    a,sr=sf.read(f'{L}_{i}.wav',dtype='float32')
    if sr!=SR: g=gcd(SR,sr); a=resample_poly(a,SR//g,sr//g)
    st=I['starts'][i]; s=int(st*SR); v[s:s+len(a)]+=a; d=I['durs'][i]
    # tokenize keeping *..* and ~..~ spans together
    toks=[]
    for m in re.finditer(r'\*[^*]+\*|~[^~]+~|[^|\s]+' if not cjk else r'\*[^*]+\*|~[^~]+~|[^|*~]+',ch):
        t=m.group(0); kind='t' if t.startswith('*') else 'a' if t.startswith('~') else 'w'
        txt=clean(t.strip('*~'))
        if not txt:
            continue
        if kind=='w' and toks and not cjk and False: pass
        toks.append((txt,kind))
    ws=[syl(t) for t,_ in toks]; tot=sum(ws); t=st
    for (txt,kind),w in zip(toks,ws):
        dur=d*w/tot
        disp=txt if cjk else (txt.upper() if kind=='t' else txt.lower())
        caps.append([round(t,3),round(t+dur,3),disp,kind]); t+=dur
for j,c in enumerate(caps):
    nxt=caps[j+1][0] if j+1<len(caps) else TOT
    c[1]=round(min(nxt,c[1]+(1.6 if c[3]!='w' else 0.35)),3)
caps[-1][1]=TOT
json.dump(caps,open(f'caps_{L}.json','w'),ensure_ascii=False)
sf.write(f'vo_{L}_raw.wav',v[:int(TOT*SR)].astype('float32'),SR)
print(L,' '.join(f'{c[0]:.2f}:{c[2]}{"*" if c[3]=="t" else "~" if c[3]=="a" else ""}' for c in caps))
