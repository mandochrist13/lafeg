"""f12f_feuille_commun.py : trois formulaires, trois figurines, et comment ils n'en font plus qu'un. À importer après b3d.reset().
Coordonnées de l'ancre OE (f04_commun) : x vers la droite, y vers le fond, z = 0 sur le bois ; mètres et degrés. La feuille du milieu (B) est dessus ; celles de gauche (A) et de droite (C) se glissent dessous, et leurs figurines montent sur elle."""
from f12f_feuille_temps import *
from jouet_ouvriers import *
ICI = os.path.dirname(os.path.abspath(__file__))
# ------------------------------------------------------------------ places : (x, y, angle) du centre de chaque feuille : au départ, après les deux rencontres, à la fin
DEBUT = {"A": (-.1230, -.0040, 13.), "B": (.0, .0080, 2.5), "C": (.1220, -.0010, -12.)}
CROISE = {"A": (-.0250, -.0085, 8.5), "B": (.0, .0030, -4.), "C": (.0235, .0105, -7.5)}
FIN = (.0, .0030, 0.)
RANG_Y = -.0040                                                           # où se tient le rang de figurines sur la feuille finale (m, depuis son centre)
REGARD = {"A": (30., 11.), "B": (-9., -3.), "C": (-34., -15.)}           # vers où elles regardent : au départ, à la fin (0 : vers nous)
E_, PAS_ = .00020, .00026                                                # épaisseur d'une feuille, écart entre deux feuilles


def rot(a, v): a = math.radians(a); return np.array([v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)])


def glisse(f, a, b, arrivee=.95):
    """part doucement, arrive avec encore un peu de vitesse : c'est ce qui fait « toc »"""
    u = clamp((f - a) / float(b - a)); return u * u * (3 - 2 * u) + arrivee * (u ** 3 - u * u)


def coup(f):
    """0 → 1 : un coup sec (deux images pour prendre sa vitesse), un rien trop loin, puis en place"""
    u = clamp((f - COUP0) / float(COUP1 - COUP0)) ** 1.35 - 1.; return 1. + 1.95 * u ** 3 + .95 * u * u if f > COUP0 else 0.


def ressort(f, f0, w, tau): u = f - f0; return math.exp(-u / tau) * math.sin(w * u) if u > 0 else 0.
def recul(f, f0, d, tau=2.2): return d * (1 - math.exp(-(f - f0) / tau)) if f > f0 else 0.


def feuilles_en(f):
    """→ {"A" | "B" | "C": (x, y, angle)} à l'image f"""
    P = {}; d = recul(f, TOC1, .0014) - recul(f, TOC2, .0014); k = coup(f)
    for n in "ABC":
        a, b = np.array(DEBUT[n]), np.array(CROISE[n]); u = {"A": glisse(f, DEPART_A, TOC1), "C": glisse(f, DEPART_C, TOC2), "B": .45 * glisse(f, DEPART_A + 6, TOC1 + 5, 0.) + .55 * glisse(f, DEPART_C + 6, TOC2 + 5, 0.)}[n]; p = a + (b - a) * u
        if n == "B" or (n == "A" and f > TOC1) or (n == "C" and f > TOC2): p = p + (d, 0, 0)
        if n == "A": p = p + (recul(f, TOC1, .0022, 1.8), 0, recul(f, TOC1, -1.2, 2.))      # la feuille glisse encore un peu quand la figurine s'arrête
        if n == "C": p = p + (-recul(f, TOC2, .0022, 1.8), 0, recul(f, TOC2, 1.2, 2.))
        P[n] = tuple(p + (np.array(FIN) - p) * k)
    return P


# ------------------------------------------------------------------ le souffle : une feuille qui glisse prend l'air par les coins de derrière, et retombe
def vitesse(f, n):
    """de 0 à 1 : vitesse de la feuille n (1 : 11 mm par image)"""
    a, b = (np.array(feuilles_en(q)[n][:2]) for q in (f - .5, f + .5)); return min(1.2, float(np.linalg.norm(b - a)) / .011)


