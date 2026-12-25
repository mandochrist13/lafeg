"""Finition du plan n8 : halos, optique, AgX ; les dernières images se fondent dans la première du plan 4."""
import json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, "..", "tools")]
from finish import *
import n8_commun as C
GRAIN, GRAIN_P4 = .009, .0079; f4 = np.float32; _c = {}
EXPO = {"a": -0.95, "b": -0.95, "c": 0.0}                                  # exposition de chaque vue (diaphragmes)
JOUR = {"a": .50, "b": .50, "c": .50}                                       # plan éclairci entre n7 et p4 (diaphragmes) ; vue C : le gain s'en va pendant la descente, la jonction avec le plan 4 ne change pas
APPOINT = {"a": .15, "b": .25, "c": .35}                                   # en plus, sur la plaque seule (et les cocotiers du front de mer en vue C)
_X, _Y = np.array([0, .05, .27, .50, .68, .85, 1.0]), np.array([0, .030, .235, .56, .83, .945, 1.0])      # vues A et B : courbe en S, le bois clair et le laiton prennent la lumière
_YA = np.array([0, .046, .232, .548, .83, .945, 1.0])                      # vue A : pied relevé, les blocs du premier plan et les coins se lisent
def _table(_Y):
    """courbe douce et toujours croissante (Hermite, pentes de Fritsch-Carlson) échantillonnée sur 4096 valeurs."""
    h = np.diff(_X); d = np.diff(_Y)/h; m = np.r_[d[0], [(h[i]+h[i+1])*3/((2*h[i+1]+h[i])/d[i]+(h[i+1]+2*h[i])/d[i+1]) for i in range(len(d)-1)], d[-1]*.8]; x = np.linspace(0, 1, 4096); i = np.clip(np.searchsorted(_X, x, "right")-1, 0, len(d)-1); t = (x-_X[i])/h[i]
    return ((1+2*t)*(1-t)**2*_Y[i]+t*(1-t)**2*h[i]*m[i]+t*t*(3-2*t)*_Y[i+1]+t*t*(t-1)*h[i]*m[i+1]).astype(np.float32)
TABLE, TABLE_A = _table(_Y), _table(_YA)
def courbe(im, T=TABLE):
    """la courbe, pour moitié sur chaque couleur et pour moitié sur la seule clarté : le contraste monte sans que le bois vire à l'orange."""
    _c1 = lambda v: np.interp(v, np.linspace(0, 1, 4096), T).astype(np.float32); y = np.maximum(im@np.float32([.2126, .7152, .0722]), 1e-4)[..., None]; return (.5*_c1(im)+.5*np.minimum(im*_c1(y)/y, 1)).clip(0, 1)
def fini(E, cam, f, d):
    global GRAIN; GRAIN = .009+(GRAIN_P4-.009)*float(C.pas(f, 97, C.LAST))    # le grain rejoint celui du plan 4 avant la coupe
    rgb = E["rgb"]; h, w = rgb.shape[:2]; v = C.vue(f); x = C.fondu(f)
    rgb = bloom(rgb, .05, clip=6.0); rgb = vignette(rgb, .18 if v == "a" else .30); rgb = aberration(rgb, .5*w/1600); j = 1-C.pas(f, 90, 104) if v == "c" else 1.0
    rgb = rgb*(2**(j*(JOUR[v]+APPOINT[v]*appoint(E, d, v, f, h, w))))[..., None]; im = pied(to_display(rgb, exposure=EXPO[v]), j)
    if v == "a": im = courbe(im**1.13, TABLE_A); y = im@f4([.2126, .7152, .0722]); o = (np.clip(1-y/.34, 0, 1)**1.5)[..., None]; return (im*(1+o*f4([-.09, .005, .16]))).clip(0, 1)      # ombres un peu plus froides, clartés inchangées
    if v == "b": return courbe(im**1.13)
    if f <= 96: return im
    B, m = ville(x, f, h, w); return im*(1-m)+B*m
def pied(im, j):
    """rend aux noirs ce que l'éclaircissement leur a ôté : sous 0,14 de clarté, l'image redescend ; et aux couleurs la chaleur qu'elles perdent en montant dans AgX (+10 %)."""
    y = np.maximum(im@f4([.2126, .7152, .0722]), 1e-4)[..., None]; return ((y+(im-y)*(1+.10*j))*(1-.42*j*np.clip(1-y/.14, 0, 1)**1.5)).clip(0, 1)
