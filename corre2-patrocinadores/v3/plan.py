import json
K=1.18
# segments: (src_a, src_b, gap_before)
segs=[(0.00,2.40,0.20),(2.40,4.96,0.15),(4.96,8.63,0.15),(8.63,10.88,0.30),(10.88,13.11,0.75),(13.11,15.72,0.75),
      (15.72,20.16,0.75),(20.16,24.78,0.40),(24.78,26.61,0.40),(26.61,27.55,0.0),(27.55,32.40,0.95)]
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
 (n(0.22),0.44),(n(0.853),1.29),(n(1.787),2.43),
 (seg_start(1)-0.05,3.2),(n(2.56),3.3),(n(4.24),5.0),
 (seg_start(2)-0.05,6.2),(n(5.04),6.4),(n(6.52),7.65),(n(7.807),8.8),
 (seg_start(3)-0.3,10.25),(n(8.694),10.6),(n(10.209),12.05),
 (seg_start(4)-0.45,14.1),(n(10.961),14.4),(n(12.281),15.55),
 (seg_start(5)-0.45,18.0),(n(13.174),18.2),(n(14.55),19.5),
 (seg_start(6)-0.45,22.1),(n(15.841),22.35),(n(17.494),23.7),(n(18.081),24.35),(n(18.854),25.2),
 (seg_start(7)-0.3,27.45),(n(20.241),27.75),(n(21.261),28.62),(n(22.071),29.57),(n(23.441),30.88),
 (seg_start(8)-0.3,32.65),(n(24.841),32.8),(n(26.668),34.5),
 (seg_start(10)-0.6,37.6),(n(28.211),38.2),(n(29.247),38.95),(n(30.961),40.3),(n(31.567),41.1),(END,43.4)]
A=sorted(A)
for i in range(1,len(A)): assert A[i][0]>A[i-1][0] and A[i][1]>A[i-1][1],(A[i-1],A[i])
json.dump({'anchors':A,'end':END,'segs':[(a,b,d) for (a,b,g),d in zip(segs,dst)],'K':K},open('/tmp/sp/v3/plan.json','w'),indent=1)
print('END',round(END,2))
for x in A: print(round(x[0],2),x[1], round((x[1]-0)/max(x[0],1e-3),2))