def souffle(f):
    """→ {n: (gauche, droite)} : soulèvement (mm) des coins de chaque côté. Il suit la vitesse avec un peu de retard, puis s'amortit en deux battements ; jamais négatif : la feuille ne passe pas sous le bois"""
    P = {}
    def air(n, amp, tau=1.7): p = [math.exp(-q / tau) for q in range(12)]; return amp * sum(k * vitesse(f - q - .5, n) for q, k in enumerate(p)) / sum(p)
    bat = lambda f0, a: a * math.exp(-(f - f0) / 3.6) * math.sin(.62 * (f - f0)) ** 2 if f > f0 else 0.      # la feuille se repose
    monte = lambda d, t: 1.5 * ease(f, d + 3, t - 3, "smooth") * (1 - ease(f, t - 2, t + 9, "smooth"))        # celle du milieu se soulève quand l'autre passe dessous
    P["A"] = (air("A", 7.5) + bat(TOC1 + 2, 1.6) + bat(COUP1, .7), 0.); P["C"] = (0., air("C", 8.5) + bat(TOC2 + 2, 1.6) + bat(COUP1, .7))
    c = .35 + .65 * ease(f, COUP0, COUP1 - 2, "smooth") if f > COUP0 else 0.; P["B"] = (monte(DEPART_A, TOC1) + bat(TOC1 + 6, .8) + c * P["A"][0], monte(DEPART_C, TOC2) + bat(TOC2 + 6, .8) + c * P["C"][1]); return P      # au coup, l'air les soulève ensemble


def rang_de(n): return {"A": -1., "B": 0., "C": 1.}[n]


def figurines_en(f):
    """→ {n: (x, y, z, regard, axe, bascule)}"""
    F = feuilles_en(f); G = {}; bx, by, ba = F["B"]; e = 2 * PIED + .00006
    for n in "ABC":
        a0, a1 = REGARD[n]; dep, toc = {"A": (DEPART_A, TOC1), "B": (DEPART_A + 6, TOC2 + 3), "C": (DEPART_C, TOC2)}[n]; u = glisse(f, dep, toc); p1 = np.array([bx, by]) + rot(ba, (rang_de(n) * e, RANG_Y)); z = .00072; bas, axe = 0., 0.
        if n != "B" and f < toc:                                         # portée par sa feuille : même place sur elle qu'à l'arrivée
            X = {k: np.array(DEBUT[k]) for k in "ABC"}; ft = feuilles_en(toc); c1 = np.array(ft[n][:2]); q1 = np.array(ft["B"][:2]) + rot(ft["B"][2], (rang_de(n) * e, RANG_Y)); l = rot(-ft[n][2], q1 - c1); c = np.array(F[n][:2]); p1 = c + rot(F[n][2], l)
            m = clamp((abs(p1[0]) - (LF / 2000. - .010)) / .024); bord = {"A": .00044, "C": .00020}[n]; z = bord + (.00072 - bord) * (1 - m) + .0009 * 4 * m * (1 - m)      # elle monte sur la feuille du milieu
        s = -rang_de(n)
        if n != "B" and f < toc: bas = -s * 55. * max(0., glisse(f + 2, dep, toc) + glisse(f - 2, dep, toc) - 2 * glisse(f, dep, toc))      # elle penche en arrière en prenant sa vitesse ; droite quand elle touche
        w1, w2, w3 = ressort(f, TOC1, .85, 4.2), ressort(f, TOC2, .85, 4.2), ressort(f, COUP0 + 1, 1.0, 3.6)
        bas += {"A": 2.5 * w1 - 1.4 * w2, "B": 2.5 * w1 - 2.1 * w2, "C": -2.4 * w2}[n]      # épaule contre épaule : elles penchent ensemble
        bas += {"A": -.9, "B": -1.2, "C": -1.1}[n] * w3
        G[n] = (p1[0], p1[1], z, a0 + (a1 - a0) * u + ba * .5 + .8 * w3 * rang_de(n), 0., bas)
    return G


