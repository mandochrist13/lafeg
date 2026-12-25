"""n7_semis.py : place les 990 personnes dans le vrai contour du Gabon (OSM + Natural Earth) → lib/n7/carte/semis.npz et epreuves/n7/semis.png (contrôle à plat)
usage : venv/bin/python plans/n7_semis.py"""
import json, re, sys, os, numpy as np, cv2
B3D = "/tmp/claude-0/s/484716051818/scratchpad/b3d"; sys.path.insert(0, B3D + "/plans"); sys.dont_write_bytecode = True; import n7_carte_commun as K
from scipy.spatial import cKDTree
G = json.load(open("/home/user/lafeg/video/feg-portrait-kit/geo/gabon.json")); N = 990; PX = 40; rng = np.random.default_rng(41)
def anneaux(d): return [np.array([[float(z) for z in q.split()] for q in re.findall(r"-?[\d.]+ -?[\d.]+", r)]) for r in d.split("M") if r.strip()]
R = sorted(anneaux(G["gabon"]), key=len, reverse=True); A = np.concatenate(R[:3]); lo, hi = A.min(0), A.max(0); ech = K.HS / (hi[1] - lo[1]); ctr = (lo + hi) / 2
M = lambda P: (np.asarray(P, float) - ctr) * [1, -1] * ech                                         # carte → mètres, nord en haut
W, H = int(54 * PX), int(48 * PX); pix = lambda P: np.c_[P[:, 0] * PX + W / 2, H / 2 - P[:, 1] * PX]; met = lambda Q: np.c_[(Q[:, 0] - W / 2) / PX, (H / 2 - Q[:, 1]) / PX]
def remplir(L, im, v=255):
    for r in L: cv2.fillPoly(im, [np.round(pix(M(r)) * 16).astype(np.int32)], v, shift=4, lineType=cv2.LINE_AA)
    return im
disque = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(r * PX) + 1,) * 2)
terre = remplir(R, np.zeros((H, W), np.uint8)); terre = (terre > 127).astype(np.uint8) * 255
est = remplir(anneaux(G["komo_estuary"]), np.zeros((H, W), np.uint8)); est = (est > 127).astype(np.uint8) * 255
plein = cv2.morphologyEx(terre, cv2.MORPH_CLOSE, disque(.55))                                       # lagunes et criques bouchées
eau = cv2.dilate(est, disque(.42)); eau[:, : int(W / 2 - 20 * PX)] = 0; plein[eau > 0] = 0                 # l'estuaire de Libreville reste ouvert et se lit
# le cap Lopez : langue de terre un peu épaissie pour qu'elle porte une file de personnes
c, _ = cv2.findContours(plein, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(c, key=cv2.contourArea); m = np.zeros((H, W), np.uint8); cv2.drawContours(m, [c], -1, 255, -1)
cap = M(np.array([[G["cities"]["Port-Gentil"]["x"], G["cities"]["Port-Gentil"]["y"]]]))[0]; print("cap Lopez", cap)
yy, xx = np.mgrid[0:H, 0:W]; pres = np.hypot((xx - W / 2) / PX - cap[0], (H / 2 - yy) / PX - cap[1]) < 3.6; ile = cv2.dilate(terre, disque(.34)); m[pres & (ile > 0)] = 255
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, disque(.30)); m = (cv2.GaussianBlur(m, (0, 0), .20 * PX) > 127).astype(np.uint8) * 255
c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(c, key=cv2.contourArea); m = np.zeros((H, W), np.uint8); cv2.drawContours(m, [c], -1, 255, -1)
dedans = cv2.erode(m, disque(.26)); c, _ = cv2.findContours(dedans, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(c, key=cv2.contourArea)[:, 0].astype(float)
S = float(sys.argv[1]) if len(sys.argv) > 1 else .86                                               # écart le long du bord (m)
s_ = cv2.approxPolyDP(c.astype(np.float32)[:, None], .42 * PX, True)[:, 0]; idx = np.array([np.argmin(((c - p) ** 2).sum(1)) for p in s_]); idx = np.sort(np.unique(idx)); B = []
for a, b in zip(idx, np.r_[idx[1:], idx[0] + len(c)]):
    seg = c[np.arange(a, b + 1) % len(c)]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(seg, axis=0).T))]; n = max(1, int(round(L[-1] / (S * PX))))
    for j in range(n): t = L[-1] * j / n; B.append([np.interp(t, L, seg[:, 0]), np.interp(t, L, seg[:, 1])])
