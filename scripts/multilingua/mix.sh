#!/bin/bash
# usage: mix.sh LANG
L=$1; S=/tmp/claude-0/s/240825918804/scratchpad
ffmpeg -v error -y -i vo_${L}_raw.wav -af "acompressor=threshold=-18dB:ratio=3:attack=5:release=80,loudnorm=I=-14:TP=-1.5:LRA=7" -ar 44100 vo_${L}.wav
python3 - "$L" <<'PY'
import sys, numpy as np, soundfile as sf
L=sys.argv[1]
mus,sr=sf.read('/tmp/claude-0/s/240825918804/scratchpad/de/music_only.wav'); vo,_=sf.read(f'vo_{L}.wav'); n=int(14.7*sr)
y=mus[:n].copy(); v=vo[:n]; y[:len(v)]+=0.62*v[:,None]
sf.write(f'mix_{L}_pre.wav',y.astype('float32'),sr)
PY
ffmpeg -v error -y -i mix_${L}_pre.wav -af "alimiter=limit=0.89:attack=2:release=50:level=0" mix_${L}.wav
