"""Finition du plan n8 : halos, optique, AgX ; les dernières images se fondent dans la première du plan 4."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, "..", "tools")]
from finish import *
import n8_commun as C
GRAIN = .009; f4 = np.float32; _c = {}
EXPO = {"a": -0.95, "b": -0.95, "c": 0.0}                                  # exposition de chaque vue (diaphragmes)
_X, _Y = np.array([0, .05, .27, .50, .68, .85, 1.0]), np.array([0, .030, .235, .56, .83, .945, 1.0])      # vues A et B : courbe en S, le bois clair et le laiton prennent la lumière
def _table():
    """courbe douce et toujours croissante (Hermite, pentes de Fritsch-Carlson) échantillonnée sur 4096 valeurs."""
    h = np.diff(_X); d = np.diff(_Y)/h; m = np.r_[d[0], [(h[i]+h[i+1])*3/((2*h[i+1]+h[i])/d[i]+(h[i+1]+2*h[i])/d[i+1]) for i in range(len(d)-1)], d[-1]*.8]; x = np.linspace(0, 1, 4096); i = np.clip(np.searchsorted(_X, x, "right")-1, 0, len(d)-1); t = (x-_X[i])/h[i]
    return ((1+2*t)*(1-t)**2*_Y[i]+t*(1-t)**2*h[i]*m[i]+t*t*(3-2*t)*_Y[i+1]+t*t*(t-1)*h[i]*m[i+1]).astype(np.float32)
TABLE = _table(); _c1 = lambda v: np.interp(v, np.linspace(0, 1, 4096), TABLE).astype(np.float32)
def courbe(im):
    """la courbe, pour moitié sur chaque couleur et pour moitié sur la seule clarté : le contraste monte sans que le bois vire à l'orange."""
    y = np.maximum(im@np.float32([.2126, .7152, .0722]), 1e-4)[..., None]; return (.5*_c1(im)+.5*np.minimum(im*_c1(y)/y, 1)).clip(0, 1)
def fini(E, cam, f, d):
    rgb = E["rgb"]; h, w = rgb.shape[:2]; v = C.vue(f); x = C.fondu(f)
    rgb = bloom(rgb, .05, clip=6.0); rgb = vignette(rgb, .30); rgb = aberration(rgb, .5*w/1600); im = to_display(rgb, exposure=EXPO[v])
    if v != "c": return courbe(im**1.13)
    if f <= 96: return im
    B, m = ville(x, f, h, w); return im*(1-m)+B*m
def pirogue(f):
    """place de la pirogue de la maquette à l'image (part de la largeur, de la hauteur)."""
    c = C.camera(f); p, q = np.array(c["p"]), np.array(c["q"]); z = (q-p)/np.linalg.norm(q-p); a = np.cross(z, [0, 0, 1]); a /= np.linalg.norm(a); d = np.array([*C.PIROGUE[0], .9])*C.K-p; k = c["foc"]/36/(d@z); return .5+k*(d@a), .5-k*(d@np.cross(a, z))*1600/670
def ville(x, f, h, w):
    """image du plan 4 et sa part en chaque point. La pirogue change la première (finie à l'image 101) ; celle du plan 4 naît à la place de l'autre puis rejoint la sienne : on n'en voit jamais deux."""
    yy, xx = np.mgrid[0:h, 0:w].astype(f4); px, py = pirogue(f); s = 1-C.pas(f, 98, 105); dx, dy = (px-PIR4[0])*s, (py-PIR4[1])*s; cx, cy = PIR4[0]+dx, PIR4[1]+dy
    z = np.clip((1.0-np.hypot((xx/w-cx)/.15, (yy/h-cy)/.21))/.72, 0, 1); z = z*z*(3-2*z); B = cv2.remap(p4(h, w), f4(xx-dx*w*z), f4(yy-dy*h*z), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return B, f4(x+(max(x, C.pas(f, 96, 101))-x)*z)[..., None]
PIR4 = (.703, .768)                                                        # la pirogue du plan 4 à sa première image
def masque(P, f):
    """pour tools/suite.py (débruitage entre images voisines) : ce qui bouge ou change de lumière ne se mélange pas."""
    m = np.zeros(P.shape[:2], f4); v = C.vue(f)
    if v == "a": return m+f4(.12*C.pas(f, *C.CAM["a"]["bascule"]))
    if v == "c": return m+f4(.30*C.lueur(f)+.004*max(0, f-88))
    x, y = P[..., 0]-C.SITE["b"][0], P[..., 1]-C.SITE["b"][1]; return np.where((np.hypot(x, y) < .055) | (P[..., 2] > .0125), f4(f if f < 68 else 68), m+f4(.12*C.pas(f, *C.CAM["b"]["bascule"])))      # la pince, la travée et leurs ombres
def p4(h, w):
    """première image du plan suivant, telle qu'elle est montée dans le film."""
    if "p4" not in _c: _c["p4"] = cv2.imread(os.path.join(ICI, "..", "fini", "p4", "fini_0001.png"))[138:942, :, ::-1].astype(f4)/255
    return cv2.resize(_c["p4"], (w, h), interpolation=cv2.INTER_AREA)
