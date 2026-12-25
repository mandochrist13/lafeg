"""n7_semis.py : place les familles du plan n7 (venv/bin/python plans/n7_semis.py) → lib/n7/semis.npz et epreuves/n7/semis.png
Au centre, la composition faite à la main (n7_commun.FINALE) ; autour, des groupes tirés au sort (un ouvrier casqué et un à trois proches), assez serrés pour remplir le premier cadre."""
import sys, os, math, numpy as np, cv2; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
import n7_commun as K, n7_familles as FA; from scipy.spatial import cKDTree
rng = np.random.default_rng(41); CX, CY, L1, _ = K.cadre(1); L1 /= 2; H1 = L1 * 670 / 1600; VISE = 990
MOD = [[p["nom"] for p in g] for g in FA.GROUPES.values()]                                              # familles entières
DUO = [["parents_pere", "parents_fille"], ["bebe_garcon", "bebe_pere"], ["epaules_pere"], ["canne_mere", "canne_petit"], ["canne_mamie", "canne_mere"], ["attente_pere", "attente_mere"], ["pepe_pere", "pepe_petit"], ["signe_mere", "signe_pere"], ["ouvriere_mere", "ouvriere_fils"], ["ouvriere_petite", "ouvriere_mere"], ["bras_pere", "bras_mere"], ["escalier_pere", "escalier_ado"], ["couple_lui", "couple_elle"], ["ensemble_petite", "ensemble_lui"], ["ensemble_elle", "ensemble_lui"]]
FAM = [m for m in MOD if "bebe_mere" not in m]; SEULS = [["parents_pere"], ["ensemble_elle"], ["ensemble_lui"], ["pepe_pere"], ["couple_lui"], ["escalier_pere"], ["ouvriere_mere"]]; PAIRES = [["ensemble_elle", "ensemble_lui"]]
TOUS = DUO + FAM + SEULS + PAIRES
def poids(a, b, c, d): return np.r_[np.full(len(DUO), a / len(DUO)), np.full(len(FAM), b / len(FAM)), np.full(len(SEULS), c / len(SEULS)), np.full(len(PAIRES), d)]
PRES, LOIN = poids(.66, .34, .0, .0), poids(.27, .05, .56, .12)                                          # près du dernier cadre (vu au soleil) : des familles ; au loin (vu seulement sous les nuages) : surtout des ouvriers, en foule serrée PP = {p["nom"]: p for p in FA.PERSONNES}
PP = {p["nom"]: p for p in FA.PERSONNES}
OFF = [np.array([(PP[n]["x"], PP[n]["y"]) for n in m]) for m in TOUS]; OFF = [o - (o.min(0) + o.max(0)) / 2 for o in OFF]; CAS = [sum(bool(PP[n].get("casque")) for n in m) for m in TOUS]
# ------------------------------------------------ surfaces réservées : engins, conteneurs, buses, fers, tas, flaques, forêt
DEMI = {"camion": (4.9, 2.0), "pelle": (5.6, 2.4), "rouleau": (3.3, 1.7), "pickup": (3.0, 1.5), "chargeuse": (4.4, 1.9)}; R = []
for n, x, y, a in K.ENGINS: q = next(v for k, v in DEMI.items() if n.startswith(k)); R.append((x, y, *q, a))
R += [(x, y, 3.6, 1.8, a) for _, x, y, a, _ in K.CONTENEURS] + [(x, y, 3.8, 3.4, a) for x, y, a in K.BUSES] + [(x, y, 6.8, 1.4, a) for x, y, a in K.FERS] + [(x, y, r + .9, r + .9, 0) for _, x, y, r, _ in K.TAS] + [(x, y, 1.15 * a, 1.25 * b, an) for x, y, a, b, an in K.FLAQUES]
def libre(P, m=.45):
    ok = P[:, 0] < np.array([K.lisiere(float(y)) for y in P[:, 1]]) - 3.6
    for x, y, a, b, an in R: c, s = math.cos(math.radians(an)), math.sin(math.radians(an)); d = P - [x, y]; ok &= ~((np.abs(d @ [c, s]) < a + m) & (np.abs(d @ [-s, c]) < b + m))
    return ok
