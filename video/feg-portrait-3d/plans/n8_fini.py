"""Finition du plan n8 : halos, optique, AgX ; les dernières images se fondent dans la première du plan 4."""
import json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, "..", "tools")]
from finish import *
import n8_commun as C, reproj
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
    rgb = E["rgb"]; h, w = rgb.shape[:2]; v = C.vue(f); x = C.fondu(f); rgb = reflets(rgb, f, d) if v != "a" else rgb; rgb = fanal(rgb, f) if v == "c" and f <= 101 else rivets(rgb, f, d) if v == "b" else rgb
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
def seul(T, d):
    """pour tools/suite.py : part de l'image calculée gardée telle quelle, sans la moyenne avec ses voisines. Vue C : le ciel et le pourtour des ruptures de profondeur ; la passe Position n'y dit plus rien de juste
    (feuillage et troncs flous devant le ciel), et le recalage découpait le ciel en facettes et piquetait les palmes. Partout ailleurs, la moyenne reste : sans elle, rochers et plaque grouillent."""
    f = T["f"]
    if C.vue(f) != "c": return None
    X = read_exr("%s/%04d.exr" % (d, f))["pos"]; vide = np.abs(X).sum(-1) < 1e-4; z = np.linalg.norm(X-np.asarray(T["cam"]["matrix"], f4)[:3, 3], axis=-1); l = np.where(vide, f4(np.log(50.)), np.log(np.maximum(z, 1e-4))).astype(f4); n = np.ones((5, 5), np.uint8)
    m = ((cv2.dilate(l, n)-cv2.erode(l, n) > .05) | vide).astype(f4); return cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))), (0, 0), 2.0)[..., None]
def fanal(rgb, f):
    """vue C : le fanal de la pirogue de bois et son reflet passent à l'autre bout de la coque, là où le plan 4 porte son feu ; on n'en voit jamais deux, et la flamme s'ouvre en disque sans changer de place."""
    h, w = rgb.shape[:2]; (x0, y0), cap, _ = C.PIROGUE; a = np.radians(cap); t = float(np.clip((f-88)/7, 0, 1)); out = rgb.copy(); eau = np.roll(rgb, -34, 1); yy, xx = np.mgrid[0:h, 0:w].astype(f4)
    pt = lambda s, z: [q*n-.5 for q, n in zip(projette(f, (x0+np.cos(a)*s, y0+np.sin(a)*s, z)), (w, h))]
    for s in (1, -1):                                                      # le fanal, puis son reflet
        (lx, ly), (tx, ty) = pt(3.4, 2.62*s), pt(-5.25, 1.97*s); m = np.clip((1.45-np.hypot((xx-lx)/(8.5+6.5*t), (yy-ly)/(7+6*t if s > 0 else 6.5+5.5*t)))/.45, 0, 1); m = (m*m*(3-2*m))[..., None]
        out = out*(1-m)+eau*m+cv2.warpAffine(np.maximum(rgb-eau, 0)*m, f4([[1, 0, tx-lx], [0, 1, ty-ly]]), (w, h), flags=cv2.INTER_LINEAR)
    x, y = pt(3.4, 1.75); r = y-pt(3.4, 2.37)[1]; m = np.clip((1.3-np.hypot((xx-x)/2.6, (yy-y)/r))/.4, 0, 1)[..., None]*(1-t); return out*(1-m)+eau*m      # le bout de mât qui restait à l'ancienne place
def _rivet(f, sx, h, w):
    q = C.PLAQUES["b"]; a, i = np.radians(q["cap"]), np.radians(q["inc"]); p = projette(f, (np.array([*q["c"], .0021])+np.array([np.cos(a), -np.sin(a), 0])*sx*(q["L"]/2-.0016)+np.array([0, 0, q["l"]*np.sin(i)*.5]))/C.K); return p[0]*w-.5, p[1]*h-.5
def rivets(rgb, f, d):
    """vue B : une fois la plaque floue, ses deux rivets s'allumaient au hasard d'une image à l'autre (un reflet trop fin pour douze tirages) ; leur lumière devient la moyenne de neuf images recalées."""
    k = C.pas(f, 46, 50); h, w = rgb.shape[:2]
    if k <= 0: return rgb
    out = rgb.copy(); G = [g for g in range(max(47, f-4), min(69, f+4)+1) if os.path.exists("%s/%04d.exr" % (d, g))]
    for g in G:
        if ("riv", g) not in _c:
            R_ = read_exr("%s/%04d.exr" % (d, g))["rgb"]; _c["riv", g] = []
            for sx in (-1, 1): x, y = _rivet(g, sx, h, w); a, b = int(x)-28, int(y)-28; _c["riv", g].append((R_[b:b+58, a:a+58].copy(), x-a, y-b))
    for n, sx in enumerate((-1, 1)):
        x, y = _rivet(f, sx, h, w); a, b = int(x)-20, int(y)-20; yy, xx = np.mgrid[b:b+42, a:a+42].astype(f4); m = (k*np.clip((14-np.hypot(xx-x, yy-y))/5, 0, 1))[..., None].astype(f4)
        moy = np.mean([cv2.remap(q, f4(xx-x+u), f4(yy-y+v), cv2.INTER_LINEAR) for q, u, v in (_c["riv", g][n] for g in G)], 0); out[b:b+42, a:a+42] = out[b:b+42, a:a+42]*(1-m)+moy*m
    return out
