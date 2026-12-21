import json, re, numpy as np, soundfile as sf
D='tts/'
PH=json.load(open(D+'phrases2.json')); DU=json.load(open(D+'durs2.json'))
PH[3]['start']=5.5; PH[5]['start']=9.3; PH[6]['start']=10.3
SR=24000; TOT=14.733
mix=np.zeros(int(TOT*SR)+SR, dtype=np.float32)
EMPH={'Christmas#1':'t','personalized':'a','tree':'t'}
caps=[]; seen={}
for i,(p,d) in enumerate(zip(PH,DU)):
    a,_=sf.read(f'{D}q{i}.wav',dtype='float32'); s=int(p['start']*SR); mix[s:s+len(a)]+=a
    words=p['text'].split()
    syl=[max(1,len(re.findall(r'[aeiouy]+',w.lower().replace("e'","'"))))+0.6 for w in words]
    t=p['start']; tot=sum(syl)
    for w,sy in zip(words,syl):
        dur=d*sy/tot; clean=re.sub(r"[^\w']","",w)
        key=clean; seen[clean]=seen.get(clean,0)+1
        if clean=='Christmas': key=f'Christmas#{seen[clean]-1}'
        kind=EMPH.get(key,'w')
        txt=clean.upper() if kind=='t' else clean.lower()
        caps.append([round(t,3),round(t+dur,3),txt,kind]); t+=dur
# extend each caption to next start (max +0.35s hold), emphasis longer
for j,c in enumerate(caps):
    nxt=caps[j+1][0] if j+1<len(caps) else TOT
    hold=1.6 if c[3]!='w' else 0.35
    c[1]=round(min(nxt,c[1]+hold),3)
caps[-1][1]=TOT
json.dump(caps,open('caps_en2.json','w'))
mix=mix[:int(TOT*SR)]; mix=mix/np.abs(mix).max()*0.89
sf.write('vo_en2_raw.wav',mix,SR)
for c in caps: print(c)
