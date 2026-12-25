"""Finition du plan n10 : ciel photographié, mer de brume éclairée par le soleil, air bleuté, drapeau posé par-dessus (passe séparée, couleurs tenues), flou de mouvement, halo, étalonnage du matin."""
from finish import *
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import n10_commun as K, reproj as RP
e_ = lambda k, d: float(os.environ.get(k, d))
GRAIN = e_("GRAIN10", .009); LUM = np.array([.2126, .7152, .0722], np.float32); SUN = np.array(K.SUN, np.float32)
_c8 = os.path.join(HERE, "../lib/n10/ciel8k/%s_8k.hdr" % K.CIEL); CIEL = _c8 if os.path.exists(_c8) else os.path.join(HERE, "../lib/hdri/%s/%s_4k.hdr" % (K.CIEL, K.CIEL))
def fond(E, cam, f, d):
    h, w = E["rgb"].shape[:2]; a = np.clip(E["alpha"], 0, 1)[..., None]; return E["rgb"]+(1-a)*RP.sky(cam, h, w, CIEL, K.ROT_VUE, K.F_VUE)*np.array(K.TEINTE_VUE, np.float32)
# ---- mer de brume : une nappe à relief doux, posée dans les vallées ; on n'y entre que peu à peu, les cimes en sortent
def _vn(x, y, g):
    xi, yi = np.floor(x), np.floor(y); u, v = x-xi, y-yi; u, v = u*u*u*(u*(6*u-15)+10), v*v*v*(v*(6*v-15)+10); i, j = xi.astype(np.int32) & 255, yi.astype(np.int32) & 255; i1, j1 = (i+1) & 255, (j+1) & 255; T = _tab[g]
    return (T[j, i]*(1-u)+T[j, i1]*u)*(1-v)+(T[j1, i]*(1-u)+T[j1, i1]*u)*v
_tab = np.random.default_rng(12).random((8, 256, 256)).astype(np.float32)
def nappe(x, y, f, n=5):
    """hauteur du dessus de la brume (m)"""
    x, y = x+.10*f, y+.05*f; r = .5*(_vn(x/520, y/520, 0)-.5); a, e = .5, 190.0
    for k in range(1, n): b = _vn(x/e+k*3.1, y/e*1.15+k*7.7, k); r = r+a*(1-np.abs(2*b-1)-.5)*(1 if k < 3 else .8); a *= .48; e *= .46
    return Z_NAPPE+A_NAPPE*r
Z_NAPPE, A_NAPPE = e_("ZN", 47), e_("AN", 26)
def mer(rgb, pos, hit, cam, f):
    h, w = rgb.shape[:2]; d, o = cam_rays(cam, h, w); T = np.where(hit, np.linalg.norm(pos-o, axis=-1), 9000).astype(np.float32); dz = d[..., 2]; m = (dz < -.004) & (T > 150)
    if not m.any(): return rgb
    D, t1 = d[m], T[m]; t = np.minimum((Z_NAPPE-o[2])/D[:, 2], 9000).astype(np.float32)
    for _ in range(5): t = t+.7*(np.clip((nappe(o[0]+D[:, 0]*t, o[1]+D[:, 1]*t, f, 4)-o[2])/D[:, 2], 60, 9000)-t)
    x, y = o[0]+D[:, 0]*t, o[1]+D[:, 1]*t; e = np.clip(t*.004, 2.5, 30); z0 = nappe(x, y, f); hx, hy = (nappe(x+e, y, f)-z0)/e, (nappe(x, y+e, f)-z0)/e; n = np.stack([-hx, -hy, np.ones_like(hx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    s = SUN/np.linalg.norm(SUN); dif = np.clip((n@s+.18)/1.18, 0, 1.2); ta = s[2]/np.hypot(s[0], s[1]); u = s[:2]/np.hypot(s[0], s[1]); omb = 1.0
    for q, g in ((28, 9.), (75, 20.)): omb = omb*(1-.62*np.clip((nappe(x+u[0]*q, y+u[1]*q, f, 4)-z0-q*ta)/g+.35, 0, 1))       # une bosse voisine cache le soleil
    c = D@s; av = .75+.9*np.clip(c, 0, 1)**3; L = (dif*omb*av)[:, None]*np.array(K.C_SOLEIL, np.float32)*np.array([1, 1.06, 1.16], np.float32)*e_("LN", 1.15)+np.array([.150, .195, .262], np.float32)*e_("CN", 1.0)*(.75+.25*n[:, 2:])
    b = t1-t; b = .5*(b+np.sqrt(b*b+(30+.02*t)**2))-.0; a = 1-np.exp(-np.maximum(b-8, 0)*e_("DN", .020)); a = (a*np.clip((t-150)/250, 0, 1))[:, None]; out = rgb.copy(); out[m] = rgb[m]*(1-a)+L.astype(np.float32)*a; return out, (m, t, a[:, 0])
def tenu(x):
    """rendu des couleurs du drapeau : épaule douce par couche, la teinte reste (AgX pâlit le jaune et le vert)"""
    x = np.maximum(x, 0)*2.0**e_("EXPOD", K.EXPO_D); y = np.where(x < .5, x, .5+.5*(1-np.exp(-(x-.5)/.5))); return np.where(y < .0031308, 12.92*y, 1.055*np.maximum(y, 1e-6)**(1/2.4)-.055).astype(np.float32)
_sol = {}
def fini(E, cam, f, d):
    if d not in _sol: _sol[d] = None
    if _sol[d] is None and os.path.exists(d+"/soleil.json"): s = read_exr(d+"/soleil.exr"); m = json.load(open(d+"/soleil.json")); _sol[d] = {"depth": s["depth"], "matrix": np.array(m["matrix"], np.float32), "bias": 1.0}
    if "suite" not in E: E = {**E, "rgb": fond(E, cam, f, d), "pos": RP.clean_pos(E, cam)[0]}
    hit = E["alpha"] > .5; sc = np.array(K.C_SOLEIL, np.float32); r = E["rgb"]; pos = E["pos"]
    q = mer(r, pos, hit, cam, f)
    if isinstance(q, tuple):                                              # l'air bleuté s'arrête à la surface de la brume là où elle est opaque
        r, (m, t, a) = q; dd, o = cam_rays(cam, *r.shape[:2]); pos = pos.copy(); T = np.linalg.norm(pos[m]-o, axis=-1); pos[m] = o+dd[m]*(T*(1-a)+np.minimum(t, T)*a)[:, None]; hit = hit.copy(); hit[m] |= a > .5
    G = dict(density=e_("DG", .00034), z0=60, falloff=190, floor=60, color=(.17, .25, .40), sun_color=tuple(sc*.42), sun_dir=K.SUN, g=.70, steps=14, far=6500); r = fog(r, pos, hit, cam, G, None, f, 2)
    if "cams" in E: r = RP.motion_blur(r, E["pos"], *E["cams"])
    b = d+"/drapeau/%04d.exr" % f; a = None
    if os.path.exists(b): b = read_exr(b); a = np.clip(b["alpha"], 0, 1)[..., None]; r = r*(1-a)+b["rgb"]
    r = bloom(r, .06); r = aberration(vignette(r, .20), .4)
    im = to_display(r, "AgX - Medium High Contrast", exposure=e_("EXPO", K.EXPO)); g = (im@LUM)[..., None]; im = (g+(im-g)*1.12).clip(0, 1)
    if a is not None: im = im*(1-a)+tenu(r)*a
    return im
