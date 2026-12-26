"""La houle du film, en numpy : lue par bf_mer.py (Blender) et par bf_reflets.py (finition), pour que les deux montrent exactement les mêmes vagues."""
import math
import numpy as np
N = 512; G = 9.81
NAPPES = [(230.0, 6.0, 46.0, .00055, 3), (47.0, 1.1, 6.0, .0020, 5), (9.7, .16, 1.1, .0034, 7)]     # côté (m), longueurs d'onde mini et maxi, variance de pente, tirage
ROT = (0.0, .7, 1.9)                                                                                # rotation de chaque nappe : casse la répétition
RISEES = 640.0                                                                                      # côté (m) de la carte des risées (répétée)
def _pas(x, u, b): t = np.clip((x - u) / (b - u), 0, 1); return t * t * (3 - 2 * t)
def _spectre(L, lmin, lmax, var, seed, vent, etal=2):
    k = 2 * math.pi * np.fft.fftfreq(N, L / N); kx, ky = np.meshgrid(k[:N // 2 + 1], k); kx = kx.copy(); kx[:, -1] = np.abs(kx[:, -1]); kk = np.hypot(kx, ky); kk[0, 0] = 1; lam = 2 * math.pi / kk; a = np.arctan2(ky, kx); r = np.random.default_rng(seed)
    S = (.18 + np.maximum(np.cos(a - vent), 0) ** etal) / kk ** 2 * _pas(lam, lmin * .8, lmin * 1.2) * (1 - _pas(lam, lmax * .75, lmax * 1.25)); A = np.sqrt(S) / kk * (r.normal(size=kk.shape) + 1j * r.normal(size=kk.shape)); A[0, 0] = 0; w = np.full(kk.shape, 2.0); w[:, 0] = w[:, -1] = 1; A *= math.sqrt(var / (np.abs(A) ** 2 * kk ** 2 * w).sum()); return A, kx, ky, np.sqrt(G * kk), w
_S = {}
def spectres(vent):
    """vent : direction (radians, 0 = est, sens trigonométrique) dans le repère du monde ; chaque nappe est tournée de ROT[i]"""
    cle = round(float(vent), 3)
    if cle not in _S: _S[cle] = [_spectre(L, a, b, v, s, vent + r + .25 * (s - 5) / 2) for (L, a, b, v, s), r in zip(NAPPES, ROT)]
    return _S[cle]
def pentes(t, vent, force):
    """[(N, N, 2) pentes dans le repère de chaque nappe] à l'instant t (s)"""
    out = []
    for A, kx, ky, om, _ in spectres(vent): p = np.exp(-1j * om * t) * A * math.sqrt(force); out.append(np.stack([np.fft.irfft2(1j * kx * p, s=(N, N), norm="forward"), np.fft.irfft2(1j * ky * p, s=(N, N), norm="forward")], -1).astype(np.float32))
    return out
_R = {}
def risees(vent):
    """(256, 256) facteur des pentes, de .45 (nappe lisse) à 1.35 (ridée) ; carte périodique de RISEES m, étirée dans le sens du vent"""
    cle = round(float(vent), 3)
    if cle not in _R:
        r = np.random.default_rng(41); fx, fy = np.meshgrid(np.fft.rfftfreq(256) * 256, np.fft.fftfreq(256) * 256); u, v = fx * math.cos(vent) + fy * math.sin(vent), -fx * math.sin(vent) + fy * math.cos(vent); k = np.hypot(u * 2.6, v); g = np.fft.irfft2(np.fft.rfft2(r.normal(size=(256, 256))) * np.where(k > .5, np.maximum(k, 1) ** -1.6, 0) * (k < 60), s=(256, 256)); _R[cle] = np.clip(.92 + .30 * g / g.std(), .45, 1.35).astype(np.float32)
    return _R[cle]
