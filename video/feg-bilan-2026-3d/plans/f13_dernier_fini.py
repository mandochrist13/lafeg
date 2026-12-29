import os, re, json
from finish import *
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from f07_crayon_net import crayon_net, chaud
GRAIN = .014
# Quand la caméra recule, des croix jamais percées entraient à droite, dans le flou : la planche paraissait inachevée après « le dernier trou de l'année ». On les gomme : le trait de crayon ne fait qu'assombrir le bois,
# donc on retrouve sa force et son flou dans l'image (moindres carrés), et on rend au bois la lumière que le trait lui prenait. Rien n'est recopié : l'ombre et le fil du bois restent en place.
_B = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); _K = float(re.search(r"CARTE\s*=\s*([.\d]+)", open(_B + "/plans/ch_chaise.py").read()).group(1)); _D = json.load(open(_B + "/lib/feg/points.json")); _P = np.array(_D["points"]); _lo, _hi = _P.min(0), _P.max(0); _k = _K / (_hi[1] - _lo[1] + _D["diametre"]); _C = (_P - (_lo + _hi) / 2) * _k; _C[:, 1] *= -1
_C = _C[np.argsort(-_C[:, 1] * 1. + _C[:, 0] * .35 + np.random.default_rng(4).uniform(-.012, .012, len(_C)))]; _T = {}
def gomme(im, E, r=.0068, rangs=(25, 28, 41, 43, 47)):
    if not _T: _T["t"] = cv2.imread("/tmp/claude-0/s/484716051818/scratchpad/feg26/notes/crayon.png", 0).astype(np.float32) / 255
    P = E["pos"]; x, z = P[..., 0], P[..., 2]; face = np.abs(P[..., 1]) < .003; th, tw = _T["t"].shape; out = im
    for i in rangs:
        cx, cz = _C[i]; m = face & (np.hypot(x - cx, z - cz) < r)
        if m.sum() < 60: continue
        yy, xx = np.where(m); g = 26; a, b, c, e = max(yy.min() - g, 0), yy.max() + g, max(xx.min() - g, 0), xx.max() + g; X, Z = x[a:b, c:e], z[a:b, c:e]; d = np.hypot(X - cx, Z - cz); fen = np.clip((r - d) / (.25 * r), 0, 1) * face[a:b, c:e]
        M = cv2.remap(_T["t"], ((X / .600 + .5) * tw - .5).astype(np.float32), ((.5 - Z / .440) * th - .5).astype(np.float32), cv2.INTER_AREA if 0 else cv2.INTER_LINEAR) * fen; L = np.log(np.maximum(im[a:b, c:e], 1e-4)); l = L.mean(-1); ha = lambda q: cv2.GaussianBlur(q, (0, 0), 1.) - cv2.GaussianBlur(q, (0, 0), 14.); hl = ha(l.astype(np.float32)); w = np.clip((r * 1.25 - d) / (.3 * r), 0, 1) * face[a:b, c:e]; meil = (0, 0, None)
        for s in (1., 1.6, 2.4, 3.4, 4.6, 6., 8.):
            Q = cv2.GaussianBlur(M.astype(np.float32), (0, 0), s); h = ha(Q); q = (w * h * h).sum()
            if q < 1e-6: continue
            k = -(w * h * hl).sum() / q; gain = k * k * q
            if k > 0 and gain > meil[0]: meil = (gain, k, Q)
        if meil[2] is None: continue
        out = out.copy() if out is im else out; co = min(meil[1], 6.) * meil[2]; out[a:b, c:e] = out[a:b, c:e] * np.exp(np.clip(co, 0, 1.2))[..., None]
        if os.environ.get("DIT"): print("croix", i, "force %.2f" % meil[1], "assombrissement max %.2f" % co.max(), flush=True)
    return out
def fini(E, cam, f, d):
    im = bloom(gomme(E["rgb"].copy(), E), .10, (3, 9, 28, 80), 24); return chaud(crayon_net(to_display(vignette(im, .25), "AgX - Medium High Contrast", float(os.environ.get("EXPO", "0.8"))), float(os.environ.get("CRAYON", ".95"))))