FIX = []
for g, x, y, a in K.FINALE:
    r = math.radians(a)
    for p in FA.membres(g): FIX.append((x + p["x"] * math.cos(r) - p["y"] * math.sin(r), y + p["x"] * math.sin(r) + p["y"] * math.cos(r), r + math.radians(p["a"]), FA.RANG[p["nom"]]))
FIX = np.array(FIX); CF = np.array([(x, y) for _, x, y, _ in K.FINALE]); gx, gy = np.meshgrid(np.arange(-70.5, 40.5, .4), np.arange(-26.5, 30.5, .4)); G = np.c_[gx.ravel(), gy.ravel()]; G = G + rng.uniform(-.2, .2, G.shape); G = G[libre(G)]
x0, x1, y0, y1 = K.VIDE; dz = np.hypot(np.maximum(np.maximum(x0 - G[:, 0], G[:, 0] - x1), 0), np.maximum(np.maximum(y0 - G[:, 1], G[:, 1] - y1), 0)); pr_ = np.min(np.linalg.norm(G[:, None] - FIX[None, -5:, :2], axis=2), 1); _e = .55 + np.where(G[:, 1] > y1, .35, .75) * np.clip(np.sin(1.05 * G[:, 0] + .7) * .6 + np.sin(2.3 * G[:, 0] + 1.3 * G[:, 1]) * .5 - .1, 0, 1); ok_ = (dz > _e) & (pr_ > 1.5); G, dz = G[ok_], dz[ok_]                       # bord irrégulier : on ne doit pas voir la place gardée aux ombres
_b = np.random.default_rng(3).random((12, 24)).astype(np.float32); _b = cv2.resize(_b, None, fx=40, fy=40, interpolation=cv2.INTER_CUBIC); v = _b[np.clip(((G[:, 1] + 36) / 72 * (_b.shape[0] - 1)).astype(int), 0, _b.shape[0] - 1), np.clip(((G[:, 0] + 72) / 144 * (_b.shape[1] - 1)).astype(int), 0, _b.shape[1] - 1)]
u = np.clip(dz / 9, 0, 1); u = u * u * (3 - 2 * u); w = (.62 + .38 * u) * np.clip(.30 + 1.40 * v, .42, 1.45) * (1 + .55 * np.exp(-((G[:, 0] + 12) / 20) ** 2 - ((G[:, 1] - 2) / 13) ** 2) + .42 * np.exp(-((G[:, 0] - 18) / 8) ** 2 - (G[:, 1] / 9) ** 2) + .30 * np.exp(-(G[:, 0] / 13) ** 2 - ((G[:, 1] - 7.5) / 3.5) ** 2))                    # la foule s'éclaircit doucement vers le centre, et par endroits ailleurs


