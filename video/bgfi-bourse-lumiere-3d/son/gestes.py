"""gestes.py → gestes.json : l'instant (s du film) et la place à l'écran (−1 gauche … 1 droite) de chaque geste qui a un son.
Lit les lois des plans eux-mêmes (plans/bf_*_commun.py, bf_a08_lois.py) : si un plan change ses instants, relancer ce fichier puis mix.py.
Un plan absent ou illisible : valeurs de la fiche."""
import sys, os, json, math
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../plans")
import bf_commun as K
G, NOTE = {}, []
def essai(nom, f):
    try: f()
    except Exception as e: NOTE.append("%s : %s, valeurs de la fiche" % (nom, repr(e)[:160]))
r = lambda x, n=3: round(float(x), n)
def projette(p, c, vise, foc, w=36.0):
    """abscisse à l'écran (−1 … 1) et distance d'un point ; caméra droite (sans roulis)"""
    p, c, vise = map(lambda v: np.asarray(v, float), (p, c, vise)); f = vise - c; f /= np.linalg.norm(f); d = np.cross(f, (0, 0, 1)); d /= np.linalg.norm(d); v = p - c; z = float(v @ f); return (float(v @ d) / max(z, .1) * foc / (w / 2) if z > 0 else float("nan")), float(np.linalg.norm(v)), z
# ---------------------------------------------------------------- valeurs de la fiche (repli)
G["ponton"] = [2.2, -.55]; G["etoile"] = [[1.8, .0], [4.8, -.16]]
G["lanterne"] = [5.75, -.34]; G["lampe2"] = [12.44, .1]; G["lampes"] = [[r(12.8 + 4.6 * k / 59), r(-.5 + 1.2 * k / 59, 2), 300.] for k in range(60)]
G["usine"] = [r(17.40 + .07 * k) for k in range(5)]; G["route"] = [17.72, 18.5]; G["logements"] = [18.52, .2]; G["nuage"] = 19.14
G["files"] = [[r(20.2 + .13 * k), .0] for k in range(6)]; G["titre_bvmac"] = 23.54; G["douala"] = 24.02; G["chute"] = [25.18, 26.0]
G["panneau"] = [[27.84, -.3]] * 5; G["facade"] = [[r(29.36 + .034 * k), .4] for k in range(11)]; G["frein"] = 30.4; G["feux_verts"] = [38.31, .15]; G["passe_ouvre"] = 38.20; G["coups"] = [40.66, 42.42]; G["aiguilles"] = [39.98, 40.46, 42.18, 42.235]; G["porte_verre"] = 43.99; G["loquet"] = 44.15
G["corniche"] = [r(33.0 + .28 * k / 14) for k in range(15)]; G["ligne"] = [r(33.9 + .34 * k / 17) for k in range(18)]; G["bateau"] = [[33.0, -1.0, 72.], [37.0, .4, 66.]]
G["levee"] = [[52.0, .1], [54.2, 1.0], [58.25, .2]]; G["grande_ligne"] = 55.8; G["etoiles_laiton"] = [58.86, 59.107, 59.353, 59.6]; G["corne"] = 61.2
G["nom_coque"] = 63.3; G["tableau"] = [66.89, 67.9]; G["hublots"] = [[r(69.86 + (71.07 - 69.86) * k / 23), r(-.75 + 1.5 * (k % 12) / 11, 2)] for k in range(24)]
G["volets_aube"] = [73.02, 76.70]; G["montee"] = 79.25; G["etoile_arret"] = 84.18; G["logo"] = [85.96, 86.80]
# ---------------------------------------------------------------- A03 : la rive s'allume
def a03():
    import bf_a03_commun as A
    T = A.TL.copy(); d = np.linalg.norm(A.LAMPES[:, :2] - A.SEULE[:2], axis=1); o = np.argsort(d); T[o[1]] = 12.44
    for k in range(2, 11): T[o[k]] = min(T[o[k]], 12.74 + .066 * k) if k > 2 else 12.80
    L = []
    for k in range(len(T)):
        if T[k] < 9.75 or T[k] > 19.3: continue
        x, dist, z = projette(A.LAMPES[k], *A.camera(float(T[k])))
        if z > 0 and abs(x) < 1.25: L.append([r(T[k]), r(max(-1, min(1, x)), 2), r(dist, 0), r(A.IL[k], 1)])
    L.sort(); G["lampes"] = L; x, *_ = projette(A.LAMPES[o[1]], *A.camera(12.44)); G["lampe2"] = [12.44, r(x, 2)]
    G["usine"] = [[r(t), r(projette(p, *A.camera(float(t)))[0], 2)] for t, p in zip(A.TPROJ, A.PROJ)]
    m = [[r(t), r(projette(p, *A.camera(float(t)))[0], 2)] for t, p in zip(A.TMAT, A.LMAT)]; m = sorted(q for q in m if abs(q[1]) < 1.3); G["mats"] = m; G["route"] = [m[0][0], m[-1][0]]
