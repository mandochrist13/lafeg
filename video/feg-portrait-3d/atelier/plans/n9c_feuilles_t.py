"""n9c_feuilles.py : les 258 feuilles. Pose finale sur le vrai sol (hauteurs mesurées par n9c_prep.py), chaque feuille reposant aussi sur celles déjà tombées ; puis vol calculé à rebours depuis cette place :
balancement de feuille morte, freinage par l'air au dernier mètre, touche, glissade de quelques centimètres, bord qui se soulève et retombe. La page 258 a sa propre trajectoire (page_vol).
venv/bin/python plans/n9c_feuilles.py → lib/n9c/feuilles.pc2, page.pc2 (4 positions par image, images 0 à 78), maillage.npz ; epreuves/n9c/vol.mp4 et vol.jpg (aperçu au trait)."""
import os, sys, struct, time, math, numpy as np, cv2
H0 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H0, os.path.join(H0, "..", "tools")]; import n9c_commun as K
LIB = os.path.join(H0, "..", "lib", "n9c"); PAS, FA, FB = 4, 0, 78; TEMPS = np.arange(FA * PAS, FB * PAS + 1) / PAS; NT = len(TEMPS); ENV = lambda k, d: float(os.environ.get(k, d))
NU, NV = 8, 11; U0, V0 = np.linspace(-.5, .5, NU + 1) * K.LA, np.linspace(-.5, .5, NV + 1) * K.LO; UU, VV = np.meshgrid(U0, V0); UU, VV = UU.ravel(), VV.ravel(); NS = len(UU)      # feuille courante : u en travers, v en long
MU, MV = 34, 24; PU, PV = np.meshgrid(np.linspace(-.5, .5, MU + 1) * K.LO, np.linspace(-.5, .5, MV + 1) * K.LA); PU, PV = PU.ravel(), PV.ravel()                                                  # la page : u = sens de lecture (29,7), v = haut de page (21)
sm = lambda x: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(np.clip(x, 0, 1)); s3 = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))

