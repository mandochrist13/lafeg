"""Vingt-quatre tissus imprimés, tous différents (dessins géométriques inventés, faits au calcul) : lib/bf/tissus.png, 6 colonnes x 4 rangs, chaque carreau se répète. venv/bin/python plans/bf_tissus.py"""
import os, sys
import numpy as np
try: import cv2                                                                  # absent de Blender, qui ne lit ici que les mesures
except ImportError: cv2 = None
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bf_commun as K
CH = os.path.join(K.LIB, "bf", "tissus.png"); COLS, RANGS, T = 6, 4, 320; S = 3
def _c(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
P = [("132a4e", "e9dcc0", "c8772c"), ("b3261e", "f0d9a8", "1d1a22"), ("0f5a4a", "f2c84b", "e8e2cf"), ("d9861f", "1c2f63", "f6e7c4"), ("3a1f5c", "e8b23a", "e6e0ea"), ("e9e0cb", "174a7c", "b5402a"), ("14505f", "f1e6c8", "e0672d"), ("7a1530", "f3c1a0", "f0e2c6"), ("243b1e", "d9c25a", "f3ead2"), ("c9502b", "f7e6bf", "28324f"), ("0d2f66", "f4f0e2", "6fa6d6"), ("f0cf5c", "7c2a1e", "1f4d3c"),
     ("5b2b16", "ecc48a", "f3e8d2"), ("1b1b26", "e2a93b", "b83a2b"), ("e7d6b4", "8a2b3f", "2b5e55"), ("1f6f86", "f7e3b0", "17324d"), ("a63a5a", "f5dfc3", "3a2350"), ("33502a", "ef9a3c", "f4ecd6"), ("e4572e", "fbe8c8", "7b1e3a"), ("10324a", "d7e3df", "d98e2b"), ("6b4a9c", "f2e3ef", "f0b43c"), ("ece6da", "3c6b3a", "d2662a"), ("8c1c13", "f4d58d", "0f3b57"), ("234f9a", "f6d35b", "f5efe0")]
def motif(i, n):
    """indices 0, 1, 2 (n, n) ; période 1 en x et en y"""
    y, x = (np.mgrid[0:n, 0:n] + .5) / n; f = lambda a: a - np.floor(a); c = lambda k: (f(x * k) - .5, f(y * k) - .5); o = np.zeros((n, n), int)
    def pose(m, v): o[m] = v
    if i == 0: a, b = c(2); r = np.hypot(a, b); pose((r * 14 % 2) < 1, 1); pose(r < .11, 2); pose(r > .47, 2)
    elif i == 1: a, b = c(2); r, t = np.hypot(a, b), np.arctan2(b, a); pose(r < .44 * np.abs(np.cos(3 * t)) ** .6, 1); pose(r < .26 * np.abs(np.cos(3 * t)), 2); pose(r < .07, 1)
    elif i == 2: q = f(y * 5 + 1.2 * np.abs(f(x * 3) - .5)); pose(q < .42, 1); pose((q > .60) & (q < .72), 2)
    elif i == 3: a, b = c(2); d = np.abs(a) + np.abs(b); pose((d * 8 % 2) < 1, 1); pose(d < .12, 2); pose(d > .92, 2)
    elif i == 4: q = f(x * 4); pose(q < .22, 1); pose((q > .34) & (q < .40), 2); pose((q > .46) & (q < .52), 2); pose((np.abs(q - .76) < .10) & (f(y * 12) < .5), 1)
    elif i == 5: a, b = c(3); r = np.hypot(a, b); pose(r < .34, 1); pose(r < .17, 2); a, b = f(x * 3 + .5) - .5, f(y * 3 + .5) - .5; pose(np.hypot(a, b) < .11, 1)
    elif i == 6:
        for k in range(8):
            q = k / 8; a = f(x * 4 + (k % 2) * .5) - .5; b = f(y - q + .5) - .5; r = np.hypot(a, b * 4); m = (b > -.02) & (r < .5); o[m] = 0; pose(m & (r > .40), 1); pose(m & (r > .18) & (r < .27), 2)
    elif i == 7: a, b = f(x * 4), f(y * 4); s = (np.floor(x * 4) + np.floor(y * 4)) % 2; pose((a > b) ^ (s > 0), 1); pose((np.abs(a - .5) < .13) & (np.abs(b - .5) < .13), 2)
    elif i == 8: a, b = c(2); q = np.abs(a) + 1.6 * (b * b) ; pose(q < .34, 1); pose(np.abs(a) < .018, 0); pose((np.abs(f(np.abs(a) * 9 + b * 9) - .5) < .10) & (q < .30), 0); a, b = f(x * 2 + .5) - .5, f(y * 2 + .5) - .5; pose(np.abs(b) + 1.6 * a * a < .13, 2)
    elif i == 9: g = np.maximum(np.abs(c(2)[0]), np.abs(c(2)[1])); q = np.floor(g * 10); s = (np.floor(x * 2) + np.floor(y * 2)) % 2; pose((q % 2) == s, 1); pose(g < .10, 2)
    elif i == 10: a, b = c(2); r, t = np.hypot(a, b), np.arctan2(b, a); e = .22 + .22 * np.abs(np.cos(4 * t)) ** 3; pose(r < e, 1); pose((r < .17) & (r > .10), 0); pose(r < .05, 2); a, b = f(x * 2 + .5) - .5, f(y * 2 + .5) - .5; pose(np.abs(a) + np.abs(b) < .13, 2)
    elif i == 11: q = f(y * 6 + .30 * np.sin(2 * np.pi * x * 3)); pose(q < .36, 1); pose((q > .50) & (q < .62), 2)
    elif i == 12: a, b = c(3); s = (np.floor(x * 3) + np.floor(y * 3)) % 2; m = np.where(s > 0, np.abs(a), np.abs(b)); pose((m * 10 % 2) < 1, 1); pose(np.maximum(np.abs(a), np.abs(b)) > .46, 2)
    elif i == 13: a, b = c(2); d = np.abs(a) + np.abs(b); pose((d > .36) & (d < .46) & (f(x * 24) < .6), 1); pose((d < .28) & (f(x * 16 + y * 16) < .5), 1); pose(d < .08, 2); pose((d > .54) & (f(y * 20) < .5) & (f(x * 20) < .5), 2)
    elif i == 14: q = f(y * 3); a = f(x * 6) - .5; pose(q < .30, 1); pose((q > .36) & (q < .42), 2); pose((q > .88) & (q < .94), 2); pose(np.abs(a) + np.abs((q - .65) * 3) < .42, 1); pose(np.abs(a) + np.abs((q - .65) * 3) < .18, 2)
    elif i == 15: a, b = c(2); r, t = np.hypot(a, b), np.arctan2(b, a); q = f(r * 6 - t / (2 * np.pi) * 1); pose((q < .45) & (r < .47), 1); pose(r > .485, 2)
    elif i == 16:
        g = np.random.default_rng(5)
        for px, py, k in zip(np.arange(9) % 3 / 3 + g.uniform(.05, .28, 9), np.arange(9) // 3 / 3 + g.uniform(.05, .28, 9), range(9)): a, b = f(x - px + .5) - .5, f(y - py + .5) - .5; r, t = np.hypot(a, b), np.arctan2(b, a) + k; pose(r < .10 + .035 * np.cos(5 * t), 1); pose(r < .035, 2)
    elif i == 17: a, b = f(x * 4), f(y * 4); pose((a < .30), 1); pose((b < .30) & (f(x * 40) < .5), 1); pose((a > .60) & (a < .68), 2); pose((b > .60) & (b < .68), 2)
    elif i == 18: q = np.floor(f(y * 3 + 1.0 * np.abs(f(x * 2) * 2 - 1)) * 6); pose((q == 0) | (q == 2), 1); pose(q == 4, 2)
    elif i == 19: a, b = c(2); q = np.abs(b) - .26 * (1 + np.cos(2 * np.pi * a)) * .9; pose(np.abs(q) < .055, 1); pose(q < -.14, 2); pose((q < -.20), 1)
    elif i == 20: a = f(x * 3 + np.floor(y * 6) * .5) - .5; b = f(y * 6); r = np.hypot(a, b * .5); pose((r < .46) & ((r * 12 % 2) < 1), 1); pose(r < .08, 2)
    elif i == 21: a, b = c(2); r, t = np.hypot(a, b), np.arctan2(b, a)
    elif i == 22: u, v = x * 4 + y * 2, y * 4; a, b = f(x * 4), f(y * 4); pose(a + b < .62, 1); pose((a + b > 1.38), 2)
    elif i == 23: q = np.maximum(np.abs(c(3)[0]), np.abs(c(3)[1])); pose(q < .40, 1); pose(q < .30, 0); d = np.abs(c(3)[0]) + np.abs(c(3)[1]); pose(d < .24, 2)
    if i == 21:
        for k in range(12): an = k * np.pi / 6; px, py = .33 * np.cos(an), .33 * np.sin(an); a, b = c(2); pose(np.hypot(a - px, b - py) < .055, 1)
        for k in range(6): an = k * np.pi / 3; a, b = c(2); pose(np.hypot(a - .17 * np.cos(an), b - .17 * np.sin(an)) < .06, 2)
        a, b = f(x * 2 + .5) - .5, f(y * 2 + .5) - .5; pose(np.hypot(a, b) < .10, 1)
    return o
def atlas():
    A = np.zeros((RANGS * T, COLS * T, 3), np.uint8); g = np.random.default_rng(3)
    for i in range(COLS * RANGS):
        c = np.array([_c(h) for h in P[i]], float); q = c[motif(i, T * S)]; q = cv2.resize(q, (T, T), interpolation=cv2.INTER_AREA); q = q * (1 + .06 * (g.random((T, T, 1)) - .5)) * (1 + .03 * np.sin(np.arange(T) * 2 * np.pi / 2.5))[None, :, None]; r, k = divmod(i, COLS); A[r * T:(r + 1) * T, k * T:(k + 1) * T] = np.clip(q, 0, 255)
    cv2.imwrite(CH, A[..., ::-1]); return A
if __name__ == "__main__": a = atlas(); cv2.imwrite(os.path.join(K.RACINE, "out", "bf_navire_tmp", "tissus.jpg"), cv2.resize(a[..., ::-1], None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA), [1, 90]); print(CH, a.shape)
