"""Motif du ruban du fanal (création originale) → lib/bf/ruban.png (couleur) et ruban_masque.png (blanc = fil blanc). À lancer une fois : venv/bin/python plans/bf_fanal_motif.py
Bande déchirée dans un pagne bleu profond : chaîne de grands losanges blancs évidés, chacun gardant un petit losange plein (la lumière gardée) ; demi-losanges coupés par la déchirure ; fines craquelures de la cire.
u (horizontal) = le long du ruban, v (vertical) = la largeur. Une répétition = une largeur de ruban."""
import os, numpy as np, cv2
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "..", "lib", "bf"); os.makedirs(OUT, exist_ok=True)
S, N = 4, 1024; n = N * S; v, u = np.mgrid[0:n, 0:n].astype(np.float32) / n; v = np.abs((v - .5) * 2.06 + .055); u = np.abs(u - .5) * 2       # 0 au milieu, 1 au bord (motif symétrique)
los = lambda a, b: u / a + v / b                                                 # < 1 : dans le losange de demi-diagonales a (long) et b (large)
m = ((los(.92, .66) < 1) & (los(.62, .445) > 1)) | (los(.30, .215) < 1)            # losange évidé et son petit cœur plein
uu = 1 - u; m |= (uu / .50 + np.abs(1.02 - v) / .56 < 1) & ~(uu / .25 + np.abs(1.02 - v) / .28 < 1)                      # demi-losanges évidés, coupés par la déchirure
m = cv2.resize(m.astype(np.float32), (N, N), interpolation=cv2.INTER_AREA)
# craquelures de la cire : lignes fines et brisées, où le blanc du coton reparaît un peu
g_ = np.random.default_rng(6); k_ = np.zeros((N, N), np.float32)
for _ in range(46):
    x, y, a = g_.uniform(0, N), g_.uniform(0, N), g_.uniform(0, 6.283); P = [(x, y)]
    for _k in range(int(g_.integers(6, 26))): a += g_.normal(0, .55); d = g_.uniform(8, 34); x += np.cos(a) * d; y += np.sin(a) * d; P.append((x, y))
    P = np.array(P); e = float(g_.uniform(.25, .75))
    for dx in (-N, 0, N): cv2.polylines(k_, [np.round((P + (dx, 0)) * 8).astype(np.int32).reshape(-1, 1, 2)], False, e, int(g_.integers(1, 4)), cv2.LINE_AA, 3)
m = np.maximum(m, .42 * cv2.GaussianBlur(k_, (0, 0), .9))
# bord des dessins un peu irrégulier, comme un tissage : décalage au fil près
rng = np.random.default_rng(3); fil = 84; q = cv2.resize(rng.normal(0, 1, (fil, fil)).astype(np.float32), (N, N), interpolation=cv2.INTER_NEAREST); gx, gy = np.meshgrid(np.arange(N, dtype=np.float32), np.arange(N, dtype=np.float32)); m = cv2.remap(m, np.mod(gx + q * 1.6, N - 1), np.clip(gy + np.roll(q, 9, 0) * 1.2, 0, N - 1), cv2.INTER_LINEAR)
bleu, blanc = np.array((12, 44, 132.)), np.array((240, 237, 228.)); tr = rng.normal(0, 1, (1, 168, 1)); tr = cv2.resize(tr.astype(np.float32).reshape(1, 168), (N, 1))[..., None]; tl = cv2.resize(rng.normal(0, 1, (168, 1)).astype(np.float32), (1, N))[..., None]
c = bleu + (blanc - bleu) * m[..., None]; c = c * (1 + .028 * tr + .035 * tl)
cv2.imwrite(OUT + "/ruban.png", np.clip(c, 0, 255)[..., ::-1].astype(np.uint8)); cv2.imwrite(OUT + "/ruban_masque.png", (m * 255).astype(np.uint8))
b = np.concatenate([np.clip(c, 0, 255)] * 4, 1)[..., ::-1].astype(np.uint8); g = cv2.resize(b, (1600, 400), interpolation=cv2.INTER_AREA); p = np.full((120, 1600, 3), 40, np.uint8); s = cv2.resize(b, (240, 60), interpolation=cv2.INTER_AREA); p[30:90, 40:280] = s; s = cv2.resize(b, (80, 20), interpolation=cv2.INTER_AREA); p[50:70, 340:420] = s; s = cv2.resize(b, (32, 8), interpolation=cv2.INTER_AREA); p[56:64, 480:512] = s
cv2.imwrite(os.path.join(H, "..", "epreuves", "ruban.jpg"), np.concatenate([g, p], 0), [1, 92])