def pose_tout(O, S, V, f):
    F, G = feuilles_en(f), figurines_en(f); O = Vector(O); k = coup(f)
    for n, h in (("C", 0), ("A", 1), ("B", 2)): x, y, a = F[n]; o = S[n]; o.location = O + Vector((x, y, .00006 + h * PAS_)); o.rotation_euler = (0, 0, math.radians(a)); o.scale = (1., 1., 1. - .45 * k)      # le coup les met aussi bien à plat
    for n, (g, d) in souffle(f).items():
        for c, v in (("gauche", g), ("droite", d)): q = S[n].data.shape_keys.key_blocks[c]; q.value = v / 10.; q.keyframe_insert("value", frame=f)
    for n, i in (("A", 0), ("B", 1), ("C", 2)): x, y, z, la, ax, b = G[n]; penche(V[i], O + Vector((x, y, z)), la, ax, b); t = V[i]["tete"]; t.rotation_euler = (0, 0, math.radians({"A": 9., "B": -6., "C": -8.}[n] * (1 - coup(f) * .5)))


# ------------------------------------------------------------------ le papier
def papier(nom, img, teinte):
    """papier de formulaire, un peu bulle ; img : rouge = encre, vert = cases grisées, bleu = stylo"""
    m = material(nom, teinte, .80, 0., Specular_IOR_Level=.24); uv = uvco(m); q = N_(m, "ShaderNodeSeparateColor", {0: image(m, img, uv, True, "CLIP", "Cubic")}).outputs; po = objco(m); fi = noise(m, po, 900, 4, .7); f2 = noise(m, po, 210, 5, .65); f3 = noise(m, po, 26, 4, .6); c = mixc(m, remap(m, f2, .30, .72), tuple(.94 * x for x in teinte), tuple(min(1, 1.05 * x) for x in teinte)); c = mixc(m, math_(m, "MULTIPLY", remap(m, noise(m, po, 2600, 2, .6), .70, .78), .26), c, (.45, .36, .25)); c = mixc(m, math_(m, "MULTIPLY", remap(m, f3, .50, .76), .16), c, tuple(a * b for a, b in zip(teinte, (.80, .68, .50))))
    en = math_(m, "MULTIPLY", q[0], remap(m, noise(m, po, 3000, 3, .6), .30, .62, .74, .96)); c = mixc(m, math_(m, "MULTIPLY", q[1], .80), c, mixc(m, 1., c, (.40, .38, .36), "MULTIPLY")); c = mixc(m, en, c, (.060, .054, .054)); st = math_(m, "MULTIPLY", q[2], remap(m, noise(m, po, 2200, 3, .6), .30, .60, .72, .97)); c = mixc(m, st, c, (.022, .040, .125)); wire(m, c, "Base Color"); wire(m, bump(m, fi, .00005, .5, bump(m, f2, .00010, .35)), "Normal"); return m


def leve(x, y, s):
    """part de soulèvement (0 à 1) au point (x, y) mm d'une feuille, côté s (-1 gauche, +1 droite) : seulement les coins, près du bord extérieur ; rien sous les pieds des figurines, rien là où une autre feuille passe dessus"""
    r = np.min([np.hypot(x - q, y + 1.) for q in (-25., 0., 25.)], 0); c = np.clip((s * x * 2. / LF - .50) / .50, 0, 1); m = np.clip(y / HF + .5, 0, 1); return np.clip((r - 17.) / 60., 0, 1) ** 1.5 * c ** 1.6 * (.72 + .28 * m) * (1. + .08 * np.sin(y * .062))


def repos(u, v, i, coins):
    """hauteur (m) de la feuille au repos : coins relevés, papier un peu bulle"""
    Z = .00012 * (1 + np.sin(u * 3.1 + i) * np.cos(v * 4.3 + 2 * i))
    for (a, b), h in zip(((-1, -1), (1, -1), (-1, 1), (1, 1)), coins): Z = Z + h * 1e-3 * np.clip((a * u + b * v * 1.15 - 1.12) / 1.03, 0, 1) ** 2
    return Z


