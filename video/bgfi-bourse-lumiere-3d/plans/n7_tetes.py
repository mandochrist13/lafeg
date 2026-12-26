"""n7_tetes.py : reprend au chargement la silhouette de chaque personne du plan n7 (sans rien refabriquer).
Le soleil est bas (30°) : une tête ordinaire donne une ombre deux fois et demie plus haute que large, en ogive. Vue exactement d'en haut, la hauteur ne se voit pas : on tasse donc un peu
les corps, davantage les têtes, et on les renverse vers le soleil (x et y ne bougent pas). Dans l'ombre, les crânes sont ronds et les casques montrent leur calotte et leur bord.
reprendre(d, angle) : d = contenu d'un p_<nom>.npz, angle = cap de la personne dans son groupe (degrés) → d["v2"], d["d2"] (positions et formes clés corrigées)."""
import math, numpy as np
CORPS, S_TETE, S_CASQUE = .90, .66, .68                                  # tassement vertical du corps, de la tête, du casque
PENTE, PENTE_C = .50, .53                                                # renversement vers le soleil (1/1,73 = 0,577 : le bord du casque serait vu exactement par la tranche)
BORD, VISIERE, LARGE = .020, .012, .97                                  # bord et visière en plus (m) ; casque : taille au premier plan (la foule lointaine le demande plus large, voir n7.py)
OUVRE = 21.; PETIT = 1.20                                                             # tête de l'enfant perché, agrandie
VUS = {"escalier_pere": 60, "signe_pere": 58, "couple_lui": -58, "parents_pere": 62, "ensemble_lui": -60, "canne_mere": 56}      # les ouvriers dont l'ombre se voit le mieux : le casque est tourné de côté (degrés, vers les proches), la visière se lit de profil
PENTE_V, S_VU, VIS_V, BORD_V, COU_FIN = .435, .68, .068, -.004, .82                    # pour eux : bord moins couché (plus épais dans l'ombre), calotte plus ronde, visière plus longue (m), cou affiné
COU, COU_C = .035, .050                                                  # la tête remonte d'autant (m) : le cou se lit entre le menton et les épaules


def matiere_sommets(d):
    m = np.full(len(d["v"]), -1, np.int32); m[d["li"]] = np.repeat(d["mt"].astype(np.int32), d["lt"]); return m


def jupe(p, i, alea):
    """jupe reprise anneau par anneau (72 points) : moins ample, ovale, un pan en avant, un pli creusé, ourlet irrégulier au lieu d'un disque festonné ; alea : tirages de la personne"""
    n = len(i) // 72; red, ph, fr, fo, tf, t1, t2, c1, c2 = alea; th = np.arange(72) / 72 * math.tau; U = np.c_[np.cos(th), np.sin(th)]; N = np.c_[-U[:, 1], U[:, 0]]; ec = lambda t: (th - t + math.pi) % math.tau - math.pi
    for r in range(n):
        q = p[i[r * 72:(r + 1) * 72]]; c = np.linalg.lstsq(N, (q[:, :2] * N).sum(1), rcond=None)[0]; R = ((q[:, :2] - c) * U).sum(1); w = min(1., r / 25) ** 1.1; F = np.fft.rfft(R); F[3:] = 0; S = np.fft.irfft(F, 72); k = red * (.35 if R.mean() < .19 else 1.)
        R = S * (1 - k * w) * (1 + w * (.055 * np.cos(2 * th + ph) + .10 * np.exp(-(ec(tf) / .55) ** 2) - c1 * np.exp(-(ec(t1) / .24) ** 2) - c2 * np.exp(-(ec(t2) / .17) ** 2) + .035 * np.sin(5 * th + fr))) + (R - S) * (.30 + .55 * np.clip(np.sin(th * 1. + fo), 0, 1)); p[i[r * 72:(r + 1) * 72], :2] = c + R[:, None] * U
    return p