def essai(N):
    r = np.random.default_rng(7); C = G[r.choice(len(G), N, False, w / w.sum())]
    for it in range(14):                                                                                   # Lloyd pondéré : des intervalles réguliers en moyenne, jamais alignés
        i = cKDTree(np.r_[C, CF]).query(G)[1]; m = np.bincount(i, w, N + len(CF))[:N]; s = np.stack([np.bincount(i, w * G[:, q], N + len(CF))[:N] for q in (0, 1)], 1); C = np.where(m[:, None] > 0, s / np.maximum(m, 1e-9)[:, None], C)
    C = C + r.normal(0, .30, C.shape); D = cKDTree(C); V = D.query(C, 9)[1]; T = np.full(N, -1)
    for i in np.argsort(np.hypot(*C.T)): e_ = float(np.clip((max(abs(C[i, 0]) - 13, (abs(C[i, 1]) - 6.5) * 1.5) - 3) / 5, 0, 1)); p = PRES * (1 - e_) + LOIN * e_; q = [T[j] for j in V[i] if T[j] >= 0]; p[q] *= .15; T[i] = r.choice(len(TOUS), p=p / p.sum())
    A = np.radians(r.normal(0, 13, N).clip(-26, 26)) + math.pi * ((r.random(N) < .38) & (np.maximum(np.abs(C[:, 0]) / 20, np.abs(C[:, 1]) / 10) > 1)); gid = np.concatenate([np.full(len(OFF[t]), i) for i, t in enumerate(T)]); loc = np.concatenate([OFF[t] for t in T]); ca, sa = np.cos(A)[gid], np.sin(A)[gid]; loc = np.c_[loc[:, 0] * ca - loc[:, 1] * sa, loc[:, 0] * sa + loc[:, 1] * ca]
    for it in range(70):                                                                                   # chacun garde sa place : au moins 0,68 m entre deux personnes de groupes différents
        P = C[gid] + loc; Q = np.r_[P, FIX[:, :2]]; pr = cKDTree(Q).query_pairs(.68, output_type="ndarray"); g2 = np.r_[gid, np.full(len(FIX), -1)]; pr = pr[g2[pr[:, 0]] != g2[pr[:, 1]]]
        if not len(pr): break
        d = Q[pr[:, 0]] - Q[pr[:, 1]]; l = np.maximum(np.linalg.norm(d, axis=1), 1e-3); f = (d / l[:, None]) * (.70 - l)[:, None] * .5
        for k, sg in ((0, 1), (1, -1)): gg = g2[pr[:, k]]; ok = gg >= 0; np.add.at(C, gg[ok], sg * f[ok] * .8)
    P = C[gid] + loc; bon = np.ones(N, bool); bon[np.unique(gid[~libre(P, .15)])] = False; k = bon[gid]; num = np.concatenate([[FA.RANG[n] for n in TOUS[t]] for t in T]); rz = A[gid] + np.radians([FA.PERSONNES[n]["a"] for n in num])
    P, rz, num, gid = np.r_[P[k], FIX[:, :2]], np.r_[rz[k], FIX[:, 2]], np.r_[num[k], FIX[:, 3]].astype(int), np.r_[gid[k], np.concatenate([np.full(len(FA.membres(g)), (9000 if g[0] == "+" else 10000) + j) for j, (g, *_) in enumerate(K.FINALE)])]; cas = np.array([bool(FA.PERSONNES[n].get("casque")) for n in num]); vu = (np.abs(P[:, 0] - CX) < L1) & (np.abs(P[:, 1] - CY) < H1); return P, rz, num, gid, cas, int((cas & vu).sum())


