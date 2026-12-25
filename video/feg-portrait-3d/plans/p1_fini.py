"""Finition du plan 1 : ciel recalculé sans bruit et retenu comme avec un filtre dégradé, mer de brume éclairée par le premier rayon,
air sec, oiseaux, flou de mouvement, halo, étalonnage (aube bleue, pierre dorée). Réglages comparés sur les images 1 et 120."""
from finish import *
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import p1_commun as K, reproj as RP
def masque(P, f):
    """part du disque solaire visible depuis P à l'image f (0 : ombre du cache, 1 : plein soleil) ; pénombre du cache de p1.py : 620 m x 0,55°"""
    x = np.clip((np.asarray(P, np.float32) @ np.asarray(K.N, np.float32) - K.level(f)) / (620*np.radians(.55)/2), -1, 1); return .5+(x*np.sqrt(1-x*x)+np.arcsin(x))/np.pi


SUN1 = K.SUN; GRAIN = float(os.environ.get("GRAIN1", .009)); LUM = np.array([.2126, .7152, .0722], np.float32); CIEL_MOYEN = .690
CIEL = os.path.join(HERE, "../lib/hdri/drackenstein_quarry_puresky/drackenstein_quarry_puresky_%s.hdr")
CIEL = CIEL % ("8k" if os.path.exists(CIEL % "8k") else "4k")
def fond(E, cam, f, d):
    """image de Cycles (fond transparent) posée sur le ciel photographié, un peu retenu comme avec un filtre dégradé."""
    h, w = E["rgb"].shape[:2]; a = np.clip(E["alpha"], 0, 1)[..., None]
    S = RP.sky(cam, h, w, CIEL, -133, .42) * np.array([.66, .66, .70], np.float32)
    return E["rgb"] + (1-a) * S * (.36*((S@LUM)/CIEL_MOYEN)**.35)[..., None]                      # nuages plus contrastés, valeur de référence fixe (pas de battement)
_cam120 = {}
def cam120(dossier):
    """position de la caméra à la dernière image du plan"""
    if dossier not in _cam120: _cam120[dossier] = np.array(json.load(open(dossier+"/cams.json"))["120"]["matrix"], np.float32)[:3, 3]
    return _cam120[dossier]
def sous_bois(r, E, cam, f, dossier):
    """le premier rayon s'arrête à mi-hauteur des arbres proches : cimes dorées, troncs et sous-bois encore dans l'ombre bleue (sans cela, feuillage vert et troncs clairs font maquette).
    L'ombre est fixe dans le décor (distance prise depuis la dernière caméra) et n'apparaît que là où le soleil vient d'arriver : le pied des murs ne s'allume pas pour s'éteindre ensuite."""
    P = E["pos"]; o = np.asarray(cam["matrix"], np.float32)[:3, 3]; d = np.linalg.norm(P-o, axis=-1); d120 = np.linalg.norm(P-cam120(dossier), axis=-1); q = P @ np.asarray(K.N, np.float32)
    u = np.clip((SB_NIV+SB_PEN-q)/(2*SB_PEN), 0, 1); u = u*u*(3-2*u); u *= np.clip((360-d120)/60, 0, 1)*np.clip(E["alpha"], 0, 1)*masque(P, f)
    k = np.clip((f-76)/18, 0, 1); k = k*k*(3-2*k)*SB_K; y = np.maximum(r@LUM, 0); lit = (y/(y+.010))[..., None]; m = cv2.GaussianBlur(u.astype(np.float32), (0, 0), 1.2*r.shape[1]/1600)[..., None]*SB_K
    v = np.clip((r[..., 1]-.94*r[..., 0])/np.maximum(r[..., 1], 1e-4)/.16, 0, 1)[..., None]*np.clip((400-d)/60, 0, 1)[..., None]*k; g = y[..., None]*np.array([1.03, 1.0, .74], np.float32); r = r+(g-r)*v*SB_SAT          # verts moins crus
    return r*(1-m*lit*(1-SB_OMB*np.array([.80, .95, 1.22], np.float32)))
SB_NIV, SB_PEN, SB_OMB, SB_SAT, SB_K = (float(os.environ.get(n, v)) for n, v in (("SB_NIV", 66), ("SB_PEN", 9), ("SB_OMB", .22), ("SB_SAT", .40), ("SB_K", 1)))
def fini(E, cam, f, d):
    s = read_exr(d+"/soleil.exr"); m = json.load(open(d+"/soleil.json")); sun = {"depth": s["depth"], "matrix": np.array(m["matrix"], np.float32), "bias": 1.0}
    if "suite" not in E: E = {**E, "rgb": fond(E, cam, f, d), "pos": RP.clean_pos(E, cam)[0]}
    E = {**E, "rgb": sous_bois(E["rgb"], E, cam, f, d)}; hit = E["alpha"] > .5
    F = dict(density=.021, z0=27, falloff=11, floor=24, color=(.0945, .1085, .14), sun_color=(.95, .54, .28), sun_dir=SUN1, g=.62, steps=64, far=3600, noise=dict(scale=170, amount=.85, flat=3.2, wind=(.10, .03, 0)), edge=(K.N, K.level(f), 9.0))
    r = fog(E["rgb"], E["pos"], hit, cam, F, sun, f, 2)
    G = dict(density=.00030, z0=60, falloff=140, floor=60, color=(.14, .147, .182), sun_color=(.40, .23, .12), sun_dir=SUN1, g=.72, steps=14, far=4200, edge=(K.N, K.level(f), 14.0))   # brume sèche de l'air
    r = fog(r, E["pos"], hit, cam, G, None, f, 2)
    if "cams" in E: r = RP.motion_blur(r, E["pos"], *E["cams"])
    b = d+"/oiseaux/%04d.exr" % f
    if os.path.exists(b):
        b = read_exr(b); a = np.clip(b["alpha"], 0, 1)[..., None]; r = r*(1-a) + b["rgb"]*.88 + a*.12*np.array([.30, .30, .34], np.float32)
    r = bloom(r, .08); r = aberration(vignette(r, .24), .5)
    t = np.clip((np.log2(r@LUM+1e-4)-np.log2(.18))/3+.5, 0, 1)[..., None]                          # ombres un peu plus bleues, lumières un peu plus chaudes
    r = r*((1-t)*np.array([.90, 1., 1.14], np.float32)+t*np.array([1.10, 1., .86], np.float32))
    im = to_display(r, "AgX - High Contrast", exposure=.70+.10*float(np.clip((92-f)/60, 0, 1))); g = (im@LUM)[..., None]
    return (g+(im-g)*1.12).clip(0, 1)
