"""legendes.py [plan …] [--de dossier] [--vers dossier] [--images a-b] : les trois légendes datées du film (points 4 de son-complet/CORRECTIONS.md), suite du compteur de la montre de n2.
Sans rien : n5, n6 et n10b, de fini/<plan> vers fini/<plan>_leg (seulement les images concernées), puis son-complet/legendes.json (instants en secondes du film, pour le bruitage).
--de et --vers : essais, pour un seul plan ; les images absentes sont sautées. --json : seulement les instants.
applique(plan, image, img) : img = image 1920x1080 lue par cv2 ; rend l'image légendée (ou img elle-même si le plan n'a pas de légende à cette image)."""
import argparse, json, math, os, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, B + "/plans")
from n2_commun import tambours, lisse, _pchip                      # les mêmes tambours et la même retenue mécanique que dans la montre

DEB, _n = {}, 0
for _p, _k in json.load(open(B + "/son-complet/montage.json"))["plans"]: DEB[_p] = (_n / 24, _k); _n += _k

# ---------------------------------------------------------------- mise en page (pixels de l'image 1920x1080)
X0, BAS = 96, 942 - 60                                             # marge de gauche ; bas du texte
H = 84                                                             # hauteur d'un chiffre
CREME = (.960, .905, .800)                                         # crème des tambours, en lumière (rouge, vert, bleu)
L1, L2 = ("Medium", 46), ("Medium", 42)                            # police et taille des petites lignes (37 et 34 jusqu'au 26/12 : trop petites sur un téléphone tenu droit)
ECART, INTER, DESC = 30, 57, 7                                     # chiffres → première ligne (entre la base et le haut des capitales) ; entre lignes ; sous la dernière ligne
LMAX = .24                                                        # lumière la plus forte tolérée derrière le texte (le reste est assombri en douceur, comme un coin de cadre)
PLUS = .52                                                        # assombrissement le plus fort du grand dégradé : dans une brume claire et unie, plus fort se lirait comme une colline ou une fumée
OBT = .5                                                           # durée d'ouverture (comme les plans)

# ---------------------------------------------------------------- instants (secondes du film). marche : (seconde, année) ; le dernier point est le déclic
LEG = {      # A : remonte de 2026 à 2009 (avant : de 1959 à 2009 ; l'année de naissance est retirée le 26/12)
    "A": dict(plans=["n5"], chiffres=(32.30, 32.46, None, None), glisse=(36.62, 36.95, "B"), marche=[(32.42, 2026), (32.50, 2025), (32.60, 2022), (32.72, 2017.6), (32.83, 2014.3), (32.93, 2012.2), (33.01, 2011), (33.062, 2010), (33.12, 2009)],
              lignes=[("Lambaréné", 33.10, 33.30), ("une série de chantiers", 33.14, 33.34)], depart=(36.50, 36.70), base=2),      # « fêtes de l'indépendance » et « marchés publics », mots de la biographie, retirés le 26/12 : côte à côte, ils rappellent une affaire connue au Gabon (éditions 2002 à 2008)
    "B": dict(plans=["n6"], chiffres=(None, None, 38.70, 38.93), bas=16, marche=[(37.30, 2009), (37.53, 2010), (37.74, 2011), (37.95, 2012)], lignes=[], depart=(38.70, 38.93), base=0),      # partis avant que la tablette ne monte derrière eux
    "C": dict(plans=["n10b"], chiffres=(66.84, 66.96, 69.75, 70.00), marche=[(66.75, 2012), (66.84, 2013.2), (66.94, 2016.5), (67.04, 2021), (67.12, 2023.8), (67.18, 2025), (67.25, 2026)],
              lignes=[("La Holding ACK signe le rachat de Colas Gabon", 67.10, 67.36)], depart=(69.75, 70.00), monte=(66.84, 67.55), voile=(69.75, 70.45), base=1, bas=10)}
