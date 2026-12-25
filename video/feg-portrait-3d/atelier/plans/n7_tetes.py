"""n7_tetes.py : reprend au chargement la silhouette de chaque personne du plan n7 (sans rien refabriquer).
Le soleil est bas (30°) : une tête ordinaire donne une ombre deux fois et demie plus haute que large, en ogive. Vue exactement d'en haut, la hauteur ne se voit pas : on tasse donc un peu
les corps, davantage les têtes, et on les renverse vers le soleil (x et y ne bougent pas). Dans l'ombre, les crânes sont ronds et les casques montrent leur calotte et leur bord.
reprendre(d, angle) : d = contenu d'un p_<nom>.npz, angle = cap de la personne dans son groupe (degrés) → d["v2"], d["d2"] (positions et formes clés corrigées)."""
import math, numpy as np
CORPS, S_TETE, S_CASQUE = .90, .66, .68                                  # tassement vertical du corps, de la tête, du casque
PENTE, PENTE_C = .50, .53                                                # renversement vers le soleil (1/1,73 = 0,577 : le bord du casque serait vu exactement par la tranche)
BORD, VISIERE, LARGE = .022, .014, 1.08                                  # bord et visière en plus (m) ; casque un peu plus large
COU, COU_C = .035, .050                                                  # la tête remonte d'autant (m) : le cou se lit entre le menton et les épaules


def matiere_sommets(d):
    m = np.full(len(d["v"]), -1, np.int32); m[d["li"]] = np.repeat(d["mt"].astype(np.int32), d["lt"]); return m


def reprendre(d, angle=0.):
    if "v2" in d: return d["v2"], d["d2"]
    v = d["v"].astype(np.float64); D = d["d"].astype(np.float64); rp = d["rp"].astype(np.float64); H = float(d["h"]); m = matiere_sommets(d); n = len(v); ix = np.arange(n); a = math.radians(angle); sa, ca = math.sin(a), math.cos(a); v[:, 2] -= v[:, 2].min()
    soul = np.nonzero(m == 4)[0]; ip = n
    if len(soul):
        q = np.nonzero((m == 0) & (ix > soul[0]))[0]; ip = int(q[0]) if len(q) else n                                  # premier sommet de l'enfant porté
    def tete(sel, h):
        """sel : sommets possibles de cette personne ; h : sa taille → sommets de la tête, coiffure ou casque, menton, hauteur, centre"""
        cr = sel & (m == 0) & (rp[:, 2] > 1.62) & (np.abs(rp[:, 0]) < .13); c = v[cr].mean(0); haut = v[cr][:, 2].max(); hh = .15 + .0444 * h; men = haut - hh; r = np.hypot(v[:, 0] - c[0], v[:, 1] - c[1]); corps = sel & (m == 0) & (rp[:, 2] > 1.38) & (np.abs(rp[:, 0]) < .15)
        coif = sel & np.isin(m, (5, 6, 9)) & (np.abs(rp[:, 2]) < .36) & (r < .30) & (v[:, 2] > men - .42); coif = coif | (sel & (m == 9) & (rp[:, 2] > 1.52) & (np.abs(rp[:, 0]) < .30) & (r < .30)); return corps, coif, men, hh, c
    L = [tete(ix < ip, H)]
    if ip < n and (m[ip:] == 0).any() and float(v[ip:, 2].max()) > 1.45:                                            # (le bébé porté au dos garde sa forme)
        e = v[ip:]; L.append(tete(ix >= ip, float(np.clip(e[:, 2].max() - e[:, 2].min(), .6, 1.0))))
    haut_perche = ip < n and float(v[ip:, 2].max()) > 1.95
    def f(p):
        o = p; p = p.copy(); p[:, 2] *= CORPS; leve = .16 if haut_perche else 0.
        for corps, coif, men, hh, c in L:
            k = coif & (m == 5); q = corps | (coif & (m != 5)); cas = k.any(); cou = (COU_C if cas else COU) * hh / .23; z = o[:, 2] - men; w = np.clip((z + .07) / .07, 0, 1); w = w * w * (3 - 2 * w); yr = (o[:, 0] - c[0]) * sa + (o[:, 1] - c[1]) * ca            # yr : profondeur vers le haut de l'image, comptée du centre de la tête
            p[:, 2] = np.where(q, men * CORPS + np.minimum(z, 0) * CORPS + np.maximum(z, 0) * S_TETE + (cou - PENTE * np.clip(yr, -.2, .2)) * w, p[:, 2])
            if cas:
                b = rp[k]; r0 = np.median(b[b[:, 2] < .002][:, 2]) if (b[:, 2] < .002).any() else 0.; h_, y_, x_ = b[:, 2], b[:, 1], b[:, 0]; ph = np.arctan2(x_ / .114, -y_ / .139); u = np.where(h_ < -.0005, np.clip(-h_ / .012, 0, 1), 0); cx = L0["cx"]                     # b : repère du casque au repos (avant = -Y)
                rad = o[k][:, :2] - cx[:2]; l = np.maximum(np.linalg.norm(rad, axis=1), 1e-6); plus = u * (BORD + VISIERE * np.clip(np.cos(ph), 0, 1) ** 1.5); xy = cx[:2] + rad * LARGE + rad / l[:, None] * plus[:, None]; i = np.nonzero(k)[0]; p[i, :2] = xy
                yr = (xy[:, 0] - cx[0]) * sa + (xy[:, 1] - cx[1]) * ca; base = men * CORPS + (L0["bas"] - men) * S_TETE + cou; p[i, 2] = base + np.maximum(h_, 0) * S_CASQUE - PENTE_C * yr
        p[ip:, 2] += leve; return p                                                                              # l'enfant sur les épaules est assis un peu plus haut : dans l'ombre, on voit son buste et ses bras
    k = L[0][1] & (m == 5); L0 = {}
    if k.any(): L0 = {"cx": v[k].mean(0), "bas": float(np.percentile(v[k][:, 2], 12))}
    b = f(v); d["v2"] = b.astype(np.float32); d["d2"] = np.stack([f(v + q) - b for q in D]).astype(np.float32) if len(D) else D.astype(np.float32); return d["v2"], d["d2"]
