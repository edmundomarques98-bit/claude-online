import json
K=1.18
# segments: (src_a, src_b, gap_before)
segs=[(0.00,2.70,0.20),(2.70,5.08,0.15),(5.08,8.85,0.15),(8.85,11.08,0.30),(11.08,13.32,0.75),(13.32,15.96,0.75),
      (15.96,20.54,0.75),(20.54,24.70,0.40),(24.70,26.22,0.40),(26.22,27.20,0.0),(27.20,32.30,0.95)]
dst=[];t=0
for a,b,g in segs:
    t+=g; dst.append(t); t+=(b-a)/K
END=t+1.0
def n(src):  # src VO time -> new timeline
    for (a,b,g),d in zip(segs,dst):
        if a<=src<=b+1e-6: return d+(src-a)/K
    raise ValueError(src)
seg_start=lambda i:dst[i]
# anchors (new, old)
A=[(0,0),
 (n(0.225),0.44),(n(0.96),1.29),(n(2.0),2.43),
 (seg_start(1)-0.05,3.2),(n(2.76),3.3),(n(4.267),5.0),
 (seg_start(2)-0.05,6.2),(n(5.12),6.4),(n(6.52),7.65),(n(7.909),8.8),
 (seg_start(3)-0.3,10.25),(n(8.907),10.6),(n(10.368),12.05),
 (seg_start(4)-0.45,14.1),(n(11.12),14.4),(n(12.3),15.55),
 (seg_start(5)-0.45,18.0),(n(13.36),18.2),(n(14.469),19.5),
 (seg_start(6)-0.45,22.1),(n(16.0),22.35),(n(17.347),23.7),(n(17.96),24.35),(n(18.853),25.2),
 (seg_start(7)-0.3,27.45),(n(20.6),27.75),(n(21.42),28.62),(n(22.29),29.57),(n(23.36),30.88),
 (seg_start(8)-0.3,32.65),(n(24.76),32.8),(n(26.267),34.5),
 (seg_start(10)-0.6,37.6),(n(27.49),38.2),(n(28.32),38.95),(n(30.24),40.3),(n(31.029),41.1),(END,43.4)]
A=sorted(A)
for i in range(1,len(A)): assert A[i][0]>A[i-1][0] and A[i][1]>A[i-1][1],(A[i-1],A[i])
json.dump({'anchors':A,'end':END,'segs':[(a,b,d) for (a,b,g),d in zip(segs,dst)],'K':K},open('/tmp/sp/v2/plan.json','w'),indent=1)
print('END',round(END,2))
for x in A: print(round(x[0],2),x[1], round((x[1]-0)/max(x[0],1e-3),2))
