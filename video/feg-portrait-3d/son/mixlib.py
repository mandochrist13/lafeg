"""mixlib.py : petite table de mixage (numpy/scipy). Tout est en flottant 48 kHz stéréo, sur la ligne de temps du film."""
import subprocess, numpy as np
from scipy import signal
SR = 48000


def load(path, a=0.0, d=None, tempo=None):
    """lit un extrait (début a, durée d en secondes) avec ffmpeg → (n, 2)"""
    cmd = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-t", str(d)] if d else []) + ["-i", path] + (["-af", "atempo=%g" % tempo] if tempo else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)


def db(x): return 10 ** (x / 20)


def rms(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def peak(x): return 20 * np.log10(np.abs(x).max() + 1e-12)


def filt(x, lo=None, hi=None, order=2):
    """coupe-bas lo, coupe-haut hi (Hz)"""
    if lo: x = signal.sosfiltfilt(signal.butter(order, lo, "hp", fs=SR, output="sos"), x, axis=0)
    if hi: x = signal.sosfiltfilt(signal.butter(order, hi, "lp", fs=SR, output="sos"), x, axis=0)
    return x


def pitch(x, r):
    """relecture à vitesse r (0,5 = une octave plus bas, deux fois plus long)"""
    n = int(len(x) / r); t = np.arange(n) * r; i = np.minimum(t.astype(int), len(x) - 2); f = (t - i)[:, None]
    return x[i] * (1 - f) + x[i + 1] * f


def fade(x, a=.01, b=.05):
    x = x.copy(); n, m = min(len(x), int(a * SR)), min(len(x), int(b * SR))
    if n: x[:n] *= (np.sin(np.linspace(0, np.pi / 2, n)) ** 2)[:, None]
    if m: x[-m:] *= (np.cos(np.linspace(0, np.pi / 2, m)) ** 2)[:, None]
    return x


def pan(x, p):
    """p de −1 (gauche) à 1 (droite), nombre ou courbe de même longueur ; loi à puissance constante"""
    a = (np.asarray(p) + 1) * np.pi / 4; m = x.mean(1); return np.stack([m * np.cos(a) * 1.414, m * np.sin(a) * 1.414], 1) * .85


def room(x, seconds=2.2, wet=.35, dark=2600, pre=.02, seed=1):
    """réverbération par convolution avec une réponse synthétique (bruit décroissant, plus sourd avec le temps)"""
    n = int(seconds * 1.4 * SR); g = np.random.default_rng(seed); t = np.arange(n) / SR; ir = g.normal(size=(n, 2)) * np.exp(-6.9 * t / seconds)[:, None]
    ir = signal.sosfilt(signal.butter(2, dark, "lp", fs=SR, output="sos"), ir, axis=0); ir = np.concatenate([np.zeros((int(pre * SR), 2)), ir]); ir /= np.sqrt((ir ** 2).sum(0))
    y = np.stack([signal.fftconvolve(x[:, c], ir[:, c]) for c in (0, 1)], 1); y[:len(x)] += x * (1 - wet) / max(wet, 1e-6); return y * wet


class Mix:
    def __init__(s, dur): s.n = int(dur * SR); s.bus = {}
    def put(s, bus, x, t, gain=0.0):
        """pose x à l'instant t (secondes) sur un bus, gain en dB"""
        b = s.bus.setdefault(bus, np.zeros((s.n, 2))); i = int(round(t * SR)); j = 0
        if i < 0: j, i = -i, 0
        k = min(len(x) - j, s.n - i)
        if k > 0: b[i:i + k] += x[j:j + k] * db(gain)
    def curve(s, pts):
        """courbe de gain (dB) par points (temps, dB)"""
        t = np.arange(s.n) / SR; return db(np.interp(t, [p[0] for p in pts], [p[1] for p in pts]))[:, None]


def duck(x, key, depth=8.0, attack=.12, release=.45, thr=-42):
    """baisse x de `depth` dB quand la voix `key` parle"""
    e = np.sqrt(signal.fftconvolve(key.mean(1) ** 2, np.ones(960) / 960, "same").clip(0)); on = (20 * np.log10(e + 1e-9) > thr).astype(float)
    step = 48; o = on[::step]; g = np.zeros_like(o); v = 0.0; a, r = 1 - np.exp(-step / SR / attack), 1 - np.exp(-step / SR / release); la = int(.10 * SR / step); o = np.maximum.reduce([np.roll(o, -k) for k in range(0, la, 8)])
    for i, q in enumerate(o): v += (q - v) * (a if q > v else r); g[i] = v
    g = np.interp(np.arange(len(x)), np.arange(len(g)) * step, g); return x * db(-depth * g)[:, None]


def limiter(x, ceiling=-1.5, look=.004, release=.08):
    """limiteur à anticipation, sur la crête vraie (suréchantillonnage x4)"""
    up = np.abs(signal.resample_poly(x, 4, 1, axis=0)).max(1).reshape(-1, 4).max(1); c = db(ceiling); need = np.minimum(1, c / np.maximum(up, 1e-9)); L = int(look * SR)
    m = np.lib.stride_tricks.sliding_window_view(np.pad(need, (L, L), constant_values=1), 2 * L + 1).min(1); g = np.empty_like(m); v = 1.0; r = 1 - np.exp(-1 / SR / release)
    for i, q in enumerate(m): v = q if q < v else v + (q - v) * r; g[i] = v
    g = signal.fftconvolve(np.pad(g, (L, L), mode="edge"), np.hanning(2 * L + 1) / np.hanning(2 * L + 1).sum(), "valid"); return x * np.minimum(g, need * 1.0001)[:, None]
