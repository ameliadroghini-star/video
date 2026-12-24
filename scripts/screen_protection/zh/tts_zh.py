import sherpa_onnx, numpy as np
D='/tmp/claude-0/s/240825918804/scratchpad/detts/kokoro-multi-lang-v1_1/'
LEX='/tmp/claude-0/s/240825918804/scratchpad/prot/zh/lex_en_jic.txt'     # US lexicon + "gik" = JIC
k=sherpa_onnx.OfflineTtsKokoroModelConfig(model=D+'model.onnx',voices=D+'voices.bin',tokens=D+'tokens.txt',data_dir=D+'espeak-ng-data',dict_dir=D+'dict',lexicon=LEX+','+D+'lexicon-zh.txt')
tts=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=k,num_threads=4),rule_fsts=D+'date-zh.fst,'+D+'number-zh.fst'))
def synth(text,speed=1.0,sid=47):
    g=tts.generate(text,sid=sid,speed=speed); return np.array(g.samples,dtype='float32'),g.sample_rate