def souple(o, P):
    """deux formes, « gauche » et « droite » : les coins de ce côté se lèvent de 10 mm (valeur 1). Les mêmes sur les trois feuilles : celle du dessus n'est jamais percée"""
    o.shape_key_add(name="base")
    for nom, s in (("gauche", -1.), ("droite", 1.)): k = o.shape_key_add(name=nom); Q = P.copy(); Q[:, 2] += .010 * leve(P[:, 0] * 1e3, P[:, 1] * 1e3, s); k.data.foreach_set("co", Q.astype(np.float32).ravel()); k.slider_max = 1.


def feuille(i, nom, teinte, coins, n=(49, 69), ech=1.):
    """un formulaire : coins = soulèvement (mm) des coins (bas gauche, bas droit, haut gauche, haut droit) ; origine au centre"""
    u, v = np.meshgrid(np.linspace(-1, 1, n[0]), np.linspace(-1, 1, n[1]), indexing="ij"); Z = repos(u, v, i, coins); V = np.stack([u * LF * ech / 2000., v * HF * ech / 2000., Z], -1); du, dv = np.gradient(V, axis=0), np.gradient(V, axis=1); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=-1, keepdims=True); F = grille(n[0], n[1], False); P = V.reshape(-1, 3); q = F[0]
    if np.cross(P[q[1]] - P[q[0]], P[q[2]] - P[q[0]])[2] < 0: F = F[:, ::-1]
    o = npmesh(nom, P, F, papier(nom, os.path.join(ICI, "..", "lib", "f12f", "form%d.png" % i), teinte), N.reshape(-1, 3), np.stack([(u + 1) / 2, (v + 1) / 2], -1).reshape(-1, 2)); souple(o, P); sd = o.modifiers.new("ep", "SOLIDIFY"); sd.thickness, sd.offset = E_, -1.; return o


COINS = {"A": (1.8, .0, 2.6, .0), "B": (3.0, 3.4, 3.6, 3.0), "C": (.0, 2.2, .0, 1.9)}       # soulèvement au repos (mm) : bas gauche, bas droit, haut gauche, haut droit


def ecart(f, n):
    """plus petite distance (mm) entre la feuille du dessus (B) et la feuille n là où elles se recouvrent, à l'image f : doit rester positive (contrôle sans Blender)"""
    F, S, k = feuilles_en(f), souffle(f), 1. - .45 * coup(f); z0 = {"C": 0, "A": 1, "B": 2}; e = .977; u, v = np.meshgrid(np.linspace(-1, 1, 57), np.linspace(-1, 1, 79), indexing="ij")
    def haut(q, x, y, ech): i = "ABC".index(q); return z0[q] * PAS_ * 1e3 + k * (repos(x * 2 / LF / ech, y * 2 / HF / ech, i, COINS[q]) * 1e3 + S[q][0] * leve(x, y, -1.) + S[q][1] * leve(x, y, 1.))
    bx, by, ba = F["B"]; x, y = u * LF / 2, v * HF / 2; ca, sa = math.cos(math.radians(ba)), math.sin(math.radians(ba)); X, Y = bx * 1e3 + x * ca - y * sa, by * 1e3 + x * sa + y * ca
    nx, ny, na = F[n]; ca, sa = math.cos(math.radians(-na)), math.sin(math.radians(-na)); dx, dy = X - nx * 1e3, Y - ny * 1e3; xn, yn = dx * ca - dy * sa, dx * sa + dy * ca; ok = (np.abs(xn) < LF * e / 2) & (np.abs(yn) < HF * e / 2)
    return float((haut("B", x, y, 1.) - haut(n, xn, yn, e))[ok].min()) if ok.any() else 99.


def feuilles():
    """→ {"A", "B", "C"} : jaune paille, crème, rosé (de vieux doubles d'administration) ; celles du dessous sont un rien plus petites : alignées, on ne voit plus qu'une feuille"""
    return {"A": feuille(0, "feuille_a", (.785, .530, .255), COINS["A"], ech=.977), "B": feuille(1, "feuille_b", (.745, .655, .510), COINS["B"]), "C": feuille(2, "feuille_c", (.720, .410, .280), COINS["C"], ech=.977)}
