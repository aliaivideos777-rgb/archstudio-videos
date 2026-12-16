import numpy as np, wave
SR=44100; D=68.0; n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n)
def hz(m): return 440*2**((m-69)/12)
prog=[[57,60,64,67],[53,57,60,64],[48,52,55,59],[55,59,62,66]]
L=8.0; i=0; s0=0.0
while s0<D:
    ch=prog[i%4]; s,e=int(s0*SR),int(min(D,s0+L+1.5)*SR); tt=t[s:e]-s0
    env=np.clip(tt/1.5,0,1)*np.clip((L+1.5-tt)/2.0,0,1)
    for m in ch:
        for det in (-0.1,0.1):
            f=hz(m)*2**(det/12); out[s:e]+=0.04*env*(np.sin(2*np.pi*f*tt)+0.2*np.sin(2*np.pi*2*f*tt))
    out[s:e]+=0.07*env*np.sin(2*np.pi*hz(ch[0]-12)*tt)
    # soft arpeggio
    for k in range(8):
        a=s0+k*1.0; si=int(a*SR); m=min(n-si,int(0.9*SR))
        if m<=0: break
        ta=np.arange(m)/SR; note=ch[(k*2)%4]+12
        out[si:si+m]+=0.025*np.sin(2*np.pi*hz(note)*ta)*np.exp(-ta*3.5)
    s0+=L; i+=1
beat=60/90
for k in np.arange(11.5,D-2,beat):
    s=int(k*SR); m=min(n-s,int(0.35*SR)); tt=np.arange(m)/SR
    out[s:s+m]+=0.22*np.sin(2*np.pi*(50+80*np.exp(-tt*30))*tt)*np.exp(-tt*9)
out[:int(1*SR)]*=np.linspace(0,1,int(1*SR)); out[-int(3*SR):]*=np.linspace(1,0,int(3*SR))
out=out/np.max(np.abs(out))*0.8
st=np.stack([out,out],1)
with wave.open('music.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes())