def a02():
    G["lanterne"] = [5.75, -.34]
def a06():
    import bf_a06_commun as A; cam = tuple(A.CAM); b = []
    for t in np.arange(31.5, 37.3, .25):
        x, y, cap, *_ = A.bateau(float(t)); e = math.radians(A.bascule(float(t))); vise = np.array(cam) + np.array((0, math.cos(e), math.sin(e))); u, d, z = projette((x, y, 2.0), cam, vise, A.FOC); b.append([r(t, 2), r(max(-1.4, min(1.4, u)), 2), r(d, 1)])
    G["bateau"] = b; tt = np.arange(32.0, 35.5, 1 / 240); c, l = zip(*[A.lampes(float(t)) for t in tt]); c, l = np.array(c), np.array(l); G["corniche"] = [r(tt[np.argmax(c[:, k] > .25)]) for k in range(c.shape[1])]; G["ligne"] = [r(tt[np.argmax(l[:, k] > .25)]) for k in range(l.shape[1])]
def a08():
    import bf_a08_lois as A; G["coups"] = [r(c) for c in A.COUPS]; G["aiguilles"] = sorted(r(t) for v in A.ORDRES.values() for t, _ in v)
    # arrivée de chaque aiguille : premier passage par sa position finale
    arr = []
    for i, nom in enumerate(("doree", "noire")):
        for t0, a in A.ORDRES[nom]:
            tt = np.arange(t0, t0 + .8, 1 / 480); v = np.array([A.aiguilles(float(t))[i] for t in tt]) - a; s = np.where(np.sign(v[:-1]) != np.sign(v[1:]))[0]; arr.append([r(tt[s[0]]) if len(s) else r(t0 + .2), nom])
    G["arrivees"] = sorted(arr)
def a12():
    import bf_a12_commun as A; tt = np.arange(52.0, 58.26, .1); z = np.array([A.z_charge(float(t)) for t in tt]); v = np.gradient(z, .1); G["levee"] = [[r(t, 2), r(q / v.max(), 3)] for t, q in zip(tt, v)]
def vue(cam, P):
    """abscisse à l'écran (−1 … 1) de points, pour une caméra {matrix, fx, shift}"""
    M = np.array(cam["matrix"]); q = (np.atleast_2d(np.asarray(P, float)) - M[:3, 3]) @ M[:3, :3]; return np.clip(2 * (q[:, 0] / np.maximum(-q[:, 2], .1) * cam["fx"] - cam.get("shift", [0, 0])[0]), -1, 1)
def a04():
    """chaque file : premier instant où sa première lampe se voit (la même loi que le plan)"""
    import bf_a04_fini as A; L = []; X = {"Gabon": .03, "Congo": .50, "Guinée équatoriale": .0, "Tchad": -.05, "Centrafrique": .41, "Cameroun": .04}       # places relevées sur les images finies
    for i, (k, p) in enumerate(A.FIL.items()):
        lg = A.trace(p)[1]; dep = 19.75 + .13 * i; N_ = int(lg / 36) + 1; al = np.random.default_rng(50 + i).random(N_ + 40)
        for t in np.arange(dep, dep + 1.6, 1 / 240):
            q = (np.arange(N_ + 40) * 36.0 + 62 * (t - dep)) % (max(lg, 1) + 36); ok = (q < A.s5(min((t - dep) / 2.55, 1)) * lg) & (q > 0) & (q < lg); e = (.7 + .6 * al)[ok] * A.pas_(q[ok], 0, 50)
            if len(e) and e.max() > .45: L.append([r(t), X.get(k, 0)]); break
    G["files"] = sorted(L)