_ov = lambda v, n: .5*(cv2.morphologyEx(cv2.morphologyEx(v, cv2.MORPH_OPEN, n), cv2.MORPH_CLOSE, n)+cv2.morphologyEx(cv2.morphologyEx(v, cv2.MORPH_CLOSE, n), cv2.MORPH_OPEN, n))
def _calcul(f, d):
    """image calculée f : couleur, position (ciel au loin), caméra ; gardée en mémoire tant qu'une voisine en a besoin."""
    if ("im", f) not in _c:
        if "cams" not in _c: _c["cams"] = {int(k): v for k, v in json.load(open(d+"/cams.json")).items()}
        E = read_exr("%s/%04d.exr" % (d, f)); _c["im", f] = (E["rgb"].astype(f4), reproj.fill_pos(E, _c["cams"][f])[0], E["pos"][..., 2])
        for k in [k for k in _c if k[0] == "im" and abs(k[1]-f) > 9]: del _c[k]
    return _c["im", f]
TABLIER = np.radians(-14.6)                                                # direction du tablier au droit de la travée (radians)
def reflets(rgb, f, d):
    """vues B et C : les petits arbres et les mâts de laiton étincelaient au hasard (des reflets plus fins qu'un pixel, trop peu de tirages ; la moyenne de tools/suite.py écarte les voisines dont la couleur
    diffère, donc les laissait passer). Là où un petit point clair change d'une image à l'autre, la lumière devient la moyenne simple de neuf images recalées. Jamais sur la pince, la travée ni la plaque."""
    v = C.vue(f); a, b = (31, 69) if v == "b" else (70, 107); dose = 1.0 if v == "b" else 1-C.pas(f, 82, 87); h, w = rgb.shape[:2]
    if dose <= 0: return rgb
    yy, xx = np.mgrid[0:h, 0:w].astype(f4); P = _calcul(f, d)[1]; S, Z = [], np.zeros((h, w), f4); l = f4([.2126, .7152, .0722])
    for g in range(max(a, f-4), min(b, f+4)+1):
        R_, _, z = _calcul(g, d); x, y, _ = reproj.project(P, _c["cams"][g], h, w); x, y = [xx*(i == 0)+yy*(i == 1)+cv2.GaussianBlur(cv2.medianBlur(f4(np.clip(q, -90, 90)), 5), (0, 0), 6) for i, q in enumerate((x-xx, y-yy))]
        S.append(cv2.remap(R_, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)); Z = np.maximum(Z, cv2.remap(f4(z > .0145), x, y, cv2.INTER_LINEAR))
    n = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)); vu = lambda q: f4(255*(np.maximum(q@l, 0)/(np.maximum(q@l, 0)+.36))**(1/2.2)); D = [cv2.GaussianBlur(q-_ov(q, n), (0, 0), .8) for q in map(vu, S)]; bat = np.max(D, 0)-np.min(D, 0)
    m = cv2.GaussianBlur(cv2.dilate(f4(bat > 9), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))), (0, 0), 2.5)
    if v == "b":                                                            # ni la pince et la travée (tout ce qui dépasse 14,5 mm, plus haut que les cocotiers, et l'emplacement de la travée), ni la plaque
        X, Y = P[..., 0]-C.SITE["b"][0], P[..., 1]-C.SITE["b"][1]; c_, s_ = np.cos(TABLIER), np.sin(TABLIER); U, V = X*c_+Y*s_, Y*c_-X*s_; Z = np.maximum(Z, f4((np.abs(U) < (.029 if f < 62 else .021)) & (np.abs(V) < (.0118 if f < 62 else .0095)))*(f < 66)); q = C.PLAQUES["b"]; a_, i = np.radians(q["cap"]), np.radians(q["inc"]); dr, av = np.array([np.cos(a_), -np.sin(a_), 0]), np.array([np.sin(a_), np.cos(a_), 0]); o = np.array([*q["c"], .002])
        K = [projette(f, (o+dr*sx*q["L"]/2+av*sy*q["l"]/2*np.cos(i)+np.array([0, 0, q["l"]*np.sin(i)*(sy > 0)]))/C.K) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        if all(p is not None for p in K): u = np.zeros((h, w), f4); cv2.fillConvexPoly(u, np.int32(np.array(K)*(w, h)*16), 1.0, cv2.LINE_AA, 4); Z = np.maximum(Z, u)
        m = m*(1-np.clip(1.5*cv2.GaussianBlur(cv2.dilate(Z, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))), (0, 0), 3), 0, 1))
    else: m = m*np.clip((xx/w-.25)/.03, 0, 1)*np.clip((.83-xx/w)/.03, 0, 1)*np.clip((yy/h-.19-.13*np.clip((.45-xx/w)/.03, 0, 1))/.03, 0, 1)*np.clip((.56-yy/h)/.03, 0, 1)      # la rive seule : les grands cocotiers du premier plan et la grue, au-dessus, se dédoubleraient
    moy = np.mean(S, 0); k = [cv2.GaussianBlur(_ov(np.maximum(q@l, 0).astype(f4), n), (0, 0), 3)+.004 for q in (rgb, moy)]; moy = moy*np.clip(k[0]/k[1], .5, 2)[..., None]      # l'ombre de la pince passe sur les pelouses : la lumière d'ensemble reste celle de l'image
    m = np.clip(m*dose, 0, 1)[..., None]; _c["reflets"] = m; return rgb*(1-m)+moy*m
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
