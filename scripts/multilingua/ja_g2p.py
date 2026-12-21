import re, jaconv, pyopenjtalk
from fugashi import Tagger  # noqa (import needed by misaki module)
import misaki.ja as mj
class G2P(mj.JAG2P):
    def __init__(self):
        self.table=dict(mj.HEPBURN); self.exceptions={}
    def __call__(self,text):
        text=self._normalize_text(text)
        words=[]
        for n in pyopenjtalk.run_frontend(text):
            s=n['string']; pron=n['pron'].replace('’','')
            if n['pos']=='記号' or all(not c.isalnum() for c in s):
                words.append(mj.Word(s,s,3))
            else:
                words.append(mj.Word(s,jaconv.kata2hira(pron),6))
        out=''.join(str(t) for t in self._romaji_tokens(words))
        ps=re.sub(r'\s+',' ',out.strip())
        ps=re.sub(r'(?<![!",.:;?»—…”]) (?=ʔ)|(?<=ʔ) (?!["«“])','',ps)
        return ps.replace('、',',').replace('。','.').replace('！','!').replace('？','?')
