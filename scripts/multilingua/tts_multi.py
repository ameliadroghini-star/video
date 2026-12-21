import sherpa_onnx, numpy as np, os
D='/tmp/claude-0/s/240825918804/scratchpad/detts/'
_cache={}
def _vits(name):
    d=D+name+'/'
    if 'coqui' in name:
        v=sherpa_onnx.OfflineTtsVitsModelConfig(model=d+'model.onnx',tokens=d+'tokens.txt')
    else:
        onnx=[f for f in os.listdir(d) if f.endswith('.onnx')][0]
        v=sherpa_onnx.OfflineTtsVitsModelConfig(model=d+onnx,tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data')
    return sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=v,num_threads=4)))
def _kokoro_zh():
    d=D+'kokoro-multi-lang-v1_1/'
    k=sherpa_onnx.OfflineTtsKokoroModelConfig(model=d+'model.onnx',voices=d+'voices.bin',tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data',dict_dir=d+'dict',lexicon=d+'lexicon-us-en.txt,'+d+'lexicon-zh.txt')
    return sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=k,num_threads=4),rule_fsts=d+'date-zh.fst,'+d+'number-zh.fst'))
def synth(backend,text,speed=1.0,sid=0):
    if backend=='ja':
        if 'ja' not in _cache:
            from kokoro_onnx import Kokoro
            K='/tmp/claude-0/s/240825918804/scratchpad/tts/'; _cache['ja']=Kokoro(K+'kokoro-v1.0.onnx',K+'voices-v1.0.bin')
        a,sr=_cache['ja'].create(text,voice=sid if isinstance(sid,str) else 'jf_alpha',speed=speed,lang='ja'); return np.asarray(a,dtype='float32'),sr
    if backend not in _cache: _cache[backend]=_kokoro_zh() if backend=='kokoro-zh' else _vits(backend)
    g=_cache[backend].generate(text,sid=sid,speed=speed); return np.array(g.samples,dtype='float32'),g.sample_rate
_asr={}
def asr(lang):
    if lang not in _asr:
        d=D+'sherpa-onnx-whisper-small/'
        _asr[lang]=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'small-encoder.int8.onnx',decoder=d+'small-decoder.int8.onnx',tokens=d+'small-tokens.txt',language=lang,num_threads=4)
    return _asr[lang]
def rec(lang,a,sr):
    r=asr(lang); s=r.create_stream(); s.accept_waveform(sr,a); r.decode_stream(s); return s.result.text
