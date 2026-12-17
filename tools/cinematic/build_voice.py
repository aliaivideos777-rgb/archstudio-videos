import json, subprocess, numpy as np, wave
from script import S
SR=44100; TEMPO=1.04
raw=subprocess.run(['ffmpeg','-v','error','-i','rec.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
x=np.frombuffer(raw,np.float32)
al=json.load(open('align.json'))
def cut(a,b,pad=0.06):
    s=max(0,int((a-pad)*SR)); e=min(len(x),int((b+pad)*SR)); y=x[s:e].copy()
    f=int(0.012*SR); y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); return y
out=[np.zeros(int(0.3*SR),np.float32)]; starts=[]; ends=[]
pos=lambda: sum(len(o) for o in out)/SR
for j,(a,b,ch) in enumerate(al):
    starts.append(pos())
    for k,(ca,cb) in enumerate(ch):
        out.append(cut(ca,cb))
        if k<len(ch)-1:
            g=ch[k+1][0]-cb; out.append(np.zeros(int(min(g,0.22)*SR),np.float32))
    ends.append(pos())
    if j<len(al)-1:
        gap=0.55 if S[j+1][0]!=S[j][0] else 0.38
        out.append(np.zeros(int(gap*SR),np.float32))
out.append(np.zeros(int(0.6*SR),np.float32))
y=np.concatenate(out)
with wave.open('voice_raw.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg','-v','error','-y','-i','voice_raw.wav','-af',f'atempo={TEMPO}','voice.wav'])
subprocess.run(['ffmpeg','-v','error','-y','-i','voice.wav','-b:a','192k','voice.mp3'])
st=[s/TEMPO for s in starts]; en=[e/TEMPO for e in ends]
segs=[]
for i in range(len(S)):
    a=st[i]-0.05 if i else 0.0
    b=(st[i+1]-0.05) if i+1<len(S) else en[i]+0.4
    segs.append((round(a,2),round(b,2),S[i][0],S[i][1]))
json.dump(segs,open('segs.json','w'),ensure_ascii=False)
print('voice len',round(len(y)/SR/TEMPO,2),'END',int(segs[-1][1]+2.5))
for s in segs: print(s)
