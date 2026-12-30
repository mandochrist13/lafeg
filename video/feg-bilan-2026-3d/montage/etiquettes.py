"""etiquettes_A.py : les repères du film posés DANS l'image, direction A « titre de cinéma » (police de la FEG).

Même interface que montage/etiquettes.py :  actives(t) → liste (vide : rien à poser)  ;  pose(img, t) → img (BGR uint8 1920x1080, modifiée sur place), t = seconde du film.
Fonction pure de (img, t) : aucun hasard, aucun état d'une image à l'autre. numpy, cv2, PIL.

Le système, le même partout (seule la place change) :
  · la date en grand (corps 112, capitales 76 px), ce que c'est juste dessous (corps 54, capitales 37 px), police FEG Medium ;
  · deux encres, celles du plan du président : CRÈME dans l'ombre, VERT FEG dans la lumière ;
  · un point d'or s'allume, court le long de la ligne de base, la date sort de sa lumière ; il s'arrête en point final. Il ferme la date ; quand le crayon ou la voix donne déjà la date, il ferme la phrase ;
  · derrière la crème, l'image baisse doucement (et surtout où elle est trop claire) ; derrière le vert, un voile de lumière ;
  · le texte ne bouge pas. Entrée 0,45 s ; sortie 0,2 s, ou la coupe.
"""
import math, os, sys, threading
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
for _d in (ICI, os.path.join(ICI, "..", "..", "montage")):
    if os.path.exists(os.path.join(_d, "edl.py")): sys.path.insert(0, os.path.abspath(_d)); break
from edl import debuts, IPS, JUIN

POLICE = "/home/user/lafeg/public/Police Feg/Police Feg/HyundaiSansHeadOffice-Medium.ttf"
GRAND, PETIT = 112, 54                                  # corps, en px
SERRE = {GRAND: -.010, PETIT: .004}                     # interlettrage, en cadratins : un grand corps se serre, un petit s'ouvre
CAP = .680                                              # hauteur des capitales de cette police, en cadratins
SOUS_DATE, PAS = 32, 67                                 # du pied de la date au haut des capitales de la ligne ; d'une ligne à l'autre
H, B, G, D = 184, 891, 82, 1840                         # haut des capitales (places hautes), dernier pied (places basses), marges gauche et droite : accents, jambages, débords et point tiennent dans les lignes 178 à 902 et les colonnes 80 à 1840
OR, CREME, VERT = (217, 172, 108), (242, 236, 224), (10, 58, 36)
MORCEAUX = {"f12a": ("f12_juin", 0), "f12b": ("f12_juin", JUIN[0]), "f12c": ("f12_juin", JUIN[0] + JUIN[1])}      # plan calculé → plan du montage et première image


def E(n, de, a, x, y, cale, date, lignes, encre=CREME, **k):
    """n : numéro ; de = (plan, s) ; a = (plan, s ou None = la coupe) ; x, y, cale : place (cale = 'g', 'c', 'd' puis 'h' : y = haut des capitales de la date, 'b' : y = pied de la dernière ligne).
    date : texte en grand, ou [(texte, plan, s), …] s'il change ; lignes : [texte ou (texte, rang, (plan, s) ou None = avec la date, (plan, s) ou None = jusqu'au bout), …].
    k : point = 'date' (le point ferme la date), 'fin' (il ferme la dernière ligne) ou 'adresse' ; deja (tout est là à la première image) ; reste (la date passe la coupe) ; compte ; et les réglages de la lumière derrière le texte."""
    return dict(n=n, de=de, a=a, x=x, y=y, cale=cale, date=date, lignes=[(l, 1 + i, None, None) if isinstance(l, str) else l for i, l in enumerate(lignes)], encre=encre, **k)


