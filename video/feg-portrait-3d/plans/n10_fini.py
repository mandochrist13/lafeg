"""Finition du plan n10 : ciel photographié, mer de brume et air bleuté, drapeau posé par-dessus (passe séparée), flou de mouvement, halo, étalonnage du matin."""
from finish import *
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import n10_commun as K, reproj as RP
e_ = lambda k, d: float(os.environ.get(k, d))
GRAIN = e_("GRAIN10", .009); LUM = np.array([.2126, .7152, .0722], np.float32)
CIEL = os.path.join(HERE, "../lib/hdri/%s/%s_%%s.hdr" % (K.CIEL, K.CIEL)); CIEL = CIEL % ("8k" if os.path.exists(CIEL % "8k") else "4k")
def fond(E, cam, f, d):
    h, w = E["rgb"].shape[:2]; a = np.clip(E["alpha"], 0, 1)[..., None]; return E["rgb"]+(1-a)*RP.sky(cam, h, w, CIEL, e_("ROT_VUE", K.ROT_VUE), K.F_VUE)*np.array(K.TEINTE_VUE, np.float32)
_sol = {}
def fini(E, cam, f, d):
    if d not in _sol: _sol[d] = None
    if _sol[d] is None and os.path.exists(d+"/soleil.json"):
        s = read_exr(d+"/soleil.exr"); m = json.load(open(d+"/soleil.json")); _sol[d] = {"depth": s["depth"], "matrix": np.array(m["matrix"], np.float32), "bias": 1.0}
    if "suite" not in E: E = {**E, "rgb": fond(E, cam, f, d), "pos": RP.clean_pos(E, cam)[0]}
    hit = E["alpha"] > .5; sc = np.array(K.C_SOLEIL, np.float32)
    F = dict(density=.016, z0=30, falloff=12, floor=26, color=(.20, .25, .33), sun_color=tuple(sc*.95), sun_dir=K.SUN, g=.55, steps=72, far=6500, noise=dict(scale=230, amount=.85, flat=3.0, wind=(.12, .04, 0)))
    r = fog(E["rgb"], E["pos"], hit, cam, F, _sol[d], f, 2)
    G = dict(density=.00022, z0=60, falloff=170, floor=60, color=(.18, .25, .38), sun_color=tuple(sc*.45), sun_dir=K.SUN, g=.70, steps=14, far=6500); r = fog(r, E["pos"], hit, cam, G, None, f, 2)
    if "cams" in E: r = RP.motion_blur(r, E["pos"], *E["cams"])
    b = d+"/drapeau/%04d.exr" % f
    if os.path.exists(b): b = read_exr(b); a = np.clip(b["alpha"], 0, 1)[..., None]; r = r*(1-a)+b["rgb"]
    r = bloom(r, .06); r = aberration(vignette(r, .20), .5)
    im = to_display(r, "AgX - Medium High Contrast", exposure=e_("EXPO", K.EXPO)); g = (im@LUM)[..., None]; return (g+(im-g)*1.10).clip(0, 1)
