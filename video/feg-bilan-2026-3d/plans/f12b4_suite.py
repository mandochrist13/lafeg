"""f12b4_suite.py [--refait a-b] : finition au fil de l'eau de f12b4, avec des copies intermédiaires légères (le disque est presque plein).
Images calculées : final/f12b4_vide (table seule), final/f12b4_glisse (zone du rapport qui glisse), final/f12b4 (images entières). Chaque image brute est finie, rangée en léger (lumière en JPEG 2000 16 bits logarithmique ; distance seulement si elle sert à recomposer une voisine) puis vidée.
Images sautées : recomposées entre leurs deux voisines de même lumière (tools/milieu_flou.py)."""
import sys, os, time, json, glob; H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, ".."); sys.path[:0] = [H, R + "/tools"]
import numpy as np, cv2
from finish import read_exr, load_cam, frame_1080, cam_rays
import f12b4_fini as M, f12b4_page as PG
from milieu_flou import milieu
C = R + "/final/f12b4_c"; O = R + "/fini/f12b4"; os.makedirs(C, exist_ok=True); os.makedirs(O, exist_ok=True); D = {k: R + "/final/" + k for k in ("f12b4", "f12b4_vide", "f12b4_glisse")}
FIXES = [26, 34, 42, 50, 58, 66]; NUITS = [74, 88, 102]; FIN = [131, 139, 147, 155, 163, 171, 179, 184]; VIDES = [1, 13, 25]; G0 = int(os.environ.get("G0", 4))
JOURS = [f for f in range(67, 131) if f not in (74, 75, 87, 88, 89, 101, 102, 103)]; CALC = FIXES + JOURS + NUITS + FIN; APPUI = set(FIXES + NUITS + FIN)
def voisines(f):
    """image non calculée → ses deux appuis de même lumière"""
    for S in (FIXES, NUITS, FIN):
        if S is NUITS and f not in (74, 75, 87, 88, 89, 101, 102, 103): continue
        if S is NUITS: a = max([q for q in S if q <= f] or [S[0]]); b = min([q for q in S if q > f] or [a]); return (a, b) if b != a else (S[-2], S[-1])
        if S[0] < f < S[-1]: return max(q for q in S if q < f), min(q for q in S if q > f)
B0 = 2e-4; cod = lambda x: np.clip(np.log2(np.maximum(x, 0) / B0 + 1) * 3200, 0, 65535).astype(np.uint16); dec = lambda q: ((2. ** (q.astype(np.float32) / 3200) - 1) * B0).astype(np.float32)      # 3200 pas par diaphragme
def range_(p, E, cam, pos):
    cv2.imwrite(p + "_t.jp2", cod(E["rgb"])[..., ::-1], [cv2.IMWRITE_JPEG2000_COMPRESSION_X1000, 160]); os.replace(p + "_t.jp2", p + ".jp2")
    if pos: o = np.asarray(cam["matrix"], float)[:3, 3]; P = E["pos"]; q = np.where(np.abs(P).sum(-1) < 1e-6, 0, np.sqrt(((P - o) ** 2).sum(-1))); np.savez_compressed(p + "_t.npz", d=(np.clip(q, 0, 6.5) * 1e4 + .5).astype(np.uint16), fin=((q * 1e4 + .5) % 1 * 255).astype(np.uint8)); os.replace(p + "_t.npz", p + ".npz")
def relit(p, cam, pos=True):
    rgb = dec(cv2.imread(p + ".jp2", cv2.IMREAD_UNCHANGED)[..., ::-1]); h, w = rgb.shape[:2]; E = dict(rgb=rgb, alpha=np.ones((h, w), np.float32))
    if pos: Z = np.load(p + ".npz"); q = (Z["d"].astype(np.float32) + Z["fin"].astype(np.float32) / 255 - .5) / 1e4; d, o = cam_rays(cam, h, w); d = d / np.linalg.norm(d, axis=-1, keepdims=True); E["pos"] = np.where(q[..., None] > .01, o + d * q[..., None], 0).astype(np.float32)
    return E
def ecrit(im, f): p = "%s/fini_%04d.png" % (O, f); a = (frame_1080(im, f, M.GRAIN).clip(0, 1) * 255 + .5).astype(np.uint8)[..., ::-1]; cv2.imwrite(p + ".tmp.png", a, [cv2.IMWRITE_PNG_STRATEGY, 3]); os.replace(p + ".tmp.png", p)
def finit(f, E, cam): t = time.time(); ecrit(M.fini(E, cam, f, D["f12b4"]), f); print("FINI", f, "%.1f s" % (time.time() - t), flush=True)
def camera(f):
    for d in (D["f12b4"], D["f12b4_vide"], D["f12b4_glisse"]):
        try: return load_cam(d + "/cams.json", f)
        except Exception: pass
