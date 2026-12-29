"""lecture.py : lit seulement le morceau utile d'un fichier (peu de mémoire). lis(chemin, début, fin) -> stéréo 48 kHz"""
import numpy as np, soundfile as sf, subprocess
from scipy.signal import resample_poly
from math import gcd
def lis(p, a=0.0, b=None):
    try:
        with sf.SoundFile(p) as f:
            r = f.samplerate; f.seek(min(int(a * r), f.frames)); x = f.read(-1 if b is None else int((b - a) * r), dtype="float64", always_2d=True)
    except Exception:
        c = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-t", str(b - a)] if b else []) + ["-i", p, "-f", "f32le", "-ac", "2", "-ar", "48000", "-"]; x = np.frombuffer(subprocess.run(c, capture_output=True).stdout, "<f4").reshape(-1, 2).astype(float); r = 48000
    if x.shape[1] == 1: x = np.repeat(x, 2, 1)
    x = x[:, :2]
    if r != 48000: g = gcd(r, 48000); x = resample_poly(x, 48000 // g, r // g, axis=0)
    return x
