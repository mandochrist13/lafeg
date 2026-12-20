"""Montage musical : gain de nivellement (sur le temps source), coupes sur les barres, fondus enchaînés à puissance constante.
usage: python3 -I mkmusic.py SRC OUT.wav XF a0:a1 b0:b1 ...   (chaque segment suivant démarre XF s avant sa barre)"""
import subprocess, sys
import numpy as np
SR = 44100
src, out, xf = sys.argv[1], sys.argv[2], float(sys.argv[3])
segs = [tuple(float(v) for v in s.split(":")) for s in sys.argv[4:]]
raw = subprocess.run(["ffmpeg","-nostdin","-v","error","-i",src,"-map","0:a:0","-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout
y = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)
t = np.arange(len(y)) / SR
# gain (dB) en fonction du temps source : remonte l'introduction très douce, rien après l'entrée (75,0 s)
pts = [(0, 11), (38, 11), (47, 8), (58, 4), (68, 4), (72, 9), (74.9, 9), (75.0, 0), (1e9, 0)]
gdb = np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
y = y * (10 ** (gdb / 20))[:, None]
n_xf = int(round(xf * SR))
fade_in = np.sin(0.5 * np.pi * np.linspace(0, 1, n_xf))[:, None]
fade_out = np.cos(0.5 * np.pi * np.linspace(0, 1, n_xf))[:, None]
acc = None
for i, (a, b) in enumerate(segs):
    s0 = int(round((a - (xf if i else 0)) * SR)); s1 = min(len(y), int(round(b * SR)))
    seg = y[s0:s1].copy()
    if acc is None:
        acc = seg
    else:
        tail = acc[-n_xf:] * fade_out + seg[:n_xf] * fade_in
        acc = np.concatenate([acc[:-n_xf], tail, seg[n_xf:]])
pk = np.abs(acc).max()
print(f"length {len(acc)/SR:.3f}s  sample peak {20*np.log10(pk):.2f} dBFS")
if pk > 0.89: acc *= 0.89 / pk
pcm = (np.clip(acc, -1, 1) * 32767).astype("<i2").tobytes()
subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-f","s16le","-ar",str(SR),"-ac","2","-i","-",out], input=pcm, check=True)