# « glisse » (A) : pendant que ses lignes s'effacent, « 2009 » descend à la place qu'il a dans le plan suivant ; il traverse la coupe sans s'éteindre et repart de là vers 2012.
# « bas » : pixels de moins dans la marge du bas (B : pour dégager la tablette d'inox ; C : pour rester dans la mer, sous l'écume). « base » : nombre de lignes réservées sous les chiffres. B (n6) n'en a pas : les chiffres sont au ras de la marge, sous la tablette où tombent les plaques.
# « voile » (C) : le coin assombri derrière le texte s'en va plus lentement que lui ; parti en cinq images avec les mots, il éclaircissait la plage d'un coup, dans une image presque fixe. « monte » : pour la même raison, il arrive plus lentement que les chiffres, déjà à sa largeur finale.
_loi = {k: _pchip(v["marche"]) for k, v in LEG.items()}

def annee(k, t):
    """année affichée, continue. Vite : les tambours filent ; lentement : chaque cran retient le tambour, qui saute au suivant. Après le déclic, petit dépassement amorti."""
    P = LEG[k]["marche"]; clic = P[-1][0]; g = _loi[k]
    if t >= clic: s = t - clic; return P[-1][1] + .085 * math.exp(-s / .055) * math.sin(s * 2 * math.pi / .15)
    y = g(t); v = abs(g(t, True)); n = math.floor(y + 1e-9); q = n + lisse(y - n, .34, 1.0); return y + (q - y) * (1 - lisse(v, 18, 45))

def crans(k):
    """instants où l'unité entre dans un cran (pour le bruitage)"""
    P = LEG[k]["marche"]; T = np.arange(P[0][0], P[-1][0] + 1e-6, .001); Y = np.array([_loi[k](t) for t in T]); sens = 1 if P[-1][1] > P[0][1] else -1; return [round(float(T[np.argmax(sens * (Y - a) >= -1e-6)]), 3) for a in range(int(P[0][1]) + sens, int(P[-1][1]) + sens, sens)]

_f = lambda t, a, b: 1.0 if a is None and b is None else lisse(t, a, b)
def etat(plan, image):
    """ce qui est à l'écran : (légende, année à suivre, opacité des chiffres, [(ligne, opacité)], base) ; None si rien"""
    if plan not in DEB: return None
    t = DEB[plan][0] + (image - 1) / 24
    k = "A" if plan == "n5" else "B" if plan == "n6" else "C" if plan == "n10b" else None
    if k is None: return None
    a, b, c, d = LEG[k]["chiffres"]; o = _f(t, a, b) * (1 - (0.0 if c is None else lisse(t, c, d))); d0, d1 = LEG[k]["depart"]
    L = [(x, lisse(t, u, v) * (1 - lisse(t, d0, d1))) for x, u, v in LEG[k]["lignes"]]
    return (k, t, o, L, (LEG[k]["base"], BAS + LEG[k].get("bas", 0))) if o > .002 or any(q > .002 for _, q in L) or d0 <= t < LEG[k].get("voile", (0, 0))[1] else None

# ---------------------------------------------------------------- les chiffres : un tambour déroulé (0 à 9 vers le bas), en couverture 0 à 1, quatre fois plus fin en hauteur
SS = 4; PASY = 1.2 * H; RAY = 10 * PASY / (2 * math.pi)            # mêmes proportions que les tambours de n2 : pas de 1,2 chiffre
_em = H / .764; PASX = round(_em * .668)
def _bande():
    f = ImageFont.truetype(B + "/lib/n2/Gloock-Regular.ttf", _em * SS); W, h = PASX * SS, round(PASY * SS); S = Image.new("L", (W, 10 * h), 0); d = ImageDraw.Draw(S)
    for c in range(10):
        x0, _, x1, _ = f.getbbox(str(c), anchor="ls"); d.text(((W - (x1 - x0)) / 2 - x0, h * c + h / 2 + H * SS / 2), str(c), font=f, fill=255, anchor="ls")
    a = np.asarray(S, np.float32) / 255; return a.reshape(10 * h, PASX, SS).mean(2)