# ================================================================ sol
q = np.load(LIB + "/sol_faux.npz"); SOL, X0, Y0, P = q["Z"].copy(), float(q["x0"]), float(q["y0"]), float(q["p"]); trou = np.isnan(SOL); SOL[trou] = -.02; SOL = SOL.astype(np.float32)
def lire(H, x, y): return cv2.remap(H, ((x - X0) / P).astype(np.float32).reshape(1, -1), ((y - Y0) / P).astype(np.float32).reshape(1, -1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).ravel()
def etaler(H, x, y, z, nu, nv):
    """reporte une feuille posée dans la carte des hauteurs (les suivantes reposeront dessus)"""
    X, Y, Z = (cv2.resize(a.reshape(nv + 1, nu + 1).astype(np.float32), (nu * 5 + 1, nv * 5 + 1), interpolation=cv2.INTER_LINEAR) for a in (x, y, z)); j, i = np.round((Y - Y0) / P).astype(int).ravel(), np.round((X - X0) / P).astype(int).ravel(); np.maximum.at(H, (j, i), Z.ravel() + 2.5e-4)


# ================================================================ pose
al = np.random.default_rng(2580); SLOTS = sorted(K.T_POSE, key=lambda s: K.T_POSE[s]); N = len(SLOTS); T = np.array([K.T_POSE[s] for s in SLOTS])
def place(r, c, a): return np.array([(c - (K.NX - 1) / 2) * K.PX, K.rang_y(r)]) + np.clip(a.normal(0, (.010, .012)), -.03, .03), math.radians(np.clip(a.normal(0, 2.9), -6, 6))
def gondole(a, u, v, l, h, fort=1.):
    """forme propre d'une feuille qui a vécu, toujours au-dessus du sol : coins qui rebiquent, courbure générale, légère ondulation ; u, v en mètres, l x h le format"""
    x, y = 2 * u / l, 2 * v / h; z = 0 * u
    for sx in (-1, 1):
        for sy in (-1, 1):
            A = a.lognormal(-5.35, .95) * fort; A = min(A, .034); d = (sx * x * l + sy * y * h * a.uniform(.7, 1.3)) / (l + h); z = z + A * np.clip((d - .42) / .58, 0, 1.2) ** 2
    k = a.normal(.35, .75) * fort; b = a.normal(0, .35) * fort; z = z + (k * u * u / 2 if k > 0 else -k * ((l / 2) ** 2 - u * u) / 2) + (b * v * v / 2 if b > 0 else -b * ((h / 2) ** 2 - v * v) / 2)
    p = a.uniform(0, 6.28, 2); q = a.uniform(-1, 1, 2); return z + .0007 * fort * (1 + np.sin(2 * np.pi * (u / l * .9 + q[0] * v / h) + p[0])) * .5 + .0006 * fort * (1 + np.sin(2 * np.pi * (v / h * 1.3 + q[1] * u / l) + p[1]))
def reposer(H, x, y, nu, nv, fois=16):
    """feuille souple sur un sol inégal : elle porte sur les points hauts et franchit les joints"""
    h = lire(cv2.dilate(H, np.ones((3, 3), np.uint8)), x, y).reshape(nv + 1, nu + 1); z = h.copy()
    for _ in range(fois): e = np.pad(z, 1, mode="edge"); z = np.maximum(h, .2 * z + .2 * (e[:-2, 1:-1] + e[2:, 1:-1] + e[1:-1, :-2] + e[1:-1, 2:]))
    return z.ravel() + 2.5e-4
def marche(u, v, x0):
    """la feuille à cheval sur la marche : à plat sur le palier, roulée sur le nez de pierre, couchée en pente jusqu'aux dalles du bas"""
    s = K.LO / 2 - v; y1, z0, zb = K.YM + .085, K.Z0 + .0035, .004; R = .035; an = math.radians(56); L1 = .085 + .010; L2 = R * an; dz = z0 - zb - 2 * R * (1 - math.cos(an)); L3 = dz / math.sin(an); Y, Z = [], []
    for q in s:
        if q < L1: y, z = q, 0.
        elif q < L1 + L2: t = (q - L1) / R; y, z = L1 + R * math.sin(t), -R * (1 - math.cos(t))
        elif q < L1 + L2 + L3: t = q - L1 - L2; y, z = L1 + R * math.sin(an) + t * math.cos(an), -R * (1 - math.cos(an)) - t * math.sin(an)
        elif q < L1 + 2 * L2 + L3: t = an - (q - L1 - L2 - L3) / R; y, z = L1 + 2 * R * math.sin(an) + L3 * math.cos(an) - R * math.sin(t), -(z0 - zb) + R * (1 - math.cos(t))
        else: y, z = L1 + 2 * R * math.sin(an) + L3 * math.cos(an) + q - L1 - 2 * L2 - L3, -(z0 - zb) + .10 * (q - L1 - 2 * L2 - L3) ** 1.0 * .5
        Y.append(y1 + .0 - y); Z.append(z0 + z)
    return x0 + u, np.array(Y), np.array(Z)


t0 = time.time(); H = SOL.copy(); REPOS, CENTRE, CAP, FORME = np.zeros((N, NS, 3)), np.zeros((N, 2)), np.zeros(N), np.zeros((N, NS))
for i, s in enumerate(SLOTS):
    a = np.random.default_rng(1000 + s[0] * 10 + s[1]); c, cap = place(*s, a); co, si = math.cos(cap), math.sin(cap)
    if s == K.MARCHE:
        x, y, z = marche(UU, VV, c[0]); g = 0 * UU; k = math.radians(4.); xx = c[0] + (x - c[0]) * math.cos(k) - (y - K.YM) * math.sin(k); y = K.YM + (x - c[0]) * math.sin(k) + (y - K.YM) * math.cos(k); x = xx; z = np.maximum(z, lire(cv2.dilate(SOL, np.ones((3, 3), np.uint8)), x, y) * (np.abs(y - K.YM) > .05) + 2e-4); c, cap = np.array([x.mean(), y.mean()]), k
    else: x, y = c[0] + co * UU - si * VV, c[1] + si * UU + co * VV; g = gondole(a, UU, VV, K.LA, K.LO); z = reposer(H, x, y, NU, NV) + g
    etaler(H, x, y, z - (g if s != K.MARCHE else 0), NU, NV); REPOS[i], CENTRE[i], CAP[i], FORME[i] = np.stack([x, y, z], -1), c, cap, g
a = np.random.default_rng(77); CP, CAPP = np.array([(K.PAGE[1] - (K.NX - 1) / 2) * K.PX + .012, K.rang_y(K.PAGE[0]) - .008]), math.radians(90 + 4.5)                      # la page : sens de lecture vers la porte
xp, yp = CP[0] + math.cos(CAPP) * PU - math.sin(CAPP) * PV, CP[1] + math.sin(CAPP) * PU + math.cos(CAPP) * PV; gp = gondole(a, PU, PV, K.LO, K.LA, .8); REPOSP = np.stack([xp, yp, reposer(H, xp, yp, MU, MV, 120) + gp], -1)
print("pose %.1f s ; feuilles %d + page = %d ; hauteur sol salle %.4f" % (time.time() - t0, N, N + 1, np.median(SOL[(np.arange(SOL.shape[0]) * P + Y0) < -4])))

# ================================================================ vol des 257 feuilles : tau = secondes avant la pose (négatif après)
r = np.random.default_rng(81); TAU = (T[None] - TEMPS[:, None]) / K.FPS; DT = 1 / K.FPS / PAS
A = r.uniform(.10, .25, N); PER = r.uniform(.78, 1.18, N); OM = 2 * np.pi / PER; TH0 = r.uniform(.30, .62, N); sens = r.choice([-1, 1], N); AXE = np.select([r.random(N) < .55, r.random(N) < .6], [0., np.pi / 2], r.uniform(.4, 1.2, N)) * r.choice([-1, 1], N)      # axe du balancement dans la feuille
V0_ = r.uniform(1.0, 1.22, N) * ENV("VCH", 1.); RY = r.normal(0, .55, N); TH2, OM2, PH2 = r.uniform(.05, .22, N), OM * r.uniform(.55, 1.6, N), r.uniform(0, 6.28, N); DER = np.stack([r.normal(0, .10, N), r.uniform(.05, .34, N)], -1)
# hauteur du centre : intégrée en remontant le temps
ft = np.arange(0, 3.6, DT / 4); hh = np.zeros((len(ft), N))
for j in range(1, len(ft)): h = hh[j - 1]; hh[j] = h + DT / 4 * V0_ * (1 + .42 * np.cos(2 * OM * ft[j])) * (1 - .68 * np.exp(-h / .20)) * (1 + ENV("HAUT", .9) * s3((h - 1.3) / 1.6))
HC = np.stack([np.interp(np.maximum(TAU[:, i], 0), ft, hh[:, i]) for i in range(N)], 1)
tp = np.maximum(TAU, 0); envA = .30 + .70 * s3(tp / .75); vs = A * OM * np.cos(OM * tp) * envA * np.where(TAU < 0, np.exp(TAU / .105), 1) * sens; LAC = CAP + RY * (tp - .2 * (1 - np.exp(-tp / .2)))      # vitesse le long de l'axe, cap de la feuille
frein = np.where(TAU < 0, np.exp(TAU / .09), 1) * (.25 + .75 * s3(tp / .6)); vx = vs * np.cos(LAC + AXE) + DER[:, 0] * frein; vy = vs * np.sin(LAC + AXE) + DER[:, 1] * frein
def integrer(v): c = np.concatenate([np.zeros((1, N)), np.cumsum(.5 * (v[1:] + v[:-1]) * DT, 0)]); return c - c[-1]                                                                                    # finit exactement à sa place
CX, CY = CENTRE[:, 0] + integrer(vx), CENTRE[:, 1] + integrer(vy); INC = -TH0 * np.sin(OM * tp) * s3(HC / .22) * sens; INC2 = TH2 * np.sin(OM2 * tp + PH2) * s3(HC / .30)
KA = r.uniform(.6, 2.6, N) * r.choice([1, 1, 1, -.6], N); TW = r.uniform(-3.2, 3.2, N); FEU = np.zeros((NT, N, NS, 3), np.float32); SOLH = lambda y: K.Z0 * (y > K.YM)
for i in range(N):
    if SLOTS[i] == K.MARCHE: A_ = 0
    ca, sa = math.cos(AXE[i]), math.sin(AXE[i]); s, w = UU * ca + VV * sa, -UU * sa + VV * ca; cl, sl = np.cos(LAC[:, i] + AXE[i])[:, None], np.sin(LAC[:, i] + AXE[i])[:, None]; th, t2 = INC[:, i][:, None], INC2[:, i][:, None]; vol = s3(HC[:, i] / .35)[:, None]
    f = vol * (KA[i] * (1 + .45 * np.sin(2 * OM[i] * tp[:, i] + 1.))[:, None] * (s * s - .006) / 2 + TW[i] * np.sin(OM[i] * tp[:, i] + .9)[:, None] * s * w + 2.2 * np.sin(OM[i] * tp[:, i] - .5)[:, None] * (w * w - .006) / 2)      # la feuille plie sous l'air
    a_ = s * np.cos(th) - f * np.sin(th); b_ = w * np.cos(t2); dz = s * np.sin(th) + f * np.cos(th) + w * np.sin(t2) + HC[:, i][:, None]; X = CX[:, i][:, None] + a_ * cl - b_ * sl; Y = CY[:, i][:, None] + a_ * sl + b_ * cl
    ap = np.maximum(-TAU[:, i], 0)[:, None]; bord = np.clip(s * np.sign(vs[np.argmin(np.abs(TAU[:, i])), i]) / (.5 * (abs(ca) * K.LA + abs(sa) * K.LO)) * .5 + .5, 0, 1); dz = dz + (TAU[:, i][:, None] < 0) * (.030 * A[i] / .18) * np.sin(np.pi * np.clip(ap / .20, 0, 1)) ** 2 * bord ** 3 * (1 + .3 * w / .15)          # après la touche, le bord d'attaque se soulève et retombe
    e = .010 * s3(HC[:, i] / .15)[:, None]; dz = .5 * (dz + np.sqrt(dz * dz + e * e)) - .5 * e * (dz < 1); sol = REPOS[i, :, 2][None]; k = s3(HC[:, i] / .10)[:, None]                                                                                   # contact progressif : jamais sous sa forme posée
    fin = (REPOS[i, :, :2][None] - np.stack([CENTRE[i, 0] + np.cos(CAP[i]) * UU - np.sin(CAP[i]) * VV, CENTRE[i, 1] + np.sin(CAP[i]) * UU + np.cos(CAP[i]) * VV], -1)[None]); FEU[:, i] = np.stack([X + fin[..., 0] * (1 - k), Y + fin[..., 1] * (1 - k), sol + dz], -1)


# ================================================================ la page 258
exec(open(os.path.join(H0, "n9c_page.py"), encoding="utf8").read())
PAG = page_vol()

# ================================================================ export
def pc2(p, Q): Q = np.ascontiguousarray(Q, "<f4"); g = open(p, "wb"); g.write(struct.pack("<12siiffi", b"POINTCACHE2\0", 1, Q.shape[1], 0., 1., Q.shape[0])); g.write(Q.tobytes()); g.close()
def carreaux(nu, nv, n=1): i, j = np.meshgrid(np.arange(nu), np.arange(nv)); a = (j * (nu + 1) + i).ravel(); F = np.stack([a, a + 1, a + nu + 2, a + nu + 1], -1); return (F[None] + (np.arange(n) * (nu + 1) * (nv + 1))[:, None, None]).reshape(-1, 4)
B = FEU.reshape(NT, -1, 3); pc2(LIB + "/feuilles.pc2", B); pc2(LIB + "/page.pc2", PAG); np.savez_compressed(LIB + "/maillage.npz", A=B[-1], F=carreaux(NU, NV, N), uu=UU / K.LA + .5, vv=VV / K.LO + .5, n=N, ns=NS, P=PAG[-1], FP=carreaux(MU, MV), pu=PU / K.LO + .5, pv=PV / K.LA + .5, pas=PAS, fa=FA, fb=FB, T=T)
pose = np.array([FEU[-1, :, :, 2].min(), PAG[-1, :, 2].min()]); print("export %.0f s, %s, %.0f Mo ; plus bas point posé %.4f" % (time.time() - t0, B.shape, os.path.getsize(LIB + "/feuilles.pc2") / 1e6, pose.min()))
air = [(int(f), int((T > f).sum())) for f in (1, 14, 18, 24, 32, 40, 50, 58)]; print("en l'air :", air)


# ================================================================ aperçu : polygones vus par la caméra du plan
def camera(f):
    p, v = K.chemin(f); p, v = np.array(p), np.array(v); z = p - v; z /= np.linalg.norm(z); x = np.cross([0, 0, 1], z); x /= np.linalg.norm(x); return np.stack([x, np.cross(z, x), z], 1), p
def apercu(f, W=640, HH=268):
    R, p = camera(f); fx = K.FOCALE / 36 * W; im = np.full((HH, W, 3), (34, 30, 28), np.uint8); proj = lambda Q: (lambda q: (np.stack([q[:, 0] / np.maximum(-q[:, 2], .02) * fx + W / 2, HH / 2 - q[:, 1] / np.maximum(-q[:, 2], .02) * fx], -1), -q[:, 2]))((Q - p) @ R)
    an = np.linspace(0, np.pi, 24); ar = np.array([[K.RP, 0, K.Z0]] + [[K.RP * math.cos(t), 0, K.ZS + K.RP * math.sin(t)] for t in an] + [[-K.RP, 0, K.Z0]]); cv2.fillPoly(im, [np.round(proj(ar)[0] * 8).astype(np.int32)], (225, 235, 245), cv2.LINE_AA, 3)
    for z, y in ((K.Z0, K.YM), (0, K.YM)): l = proj(np.array([[-7, y, z], [7, y, z]]))[0]; cv2.polylines(im, [np.round(l * 8).astype(np.int32)], False, (80, 80, 80), 1, cv2.LINE_AA, 3)
    j = int(round((f - FA) * PAS)); B_ = [0, NU, NS - 1, NS - 1 - NU]; L = [(FEU[j, i][np.r_[0:NU + 1, NU:NS:NU + 1, NS - 1:NS - 2 - NU:-1, NS - 1 - NU:-1:-(NU + 1)]], (150, 200, 235) if T[i] > f else (205, 215, 220), T[i] > f) for i in range(N)]; n = MU + 1; m = len(PU); L.append((PAG[j][np.r_[0:n, n - 1:m:n, m - 1:m - n - 1:-1, m - n:-1:-n]], (60, 170, 255), True))
    for Q, c, ha in sorted(L, key=lambda q: -np.linalg.norm(q[0].mean(0) - p)):
        s, z = proj(Q)
        if z.min() < .05: continue
        cv2.fillPoly(im, [np.round(s * 8).astype(np.int32)], c, cv2.LINE_AA, 3); cv2.polylines(im, [np.round(s * 8).astype(np.int32)], True, tuple(int(k * .62) for k in c), 1, cv2.LINE_AA, 3)
    cv2.putText(im, "%d  en l'air %d" % (f, (T > f).sum()), (8, 20), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); return im
if not os.environ.get("SANS_APERCU"):
    D = os.path.join(H0, "..", "epreuves", "n9c"); w = cv2.VideoWriter(D + "/_vol.avi", cv2.VideoWriter_fourcc(*"MJPG"), 24, (640, 268)); IM = {}
    for f in range(1, 78): IM[f] = apercu(f); w.write(IM[f])
    w.release(); g = [1, 8, 14, 18, 20, 22, 24, 26, 28, 30, 33, 36, 40, 44, 48, 52, 56, 59, 61, 62, 63, 65, 66, 77]; cv2.imwrite(D + "/vol.jpg", np.vstack([np.hstack([IM[k] for k in g[i:i + 3]]) for i in range(0, 24, 3)])); print("aperçu %.0f s" % (time.time() - t0))
