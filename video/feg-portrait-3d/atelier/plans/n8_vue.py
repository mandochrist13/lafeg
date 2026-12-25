"""Repérage au trait, sans rendu : venv/bin/python plans/n8_vue.py <image> [x y …]  → epreuves/n8/vue_<image>.png ; les couples x y (pixels sur 1600 x 670) sont ramenés au sol (mètres de maquette)."""
import sys, os, json, math, numpy as np, cv2
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import n8_commun as C
f = int(sys.argv[1]); v = C.vue(f); c = C.camera(f); D = I+"/../lib/n8_donnees/"; p, q = np.array(c["p"]), np.array(c["q"]); z = (q-p)/np.linalg.norm(q-p); x = np.cross(z, [0, 0, 1]); x /= np.linalg.norm(x); y = np.cross(x, z); F = c["foc"]/36*1600
def pr(P): P = np.atleast_2d(np.asarray(P, float))-p; d = P@z; d = np.where(d < .02, np.nan, d); return np.c_[800+F*(P@x)/d, 335-F*(P@y)/d]
im = np.full((670, 1600, 3), 235, np.uint8); d = json.load(open(D+v+".json")); col = dict(erable=(150, 200, 235), erable2=(120, 190, 230), vert=(90, 170, 110), nu=(200, 170, 170), blanc=(255, 255, 255), laiton=(0, 110, 190))
def tr(P, co, plein): 
    Q = pr(P)
    if np.isnan(Q).any() or np.abs(Q).max() > 3e4: return
    Q = np.round(Q*8).astype(np.int32); cv2.fillPoly(im, [Q], co, cv2.LINE_AA, 3) if plein else cv2.polylines(im, [Q], True, co, 1, cv2.LINE_AA, 3)
for a in sorted(d["plaques"], key=lambda a: a["z1"]):
    if a["m"] == "laiton": continue
    for i, r in enumerate(a["a"]): tr([(*w, a["z1"]) for w in np.array(r)*C.K] if False else np.c_[np.array(r)*C.K, np.full(len(r), a["z1"]*C.K)], col.get(a["m"], (225, 225, 225)) if i == 0 else (225, 225, 225), i == 0 and a["m"] in col or i > 0 and a["m"] == "erable"); tr(np.c_[np.array(r)*C.K, np.full(len(r), a["z1"]*C.K)], (110, 110, 110), False)
if v == "b":
    A = np.load(D+"b_axe.npz"); k = np.abs(A["u"]) < 306
    P = np.vstack([np.c_[A["axe"][k]+A["ey"]*9.7, A["z"][k]], np.c_[A["axe"][k]-A["ey"]*9.7, A["z"][k]][::-1]])*C.K; tr(P, (190, 225, 250), True); tr(P, (0, 0, 200), False)
    for t in np.load(D+"b_palmiers.npy"): a = pr([(t[0]*C.K, t[1]*C.K, t[2]*C.K), (t[0]*C.K, t[1]*C.K, (t[2]+t[3])*C.K)]); cv2.line(im, tuple(map(int, a[0])), tuple(map(int, a[1])), (0, 120, 200), 2)
Z = np.load(D+v+".npz")
for t in Z["arbres"][:]:
    a = pr(np.array([(t[0], t[1], t[2]+t[3])])*C.K)[0]; r = F*t[3]*C.K/max(.05, (np.array([t[0], t[1], 0])*C.K-p)@z)
    if 0 < a[0] < 1600 and 0 < a[1] < 670: cv2.circle(im, (int(a[0]), int(a[1])), int(r), (60, 130, 60), 1, cv2.LINE_AA)
P = C.PLAQUES[v]; ca, inc = math.radians(P["cap"]), math.radians(P["inc"]); u = np.array([math.cos(ca), -math.sin(ca), 0]); w = np.array([math.sin(ca)*math.cos(inc), math.cos(ca)*math.cos(inc), math.sin(inc)]); o = np.array([*P["c"], .0012+P["l"]/2*math.sin(inc)]); tr([o+u*a*P["L"]/2+w*b*P["l"]/2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 170, 220), True)
cv2.imwrite(I+"/../epreuves/n8/vue_%d.png" % f, im); print("hauteur camera %.3f, net %s" % (p[2], c["net"]), "plaque", np.round(pr([o])[0]))
L = [float(a) for a in sys.argv[2:]]
for a, b in zip(L[::2], L[1::2]): r = z*F+x*(a-800)-y*(b-335); t = -p[2]/r[2]; print((a, b), "sol", np.round(p+r*t, 4)[:2])