ETI = [
    E("1", ("f01_meche", 0), ("f01_meche", 4.5), G, B, "gb", "Vœux 2027", ["Fédération des Entreprises du Gabon"], deja=True),
    E("2", ("f04_charniere", 2.625), ("f04b_mer", None), 950, H, "ch", "20 janvier", ["Comité National de Facilitation des Échanges"], encre={"f04_charniere": CREME, "f04b_mer": VERT}, marge=(150, 50), flou=(90, 72), maxi=.95, garde=(655, 344, 1090, 420)),
    E("3", ("f04c_texte", .40), ("f04c_texte", 5.20), G, H, "gh", "22 septembre", ["Guichet unique du commerce extérieur,", "au siège de la FEG"], retour=.60, cible=62, relief=.20, marge=(120, 60), flou=(190, 130), teinte=(1.04, 1., .95)),
    E("4", ("f05_prise", .45), ("f05b_table", None), D, B, "db", "7 octobre", ["Réunion sur la réforme de la SEEG"]),
    E("5a", ("f06b_table", .15), ("f06b_table", None), 716, 188, "gh", "21 août", ["BEAC"], encre=VERT),
    E("5b", ("f06b_table", 1.05), ("f06b_table", None), 716, 188 + 206, "gh", "7 octobre", ["Banque mondiale"], encre=VERT),
    E("6", ("f07_points", 6.70), ("f07_points", 10.08), G, B, "gb", "15 au 17 décembre", ["Journées de l’économie circulaire"]),
    E("7", ("f07_points", 10.10), ("f07_points", 12.96), G, B, "gb", "Décembre 2025", [("Forum des créateurs d’avenir", 1, ("f07_points", 10.62), None)]),
    E("8", ("f07_points", 12.98), ("f07_points", None), G, B, "gb", "27 octobre", ["14 start-up récompensées, avec l’État"]),
    E("9", ("f08_mur", 2.95), ("f11_salles", 3.6), G, B, "gb", None, ["platform.lafeg.ga"], point="adresse"),
    E("10", ("f12a", 1.30), ("f12a", None), G, B, "gb", "4 au 11 juin", ["Haut Conseil pour l’Investissement"]),
    E("11", ("f12b", .20), ("f12b", None), G, B, "gb", [("22 juin", "f12b", .20), ("23 juin", "f12b", 73 / 24), ("24 juin", "f12b", 87 / 24), ("25 juin", "f12b", 101 / 24)],
      [("Rapport remis", 1, None, ("f12b", 73 / 24)), ("au Gouvernement", 2, None, ("f12b", 73 / 24)), ("Feuille de route approuvée", 1, ("f12b", 102 / 24), None), ("en Conseil des ministres", 2, ("f12b", 103 / 24), None)], cible=68, relief=.22, marge=(130, 60), flou=(190, 140)),
    E("12", ("f12c", .10), ("f12c", None), D, B, "db", "27 juin", ["Gabon Economic Forum : 40 recommandations"], compte=("40", "f12c", 19 / 24)),      # un de plus à chaque éclat de voyant (images 20 à 59)
    E("12b", ("f12g_declaration", 0), ("f12g_declaration", None), D, B, "db", "27 juin", [("Déclaration de Libreville", 1, ("f12g_declaration", 1.05), None)], reste=True),      # la date du forum reste, la Déclaration en sort
    E("13", ("f12d_route", .80), ("f12d_route", None), D, B, "db", "18 septembre",
      [("Projets de loi", 1, ("f12d_route", 1.30), None), ("Fer à béton de Nkok : droit réduit à 2 %", 2, ("f12d_route", 1.45), ("f12d_route", 4.50)), ("Compagnie nationale de transport", 2, ("f12d_route", 4.56), None)]),
    E("14", ("f12e_bateau", .15), ("f12e_bateau", None), G, B, "gb", "25 juin", ["Conseil des ministres", "Compagnie de navigation CNNII : projet de loi"]),
    E("15a", ("f12f_feuille", 0), ("f12f_feuille", 1.95), 1070, H, "gh", "25 juin", [("Brigades mixtes de contrôle", 1, ("f12f_feuille", .04), None)], reste=True),
    E("15b", ("f12f_feuille", 1.95), ("f12f_feuille", None), G, H, "gh", "22 octobre", ["Déclaration unique", "des salaires, avec la FEG"]),
    E("16", ("f13_dernier", .50), ("f13_dernier", None), G, B, "gb", "24 décembre", [("Accord-cadre entre le Gouvernement et la FEG", 1, None, ("f13_dernier", 4.40)), ("Pour le Plan national de croissance et de développement 2026-2030", 1, ("f13_dernier", 4.46), None)], cadre=(80, 746, 1840, 891), flou=(150, 110), marge=20, trous=(690, 34), trous_des="f13_dernier", braise=(27, 90, 166)),      # version 4 : la date en grand, comme les autres ; les trous du bas sont en braise dès la première image du plan (sinon ils viraient du blanc au brun en un quart de seconde quand la date arrive)
    E("17", ("f17_table", 4.45), ("f17_table", None), 948, 452, "ch", "Plus de mille", ["entreprises membres de la FEG"], point="fin"),
]