BANDE = _bande(); _nb = len(BANDE)
G2 = (PASX - (504 - (-7)) / 1000 * _em) / 2 + 0                    # blanc à gauche du « 2 » dans sa case : retiré pour aligner le chiffre sur les lignes
OUV = round(1.02 * H)                                              # demi-hauteur calculée autour du milieu des chiffres
_dy = np.arange(-OUV, OUV) + .5; _ang = np.arcsin(np.clip(_dy / RAY, -1, 1)) / (2 * math.pi / 10)      # hauteur à l'écran → chiffres le long du tambour

def chiffres(k, t):
    """couverture des quatre chiffres (2·OUV lignes) à l'instant t, avec le vrai flou de mouvement de chaque tambour"""
    T = [t + (j / 8 - .5) * OBT / 24 for j in range(9)]; P = np.array([tambours(annee(k, x)) for x in T]); R = np.zeros((2 * OUV, 4 * PASX), np.float32)
    V = np.array(np.unwrap([tambours(annee(k, t + x / 24)) for x in (-1.5, -1, -.5, 0, .5, 1, 1.5)], axis=0, period=10)); V = np.abs(np.diff(V, axis=0)); V = V.T @ np.array([.08, .17, .25, .25, .17, .08])      # vitesse de chaque tambour autour de t, en chiffres par demi-image
    for i in range(4):
        fen = np.array([1 - lisse(abs(y) / H, .51, .60 + .30 * lisse(V[i], .05, .6)) for y in _dy], np.float32)[:, None]      # la fenêtre d'un tambour s'ouvre quand il file et se referme quand il s'arrête
        p = P[:, i].copy(); p = np.unwrap(p, period=10); course = abs(p - p[0]).max() * PASY; n = max(1, int(math.ceil(course * 1.2))); q = np.interp((np.arange(n) + .5) / n, np.linspace(0, 1, 9), p) if n > 1 else [p[4]]
        acc = np.zeros((2 * OUV, PASX), np.float32)
        for u in q:                                                # le chiffre u est au milieu ; les suivants arrivent par le bas et montent
            r = ((u + _ang + .5) % 10) * PASY * SS - .5; a = np.floor(r).astype(int); w = (r - a).astype(np.float32)[:, None]; e = 0
            for s in (-1.5, -.5, .5, 1.5): b = a + int(s + 1.5) - 1; e = e + BANDE[b % _nb] * (1 - w) + BANDE[(b + 1) % _nb] * w
            acc += e / 4
        R[:, i * PASX:(i + 1) * PASX] = acc / len(q) * fen
    return R

