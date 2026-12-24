timeout 115 ffmpeg -v error -y -i src.mp4 -loop 1 -framerate 30 -t 2.667 -i t0.png -loop 1 -framerate 30 -t 2.9 -i t1.png -loop 1 -framerate 30 -t 3 -i t2.png -loop 1 -framerate 30 -t 2.9 -i t3.png -loop 1 -framerate 30 -t 2.9 -i t4.png -i mix.wav -filter_complex "
[1]format=rgba,fade=in:st=0:d=0.25:alpha=1,fade=out:st=2.45:d=0.2:alpha=1[a];
[2]format=rgba,fade=in:st=0:d=0.15:alpha=1,fade=out:st=2.7:d=0.18:alpha=1,setpts=PTS+6.4/TB[b];
[3]format=rgba,fade=in:st=0:d=0.15:alpha=1,fade=out:st=2.8:d=0.18:alpha=1,setpts=PTS+10.84/TB[c];
[4]format=rgba,fade=in:st=0:d=0.15:alpha=1,fade=out:st=2.7:d=0.18:alpha=1,setpts=PTS+17.64/TB[d];
[5]format=rgba,fade=in:st=0:d=0.15:alpha=1,fade=out:st=2.7:d=0.18:alpha=1,setpts=PTS+25.64/TB[e];
[0:v]scale=1080:1920:flags=lanczos[v];[v][a]overlay=eof_action=pass:format=auto[v1];[v1][b]overlay=eof_action=pass:format=auto[v2];[v2][c]overlay=eof_action=pass:format=auto[v3];[v3][d]overlay=eof_action=pass:format=auto[v4];[v4][e]overlay=eof_action=pass:format=auto,format=yuv420p[o]" -map "[o]" -map 6:a -c:v libx264 -crf 18 -preset superfast -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart v6.mp4
