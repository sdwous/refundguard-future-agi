#!/usr/bin/env python3
"""Synth a soft corporate pad bed (Am-F-C-G) + gentle pulse. No samples."""
import numpy as np, wave, struct, sys
SR=44100; DUR=float(sys.argv[2]) if len(sys.argv)>2 else 93.0
t=np.arange(int(SR*DUR))/SR
chords=[[220,261.63,329.63],[174.61,220,261.63],[130.81,164.81,196],[196,246.94,293.66]]
seg=3.875; out=np.zeros_like(t)
for i,freqs in enumerate(chords*8):
    m=(t>=i*seg)&(t<(i+1)*seg)
    if not m.any(): continue
    lt=t[m]-i*seg; env=np.minimum(1,lt/0.6)*np.minimum(1,(seg-lt)/0.6)
    s=np.zeros(m.sum())
    for f in freqs:
        s+=np.sin(2*np.pi*f*t[m])+0.35*np.sin(2*np.pi*f*2*t[m])+0.12*np.sin(2*np.pi*f*3*t[m])
    out[m]+=s/3*env
# gentle pulse + soft arpeggio sparkle
pulse=(np.sin(2*np.pi*55*t)*np.exp(-((t%0.96875))*9))*0.5
arp=np.zeros_like(t); notes=[440,523.25,659.25,523.25,349.23,440,523.25,440,523.25,659.25,783.99,659.25,392,493.88,587.33,493.88]
step=seg/4
for i in range(int(DUR/step)):
    m=(t>=i*step)&(t<(i+1)*step); lt=t[m]-i*step
    arp[m]+=np.sin(2*np.pi*notes[i%16]*t[m])*np.exp(-lt*4)*0.35
mix=out*0.16+pulse*0.10+arp*0.10
mix*=np.minimum(1,t/1.5)*np.minimum(1,(DUR-t)/2.5)
mix=np.clip(mix,-0.9,0.9)
stereo=np.stack([mix,mix*0.96],axis=1)
with wave.open(sys.argv[1],"wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((stereo*32767).astype(np.int16).tobytes())
print("music",DUR,"s ->",sys.argv[1])
