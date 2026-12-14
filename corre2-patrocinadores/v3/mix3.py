import json,subprocess,sys
PL=json.load(open('/tmp/sp/v3/plan.json'));K=PL['K'];END=PL['end']
vo=sys.argv[1]
subprocess.run(['ffmpeg','-v','error','-y','-i',vo,'-ar','44100','-ac','1','/tmp/sp/v3/vo.wav'],check=True)
F='';M=''
for i,(a,b,d) in enumerate(PL['segs']):
    if i==0: continue
    fx=',aecho=0.8:0.85:180|360|540:0.55|0.35|0.2,apad=pad_dur=1.2' if i==9 else ''
    L=(b-a)/K
    F+=f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,atempo={K},afade=t=in:d=0.015,afade=t=out:st={max(0,L-0.03):.3f}:d=0.03{fx},adelay={int(d*1000)}:all=1[s{i}];'
    M+=f'[s{i}]'
n=len(PL['segs'])-1
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/sp/v3/vo.wav','-filter_complex',f'{F}anullsrc=r=44100:cl=mono,atrim=0:{END}[z];[z]{M}amix=inputs={n+1}:normalize=0:duration=first,apad=whole_dur={END},atrim=0:{END}[v]','-map','[v]','/tmp/sp/v3/vo_placed.wav'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/sp/v3/vo_placed.wav','-i','/tmp/sp/v3/music.wav','-filter_complex',
 '[0:a]highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=120,volume=1.6,asplit[v1][v2];[1:a]volume=0.55[m];[m][v2]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[md];[v1][md]amix=inputs=2:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[o]',
 '-map','[o]','-ar','44100','-ac','2','/tmp/sp/v3/mixed.wav'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/sp/v3/bg.mp4','-framerate','30','-i','/tmp/sp/v3/frames/%05d.png','-i','/tmp/sp/v3/mixed.wav','-filter_complex','[0:v][1:v]overlay=0:0:format=auto[v]','-map','[v]','-map','2:a','-af','apad','-t',f'{END:.3f}',
 '-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','/tmp/sp/v3/final.mp4'],check=True)
print('built')
