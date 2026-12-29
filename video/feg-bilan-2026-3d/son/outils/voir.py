"""voir.py sortie.png fichier[@debut@duree] … : « regarde » des sons : pour chacun, spectrogramme (axe des fréquences logarithmique, 40 Hz à 20 kHz), courbe de niveau (dB, fenêtre 5 ms) et graduations en secondes."""
import sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
SR = 48000
def lit(p, a=0, d=None):
    c = ["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", str(a)] if a else []) + (["-t", str(d)] if d else []) + ["-i", p, "-map", "0:a:0", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
def carte(v):
    P = np.array([[0, 0, 8], [30, 10, 70], [110, 20, 110], [200, 50, 60], [250, 140, 20], [255, 230, 90], [255, 255, 230]], float); k = np.clip(v, 0, 1) * (len(P) - 1); i = np.minimum(k.astype(int), len(P) - 2); f = (k - i)[..., None]; return (P[i] * (1 - f) + P[i + 1] * f).astype(np.uint8)
def vue(p, a, d, L=1500, H=300):
    x = lit(p, a, d); m = x.mean(1); n = 2048 if len(m) > 3 * SR else 1024; h = max(32, len(m) // L); w = np.hanning(n); y = np.pad(m, (n // 2, n // 2)); T = range(0, len(m), h); S = np.stack([np.abs(np.fft.rfft(y[i:i + n] * w)) for i in T], 1) / (w.sum() / 2); D = 20 * np.log10(S + 1e-9)
    f = np.geomspace(40, 20000, H)[::-1]; k = f / (SR / n); i0 = np.clip(k.astype(int), 0, D.shape[0] - 2); q = (k - i0)[:, None]; M = D[i0] * (1 - q) + D[i0 + 1] * q; mx = np.percentile(M, 99.9); I = Image.fromarray(carte((M - mx + 75) / 75)).resize((L, H), Image.BILINEAR)
    B = Image.new("RGB", (L + 60, H + 130), (18, 18, 22)); B.paste(I, (60, 18)); g = ImageDraw.Draw(B); F = ImageFont.load_default()
    for z in (50, 100, 200, 500, 1000, 2000, 5000, 10000): yy = 18 + H * (1 - np.log(z / 40) / np.log(500)); g.line([(54, yy), (60, yy)], fill=(200, 200, 200)); g.text((4, yy - 6), str(z), fill=(200, 200, 200), font=F)
    e = 10 * np.log10(np.convolve(m ** 2, np.ones(240) / 240, "same") + 1e-12); q = [e[int(i * len(e) / L):int((i + 1) * len(e) / L) + 1].max() for i in range(L)]; Y0 = H + 22; g.line([(60 + i, Y0 + 80 * min(1, max(0, -v / 80))) for i, v in enumerate(q)], fill=(120, 220, 160))
    for v in (0, -20, -40, -60): yy = Y0 + 80 * (-v / 80); g.text((20, yy - 5), str(v), fill=(120, 160, 130), font=F); g.line([(60, yy), (L + 60, yy)], fill=(45, 45, 50))
    t = len(m) / SR; pas = next(s for s in (.02, .05, .1, .2, .5, 1, 2, 5, 10, 20, 30, 60, 120) if t / s <= 16); z = 0.0
    while z <= t + 1e-6: xx = 60 + z / t * (L - 1); g.line([(xx, 18), (xx, H + 104)], fill=(70, 70, 80)); g.text((xx + 2, H + 106), "%g" % round(a + z, 3), fill=(230, 230, 230), font=F); z += pas
    g.text((64, 3), "%s  [%g + %.2f s]  crete %.1f dB  moyen %.1f dB  max spectre %.0f dB" % ("/".join(p.split("/")[-3:]), a, t, 20 * np.log10(np.abs(x).max() + 1e-9), 10 * np.log10((m ** 2).mean() + 1e-12), mx), fill=(255, 255, 255), font=F); return B
if __name__ == "__main__":
    V = []
    for s in sys.argv[2:]:
        p, *r = s.split("@"); V.append(vue(p, float(r[0]) if r and r[0] else 0, float(r[1]) if len(r) > 1 and r[1] else None))
    I = Image.new("RGB", (V[0].width, sum(v.height for v in V))); y = 0
    for v in V: I.paste(v, (0, y)); y += v.height
    I.save(sys.argv[1]); print(sys.argv[1], I.size)