# ———————————————————————————————————————————————————————————————— le temps
def lisse(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def doux(x): x = min(1., max(0., x)); return x * x * x * (x * (6 * x - 15) + 10)
def bornes(p):
    """début et fin du plan p, en secondes du film"""
    M = debuts()[0]
    if p in M: return M[p][0], M[p][0] + M[p][1]
    q, i = MORCEAUX[p]; s = [j for r, j in MORCEAUX.values() if r == q and j > i]; return M[q][0] + i / IPS, M[q][0] + (min(s) / IPS if s else M[q][1])
def instant(p): return bornes(p[0])[0] + p[1]


_verrou, _cache = threading.RLock(), {}


def memo(f):                                            # chaque résultat est calculé une fois ; le montage pose les images dans plusieurs fils
    def g(*a):
        k = (f.__name__,) + a
        if k not in _cache:
            with _verrou:
                if k not in _cache: _cache[k] = f(*a)
        return _cache[k]
    return g


# ———————————————————————————————————————————————————————————————— les lettres et la mise en page
@memo
def lettres(txt, corps, chiffres, gabarit=None):
    """alpha (float32) du texte, rendu 4 fois plus grand puis réduit : (alpha, x et y de l'origine dans le tableau, bord gauche et droit de l'encre depuis l'origine, x de chaque lettre depuis l'origine).
    gabarit : texte de même longueur qui donne leur place aux lettres (un nombre qui monte ne pousse rien)"""
    S = 4; f = ImageFont.truetype(POLICE, corps * S); F = ["kern", chiffres]; L = lambda s: f.getlength(s, features=F); pas = SERRE[corps] * corps * S
    z = gabarit or txt; X = [L(z[:i + 1]) - L(z[i]) + i * pas for i in range(len(z))]; w = int(X[-1] + L(z[-1])) + corps * S; w += -w % S; h = int(corps * 1.5) * S      # chaque lettre à sa place (crénage compris), plus l'interlettrage
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im); ox, oy = corps * S // 4 // S * S, int(corps * 1.05) * S
    for c, x in zip(txt, X):
        if c != " ": d.text((ox + round(x), oy), c, font=f, fill=255, anchor="ls", features=F)
    A = np.asarray(im); a = cv2.resize(A.astype(np.float32) / 255, (w // S, h // S), interpolation=cv2.INTER_AREA); c = np.flatnonzero(A.max(0) > 127)
    return a, ox // S, oy // S, c[0] / S - ox / S, (c[-1] + 1) / S - ox / S, [x / S for x in X]


ROND, POINTE = "CGOQSœcdeoq23689&0", "VAWTY47v"         # un rond ou une pointe déborde un peu de l'alignement, sinon il paraît en retrait
def debord(ch, corps): return corps * (.012 if ch in ROND else .018 if ch in POINTE else 0)


@memo
def plan_de(i):
    """mise en page de l'étiquette i : pièces [(texte, corps, chiffres, x, pied, début, fin, genre)], course du point (départ, arrivée, y, rayon, pièce qu'il éclaire), cadre du texte"""
    e = ETI[i]; t0 = instant(e["de"]); t1 = bornes(e["a"][0])[1] if e["a"][1] is None else instant(e["a"]); hg, hp = CAP * GRAND, CAP * PETIT; quel = e.get("point", "date")
    dates = e["date"] if isinstance(e["date"], list) else [(e["date"], None, None)] if e["date"] else []; n = max(r for _, r, _, _ in e["lignes"])
    pied = (lambda r: hg + (SOUS_DATE + hp + (r - 1) * PAS if r else 0)) if dates else (lambda r: hp + (r - 1) * PAS); y0 = e["y"] if e["cale"][1] == "h" else e["y"] - pied(n)
    r = .094 * GRAND * (1 if dates and quel == "date" else .72); queue = {"date": 2 * r + .075 * GRAND, "fin": 2 * r + .119 * PETIT, "adresse": 0}[quel]      # le point final et l'espace devant lui

    def px(txt, corps, ch, q=0.):
        _, _, _, g, d, _ = lettres(txt, corps, ch); c = e["cale"][0]
        return e["x"] - g - debord(txt[0], corps) if c == "g" else e["x"] - q - d + (0 if q else debord(txt[-1], corps)) if c == "d" else e["x"] - (g + d + q * .5) / 2
    P = []; mot = dates[0][0] if len(dates) > 1 else None
    for k, (txt, p, s) in enumerate(dates):
        ch = "tnum" if mot else "pnum"; a = t0 if p is None else instant((p, s)); b = instant(dates[k + 1][1:]) if k + 1 < len(dates) else t1
        P.append((txt, GRAND, ch, px(mot or txt, GRAND, ch, queue if quel == "date" else 0), y0 + hg, a, b, "suite" if k else "date"))
    for txt, rg, a, b in e["lignes"]:
        ch = "tnum" if e.get("compte") else "pnum"; P.append((txt, PETIT, ch, px(txt, PETIT, ch, queue if quel == "fin" and rg == n else 0), y0 + pied(rg), instant(a) if a else t0, instant(b) if b else t1, "relais" if a else "ligne"))
    j = 0 if dates and quel == "date" else max(k for k, q in enumerate(P) if q[7] == "ligne"); S = P[j]; _, _, _, g, d, X = lettres(*S[:3])
    if quel == "adresse": k = S[0].rindex("."); r = .0765 * PETIT; pt = (S[3] + g + r, S[3] + X[k] + lettres(".", PETIT, "pnum")[3] + r, S[4] - r, r, j)      # une adresse ne prend pas de point final : l'or va à ses propres points
    else: pt = (S[3] + g + r, S[3] + d + queue - r, S[4] - r + 1, r, j)
    xs = [(q[3] + lettres(*q[:3])[3], q[3] + lettres(*q[:3])[4]) for q in P]; cadre = (min(x[0] for x in xs), y0, max(max(x[1] for x in xs), pt[1] + r), max(q[4] for q in P))
    return dict(t0=t0, t1=t1, coupe=e["a"][1] is None, deja=bool(e.get("deja") or e.get("reste")), pieces=P, point=pt, cadre=cadre)


# ———————————————————————————————————————————————————————————————— où en est chaque pièce
def course(p, T): return 1. if p["deja"] else doux((T - .06) / .38)      # le point, de 0 (sous la première lettre) à 1 (point final)


def etat(i, j, t):
    """la pièce j de l'étiquette i à l'instant t : None si elle n'est pas là, sinon (opacité, front de lumière ou None, largeur du front, chaleur des lettres près du front)"""
    e, p = ETI[i], plan_de(i); txt, corps, ch, x, _, a, b, genre = p["pieces"][j]; T = t - p["t0"]
    if not a - 1e-6 <= t < b - .001: return None
    bout = b >= p["t1"] - 1e-6; s = 1. if bout and p["coupe"] else lisse((b - t) / (.20 if bout else .16)); g, d = lettres(txt, corps, ch)[3:5]
    if e.get("deja") or genre == "suite" or genre == "date" and (p["deja"] or T > .62): return s, None, 1., 0.
    if genre != "relais" and (j == p["point"][4] or genre == "date"):      # ce que le point éclaire en passant ; quand il court sous la phrase, la date s'éclaire du même pas
        if T > .62: return s, None, 1., 0.
        x0, x1, _, r, k = p["point"]; u = course(p, T); av = 118 * lisse((T - .30) / .18) + r * .4; return s, (x0 + (x1 - x0) * u if j == k else x + g + (d - g) * u) + av, 110., 1 - lisse((T - .30) / .30)
    v = t - a - (0 if genre == "relais" else .20 + .05 * (p["pieces"][j][4] > p["cadre"][1] + 200))      # les lignes suivent la date
    return None if v <= 0 else (s, None, 1., 0.) if v > .5 else (s * lisse(v / .16), x + g + doux(v / .30) * (d - g + 260), 260., 0.)


# ———————————————————————————————————————————————————————————————— la lumière derrière le texte
def _erf(x): return np.array([math.erf(v) for v in x], np.float32)


@memo
def ombre(i):
    """masque de l'assombrissement (ou du voile), au quart de la taille : le cadre du texte, prolongé jusqu'au bord de l'image quand il en est proche, puis très adouci. Rend (masque, x0, y0, x1, y1) en px pleins"""
    e = ETI[i]; x0, y0, x1, y1 = e.get("cadre") or plan_de(i)["cadre"]; s = e.get("flou", 150); m = e.get("marge", 46); (sx, sy), (mx, my) = (v if isinstance(v, tuple) else (v, v) for v in (s, m))
    gx0, gx1 = (x0 - mx if x0 > 420 or e["cale"][0] == "c" else -900), (x1 + mx if x1 < 1500 or e["cale"][0] == "c" else 2900); gy0, gy1 = (y0 - my if y0 > 300 else -500), (y1 + my if y1 < 800 else 1600)
    X0, X1, Y0, Y1 = max(0, int(gx0 - 2.1 * sx) // 4 * 4), min(1920, int(gx1 + 2.1 * sx) // 4 * 4), max(138, int(gy0 - 2.1 * sy) // 4 * 4 + 2), min(942, int(gy1 + 2.1 * sy) // 4 * 4 + 2)
    X, Y = np.arange(X0 + 2, X1, 4), np.arange(Y0 + 2, Y1, 4); fx = .5 * (_erf((X - gx0) / sx) - _erf((X - gx1) / sx)); fy = .5 * (_erf((Y - gy0) / sy) - _erf((Y - gy1) / sy))
    M = fy[:, None] * fx[None]; M = np.clip(M / M.max(), 0, 1); return np.where(M < .006, 0, M).astype(np.float32), X0, Y0, X1, Y1


@memo
def abords(i, j):
    """les abords de la pièce j (une quarantaine de px, très doux), dans le cadre de l'ombre, au quart de la taille : là, aucune haute lumière ne doit manger une lettre"""
    q = plan_de(i)["pieces"][j]; M, x0, y0, x1, y1 = ombre(i); a, ox, oy = lettres(*q[:3])[:3]; Z = np.zeros((y1 - y0 + 400, x1 - x0 + 800), np.float32); X, Y = int(math.floor(q[3] - ox + .5)) - x0 + 400, int(math.floor(q[4] - oy + .5)) - y0 + 200
    Z[Y:Y + a.shape[0], X:X + a.shape[1]] = a; Z = cv2.resize(Z[200:-200, 400:-400], (M.shape[1], M.shape[0]), interpolation=cv2.INTER_AREA)
    return np.clip(cv2.GaussianBlur(cv2.dilate(np.minimum(Z * 2.2, 1), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))), (0, 0), 5.5) * 1.10, 0, 1)


@memo
def sauf(i):
    """1 partout, 0 sur l'objet que l'on regarde (garde) : il ne prend pas le voile"""
    M, x0, y0, x1, y1 = ombre(i); X0, Y0, X1, Y1 = ETI[i]["garde"]; X, Y = np.arange(x0 + 2, x1, 4), np.arange(y0 + 2, y1, 4)
    return 1 - .25 * (_erf((Y - Y0) / 9) - _erf((Y - Y1) / 9))[:, None] * (_erf((X - X0) / 30) - _erf((X - X1) / 30))[None]


LUM = np.array((.0722, .7152, .2126), np.float32)       # bleu, vert, rouge


def eclaire(img, i, k, encre, t):
    """crème : l'exposition baisse, un peu partout sous le masque et davantage où c'est clair (comme on retient la lumière au tirage). Vert : un voile de lumière, surtout sur les parties sombres. k : force, 0 à 1"""
    e, p = ETI[i], plan_de(i); M, x0, y0, x1, y1 = ombre(i); R = img[y0:y1, x0:x1]; h, w = M.shape; q = cv2.resize(R, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32); N = q @ LUM
    if encre != CREME:
        C = np.array(e.get("voile", (222, 214, 204)), np.float32); L = cv2.GaussianBlur(N, (0, 0), 2.2); lc = float(C @ LUM); a = np.clip((e.get("cible", 186) - L) / np.maximum(lc - L, 6), e.get("base", .12), e.get("maxi", .82))
        a = cv2.GaussianBlur(a, (0, 0), 2.) * M * k; a = a * sauf(i) if "garde" in e else a; a = cv2.resize(a, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)[..., None]; np.copyto(R, (R * (1 - a) + C * a + .5).astype(np.uint8)); return
    L = np.maximum(cv2.GaussianBlur(N, (0, 0), 6), 1); T = e.get("cible", 80); Lo = np.where(L > T, T * (1 + e.get("relief", .28) * np.log(L / T)), L)      # au-dessus de T, la lumière est retenue sans être aplatie
    g = 1 - M * k * (1 - np.minimum(Lo / L, e.get("base", .80))); F = np.maximum(cv2.GaussianBlur(N, (0, 0), 1.6), 1) * g; X = np.arange(x0 + 2, x1, 4)
    for j, u in enumerate(p["pieces"]):                 # puis, au contact des lettres déjà posées, ce qui brille encore trop
        v = etat(i, j, t)
        if v: z = v[0] if v[1] is None else v[0] * np.clip((v[1] + .2 * v[2] - X) / (1.4 * v[2]), 0, 1); g = g * (1 - abords(i, j) * z * (k if "retour" in e else 1) * (1 - np.minimum((92. if u[1] == GRAND else 78.) / F, 1)))
    lg = np.log(g)[..., None]; c = np.array(e["teinte"], np.float32) if "teinte" in e else np.array((1.18, 1.02, .90), np.float32) + np.clip(-lg / 1.1, 0, 1) * np.array((.62, .10, -.18), np.float32)      # le bleu descend plus vite que le rouge : une lumière qu'on retient prend la couleur du bois, jamais le gris
    K = cv2.resize(np.exp(lg * c), (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
    if "trous" in e:
        if "trous_des" in e: k = 1.
        # les trous éclairés qui passent derrière le texte baissent en braise (ils restent allumés) : la lumière blanche va aux lettres
        yh, s = e["trous"]; ya = max(y0, int(yh - 2.4 * s)); Rf = cv2.GaussianBlur(R[ya - y0:], (0, 0), 1.2).astype(np.float32) + 1; z = np.clip((Rf @ LUM - 128) / 77, 0, 1); z = (z * z * (3 - 2 * z) * (.5 * k * (1 + _erf((np.arange(ya, y1) - yh) / s)))[:, None])[..., None]
        Q = K[ya - y0:]; np.copyto(Q, np.exp(np.log(Q) * (1 - z) + np.log(np.array(e.get("braise", (20, 78, 150)), np.float32) / Rf) * z))
    np.copyto(R, cv2.multiply(R, K, dtype=cv2.CV_8U))


# ———————————————————————————————————————————————————————————————— le texte et le point
def pose_lettres(img, q, encre, etat_, ors=()):
    """une pièce de texte ; à droite du front, elle n'est pas encore éclairée ; près du front, elle a la couleur de la lumière ; ors : bandes (x0, x1, y0) à dorer"""
    k, front, large, chaleur = etat_; a, ox, oy = lettres(*q[:3], *q[8:])[:3]; ix, iy = int(math.floor(q[3] - ox + .5)), int(math.floor(q[4] - oy + .5)); h, w = a.shape; x0, x1 = max(0, ix), min(1920, ix + w); a = a[:, x0 - ix:x1 - ix]
    r = img[iy:iy + h, x0:x1]; c = np.array(encre[::-1], np.float32); al = a * k
    if front is not None:
        d = (front - np.arange(x0, x1, dtype=np.float32)) / large; z = np.clip(d, 0, 1); al = al * (z * z * (3 - 2 * z))
        if chaleur > 0: z = chaleur * np.exp(-np.maximum(d - .6, 0) * .9)[None, :, None]; c = c * (1 - z) + np.array((168, 226, 255) if encre == CREME else OR[::-1], np.float32) * z
    if ors:
        c = np.broadcast_to(c, a.shape + (3,)).copy()
        for g, d, y in ors: c[max(0, int(y) - iy):, max(0, int(g) - x0):max(0, int(d) - x0)] = OR[::-1]
    al = al[..., None]; np.copyto(r, (r * (1 - al) + c * al + .5).astype(np.uint8))


def pose_point(img, x, y, r, encre, k, eclat, trainee=0.):
    """le point d'or : un trou par où passe la lumière. eclat : halo ; trainee : chemin parcouru pendant que l'obturateur est ouvert"""
    R = int(r * 7 + trainee) + 4; x0, x1, y0, y1 = max(0, int(x) - R), min(1920, int(x) + R), max(138, int(y) - R), min(942, int(y) + R); Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); z = img[y0:y1, x0:x1].astype(np.float32)
    d = np.hypot(np.maximum(np.abs(X - (x - trainee / 2)) - trainee / 2, 0), Y - y); a = (np.clip(r + .5 - d, 0, 1) * k * min(1., 2 * r / (2 * r + .35 * trainee)))[..., None]
    if encre == CREME:
        g = (np.exp(-(d / (r * 1.9)) ** 2) * .42 + np.exp(-(d / (r * 4.2)) ** 2) * .16) * k * eclat; z += (255 - z) * g[..., None] * np.array((.42, .72, 1.), np.float32)
        c = np.array((168, 222, 252), np.float32) + (np.array(OR[::-1], np.float32) - np.array((168, 222, 252), np.float32)) * (np.clip(d / r, 0, 1) ** 2.2)[..., None] * .55
    else: c = np.array((74, 150, 210), np.float32)      # en pleine lumière, l'or doit être plus soutenu et n'éclaire plus rien autour
    np.copyto(img[y0:y1, x0:x1], np.clip(z * (1 - a) + c * a + .5, 0, 255).astype(np.uint8))


# ———————————————————————————————————————————————————————————————— l'interface du montage
def encre_de(e, t):
    c = e["encre"]; return [v for p, v in c.items() if instant((p, 0)) - 1e-6 <= t][-1] if isinstance(c, dict) else c


def debut(i): return bornes(ETI[i]["trous_des"])[0] if "trous_des" in ETI[i] else plan_de(i)["t0"]      # avant son texte, une étiquette peut déjà tenir la lumière de son plan (trous_des)
def actives(t): return [i for i in range(len(ETI)) if debut(i) - 1e-6 <= t < plan_de(i)["t1"] - .001]


def pose(img, t):
    A = actives(t)
    for i in A: p = plan_de(i); eclaire(img, i, (0. if t < p["t0"] - 1e-6 else 1. if p["deja"] else lisse((t - p["t0"] + .04) / .30)) * (1. if p["coupe"] else lisse((p["t1"] - t) / ETI[i].get("retour", .26))), encre_de(ETI[i], t), t)      # d'abord la lumière derrière tous les textes, ensuite les textes
    for i in A:
        if t < plan_de(i)["t0"] - 1e-6: continue
        e, p = ETI[i], plan_de(i); T = t - p["t0"]; encre = encre_de(e, t); fin = 1. if p["coupe"] else lisse((p["t1"] - t) / .20)
        for j, q in enumerate(p["pieces"]):
            v = etat(i, j, t); ors = ()
            if not v: continue
            if e.get("compte") and e["compte"][0] in q[0]:      # le nombre s'allume avec le premier voyant et monte avec eux ; avant, rien : on n'écrit pas « 0 »
                (m, pl, s), tout = e["compte"], q[0]; k0 = tout.index(m); u = t - instant((pl, s)); n = min(int(m), int(round(u * IPS)) + 1); q = (tout[:k0].ljust(len(tout)),) + q[1:] + (tout,)
                if n > 0: pose_lettres(img, (" " * k0 + ("%*d" % (len(m), n) + tout[k0 + len(m):])[:None if n > 1 else -1].ljust(len(tout) - k0),) + q[1:], encre, (v[0] * lisse((u + 1 / IPS) / .14), None, 1., 0.))
            if e.get("point") == "adresse": X = lettres(*q[:3])[5]; ors = [(q[3] + X[k] + 1, q[3] + X[k + 1] - .5, q[4] - 14) for k, c in enumerate(q[0]) if c == "."]
            pose_lettres(img, q, encre, v, ors)
        if e.get("point") == "adresse" and T > .50: continue      # le point s'est posé dans l'adresse
        x0, x1, y, r, _ = p["point"]; u, w = course(p, T), course(p, T - .5 / IPS)
        if p["deja"]: pose_point(img, x1, y, r, encre, fin, .55)
        else: pose_point(img, x0 + (x1 - x0) * u, y, r * (.55 + .45 * lisse(T / .10)), encre, fin * lisse((T + .045) / .09), .55 + .9 * math.exp(-max(T - .05, 0) / .16), (x1 - x0) * (u - w))
    return img


if __name__ == "__main__":
    for i, e in enumerate(ETI): p = plan_de(i); print("%-4s %7.3f → %7.3f  %.2f s  cadre %s  point %.0f" % (e["n"], p["t0"], p["t1"], p["t1"] - p["t0"], tuple(round(v) for v in p["cadre"]), p["point"][1]))