def reprendre(d, angle=0., large=None, nom=""):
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
    vu = nom in VUS; haut_perche = ip < n and float(v[ip:, 2].max()) > 1.95; large = large or LARGE; ij = np.nonzero(m == 10)[0]; g = np.random.default_rng(int(H * 1e4) + len(v)); alea = (g.uniform(.17, .26), g.uniform(0, 6.28), g.uniform(0, 6.28), g.uniform(0, 6.28), -math.pi / 2 + g.uniform(-.7, .7), g.uniform(-2.6, -.5), g.uniform(.4, 2.7), g.uniform(.12, .20), g.uniform(.06, .14))
    BR = []                                                                                                   # bras du petit perché : ouverts en grand V, écartés de la tête (sinon on lit des cornes)
    if haut_perche:
        for sg in (-1, 1): ax = sg * rp[:, 0]; e_ = (ix >= ip) & np.isin(m, (0, 9)) & (ax > .15) & (rp[:, 2] > .60); w_ = np.clip((ax - .15) / .07, 0, 1); BR.append((e_, (w_ * w_ * (3 - 2 * w_))[e_], v[e_ & (ax < .21) & (rp[:, 2] > 1.2)].mean(0), math.radians(sg * OUVRE)))
    def f(p):
        if BR:
            p = p.copy()
            for e_, w_, S_, an in BR: q = p[e_] - S_; t_ = an * w_; p[e_] = S_ + np.c_[q[:, 0] * np.cos(t_) + q[:, 2] * np.sin(t_), q[:, 1], q[:, 2] * np.cos(t_) - q[:, 0] * np.sin(t_)]
        o = p; p = p.copy(); p[:, 2] *= CORPS; leve = .06 if haut_perche else 0.
        if len(ij): p = jupe(p, ij, alea)
        for nl, (corps, coif, men, hh, c) in enumerate(L):
            k = coif & (m == 5); q = corps | (coif & (m != 5)); cas = k.any(); cou = (COU_C if cas else COU) * hh / .23; z = o[:, 2] - men; w = np.clip((z + .07) / .07, 0, 1); w = w * w * (3 - 2 * w); yr = (o[:, 0] - c[0]) * sa + (o[:, 1] - c[1]) * ca            # yr : profondeur vers le haut de l'image, comptée du centre de la tête
            p[:, 2] = np.where(q, men * CORPS + np.minimum(z, 0) * CORPS + np.maximum(z, 0) * S_TETE * (PETIT if nl and haut_perche else 1) + (cou - PENTE * np.clip(yr, -.2, .2)) * w, p[:, 2])
            if vu and not nl:                                                                                # cou plus fin, entre le menton et le col
                cl = q & ~k & (m == 0); e_ = np.clip(1 - np.abs(z + .005) / .075, 0, 1); e_ = e_ * e_ * (3 - 2 * e_) * cl; p[:, :2] = c[:2] + (p[:, :2] - c[:2]) * (1 - (1 - COU_FIN) * e_)[:, None]
            if nl and nom == "bras_pere": wq = (w * q)[:, None]; p = p + wq * [.066 * ca, -.066 * sa, .055]                    # la tête du petit porté se détache de l'épaule du père
            if nl and haut_perche: p[:, :2] = np.where(q[:, None], c[:2] + (p[:, :2] - c[:2]) * (1 + (PETIT - 1) * w[:, None]), p[:, :2])
            if cas:
                b = rp[k]; r0 = np.median(b[b[:, 2] < .002][:, 2]) if (b[:, 2] < .002).any() else 0.; h_, y_, x_ = b[:, 2], b[:, 1], b[:, 0]; ph = np.arctan2(x_ / .114, -y_ / .139); u = np.where(h_ < -.0005, np.clip(-h_ / .012, 0, 1), 0); cx = L0["cx"]                     # b : repère du casque au repos (avant = -Y)
                rad = o[k][:, :2] - cx[:2]; l = np.maximum(np.linalg.norm(rad, axis=1), 1e-6); plus = u * ((BORD_V if vu else BORD) + (VIS_V - BORD_V if vu else VISIERE) * np.clip(np.cos(ph), 0, 1) ** 1.5)
                if vu: t_ = math.radians(VUS[nom]); tr = lambda a_: np.c_[a_[:, 0] * math.cos(t_) - a_[:, 1] * math.sin(t_), a_[:, 0] * math.sin(t_) + a_[:, 1] * math.cos(t_)]; rad = tr(rad)
                xy = cx[:2] + rad * large + rad / l[:, None] * plus[:, None]; i = np.nonzero(k)[0]; p[i, :2] = xy
                yr = (xy[:, 0] - cx[0]) * sa + (xy[:, 1] - cx[1]) * ca; base = men * CORPS + (L0["bas"] - men) * S_TETE + cou; p[i, 2] = base + np.maximum(h_, 0) * (S_VU if vu else S_CASQUE) - (PENTE_V if vu else PENTE_C) * yr
        p[ip:, 2] += leve; return p                                                                              # l'enfant sur les épaules est assis un peu plus haut : dans l'ombre, on voit son buste et ses bras
    k = L[0][1] & (m == 5); L0 = {}
    if k.any(): L0 = {"cx": v[k].mean(0), "bas": float(np.percentile(v[k][:, 2], 12))}
    b = f(v); d["v2"] = b.astype(np.float32); d["d2"] = np.stack([f(v + q) - b for q in D]).astype(np.float32) if len(D) else D.astype(np.float32); return d["v2"], d["d2"]