_lignes = {}
def ligne(x, i):
    if (x, i) not in _lignes:
        g, c = (L1, L2)[i]; f = ImageFont.truetype(B + "/son/police/HyundaiSansHeadOffice-%s.ttf" % g, c * SS); w = int(f.getlength(x)) + 40 * SS; S = Image.new("L", (w // SS * SS, 2 * c * SS), 0); ImageDraw.Draw(S).text((8 * SS - f.getbbox(x, anchor="ls")[0], 1.4 * c * SS), x, font=f, fill=255, anchor="ls")
        a = np.asarray(S, np.float32) / 255; _lignes[x, i] = (a.reshape(a.shape[0] // SS, SS, a.shape[1] // SS, SS).mean((1, 3)), round(1.4 * c), f.getbbox("L", anchor="ls")[1] / -SS)
    return _lignes[x, i]

_lin = np.where((_v := np.arange(256) / 255) <= .04045, _v / 12.92, ((_v + .055) / 1.055) ** 2.4).astype(np.float32)
def _cod(l): l = np.clip(l, 0, 1); return np.where(l <= .0031308, l * 12.92, 1.055 * np.power(np.maximum(l, 1e-9), 1 / 2.4) - .055) * 255

def place(k, t, base, bas):
    """hauteur de la base des chiffres à l'instant t (pixels, continue)"""
    y = float(round(bas - DESC - (base - 1) * INTER - ligne("L", 0)[2] - ECART)) if base else float(bas); g = LEG[k].get("glisse")
    return y + (BAS + LEG[g[2]].get("bas", 0) - y) * lisse(t, g[0], g[1]) if g else y

def applique(plan, image, img):
    e = etat(plan, image)
    if e is None: return img
    k, t, o, L, (base, bas) = e; x1, y0 = 1720, 138; C = np.zeros((942 - y0, x1), np.float32)              # couverture du texte, dans le coin en bas à gauche seulement
    cap = ligne("L", 0)[2]; yb = bas - DESC - (base - 1) * INTER; yc = round(place(k, t, base, bas))       # base de la première ligne ; base des chiffres
    if o > 0:
        q = chiffres(k, t) * o; x = round(X0 - G2); Y = [place(k, t + (j / 8 - .5) * OBT / 24, base, bas) - H // 2 - OUV - y0 for j in range(9)]
        if max(Y) - min(Y) < .02: y = round(Y[4]); C[y:y + 2 * OUV, x:x + 4 * PASX] = q
        else:                                                      # la date se déplace : même flou de mouvement que les plans
            y = int(min(Y)) - 1; n = min(2 * OUV + int(max(Y)) - y + 3, 942 - y0 - y); C[y:y + n, x:x + 4 * PASX] = sum(cv2.warpAffine(q, np.float32([[1, 0, 0], [0, 1, v - y]]), (q.shape[1], n), flags=cv2.INTER_LINEAR) for v in Y) / 9
    large, haut, force = X0 + 4 * PASX, 942 - (yc - H), o
    for i, (x, a) in enumerate(L):
        if a <= 0: continue
        g, b, _ = ligne(x, i); y = yb + i * INTER - b - y0; w = min(g.shape[1], x1 - X0 + 8); z = C[y:y + g.shape[0], X0 - 8:X0 - 8 + w]; z[:] = np.maximum(z[:g.shape[0]], (g[:, :w] * a * (.97, .90)[i])[:z.shape[0]])
        large = max(large, X0 + 4 * PASX + (X0 + g.shape[1] - 32 - X0 - 4 * PASX) * a); force = max(force, a)
    vo, mo = LEG[k].get("voile"), LEG[k].get("monte"); part = vo and t >= LEG[k]["depart"][0]
    if part or (mo and t < mo[1]): force = 1 - lisse(t, *vo) if part else lisse(t, *mo); large = max([X0 + 4 * PASX] + [X0 + ligne(x, i)[0].shape[1] - 32 for i, (x, _) in enumerate(L)])
    z = img[y0:942, :x1]; I = _lin[z]                              # lumière, bleu vert rouge
    pet = lambda a, s: cv2.GaussianBlur(cv2.resize(a, (x1 // 4, (942 - y0 + 3) // 4), interpolation=cv2.INTER_AREA), (0, 0), s / 4, borderType=cv2.BORDER_REPLICATE); gr = lambda a: cv2.resize(a, (x1, 942 - y0), interpolation=cv2.INTER_CUBIC)
    lum = I @ np.array([.0722, .7152, .2126], np.float32); fond = np.maximum(pet(lum, 34), .8 * pet(lum, 7)); yy, xx = np.mgrid[0:fond.shape[0], 0:fond.shape[1]].astype(np.float32) * 4
    p_ = lambda u: (lambda q: q * q * (3 - 2 * q))(np.clip(1 - u, 0, 1)); m = p_((942 - y0 - yy) / (haut + 420)) ** .8 * p_(np.maximum(xx - .35 * large, 0) / (.65 * large + 620)) * force      # un dégradé qui tombe vers le coin, en hauteur puis en largeur : pas d'arrondi, donc pas de forme
    ombre = 1 - gr(np.minimum(m * PLUS, 1 - 1 / (1 + m * np.maximum(fond - LMAX, 0) / LMAX)))      # 1) coin assombri, large et doux, seulement là où l'image est claire
    pres = np.clip(gr(1.9 * pet(C, 13)), 0, 1); ombre = ombre * (1 - .40 * pres)                       # 2) ombre portée très douce au plus près des lettres
    moy = gr(pet(lum, 30)); w = .92 * np.clip(1.7 * pres, 0, 1) * np.clip(1.5 * np.maximum(lum - moy, 0) / np.maximum(moy, 1e-4) - .15, 0, 1)
    I = I * (1 - w[..., None]) + gr(pet(I, 30)) * w[..., None]                                       # 3) un trait clair qui passe derrière les mots (crête d'écume) prend la couleur moyenne du fond
    bord = np.clip((x1 - 1 - np.arange(x1)) / 160, 0, 1).astype(np.float32)[None] * np.clip(np.arange(942 - y0) / 80, 0, 1).astype(np.float32)[:, None]; ombre = 1 - (1 - ombre) * bord
    J = I * ombre[..., None]; J = J * (1 - C[..., None]) + np.array(CREME[::-1], np.float32) * C[..., None]
    s = img.copy(); r = _cod(J); s[y0:942, :x1] = np.where((np.abs(1 - ombre) + w < 2e-4)[..., None] & (C[..., None] < 1e-4), z, np.round(r)).astype(np.uint8); return s

def images(plan): return [i for i in range(1, DEB[plan][1] + 1) if etat(plan, i)]

def instants():
    J = {}
    for k, v in LEG.items():
        a, b, c, d = v["chiffres"]; M = v["marche"]
        J[k] = dict(plan=v["plans"][0], de=int(M[0][1]), a=int(M[-1][1]), chiffres_arrivent=a, roulement=M[0][0], crans=crans(k), declic=M[-1][0], lignes=[dict(texte=x, debut=u, pose=w) for x, u, w in v["lignes"]],
                    disparition=v["depart"][0], parti=v["depart"][1])
    J["_"] = "Écrit par legendes.py. Secondes du film. crans : passage de chaque année (au-delà d'un cran par image, un roulement continu suffit) ; declic : le plus net, léger dépassement éteint 0,15 s après."
    json.dump(J, open(B + "/son-complet/legendes.json", "w"), ensure_ascii=False, indent=1); return J

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("plans", nargs="*"); ap.add_argument("--de"); ap.add_argument("--vers"); ap.add_argument("--images"); ap.add_argument("--json", action="store_true"); a = ap.parse_args()
    instants(); PL = a.plans or ["n5", "n6", "n10b"]; cv2.setNumThreads(1); manque = 0
    if a.json: sys.exit()
    if (a.de or a.vers) and len(PL) != 1: sys.exit("--de et --vers : un seul plan à la fois")
    for p in PL:
        de = a.de or B + "/fini/" + p; vers = a.vers or B + "/fini/" + p + "_leg"; I = images(p)
        if a.images: u, v = map(int, a.images.split("-")); I = [i for i in I if u <= i <= v]
        E = [i for i in I if os.path.exists("%s/fini_%04d.png" % (de, i))]
        if not a.de and len(E) < len(I): print("%s : %d images sur %d absentes de %s, rien n'est écrit" % (p, len(I) - len(E), len(I), de)); manque = 1; continue
        os.makedirs(vers, exist_ok=True)
        def une(i):
            im = cv2.imread("%s/fini_%04d.png" % (de, i)); q = "%s/fini_%04d.png" % (vers, i); cv2.imwrite(q + ".tmp.png", applique(p, i, im), [cv2.IMWRITE_PNG_COMPRESSION, 4]); os.replace(q + ".tmp.png", q)
        with ThreadPoolExecutor(2) as X: list(X.map(une, E))
        print("%s : %d images légendées (%s à %s) dans %s" % (p, len(E), E[0] if E else "-", E[-1] if E else "-", vers))
    sys.exit(manque)
