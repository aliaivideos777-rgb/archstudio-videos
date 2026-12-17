import re, subprocess, json
from script import S
log = subprocess.run(['ffmpeg','-i','rec.mp3','-af','silencedetect=n=-35dB:d=0.3','-f','null','-'],capture_output=True,text=True).stderr
ss=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)]; se=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
sil=list(zip(ss,se))
chunks=[(sil[i][1], sil[i+1][0]) for i in range(len(sil)-1)]
sp=[s[2] if len(s)>2 else s[1] for s in S]
L=[len(x) for x in sp]
tot_speech=sum(b-a for a,b in chunks); rate=tot_speech/sum(L)
n=len(chunks); m=len(sp)
pre=[0]
for a,b in chunks: pre.append(pre[-1]+b-a)
gap=[chunks[i+1][0]-chunks[i][1] for i in range(n-1)]
INF=1e18
dp=[[INF]*(n+1) for _ in range(m+1)]; bk=[[0]*(n+1) for _ in range(m+1)]
dp[0][0]=0
for j in range(1,m+1):
    for i in range(1,n+1):
        for k in range(j-1,i):
            if dp[j-1][k]>=INF: continue
            d=pre[i]-pre[k]; e=rate*L[j-1]
            c=((d-e)/max(e,1))**2
            if i<n: c-=0.15*min(gap[i-1],1.2)  # prefer long pause after sentence
            v=dp[j-1][k]+c
            if v<dp[j][i]: dp[j][i]=v; bk[j][i]=k
i=n; cuts=[]
for j in range(m,0,-1):
    k=bk[j][i]; cuts.append((k,i)); i=k
cuts=cuts[::-1]
res=[]
for j,(k,i) in enumerate(cuts):
    a=chunks[k][0]; b=chunks[i-1][1]
    res.append([a,b,[chunks[x] for x in range(k,i)]])
    print(f"{j:2d} {a:6.2f}-{b:6.2f} speech {pre[i]-pre[k]:5.2f} exp {rate*L[j]:5.2f}  {sp[j][:60]}")
json.dump(res,open('align.json','w'))
