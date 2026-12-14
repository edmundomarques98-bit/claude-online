#!/bin/bash
# usage: mix.sh vo.mp3  -> builds vo_placed.wav and final mp4
set -e; cd /tmp/sp/work; VO="$1"
ffmpeg -v error -y -i "$VO" -ar 44100 -ac 1 vo.wav
# segments: src_start src_end dst_start
SEG="0.00 2.90 0.30
2.92 5.50 3.27
5.50 9.02 6.30
9.02 11.32 10.62
11.32 13.42 14.40
13.42 16.07 18.20
16.07 20.56 22.30
20.56 25.20 27.60
25.20 26.86 32.80
26.86 27.80 34.46
27.80 31.60 37.90"
F="";M="";i=0
while read a b d; do
  ms=$(python3 -c "print(int($d*1000))")
  if [ $i -eq 9 ]; then FX=",aecho=0.8:0.85:220|440|660:0.55|0.35|0.2,apad=pad_dur=1.6"; else FX=""; fi
  F="$F[0:a]atrim=$a:$b,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=$(python3 -c "print(max(0,$b-$a-0.04))"):d=0.04$FX,adelay=${ms}:all=1[s$i];"
  M="$M[s$i]"; i=$((i+1))
done <<< "$SEG"
ffmpeg -v error -y -i vo.wav -filter_complex "${F}${M}amix=inputs=$i:normalize=0,apad=whole_dur=43.4,atrim=0:43.4[v]" -map "[v]" vo_placed.wav
ffmpeg -v error -y -i vo_placed.wav -i music.wav -filter_complex "[0:a]highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=120,volume=1.6,asplit[v1][v2];[1:a]volume=0.55[m];[m][v2]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[md];[v1][md]amix=inputs=2:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[o]" -map "[o]" -ar 44100 -ac 2 mixed.wav
ffmpeg -v error -y -framerate 30 -i /tmp/sp/frames/%05d.jpg -i mixed.wav -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -af apad -t 43.4 -c:a aac -b:a 192k -movflags +faststart final.mp4
echo built