def appoint(E, d, v, f, h, w):
    """où va la lumière d'appoint (bords fondus) : la plaque gravée, et en vue C les cocotiers de la maquette de détail."""
    q = C.PLAQUES[v]; a, i = np.radians(q["cap"]), np.radians(q["inc"]); dr, av = np.array([np.cos(a), -np.sin(a), 0]), np.array([np.sin(a), np.cos(a), 0]); o = np.array([*q["c"], .0015+(0 if v == "c" else .0006)]); g = q["l"]/2*np.cos(i); m = np.zeros((h, w), f4)
    P = [projette(f, (o+dr*sx*q["L"]/2+av*sy*g+np.array([0, 0, q["l"]*np.sin(i)*(sy > 0)]))/C.K) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if all(p is not None for p in P): cv2.fillConvexPoly(m, np.int32(np.array(P)*(w, h)*16), 1.0, cv2.LINE_AA, 4)
    m = cv2.GaussianBlur(m, (0, 0), 7*w/1600)
    if v == "c" and "pos" in E:
        X = E["pos"]; p = "%s/%04d.exr" % (d, f)
        if E.get("suite") and os.path.exists(p): X = read_exr(p)["pos"]      # tools/suite.py prête au ciel la position du feuillage voisin : on reprend celles du calcul, nulles dans le ciel
        b = np.radians(C.DETAIL["cap"]); dx, dy = X[..., 0]-C.SITE["c"][0]-C.DETAIL["c"][0], X[..., 1]-C.SITE["c"][1]-C.DETAIL["c"][1]; u, t = dx*np.cos(b)-dy*np.sin(b), dx*np.sin(b)+dy*np.cos(b)      # le long du rivage, vers la terre
        k = ((u > -.26) & (u < .015) & (t > -.01) & (t < .11))*np.clip((X[..., 2]-.031)/.006, 0, 1).astype(f4); m = np.maximum(m, 1.9*cv2.GaussianBlur(k, (0, 0), 3*w/1600))      # métal en contre-jour : presque deux fois plus que la plaque
    return m
def pirogue(f):
    """place de la pirogue de la maquette à l'image (part de la largeur, de la hauteur)."""
    return projette(f, (*C.PIROGUE[0], .9))
def projette(f, P):
    """place à l'image d'un point de la maquette C (mètres réels)."""
    c = C.camera(f); p, q = np.array(c["p"]), np.array(c["q"]); z = (q-p)/np.linalg.norm(q-p); a = np.cross(z, [0, 0, 1]); a /= np.linalg.norm(a); d = np.array(P)*C.K-p
    if d@z < .004: return None
    k = c["foc"]/36/(d@z); return .5+k*(d@a), .5-k*(d@np.cross(a, z))*1600/670
def ville(x, f, h, w):
    """image du plan 4 et sa part en chaque point. La pirogue change la première (finie à l'image 101) ; celle du plan 4 naît à la place de l'autre puis rejoint la sienne : on n'en voit jamais deux."""
    yy, xx = np.mgrid[0:h, 0:w].astype(f4); px, py = pirogue(f); s = 1-C.pas(f, 98, 105); dx, dy = (px-PIR4[0])*s, (py-PIR4[1])*s; cx, cy = PIR4[0]+dx, PIR4[1]+dy
    z = np.clip((1.0-np.hypot((xx/w-cx)/.15, (yy/h-cy)/.21))/.72, 0, 1); z = z*z*(3-2*z); X, Y = dx*w*z, dy*h*z; m = x+(max(x, C.pas(f, 96, 101))-x)*z
    # les deux immeubles à grue : ceux du plan 4, posés à la place de ceux de la maquette, les remplacent en trois images (99 à 102) ; leurs ossatures ne se superposent plus
    k = 1-C.pas(f, 101, 106.5)
    for t, (bx, by) in zip(_tours(), TOURS4):
        a = projette(f, t); tx, ty = (a[0]-bx)*k, (a[1]-by)*k; u = np.clip((1.0-np.hypot((xx/w-bx-tx)/.115, (yy/h-by-ty+.012)/.175))/.50, 0, 1); u = u*u*(3-2*u); X = X*(1-u)+tx*w*u; Y = Y*(1-u)+ty*h*u; m = m+(max(x, C.pas(f, 98.5, 101.5)*C.fondu(C.LAST))-m)*u      # à la dernière image : exactement le fondu d'ensemble
    return cv2.remap(p4(h, w), f4(xx-X), f4(yy-Y), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), f4(m)[..., None]
def _tours():
    """haut des deux immeubles en chantier qui se découpent sur le ciel (mètres réels)."""
    if "t" not in _c: _c["t"] = [(c["c"][0], c["c"][1], c["z"]+c["nv"]*3.3) for c in json.load(open(os.path.join(ICI, "..", "lib", "n8_donnees", "c_plus.json")))["chantiers"]][:2]
    return _c["t"]
TOURS4 = ((.110, .470), (.293, .458))                                     # le haut des deux immeubles en chantier dans la première image du plan 4
PIR4 = (.703, .768)                                                        # la pirogue du plan 4 à sa première image
def masque(P, f):
    """pour tools/suite.py (débruitage entre images voisines) : ce qui bouge ou change de lumière ne se mélange pas."""
    m = np.zeros(P.shape[:2], f4); v = C.vue(f)
    if v == "a": return m+f4(.12*C.pas(f, *C.CAM["a"]["bascule"]))
    if v == "c": return m+f4(.30*C.lueur(f)+.004*max(0, f-88))
    x, y = P[..., 0]-C.SITE["b"][0], P[..., 1]-C.SITE["b"][1]; return np.where((np.hypot(x, y) < .055) | (P[..., 2] > .0125), f4(f if f < 68 else 68), m+f4(.12*C.pas(f, *C.CAM["b"]["bascule"])))      # la pince, la travée et leurs ombres
def p4(h, w):
    """première image du plan suivant, telle qu'elle est montée dans le film."""
    if "p4" not in _c:                                                      # sans son grain (P4_GRAIN=0, voir plans/n8.md), sinon il s'ajouterait à celui de ce plan
        i = [cv2.imread(os.path.join(ICI, "..", "fini", d, "fini_0001.png"), cv2.IMREAD_UNCHANGED) for d in ("p4_sg", "p4")]; i = next(x for x in i if x is not None); _c["p4"] = i[138:942, :, 2::-1].astype(f4)/(65535 if i.dtype == np.uint16 else 255)
    return cv2.resize(_c["p4"], (w, h), interpolation=cv2.INTER_AREA)