def pret(d, f): p = "%s/%04d.exr" % (d, f); return os.path.exists(p) and os.path.getsize(p) > 1000 and time.time() - os.path.getmtime(p) > 3
def poids(z, h, w, bord=26):
    b = bord * w / 1600; x, y = np.arange(w) + .5, np.arange(h) + .5; r = lambda t, a, c, n: np.minimum(np.clip((t - a * n - 2) / b, 0, 1) if a > .004 else 1., np.clip((c * n - 2 - t) / b, 0, 1) if c < .996 else 1.); g = np.minimum(r(y, z[1], z[3], h)[:, None] if np.ndim(r(y, z[1], z[3], h)) else np.ones((h, 1)), (r(x, z[0], z[2], w) * np.ones(w))[None]); return (g * g * (3 - 2 * g)).astype(np.float32)
_v = {}
def fond(f):
    """la table seule, vue par la caméra de l'image f"""
    for q in VIDES:
        if q not in _v: c = camera(q); _v[q] = (relit("%s/vide_%04d" % (C, q), c), c)
    a, b = (VIDES[0], VIDES[1]) if f <= VIDES[1] else (VIDES[1], VIDES[2])
    if f in VIDES: return _v[f][0]
    return milieu(*_v[a], *_v[b], camera(f), (f - a) / (b - a))
def glisse(f):
    E = dict(fond(f)); p = "%s/glisse_%04d" % (C, f)
    if f < G0: return E
    if not os.path.exists(p + ".jp2"):
        B = read_exr("%s/%04d.exr" % (D["f12b4_glisse"], f)); range_(p, B, camera(f), False); os.truncate("%s/%04d.exr" % (D["f12b4_glisse"], f), 0)
    Z = {}; [Z.update(json.load(open(q))) for q in sorted(glob.glob(D["f12b4_glisse"] + "/bords_*.json"), key=os.path.getmtime)]; g = poids(Z[str(f)], *E["rgb"].shape[:2])[..., None]; E["rgb"] = E["rgb"] * (1 - g) + relit(p, None, False)["rgb"] * g; return E
def main():
    refait = None
    if "--refait" in sys.argv: a, b = (int(q) for q in sys.argv[sys.argv.index("--refait") + 1].split("-")); refait = set(range(a, b + 1))
    reste = set(range(1, 185)) if refait is None else set(refait); reste = {f for f in reste if refait or not os.path.exists("%s/fini_%04d.png" % (O, f))}; der = time.time(); la = lambda f: os.path.exists("%s/%04d.jp2" % (C, f)); cam_ = camera
    while reste or any(not la(f) for f in CALC) and refait is None:
        fait = 0
        for q in VIDES:
            if not os.path.exists("%s/vide_%04d.jp2" % (C, q)) and pret(D["f12b4_vide"], q): p = "%s/%04d.exr" % (D["f12b4_vide"], q); c = cam_(q); range_("%s/vide_%04d" % (C, q), read_exr(p), c, True); os.truncate(p, 0); fait = 1
        for f in sorted(CALC):
            if not la(f) and pret(D["f12b4"], f): p = "%s/%04d.exr" % (D["f12b4"], f); c = cam_(f); E = read_exr(p); range_("%s/%04d" % (C, f), E, c, f in APPUI); os.truncate(p, 0); fait = 1
            if la(f) and f in reste: finit(f, relit("%s/%04d" % (C, f), cam_(f), False), cam_(f)); reste.discard(f); fait = 1
        for f in sorted(reste):
            if f in CALC: continue
            if f <= 25:
                if all(os.path.exists("%s/vide_%04d.jp2" % (C, q)) for q in VIDES) and (f < G0 or os.path.exists("%s/glisse_%04d.jp2" % (C, f)) or pret(D["f12b4_glisse"], f)): finit(f, glisse(f), cam_(f)); reste.discard(f); fait = 1
                continue
            a, b = voisines(f)
            if la(a) and la(b): ca, cb = cam_(a), cam_(b); E = milieu(relit("%s/%04d" % (C, a), ca), ca, relit("%s/%04d" % (C, b), cb), cb, cam_(f), min(.999, (f - a) / (b - a))); finit(f, E, cam_(f)); reste.discard(f); fait = 1; break
        if fait: der = time.time()
        elif refait is not None: print("RESTE", sorted(reste)); return
        else:
            if time.time() - der > 5400: print("ARRET, manquent", sorted(reste)); sys.exit(3)
            time.sleep(4)
    print("TERMINE", len(glob.glob(O + "/fini_*.png")), "images finies", flush=True)
if __name__ == "__main__": main()
