"""suivi.py <plan> <a-b> [--part k/n] [--garde] : finit chaque image d'un rendu final dès qu'elle est écrite dans final/<plan>/, range une copie légère (final/<plan>_c/%04d.npz : couleur, profondeur, normales, couleur propre) puis efface l'image brute.
Refaire la finition sans recalculer : suivi.py <plan> <a-b> --refait  (lit les copies légères, réécrit fini/<plan>/)."""
import sys, os, time, importlib.util, argparse
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np
from finish import read_exr, load_cam, frame_1080, save_png, cam_rays
ap = argparse.ArgumentParser(); ap.add_argument("plan"); ap.add_argument("images"); ap.add_argument("--part", default="0/1"); ap.add_argument("--garde", action="store_true"); ap.add_argument("--refait", action="store_true"); ap.add_argument("--dispo", action="store_true", help="avec --refait : refait les images sautées à partir des images calculées les plus proches, quel que soit le pas de chaque passe"); ap.add_argument("--attente", type=float, default=5400); ap.add_argument("--pas", type=int, default=1, help="une image calculée sur N : les autres sont refaites à partir de leurs voisines (milieu.py ; milieu_eau.py si le module de finition du plan contient EAU = {...})"); ap.add_argument("--sautees", action="store_true", help="avec --refait : seulement les images sautées"); A = ap.parse_args()
R = os.path.join(H, ".."); a, b = (int(x) for x in A.images.split("-")); k, n = (int(x) for x in A.part.split("/")); D = "%s/final/%s" % (R, A.plan); C = D + "_c"; O = "%s/fini/%s" % (R, A.plan); os.makedirs(C, exist_ok=True); os.makedirs(O, exist_ok=True)
sp = importlib.util.spec_from_file_location("fini_" + A.plan, "%s/plans/%s_fini.py" % (R, A.plan)); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
f2 = np.float16
def range_(p, E, cam):
    o = np.asarray(cam["matrix"], float)[:3, 3]; P = E["pos"]; fond = np.abs(P).sum(-1) < 1e-6; q = np.where(fond, 0, np.sqrt(((P - o) ** 2).sum(-1))).astype(np.float32); X = dict(rgb=E["rgb"].astype(f2), alpha=(np.clip(E["alpha"], 0, 1) * 255 + .5).astype(np.uint8), dist=q)
    if E.get("normal") is not None: X["normal"] = np.clip(np.round(E["normal"] * 127), -127, 127).astype(np.int8)
    if E.get("diffuse color") is not None: X["diffuse"] = (np.clip(E["diffuse color"], 0, 1) ** .5 * 255 + .5).astype(np.uint8)
    np.savez_compressed(p + ".tmp.npz", **X); os.replace(p + ".tmp.npz", p)
def relit(p, cam):
    Z = np.load(p); h, w = Z["dist"].shape; o = np.asarray(cam["matrix"], float)[:3, 3]; d = cam_rays(cam, h, w)[0]; d = d / np.linalg.norm(d, axis=-1, keepdims=True); q = Z["dist"][..., None]; P = np.where(q > 0, o + d * q, 0).astype(np.float32); E = dict(rgb=Z["rgb"].astype(np.float32), alpha=Z["alpha"].astype(np.float32) / 255, pos=P)
    if "normal" in Z: E["normal"] = Z["normal"].astype(np.float32) / 127
    if "diffuse" in Z: E["diffuse color"] = (Z["diffuse"].astype(np.float32) / 255) ** 2
    return M.au_relire(E, cam) if hasattr(M, "au_relire") else E                  # position corrigée par le plan (f07 : le blanc vu dans les trous suit la planche)
def finit(f, E, cam):
    t = time.time(); F = None
    if getattr(M, "BOUGE", False): from bouge import prepare; F = prepare(E, cam, D, f, **getattr(M, "BOUGE_OPT", {}))      # flou de bougé de la caméra dans les passages rapides
    im = M.fini(E, cam, f, D); im = F(im) if F else im; p = "%s/fini_%04d.png" % (O, f); save_png(p + ".tmp.png", frame_1080(im, f, getattr(M, "GRAIN", .013))); os.replace(p + ".tmp.png", p); print("FINI", A.plan, f, "%.1f s" % (time.time() - t), flush=True)
CLE = sorted(set(range(a, b + 1, A.pas)) | {b}); sauteuse = lambda f: f not in CLE
def saute(f, attendre=True):
    """image sautée : None si une de ses voisines n'est pas encore rangée"""
    from milieu_flou import milieu            # bords flous : voir tools/milieu_flou.py
    u, v = max(q for q in CLE if q < f), min(q for q in CLE if q > f); pu, pv = "%s/%04d.npz" % (C, u), "%s/%04d.npz" % (C, v)
    if not (os.path.exists(pu) and os.path.exists(pv)): return None
    cu, cv, ct = (load_cam(D + "/cams.json", q) for q in (u, v, f)); t = (f - u) / (v - u); Eu, Ev = relit(pu, cu), relit(pv, cv); eau = getattr(M, "EAU", None)
    if eau is None:
        E = milieu(Eu, cu, Ev, cv, ct, t)
        if hasattr(M, "recompose"): E = M.recompose(E, ((u, Eu, cu), (v, Ev, cv), ct), f, lambda q: (lambda c: (relit("%s/%04d.npz" % (C, q), c), c))(load_cam(D + "/cams.json", q)))      # lumière qui se déplace : f15
        return E, ct
    from milieu_eau import milieu_eau; return milieu_eau(Eu, cu, Ev, cv, ct, t, **eau), ct
F = [f for f in range(a, b + 1) if ((CLE.index(f) if f in CLE else len(CLE) + f // max(A.pas, 1)) % n) == k]
if A.refait:
    if A.dispo: CLE = [f for f in range(a, b + 1) if os.path.exists("%s/%04d.npz" % (C, f))]; F = [f for f in range(CLE[0], CLE[-1] + 1) if f % n == k]; print("calculées :", len(CLE), "| à refaire :", sum(sauteuse(f) for f in F), flush=True)
    for f in [q for q in F if sauteuse(q) or not A.sautees]:
        if sauteuse(f): E, cam = saute(f)
        else: cam = load_cam(D + "/cams.json", f); E = relit("%s/%04d.npz" % (C, f), cam)
        finit(f, E, cam)
    print("TERMINE"); sys.exit()
reste = [f for f in F if not ((sauteuse(f) or os.path.exists("%s/%04d.npz" % (C, f))) and os.path.exists("%s/fini_%04d.png" % (O, f)))]; der = time.time()
while reste:
    fait = 0
    for f in list(reste):
        if sauteuse(f):
            q = saute(f)
            if q is not None: finit(f, *q); reste.remove(f); fait = 1; der = time.time()
            continue
        p = "%s/%04d.exr" % (D, f)
        if not os.path.exists(p) or os.path.getsize(p) < 1000 or time.time() - os.path.getmtime(p) < 4: continue
        try: E = read_exr(p); cam = load_cam(D + "/cams.json", f)
        except Exception as e: print("pas encore lisible", f, e, flush=True); continue
        finit(f, E, cam); range_("%s/%04d.npz" % (C, f), E, cam)
        if not A.garde: os.truncate(p, 0)                                      # fichier vide : rendu.sh et b3d.py voient l'image comme faite
        reste.remove(f); fait = 1; der = time.time()
    if not fait:
        if time.time() - der > A.attente: print("ARRET : plus rien n'arrive, manquent", reste[:20], flush=True); sys.exit(3)
        time.sleep(4)
print("TERMINE", flush=True)
