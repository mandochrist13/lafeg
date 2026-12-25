"""essais d'étalonnage du plan 1 (EX, KC, LK, SAT, CHAUD, BR en variables d'environnement)"""
from finish import *
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import p1_commun as K, reproj as RP
e=lambda k,d: float(os.environ.get(k,d))
SUN1 = K.SUN; GRAIN = .009
CIEL = os.path.join(HERE, "../lib/hdri/drackenstein_quarry_puresky/drackenstein_quarry_puresky_8k.hdr")
def fond(E, cam, f, d):
    h, w = E["rgb"].shape[:2]; a = np.clip(E["alpha"], 0, 1)[..., None]
    S = RP.sky(cam, h, w, CIEL, -133, .42) * np.array([.66, .66, .70], np.float32)
    # filtre dégradé : le haut du ciel est retenu davantage que l'horizon ; contraste des nuages renforcé dans l'espace log
    k = e("KC",1.0); y = S@np.array([.2126,.7152,.0722],np.float32); m = np.exp(np.mean(np.log(y+1e-4))); S = S*((y/m)**(e("CN",0.0)))[...,None]*k
    return E["rgb"] + (1-a) * S
def fini(E, cam, f, d):
    s = read_exr(d+"/soleil.exr"); m = json.load(open(d+"/soleil.json")); sun = {"depth": s["depth"], "matrix": np.array(m["matrix"], np.float32), "bias": 1.0}
    E = {**E, "rgb": fond(E, cam, f, d), "pos": RP.clean_pos(E, cam)[0]}
    hit = E["alpha"] > .5; br=e("BR",1.0)
    F = dict(density=.021, z0=27, falloff=11, floor=24, color=tuple(br*x for x in (.135, .155, .20)), sun_color=(.95, .54, .28), sun_dir=SUN1, g=.62, steps=64, far=3600, noise=dict(scale=170, amount=.85, flat=3.2, wind=(.10, .03, 0)), edge=(K.N, K.level(f), 9.0))
    r = fog(E["rgb"], E["pos"], hit, cam, F, sun, f, 2)
    G = dict(density=.00030, z0=60, falloff=140, floor=60, color=tuple(br*x for x in (.20, .21, .26)), sun_color=(.40, .23, .12), sun_dir=SUN1, g=.72, steps=14, far=4200, edge=(K.N, K.level(f), 14.0))
    r = fog(r, E["pos"], hit, cam, G, None, f, 2)
    b = d+"/oiseaux/%04d.exr" % f
    if os.path.exists(b):
        b = read_exr(b); a = np.clip(b["alpha"], 0, 1)[..., None]; r = r*(1-a) + b["rgb"]*.88 + a*.12*np.array([.30, .30, .34], np.float32)
    r = bloom(r, .08); r = aberration(vignette(r, .24), .5)
    # couleur : la lumière directe un peu plus chaude, les ombres un peu plus bleues
    y = r@np.array([.2126,.7152,.0722],np.float32); c=e("CHAUD",0.0)
    t = np.clip((np.log2(y+1e-4)-np.log2(.18))/3+.5,0,1)[...,None]
    r = r*((1-t)*np.array([1-.10*c,1.0,1+.14*c],np.float32)+t*np.array([1+.10*c,1.0,1-.14*c],np.float32))
    im = to_display(r, os.environ.get("LK","AgX - Medium High Contrast"), exposure=e("EX",1.0)+e("EO",.45)*float(np.clip((92-f)/60, 0, 1)))
    g = im@np.array([.2126,.7152,.0722],np.float32); s=e("SAT",1.0)
    return (g[...,None]+(im-g[...,None])*s).clip(0,1)
