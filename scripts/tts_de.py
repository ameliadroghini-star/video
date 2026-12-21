import sherpa_onnx, soundfile as sf, numpy as np, sys, os
D='/tmp/claude-0/s/240825918804/scratchpad/detts/'
def make(name):
    d=D+name+'/'
    if 'coqui' in name:
        v=sherpa_onnx.OfflineTtsVitsModelConfig(model=d+'model.onnx',tokens=d+'tokens.txt')
    else:
        onnx=[f for f in os.listdir(d) if f.endswith('.onnx')][0]
        v=sherpa_onnx.OfflineTtsVitsModelConfig(model=d+onnx,tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data')
    cfg=sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=v,num_threads=4))
    return sherpa_onnx.OfflineTts(cfg)
def asr():
    d=D+'sherpa-onnx-whisper-small/'
    return sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'small-encoder.int8.onnx',decoder=d+'small-decoder.int8.onnx',tokens=d+'small-tokens.txt',language='de',num_threads=4)
if __name__=='__main__':
    txt="Schau mal, wie deine Weihnachtshülle entsteht! Und hier ist das Ergebnis: personalisiert! Für das lustigste Handy der Stadt!"
    r=asr()
    for name in ['vits-coqui-de-css10','vits-piper-de_DE-kerstin-low','vits-piper-de_DE-ramona-low','vits-piper-de_DE-eva_k-x_low','vits-piper-de_DE-thorsten_emotional-medium']:
        t=make(name); sid=0
        a=t.generate(txt,sid=sid,speed=1.0)
        x=np.array(a.samples,dtype="float32"); print(name,"n",len(x),a.sample_rate)
        if len(x)==0: continue
        sf.write(D+name+".wav",x,a.sample_rate)
        s=r.create_stream(); s.accept_waveform(a.sample_rate,x); r.decode_stream(s)
        print(name,a.sample_rate,round(len(x)/a.sample_rate,2),'|',s.result.text)
