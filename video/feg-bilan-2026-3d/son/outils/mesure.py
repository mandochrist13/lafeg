"""mesure.py <fichier[@début@durée]> … : mesures d'un son (python du venv b3d) : durée, format, niveau par tranche, spectre par octave, raies fixes, corrélation gauche-droite, coupure des aigus ; env PLANCHE=<png> : dessine aussi un spectrogramme."""
import sys, os, subprocess
import numpy as np
from scipy import signal
SR = 48000
def lit(p, a=None, d=None):
    c = ["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", str(a)] if a is not None else []) + (["-t", str(d)] if d is not None else []) + ["-i", p, "-map", "0:a:0", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
dB = lambda v: 20 * np.log10(np.maximum(v, 1e-9))
OCT = [31, 63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000]
def octaves(m):
    f, P = signal.welch(m, SR, nperseg=8192); return [10 * np.log10(P[(f >= c / 2 ** .5) & (f < c * 2 ** .5)].sum() * (f[1] - f[0]) + 1e-14) for c in OCT]
def raies(m, seuil=7):
    n = 1 << 14
    if len(m) < 3 * n: return []
    W = np.hanning(n); S = np.array([np.abs(np.fft.rfft(m[i:i + n] * W)) ** 2 for i in range(0, len(m) - n, n // 2)]); L = 10 * np.log10(np.percentile(S, 25, axis=0) + 1e-14); f = np.fft.rfftfreq(n, 1 / SR); md = signal.medfilt(L, 51); g = L - md; o = []
    for i in np.argsort(-g)[:400]:
        if 35 < f[i] < 15000 and g[i] == g[max(0, i - 8):i + 9].max() and g[i] > seuil: o.append("%.0f Hz +%.0f" % (f[i], g[i]))
    return o[:10]
if __name__ == "__main__":
    pl = os.environ.get("PLANCHE"); im = []
    for a in sys.argv[1:]:
        p, *r = a.split("@"); s = float(r[0]) if r else None; d = float(r[1]) if len(r) > 1 else None; x = lit(p, s, d); m = x.mean(1); n = int(.1 * SR); k = len(m) // n
        e = dB(np.sqrt((m[:k * n].reshape(k, n) ** 2).mean(1))) if k else np.array([dB(np.sqrt((m ** 2).mean()))])
        c = np.corrcoef(x.T)[0, 1] if len(x) > 10 else 0
        print("## %s : %.2f s, crête %.1f dB, moyen %.1f, par 0,1 s : p5 %.0f  p50 %.0f  p95 %.0f  max %.0f | gauche/droite %.2f" % ("/".join(p.split("/")[-2:]) + ("@%s" % "@".join(r) if r else ""), len(x) / SR, dB(np.abs(x).max()), dB(np.sqrt((m ** 2).mean())), *np.percentile(e, [5, 50, 95]), e.max(), c))
        print("   octaves (dB) " + " ".join("%s:%.0f" % (("%dk" % (q // 1000)) if q >= 1000 else q, v) for q, v in zip(OCT, octaves(m)))); R = raies(m)
        if R: print("   raies fixes : " + ", ".join(R))
        if pl: im.append((a, x))
    if pl:
        import cv2
        T = []
        for a, x in im:
            m = x.mean(1); nf = 2048; h = max(64, len(m) // 1500); f, t, S = signal.stft(m, SR, nperseg=nf, noverlap=nf - h if nf > h else 0, boundary=None); L = 20 * np.log10(np.abs(S) + 1e-9); top = np.percentile(L, 99.7); L = np.clip((L - top + 75) / 75, 0, 1)
            y = np.geomspace(60, 20000, 300)[::-1]; I = np.interp(np.arange(1500) / 1499 * (L.shape[1] - 1), np.arange(L.shape[1]), np.arange(L.shape[1])).astype(int); J = np.clip((y / (SR / nf)).round().astype(int), 0, L.shape[0] - 1); G = (L[J][:, I] * 255).astype(np.uint8); G = cv2.applyColorMap(G, cv2.COLORMAP_MAGMA)
            for q in (100, 200, 500, 1000, 2000, 5000, 10000): j = int(np.argmin(np.abs(y - q))); G[j, ::6] = (120, 120, 120); cv2.putText(G, str(q), (2, j - 2), 0, .35, (200, 200, 200), 1)
            D = len(m) / SR
            for s in np.linspace(0, D, 11)[1:-1]: i = int(s / D * 1499); G[::4, i] = (90, 90, 90); cv2.putText(G, "%.2f" % s, (i + 2, 296), 0, .35, (230, 230, 230), 1)
            w = np.zeros((70, 1500, 3), np.uint8); e = np.abs(x).max(1); b = np.linspace(0, len(e), 1501).astype(int); v = np.array([e[b[i]:max(b[i] + 1, b[i + 1])].max() for i in range(1500)]) / max(e.max(), 1e-9)
            for i, q in enumerate(v): z = int(q * 33); w[35 - z:35 + z + 1, i] = (160, 210, 120)
            cv2.putText(w, "/".join(a.split("/")[-2:])[:150], (4, 12), 0, .42, (255, 255, 255), 1); T += [w, G]
        cv2.imwrite(pl, np.concatenate(T), [cv2.IMWRITE_JPEG_QUALITY, 82])