B = met(np.array(B)); k = np.ones(len(B), bool)
for i in range(len(B)):                                                                              # deux coins trop proches : un seul
    if k[i]: d = np.hypot(*(B - B[i]).T); k[(d < .60) & (np.arange(len(B)) > i)] = False
B = B[k]; aire = (m > 0).sum() / PX ** 2; print("bord %d personnes, aire %.0f m2, intérieur %d" % (len(B), aire, N - len(B)))
# intérieur : Lloyd pondéré, bord fixe, arrêté avant la régularité parfaite
inte = cv2.erode(m, disque(.80)); gy, gx = np.nonzero(inte[::6, ::6]); g = met(np.c_[gx * 6., gy * 6.]); D0 = np.array(K.DEPART); rho = 1 / (1 + .30 * np.exp(-(np.hypot(*(g - D0).T) / 5.5) ** 2)); P = g[rng.choice(len(g), N - len(B), replace=False, p=rho / rho.sum())]
tous = met(np.c_[np.nonzero(m[::6, ::6])[1] * 6., np.nonzero(m[::6, ::6])[0] * 6.]); rt = 1 / (1 + .30 * np.exp(-(np.hypot(*(tous - D0).T) / 5.5) ** 2)); rt = rt ** 2
for it in range(26):
    A_ = np.r_[B, P]; _, q = cKDTree(A_).query(tous); q -= len(B); ok = q >= 0; w = np.bincount(q[ok], rt[ok], len(P)); cx = np.bincount(q[ok], tous[ok, 0] * rt[ok], len(P)); cy = np.bincount(q[ok], tous[ok, 1] * rt[ok], len(P)); z = w > 0; P[z] = np.c_[cx[z], cy[z]] / w[z, None]
P += rng.normal(0, .115, P.shape); paires = rng.random(len(P)) < .16; t = cKDTree(np.r_[B, P]); d, j = t.query(P[paires], 2); P[paires] += (np.r_[B, P][j[:, 1]] - P[paires]) * .20       # de petits groupes se rapprochent
B += rng.normal(0, .035, B.shape); A_ = np.r_[B, P]
for it in range(14):                                                                                 # personne ne se marche dessus
    t = cKDTree(A_); pr = t.query_pairs(.70, output_type="ndarray")
    if not len(pr): break
    v = A_[pr[:, 1]] - A_[pr[:, 0]]; d = np.hypot(*v.T)[:, None]; e = v / np.maximum(d, 1e-6) * (.72 - d) / 2; np.add.at(A_, pr[:, 0], -e * (.5 + .5 * (pr[:, :1] >= len(B)))); np.add.at(A_, pr[:, 1], e * (.5 + .5 * (pr[:, 1:] >= len(B))))
y0, y1 = A_[:, 1].min(), A_[:, 1].max(); t = (A_[:, 1] - y0) / (y1 - y0) + rng.normal(0, .009, N); bande = np.where(t > 2 / 3, 0, np.where(t > 1 / 3, 1, 2)); print("bandes", np.bincount(bande), "écart moyen %.2f m, mini %.2f" % (cKDTree(A_).query(A_, 2)[0][:, 1].mean(), cKDTree(A_).query(A_, 2)[0][:, 1].min()), "hauteur %.1f largeur %.1f" % (y1 - y0, np.ptp(A_[:, 0])), "centre", ((A_.max(0) + A_.min(0)) / 2).round(2))
os.makedirs(B3D + "/lib/n7", exist_ok=True); c = met(max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0].astype(float)); np.savez(B3D + "/lib/n7/carte/semis.npz", P=A_, bord=np.arange(N) < len(B), bande=bande, contour=c[::4])
# contrôle à plat, à la taille où on le verra (1600 x 670)
s = 1600 / (K.H1 * 36 / K.LENS); im = np.full((670, 1600, 3), (52, 74, 128), np.uint8)[..., ::1]
for (x, y), b in zip(A_, bande): p = (int((x * s + 800) * 16), int((335 - y * s) * 16)); cv2.circle(im, (p[0] + 25, p[1]), int(.42 * s * 16), (18, 24, 40), -1, cv2.LINE_AA, 4)
for (x, y), b in zip(A_, bande): p = (int((x * s + 800) * 16), int((335 - y * s) * 16)); cv2.circle(im, p, int(.21 * s * 16), ((70, 150, 30), (30, 190, 240), (190, 90, 30))[b], -1, cv2.LINE_AA, 4)
os.makedirs(B3D + "/epreuves/n7", exist_ok=True); cv2.imwrite(B3D + "/epreuves/n7_carte/semis.png", im)
