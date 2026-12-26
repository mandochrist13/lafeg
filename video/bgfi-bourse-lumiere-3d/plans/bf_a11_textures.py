"""bf_a11_textures.py : la carte marine de A11, dessinée pour le film (côte inventée, aucun nom, aucun chiffre). À lancer une fois : venv/bin/python plans/bf_a11_textures.py → lib/bf/a11_carte.png (couleur), a11_papier.png (R : relief fin, V : usure des plis et des bords, B : encre), a11_regle.png (graduations).
Repère de la carte, en cm : U vers la droite, V vers le haut ; la feuille va de U 23 à 95 et de V 24 à 72 (72 x 48 cm). La mer est bleue à gauche, la terre sauge à droite ; à cheval sur la côte, une rose des vents au dessin exact de l'étoile du logo.
Le détail caché : c'est déjà le logo. Trois routes partent du même point ; la route choisie (trait plein) va vers la terre en descendant un peu."""
import os, sys, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import bf_commun as K
U0, U1, V0, V1 = 23., 95., 24., 72.; PC = 72; W, HH = int((U1 - U0) * PC), int((V1 - V0) * PC)                  # points par cm
ROSE, R_ROSE = (54.0, 36.9), 2.45; DEPART = (31.6, 36.2); PLIS_U, PLIS_V = (42.5, 61.6, 80.), (40.2, 56.)
ROUTES = {"choisie": [DEPART, (38.4, 35.9), (45.6, 33.3), (52.75, 32.55)], "haute": [DEPART, (37., 38.0), (43.5, 40.4), (51.5, 42.3)], "basse": [DEPART, (36.2, 33.2), (43.2, 30.5), (51.0, 29.0)]}
def bezier(P, n=400): t = np.linspace(0, 1, n)[:, None]; a, b, c, d = (np.array(p, float) for p in P); return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d
if __name__ == "__main__":
    import cv2
    g = np.random.default_rng(11); f32 = np.float32; px = lambda p: np.stack([(np.asarray(p, float)[..., 0] - U0) * PC, (V1 - np.asarray(p, float)[..., 1]) * PC], -1)
    def bruit(cm, octaves=1, att=.5, gr=g):
        """bruit lissé, taille des taches en cm, écart type 1"""
        s = np.zeros((HH, W), f32); a = 1.
        for _ in range(octaves): h, w = max(4, int((V1 - V0) / cm) + 3), max(4, int((U1 - U0) / cm) + 3); s += a * cv2.resize(gr.normal(size=(h, w)).astype(f32), (W, HH), interpolation=cv2.INTER_CUBIC); a *= att; cm /= 2.1
        return s / s.std()
    U = (np.arange(W, dtype=f32) / PC + U0)[None]; V = (V1 - np.arange(HH, dtype=f32) / PC)[:, None]
    # ---------------------------------------------------------------- la côte : ligne de niveau d'un relief inventé
    xc = 53.7 + .75 * np.sin((V - 30) / 3.1) + .42 * np.sin((V - 12) / 1.63 + 1) + 1.05 * np.exp(-((V - 32.5) / .85) ** 2) - .75 * np.exp(-((V - 34.6) / .60) ** 2) + 2.2 * np.sin((V - 47) / 9.) * (V > 44) * np.clip((V - 44) / 8, 0, 1)
    h = (U - xc) + .26 * bruit(3.0) + .15 * bruit(1.2) + .075 * bruit(.55) + .035 * bruit(.24)
    for cu, cv, r in ((39.6, 30.4, .62), (41.0, 29.75, .33), (46.6, 37.6, .30), (47.5, 37.9, .20), (35.5, 42.3, .5), (33.9, 28.1, .42)): h = np.maximum(h, 1.25 * (r - np.hypot((U - cu) * .85, V - cv)) + (.30 * bruit(max(.45, r * 1.1), gr=np.random.default_rng(int(cu * 10))) + .13 * bruit(max(.2, r * .4), gr=np.random.default_rng(int(cv * 10)))) * r * np.exp(-((U - cu) ** 2 + (V - cv) ** 2) / (3 * r) ** 2))
    terre = (h > 0).astype(np.uint8); n_, lab, st, _ = cv2.connectedComponentsWithStats(terre); terre = np.isin(lab, [k for k in range(1, n_) if st[k, 4] > 180]).astype(np.uint8); n_, lab, st, _ = cv2.connectedComponentsWithStats(1 - terre); terre = 1 - np.isin(lab, [k for k in range(1, n_) if st[k, 4] > 900]).astype(np.uint8); del lab
    large = cv2.distanceTransform(1 - terre, cv2.DIST_L2, 5) / PC; inter = cv2.distanceTransform(terre, cv2.DIST_L2, 5) / PC                            # distance à la côte, en cm
    # ---------------------------------------------------------------- encre : une seule couche d'opacité ; couleurs posées en aplats de graveur
    encre, bleu = np.zeros((HH, W), f32), np.zeros((HH, W), f32)
    def trait(P, mm, dest, a=1., tirets=None, tremble=.010, gr=g):
        """ligne en cm, épaisseur en mm, un peu irrégulière comme un trait de plume ; tirets : (plein, vide) en cm"""
        P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(2, int(d[-1] / .035)); s = np.linspace(0, d[-1], n); Q = np.stack([np.interp(s, d, P[:, k]) for k in (0, 1)], 1); w = np.interp(s, np.linspace(0, d[-1], max(3, int(d[-1] / .5) + 2)), gr.normal(0, 1, max(3, int(d[-1] / .5) + 2))); Q = Q + tremble * w[:, None] * .6; q = px(Q)
        i0, i1 = np.maximum(np.floor(q.min(0) - 14).astype(int), 0), np.ceil(q.max(0) + 14).astype(int); i1 = np.minimum(i1, (W, HH))
        if (i1 <= i0).any(): return
        m = np.zeros((i1[1] - i0[1], i1[0] - i0[0]), np.uint8); ok = np.ones(n, bool) if tirets is None else (s % sum(tirets)) < tirets[0]; e = np.clip(mm / 10 * PC * (1 + (.10 if mm > .3 else .14) * w * (tremble > 0)), .8, None); q = q - i0
        if mm > .28:      # trait large : un ruban plein, bords continus
            dq = np.gradient(q, axis=0); dq /= np.linalg.norm(dq, axis=1, keepdims=True) + 1e-9; nq = np.stack([-dq[:, 1], dq[:, 0]], 1) * e[:, None] / 2; bo = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0])); 
            for a_, b_ in zip(bo[::2], bo[1::2]):
                if b_ - a_ > 1: cv2.fillPoly(m, [np.round(np.r_[(q + nq)[a_:b_], (q - nq)[a_:b_][::-1]] * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
            ok[:] = False
        q = np.round(q * 16).astype(np.int32)
        for i in range(n - 1):
            if ok[i]: cv2.line(m, tuple(int(x) for x in q[i]), tuple(int(x) for x in q[i + 1]), 255, max(1, int(round(float(e[i])))), cv2.LINE_AA, 4)
        s_ = dest[i0[1]:i1[1], i0[0]:i1[0]]; np.maximum(s_, m.astype(f32) / 255 * a * min(1., mm / 10 * PC), out=s_)
    def niveau(ch, v, mm, dest, a, mini=60):
        """ligne de niveau d'un champ, dessinée au trait"""
        cs, _ = cv2.findContours((ch > v).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE); m = np.zeros((HH, W), np.uint8); e = max(1, int(round(mm / 10 * PC)))
        for c in cs:
            if len(c) > mini: c = c[:, 0].astype(f32); c = cv2.GaussianBlur(c, (1, 9), 2., borderType=cv2.BORDER_REPLICATE) if len(c) > 12 else c; cv2.polylines(m, [np.round(c * 16).astype(np.int32)], False, 255, e, cv2.LINE_AA, 4)
        m[:, :2] = m[:, -2:] = 0; m[:2] = m[-2:] = 0; np.maximum(dest, m.astype(f32) / 255 * a, out=dest)
    niveau(terre.astype(f32), .5, .34, encre, 1.)
    for i, d in enumerate((.075, .165, .27, .39, .53, .69, .87, 1.07)): niveau(large + .010 * bruit(.8), d, .14, bleu, .80 - .085 * i, 200)            # filets d'eau le long de la côte
    pe = cv2.GaussianBlur(cv2.resize(large, (W // 8, HH // 8), interpolation=cv2.INTER_AREA), (0, 0), 1.15 * PC / 8); pe = cv2.resize(pe, (W, HH), interpolation=cv2.INTER_CUBIC); q = np.clip((large - .4) / 1.6, 0, 1); prof = large * (1 - q) + pe * q; del pe, q; prof += .55 * bruit(4.) * np.clip(large / 5, 0, 1) + .18 * bruit(1.5) * np.clip(large / 3, 0, 1)
    for d, a in ((2.4, .55), (4.6, .55), (8.0, .5), (12.5, .45)): niveau(prof, d, .17, bleu, a, 500)
    # la terre : courbes de relief au trait fin, rivières, petits arbres, chemins, un village au fond de la baie
    al = np.minimum(inter, 4.5) * .50 + 1.1 * bruit(3.4, 2) + .28 * bruit(1.1); al *= np.clip(inter / 2.5, 0, 1) ** .7; sep = np.zeros((HH, W), f32)
    for v in np.arange(.7, 9, .62): niveau(al, v, .12, sep, .50, 160)
    riv = np.zeros((HH, W), f32)
    for P in ([(53.9, 32.9), (55.6, 33.5), (57.2, 33.1), (59.5, 34.4), (62.5, 34.0), (66, 35.6), (72, 35.2), (80, 37)], [(59.5, 34.4), (60.8, 35.9), (63.0, 37.2), (64.4, 39.6)], [(52.6, 27.2), (56, 27.0), (59, 25.9), (63, 26.3)], [(55, 46), (59, 47), (64, 46.2), (70, 49)]): C = np.array(P); q = np.linspace(0, len(P) - 1, 200); Q = np.stack([np.interp(q, range(len(P)), C[:, k]) for k in (0, 1)], 1); Q = cv2.GaussianBlur(Q.astype(f32), (1, 41), 9, borderType=cv2.BORDER_REPLICATE) + np.stack([.09 * np.sin(q * 9), .09 * np.sin(q * 7 + 1)], 1); trait(Q, .30, riv, .95)
    np.maximum(bleu, riv * terre, out=bleu); del riv
    for P in ([(55.2, 32.0), (56.8, 31.0), (60.5, 30.6), (64, 29.0), (70, 28.6)], [(56.8, 31.0), (57.9, 28.4), (57.2, 25.0)]): C = np.array(P); q = np.linspace(0, len(P) - 1, 160); Q = np.stack([np.interp(q, range(len(P)), C[:, k]) for k in (0, 1)], 1); Q = cv2.GaussianBlur(Q.astype(f32), (1, 41), 9, borderType=cv2.BORDER_REPLICATE); trait(Q, .16, sep, .8, (.22, .10))
    for _ in range(900):
        x, y = g.uniform(55, 94), g.uniform(24.6, 71); i, j = int((V1 - y) * PC), int((x - U0) * PC)
        if inter[i, j] > .8 and math.sin(x * .9 + 2 * math.sin(y * .5)) + math.sin(y * 1.1 + 1.3 * math.sin(x * .7)) > .55: r = g.uniform(.055, .085); a = np.linspace(-.3, math.pi + .3, 9); trait(np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1), .11, sep, .85, tremble=.002); trait([(x, y - r), (x, y - .2 * r)], .11, sep, .8, tremble=0)
    for _ in range(46): x, y = 55.0 + abs(g.normal(0, .5)), 32.45 + g.normal(0, .5); a = g.normal(.2, .5); r = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]); P = np.array([(-1, -.7), (1, -.7), (1, .7), (-1, .7)]) * g.uniform(.030, .060) @ r + (x, y); cv2.fillPoly(encre, [np.round(px(P) * 16).astype(np.int32)], 1., cv2.LINE_AA, 4) if inter[int((V1 - y) * PC), int((x - U0) * PC)] > .08 else None
    # la mer : lignes de vent depuis la rose, quadrillage, balises, roches, ancres
    vent = np.zeros((HH, W), f32)
    for k in range(32): a = k * math.pi / 16; trait([np.array(ROSE) + R_ROSE * 1.36 * np.array((math.cos(a), math.sin(a))), np.array(ROSE) + 75 * np.array((math.cos(a), math.sin(a)))], .13 if k % 2 else .18, vent, .50 if k % 2 else .72, tremble=0)
    for u in np.arange(30., 95, 10.): trait([(u, V0 + 1.7), (u, V1 - 1.7)], .11, vent, .75, tremble=0)
    for v in np.arange(28., 72, 10.): trait([(U0 + 1.7, v), (U1 - 1.7, v)], .11, vent, .75, tremble=0)
    def croix(x, y, r=.075): [trait([(x - r * c, y - r * s), (x + r * c, y + r * s)], .16, encre, .9, tremble=.003) for c, s in ((1, 0), (0, 1))]
    for x, y in ((40.4, 31.1), (40.8, 31.0), (39.0, 29.7), (46.0, 37.2), (48.1, 38.3), (51.6, 30.9), (50.9, 34.2), (35.0, 41.6), (52.3, 28.0)): croix(x, y); a = np.linspace(0, 6.3, 40); trait(np.stack([x + .17 * np.cos(a), y + .15 * np.sin(a)], 1), .13, encre, .8, (.035, .035), .002)
    def ancre(x, y, r=.26): a = np.linspace(math.pi * 1.12, math.pi * 1.88, 18); trait([(x, y + r), (x, y - r)], .22, encre, .9, tremble=.004); trait([(x - .5 * r, y + .58 * r), (x + .5 * r, y + .58 * r)], .22, encre, .9, tremble=.004); trait(np.stack([x + .85 * r * np.cos(a), y - .12 * r + .9 * r * np.sin(a)], 1), .24, encre, .9, tremble=.004); a = np.linspace(0, 6.3, 16); trait(np.stack([x + .13 * r * np.cos(a), y + 1.13 * r + .13 * r * np.sin(a)], 1), .16, encre, .9, tremble=0)
    ancre(37.3, 39.7); ancre(45.9, 27.2)
    for x, y in ((49.6, 31.3), (47.9, 34.9), (43.4, 37.4), (36.6, 31.2)): P = np.array([(-.10, 0), (.10, 0), (0, .24)]) + (x, y); cv2.fillPoly(encre, [np.round(px(P) * 16).astype(np.int32)], .95, cv2.LINE_AA, 4); trait([(x - .17, y), (x + .17, y)], .15, encre, .9, tremble=0); trait([(x, y + .22), (x + .02, y + .40)], .14, encre, .9, tremble=0)
    # les trois routes
    route = np.zeros((HH, W), f32); trait(bezier(ROUTES["haute"]), .52, encre, .92, (.36, .20)); trait(bezier(ROUTES["basse"]), .52, encre, .92, (.36, .20)); trait(bezier(ROUTES["choisie"]), 1.05, route, 1., tremble=.006); a = np.linspace(0, 2 * math.pi, 60)
    for (x, y), d, m, e in ((ROUTES["choisie"][-1], route, .92, .46), (ROUTES["haute"][-1], encre, .5, .34), (ROUTES["basse"][-1], encre, .5, .34)): trait(np.stack([x + e * np.cos(a), y + e * np.sin(a)], 1), m, d, 1., tremble=.004)
    x, y = ROUTES["choisie"][-1]; cv2.circle(route, tuple(int(v) for v in np.round(px((x, y)) * 16)), int(.13 * PC * 16), 1., -1, cv2.LINE_AA, 4)
    x, y = DEPART; trait(np.stack([x + .30 * np.cos(a), y + .30 * np.sin(a)], 1), .5, encre, 1., tremble=.004); cv2.circle(encre, tuple(int(v) for v in np.round(px((x, y)) * 16)), int(.11 * PC * 16), 1., -1, cv2.LINE_AA, 4)
    # ---------------------------------------------------------------- la rose des vents : l'étoile du logo, exactement
    blanc, ombre = np.zeros((HH, W), f32), np.zeros((HH, W), f32); E = K.ETOILE * R_ROSE + ROSE; c = tuple(int(v) for v in np.round(px(ROSE) * 16))
    for r, m in ((1.18, .20), (1.235, .34)): cv2.circle(encre, c, int(R_ROSE * r * PC * 16), .95, max(1, int(round(m / 10 * PC))), cv2.LINE_AA, 4)
    for k in range(64): a = k * math.pi / 32; r0, r1 = (1.08 if k % 2 == 0 else 1.13) * R_ROSE, 1.18 * R_ROSE; trait([np.array(ROSE) + r0 * np.array((math.cos(a), math.sin(a))), np.array(ROSE) + r1 * np.array((math.cos(a), math.sin(a)))], .20 if k % 8 == 0 else .13, encre, .95, tremble=0)
    cv2.fillPoly(blanc, [np.round(px(E) * 16).astype(np.int32)], 1., cv2.LINE_AA, 4)
    for k in range(0, 16, 2): P = np.array([E[k], E[(k + 1) % 16], ROSE]); cv2.fillPoly(ombre, [np.round(px(P) * 16).astype(np.int32)], 1., cv2.LINE_AA, 4)
    for d in (encre, bleu, vent, sep): d *= 1 - blanc
    for k in range(16): trait([E[k], E[(k + 1) % 16]], .20, encre, .95, tremble=0)
    for k in range(0, 16, 2): trait([E[k], ROSE], .13, encre, .85, tremble=0)
    # ---------------------------------------------------------------- le cadre : double filet et échelle à cases
    e = int(1.62 * PC); encre[:e] = encre[-e:] = 0; encre[:, :e] = encre[:, -e:] = 0
    for e, m in ((1.05, .5), (1.32, .16), (1.62, .24)): trait([(U0 + e, V0 + e), (U1 - e, V0 + e), (U1 - e, V1 - e), (U0 + e, V1 - e), (U0 + e, V0 + e)], m, encre, .95, tremble=0)
    for k in range(200):
        if k % 2: continue
        for x0, y0, x1, y1 in ((U0 + 1.62 + k * .5, V0 + 1.32, U0 + 1.62 + k * .5 + .5, V0 + 1.62), (U0 + 1.62 + k * .5, V1 - 1.62, U0 + 1.62 + k * .5 + .5, V1 - 1.32), (U0 + 1.32, V0 + 1.62 + k * .5, U0 + 1.62, V0 + 1.62 + k * .5 + .5), (U1 - 1.62, V0 + 1.62 + k * .5, U1 - 1.32, V0 + 1.62 + k * .5 + .5)):
            if x1 <= U1 - 1.3 and y1 <= V1 - 1.3: a, b = px((x0, y1)), px((x1, y0)); cv2.rectangle(encre, tuple(int(v) for v in np.round(a)), tuple(int(v) for v in np.round(b)), .92, -1)
    # ---------------------------------------------------------------- couleurs
    C3 = lambda *c: np.float32(c); im = np.empty((HH, W, 3), f32); im[:] = C3(240, 233, 216)
    def pose(a, c):
        for k in range(3): im[..., k] += (c[k] - im[..., k]) * a
    S_ = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1); mar = np.zeros((HH, W), f32); e = int(1.62 * PC); mar[e:-e, e:-e] = 1; mer = (1 - terre) * mar; adou = lambda x: cv2.GaussianBlur(x.astype(f32), (0, 0), 1.1); lav = 1 + .10 * bruit(2.2, 3)
    pose(adou(mer) * .86 * lav, (190, 216, 222))
    for d, c in ((2.4, (164, 201, 213)), (4.6, (138, 184, 202)), (8.0, (112, 166, 190)), (12.5, (90, 149, 178))): pose(adou((prof > d) * mer) * .88 * lav, c)
    pose(adou(terre * mar) * .94 * lav, (209, 216, 178))
    for d, c in ((1.2, (200, 207, 165)), (2.4, (193, 201, 158)), (3.6, (186, 195, 151))): pose(adou((al > d) * terre * mar) * .8, c)
    ol = np.clip(1 - np.abs(large - .02) / .10, 0, 1) * (1 - terre) * mar; pose(ol * .35, (232, 222, 190))                                        # l'estran
    pose(vent * mar * .62, (58, 96, 116)); pose(sep * mar * .80, (112, 104, 62)); pose(bleu * mar * .88, (30, 92, 124)); pose(blanc, (250, 247, 238)); pose(ombre * blanc * .26, (120, 150, 164)); grain = 1 - .22 * np.clip(bruit(.030), 0, 2) / 2; pose(encre * .93 * grain, (26, 38, 50)); pose(route * .96 * grain, (8, 58, 92))
    # ---------------------------------------------------------------- le papier : fibres, jaunissement, rousseurs, plis usés, bords fatigués
    bd = np.minimum(np.minimum(U - U0, U1 - U), np.minimum(V - V0, V1 - V)); im *= (1 - .030 * np.clip(bruit(5., 3), -2, 2) - .014 * bruit(.06) - .010 * bruit(.03))[..., None]; jau = np.clip(np.exp(-bd / 1.3) * .9 + .10 * np.clip(bruit(7.), 0, 2), 0, 1) * .26; im *= 1 - jau[..., None] * C3(.10, .22, .50)
    ro = np.zeros((HH, W), f32)
    for _ in range(130): x, y, r = g.uniform(U0, U1), g.uniform(V0, V1), g.uniform(.02, .14); cv2.circle(ro, tuple(int(v) for v in px((x, y))), max(1, int(r * PC)), float(g.uniform(.2, .8)), -1, cv2.LINE_AA)
    ro = cv2.GaussianBlur(ro, (0, 0), 3.); pose(ro * .30, (170, 120, 60))
    us = np.zeros((HH, W), f32)
    for u in PLIS_U: d = np.abs(U - u + .012 * bruit(1.2)); us = np.maximum(us, np.exp(-(d / (.016 + .010 * np.clip(bruit(.9, 2), -1, 2))) ** 2) * np.clip(.34 + .34 * bruit(.16, 3) + .22 * bruit(2.2), 0, 1.)); im *= (1 - .045 * np.exp(-(d / .30) ** 2))[..., None]
    for v in PLIS_V: d = np.abs(V - v + .012 * bruit(1.3)); us = np.maximum(us, np.exp(-(d / (.016 + .010 * np.clip(bruit(.9, 2), -1, 2))) ** 2) * np.clip(.34 + .34 * bruit(.16, 3) + .22 * bruit(2.2), 0, 1.)); im *= (1 - .045 * np.exp(-(d / .30) ** 2))[..., None]
    for u in PLIS_U:
        for v in PLIS_V: us = np.maximum(us, np.exp(-(np.hypot(U - u, V - v) / .10) ** 2) * np.clip(.8 + .4 * bruit(.2), 0, 1))
    us = np.maximum(us, np.exp(-bd / .06) * np.clip(.6 + .5 * bruit(.5, 2), 0, 1)); us = np.clip(us, 0, 1); pose(us * .82, (244, 238, 222)); q = np.clip(bruit(1.1, 3) - 1.9, 0, 1) * (1 - terre * .3); pose(q * .10, (120, 96, 60))
    cv2.imwrite(K.LIB + "/bf/a11_carte.png", np.clip(im, 0, 255)[..., ::-1].astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 3]); rel = np.clip(128 + 26 * bruit(.045) + 16 * bruit(.12) + 14 * bruit(.5), 0, 255); cv2.imwrite(K.LIB + "/bf/a11_papier.png", np.stack([np.clip(encre + route + .5 * bleu, 0, 1) * 255, us * 255, rel], -1).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 3])
    # ---------------------------------------------------------------- graduations de la règle : 30 cm x 2,7 cm, sans chiffres
    w, h_ = 7200, 648; r = np.zeros((h_, w), np.uint8); q = w / 300.
    for k in range(4, 297): l = 5.0 if k % 10 == 0 else 3.7 if k % 5 == 0 else 2.4; x = k * q; cv2.line(r, (int(round(x * 16)), int((h_ - .9 * q) * 16)), (int(round(x * 16)), int((h_ - (.9 + l) * q) * 16)), 255, 9 if k % 10 == 0 else 7, cv2.LINE_AA, 4)
    cv2.imwrite(K.LIB + "/bf/a11_regle.png", r); a = np.clip(im, 0, 255)[..., ::-1].astype(np.uint8); cv2.imwrite(K.RACINE + "/epreuves/bf_a11_carte.jpg", cv2.resize(a, (1728, 1152), interpolation=cv2.INTER_AREA), [1, 90]); y0, x0 = int((V1 - 44) * PC), int((30 - U0) * PC); cv2.imwrite(K.RACINE + "/epreuves/bf_a11_cadre.jpg", cv2.resize(a[y0:y0 + int(15.9 * PC), x0:x0 + 38 * PC], (1920, 804), interpolation=cv2.INTER_AREA), [1, 92]); print("TERMINE carte", im.shape, "mer", float(mer.mean()))