def a05():
    import bf_a05_commun as A; B_ = A.B; tt = np.arange(27.5, 30.2, 1 / 240); pn, fc = zip(*[A.lampes(float(t)) for t in tt]); pn, fc = np.array(pn), np.array(fc); q = lambda c: [float(tt[np.argmax(c[:, k] > .30)]) for k in range(c.shape[1])]
    G["panneau"] = [[r(t), r(vue(A.camera(t), [B_.PAN[0] + (B_.PAN[1] - B_.PAN[0]) * (k + .5) / 5, B_.PAN[2], B_.PAN[4]])[0], 2)] for k, t in enumerate(q(pn))]
    G["facade"] = [[r(t), r(vue(A.camera(t), [B_.CAPI[0] + B_.LG_C * (k + .5) / 11, B_.CAPI[1], 7.4])[0], 2)] for k, t in enumerate(q(fc))]; G["frein"] = r(A.T_A)
def a07():
    import bf_a07_commun as A; tt = np.arange(38.1, 38.7, 1 / 480); t = float(tt[np.argmax([A.vert(float(q)) > .3 for q in tt])]); x = A.ecran(A.camera_port(t), A.B.SIGNAUX)[:, 0]; G["feux_verts"] = [r(t), r(2 * x.mean() - 1, 2)]; G["passe_ouvre"] = r(A.T_OUVRE)
def a13():
    import bf_a13_commun as A; G["etoiles_laiton"] = sorted(r(t) for t in A.ALLUME.values()); G["vingt_texte"] = r(A.ALLUME_T)
def a15():
    import bf_a15_commun as A; G["hublots"] = [[r(t), r(-.75 + 1.5 * (k % 12) / 11, 2)] for k, t in enumerate(A.ALLUME)]
def volets():
    """chaque volet qui tombe : instant où il claque, place à l'écran, et 1 si c'est le dernier de sa case (le même programme que l'image)"""
    import bf_volets as V; C = V.C
    for plan, noms in (("a14", ["volets_45"]), ("a16", ["volets_phase2", "volets_100"])):
        T = [t for t, _ in C.TEXTES[plan]][1:]
        for i, nom in enumerate(noms):
            L = []
            for q in V._programme(plan):
                rg, c, d, S = q[:4]
                if not (T[i] <= d < (T[i + 1] if i + 1 < len(T) else 1e9)): continue
                x = -.80 + 1.10 * c / 37; L += [[r(d + V.DUREE * j), r(x, 2), int(j == len(S) - 1)] for j in range(1, len(S))]
            G[nom] = sorted(L)
    G["tableau"] = [G["volets_45"][0][0], G["volets_45"][-1][0]]; G["volets_aube"] = [G["volets_phase2"][0][0], G["volets_100"][0][0]]
for n, f in (("a02", a02), ("a03", a03), ("a04", a04), ("a05", a05), ("a06", a06), ("a07", a07), ("a08", a08), ("a12", a12), ("a13", a13), ("a15", a15), ("volets", volets)): essai(n, f)
json.dump(G, open(H + "/gestes.json", "w"), ensure_ascii=False, indent=0)
print("lampes :", len(G["lampes"]), "de", G["lampes"][0][0], "à", G["lampes"][-1][0], "| lampadaires", len(G.get("mats", [])), G["route"], "| usine", G["usine"], "| 2e lampe", G["lampe2"])
print("bateau", G["bateau"][::3]); print("corniche", G["corniche"][0], G["corniche"][-1], "ligne", G["ligne"][0], G["ligne"][-1], "| coups", G["coups"], "aiguilles", G["aiguilles"], "arrivées", G.get("arrivees")); print("levée", G["levee"][::6])
print("files", G["files"], "| panneau", G["panneau"], "| façade", G["facade"][0], G["facade"][-1], "| feux", G["feux_verts"], "passe", G["passe_ouvre"], "| étoiles de laiton", G["etoiles_laiton"])
for k in ("volets_45", "volets_phase2", "volets_100"): print(k, len(G.get(k, [])), "volets,", (G[k][0][0], G[k][-1][0]) if k in G else "")
print("\n".join(NOTE) or "tous les plans lus")