def resserrer():
    """garde la foule validée (plans/n7_semis_base.npz), y remet les groupes de K.FINALE et comble les trous contre la place réservée : le centre cesse de ressembler à une scène vide"""
    S = np.load(H + "/n7_semis_base.npz"); k = S["gid"] < 9000; P, rz, num, gid = S["P"][k], S["rz"][k], S["num"][k], S["gid"][k]; r = np.random.default_rng(23); x0, x1, y0, y1 = K.SERRE; J = [t for t in range(len(TOUS)) if len(TOUS[t]) <= 2 and CAS[t] and TOUS[t] != ["epaules_pere"]]
    g = np.stack(np.meshgrid(np.arange(-24., 24., .22), np.arange(-15.5, 13., .22)), -1).reshape(-1, 2); g = g + r.uniform(-.1, .1, g.shape); d = np.hypot(np.maximum(np.maximum(x0 - g[:, 0], g[:, 0] - x1), 0), np.maximum(np.maximum(y0 - g[:, 1], g[:, 1] - y1), 0)); rec = 1.5 * np.clip(.5 + .5 * np.sin(.95 * g[:, 0] + 1.9) * np.where(np.abs(g[:, 1] + 1.5) > 6.3, 1, 0) + .5 * np.sin(1.25 * g[:, 1] + np.where(g[:, 0] > 0, .4, 2.2)) * np.where(np.abs(g[:, 1] + 1.5) > 6.3, 0, 1), 0, 1); q = (d > rec) & libre(g, .1); g, d = g[q], d[q]; n = 0
    seuil = 1.30 + .060 * np.clip(d - .5, 0, 9) + .28 * np.sin(1.3 * g[:, 0] + .8) * np.sin(1.1 * g[:, 1] + 2.) + np.where(d > 7.5, 9., 0.)                                              # écart voulu entre voisins : serré au bord de la place, comme ailleurs à 5 m, irrégulier
    for _ in range(4000):
        e = cKDTree(np.r_[P, FIX[:, :2]]).query(g)[0] - seuil; e = e + r.normal(0, .10, len(e)); i = int(np.argmax(e))
        if e[i] < 0: break
        for _t in range(12):
            t = int(r.choice(J)); 
            if len(TOUS[t]) > 1 and r.random() < .35: continue
            a = math.radians(float(np.clip(r.normal(0, 13), -26, 26))); L = OFF[t] @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) + g[i]; m = cKDTree(np.r_[P, FIX[:, :2]]).query(L)[0].min(); dd = ((L[:, 0] < x0) | (L[:, 0] > x1) | (L[:, 1] < y0) | (L[:, 1] > y1)).all()
            if m > .74 and dd and libre(L, .1).all(): break
        else: seuil[i] = 99.; continue
        nn = np.array([FA.RANG[q] for q in TOUS[t]]); P = np.r_[P, L]; num = np.r_[num, nn]; rz = np.r_[rz, a + np.radians([FA.PERSONNES[q]["a"] for q in nn])]; gid = np.r_[gid, np.full(len(L), 6000 + n)]; n += 1
    b = len(S["P"][k]); gf = np.concatenate([np.full(len(FA.membres(g)), (9000 if g[0] == "+" else 10000) + j) for j, (g, *_) in enumerate(K.FINALE)]); ins = lambda A, F_: np.concatenate([A[:b], F_, A[b:]])                # les ajouts à la fin : tailles et couleurs tirées au sort ne changent pour personne d'autre
    P, rz, num, gid = ins(P, FIX[:, :2]), ins(rz, FIX[:, 2]), ins(num, FIX[:, 3]).astype(int), ins(gid, gf); cas = np.array([bool(FA.PERSONNES[q].get("casque")) for q in num]); np.savez(H + "/n7_semis.npz", P=P, rz=rz, num=num, gid=gid, casque=cas)
    vu = (np.abs(P[:, 0] - CX) < L1) & (np.abs(P[:, 1] - CY) < H1); print("ajoutés : %d groupes, %d personnes ; %d casques dans le premier cadre, %d personnes" % (n, int((gid[gid < 9000] >= 6000).sum()), int((cas & vu).sum()), len(P)))


if __name__ == "__main__" and "base" not in sys.argv: resserrer(); sys.exit()
if __name__ == "__main__":                                                                             # « base » : refait toute la foule (elle remplace alors la foule validée)
    a, b, best = 600, 1700, None
    for _ in range(9):
        N = (a + b) // 2; r = essai(N); print(N, "groupes →", r[-1], "casques dans le premier cadre,", len(r[0]), "personnes", flush=True); best = r if best is None or abs(r[-1] - VISE) < abs(best[-1] - VISE) else best; a, b = (N, b) if r[-1] < VISE else (a, N)
    P, rz, num, gid, cas, vus = best; np.savez(H + "/n7_semis_base.npz", P=P, rz=rz, num=num, gid=gid, casque=cas); d = np.sort(cKDTree(P[cas]).query(P[cas], 2)[0][:, 1]); print("retenu : %d casques visibles, %d personnes ; casque le plus proche : médiane %.2f m, moyenne %.2f m" % (vus, len(P), np.median(d), d.mean()))
    e = 13.; im = np.full((int(72 * e), int(144 * e), 3), (60, 90, 150), np.uint8); px = lambda x, y: (int((x + 72) * e), int((36 - y) * e))
    for (x, y), c in zip(P, cas): cv2.circle(im, px(x, y), 3 if not c else 4, (40, 40, 60) if not c else (120, 235, 250), -1, cv2.LINE_AA)
    for x, y, a_, b_, an in R: q = cv2.boxPoints(((float((x + 72) * e), float((36 - y) * e)), (2 * a_ * e, 2 * b_ * e), -float(an))); cv2.polylines(im, [q.astype(int)], True, (0, 0, 0), 1)
    cv2.rectangle(im, px(CX - L1, CY + H1), px(CX + L1, CY - H1), (255, 255, 255), 2); cv2.rectangle(im, px(-10, 4.2), px(10, -4.2), (255, 255, 255), 1); cv2.imwrite(H + "/../epreuves/n7/semis.png", im)
