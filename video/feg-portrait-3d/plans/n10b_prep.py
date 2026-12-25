"""Préparation du plan n10b (à lancer une fois, venv/bin/python plans/n10b_prep.py [plage] [ciel] [mer]) → lib/n10b/
  plage : plage_c.png (albédo, sRGB) et plage_h.png (hauteur, 16 bits, 0 à H_MAX m), 260 x 40 m à 5 cm ; photos de sable CC0 recousues sans répétition, laisses de mer, traces de pas
  ciel  : lumiere.hdr (ciel photographié sans le disque du soleil, pour éclairer Cycles)
  mer   : simulation du ressac (n10b_mer.c), 260 images ; 5 à 10 minutes"""
import os, subprocess, sys
import numpy as np, cv2
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; import n10b_commun as K
from scipy.ndimage import gaussian_filter
f4 = np.float32; D = K.DON; TEX = K.RACINE+"/lib/texture/"; os.makedirs(D, exist_ok=True)
from n10b_prep_donnees import X0, X1, VB, VH, M, H_MAX, PIROGUE
W, H = int(round((X1-X0)/M)), int(round((VH-VB)/M))
def bruit(L, g, w=W, h=H, m=M):
    """bruit lissé, écart type 1, échelle L (m)"""
    s = max(1, int(L/m/6)); r = np.random.default_rng(g).normal(size=(h//s+3, w//s+3)).astype(f4); r = gaussian_filter(r, L/m/s*.42); r = cv2.resize(r, (w+3*s, h+3*s), interpolation=cv2.INTER_CUBIC)[:h, :w]; return (r-r.mean())/r.std()
def pas_(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def lire(aid, cle, L):
    """carte d'une photo de sable, ramenée à 5 cm par pixel ; L : côté réel (m)"""
    f = next(x for x in sorted(os.listdir(TEX+aid)) if cle in x); im = cv2.imread(TEX+aid+"/"+f, cv2.IMREAD_UNCHANGED).astype(f4); im = im if im.ndim == 2 else im[..., :3].mean(-1); im = im/(65535 if im.max() > 256 else 255); n = int(round(L/M)); return cv2.resize(im, (n, n), interpolation=cv2.INTER_AREA)
def recoudre(cartes, g, k=5, maille=7.0):
    """grandes plaques prises au hasard dans la photo, fondues le long de contours irréguliers : aucune répétition visible"""
    r = np.random.default_rng(g); n = cartes[0].shape[0]; P = np.stack([bruit(maille, 100*g+i)*1.0 for i in range(k)]); P = np.exp((P-P.max(0))*7); P /= P.sum(0); out = [np.zeros((H, W), f4) for _ in cartes]; yy, xx = np.mgrid[0:H, 0:W]
    for i in range(k):
        a, b, fx, fy, tr = r.integers(0, n), r.integers(0, n), r.random() < .5, r.random() < .5, r.random() < .5; u, v = (xx+a) % n, (yy+b) % n; u = n-1-u if fx else u; v = n-1-v if fy else v; u, v = (v, u) if tr else (u, v)
        for o, c in zip(out, cartes): o += P[i]*c[v, u]
    return out
def lin(c): return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-7)**(1/2.4)-.055)
def plage():
    r = np.random.default_rng(12); x = X0+(np.arange(W)+.5)*M; v = (VB+(np.arange(H)+.5)*M)[:, None]*np.ones((1, W)); X = np.broadcast_to(x, (H, W)); n1, n4, n16, n45 = bruit(1.1, 1), bruit(4.2, 2), bruit(16, 3), bruit(45, 4)
    sec_l, sec_h = recoudre([lire("aerial_sand", "_diff_", 15.0), lire("aerial_sand", "_disp_", 15.0)], 1); rid_l, rid_h = recoudre([lire("aerial_beach_01", "_diff_", 30.0), lire("aerial_beach_01", "_disp_", 30.0)], 2, 4, 12.0); hum_l, hum_h = recoudre([lire("aerial_beach_02", "_diff_", 20.0), lire("aerial_beach_02", "_disp_", 20.0)], 3)
    norm = lambda a: a/gaussian_filter(a, 60); sec_l, rid_l, hum_l = norm(sec_l), norm(rid_l), norm(hum_l); sec_h, rid_h, hum_h = (a-gaussian_filter(a, 80) for a in (sec_h, rid_h, hum_h))
    foule = np.clip(pas_(v, 9.5, 14)*(.62+.38*n4)+.15*n1, 0, 1); lum = sec_l**.9*foule+rid_l**1.5*(1-foule); hau = sec_h*.210*foule+rid_h*.075*(1-foule)
    lim = 5.0+.75*n16+.28*n4+.10*n1; moui = pas_(lim-v, -.35, .55); lum = lum*(1-moui)+hum_l**.8*moui; hau = hau*(1-moui)+hum_h*.040*moui                     # sable raffermi par la dernière marée
    A = np.array((.560, .372, .150), f4); A2 = np.array((.500, .345, .168), f4); Hm = np.array((.400, .254, .098), f4); q = np.clip(.5+.30*n16+.25*n4, 0, 1)[..., None]; c = (A*(1-q)+A2*q)*(1+.050*n45+.035*n4)[..., None]; c = c*(1-moui[..., None])+Hm*(1+.05*n4)[..., None]*moui[..., None]
    for i in range(6): t = 5.0+.8*bruit(14, 40+i)+.25*bruit(3, 50+i)-.62*i; l = np.exp(-((v-t)/.05)**2)*pas_(bruit(6, 60+i), -.2, .7); c = c*(1-.34*l[..., None]); hau = hau+.010*l                     # anciens festons laissés par les vagues
    c = c*np.clip(lum, .45, 1.55)[..., None]
    # litière de la lisière : feuilles mortes, humus, tapis d'herbes
    li = pas_(v+1.0*n4+.5*n1, 24.6, 26.6); hum = np.array((.060, .046, .026), f4)*(1+.35*bruit(.25, 9))[..., None]; herbe = np.array((.045, .085, .022), f4)*(1+.30*bruit(.2, 10))[..., None]; e = pas_(bruit(3.0, 11), -.3, .5)[..., None]; c = c*(1-li[..., None])+(hum*(1-e)+herbe*e)*li[..., None]
    # débris : laisse de mer du matin, ligne des grandes marées, feuilles au pied des arbres
    S = 3; deb = np.zeros((H*S//1, 1), np.uint8); couche = np.zeros((H, W, 4), f4)
    def semer(n, centre, larg, amas, L, coul, g):
        q = np.random.default_rng(g); am = bruit(5.0, g+1)[H//2]; am2 = bruit(1.3, g+2)[H//2]; k = 0
        while k < n:
            i = q.integers(0, W, 4*n); p = q.random(4*n) < np.clip(.5+amas*(am[i]*.7+am2[i]*.5), 0, 1); i = i[p]
            for a in i[:n-k]:
                vv = centre[a]+q.normal(0, larg)*(1+.5*(q.random() < .2)); l = np.exp(q.uniform(math_log(L[0]), math_log(L[1]))); w = max(.018, l*q.uniform(.10, .45)); co = np.array(coul[q.integers(len(coul))])*q.uniform(.7, 1.25); tamp(couche, X0+(a+.5)*M, vv, l, w, q.random()*np.pi, co)
            k += len(i[:n-k])
    lm = lim[0]*0+(5.0+.75*n16+.28*n4)[H//3]; semer(5600, lm+.45, .26, .55, (.06, .42), [(.050, .036, .018), (.085, .058, .026), (.035, .032, .016), (.16, .12, .07)], 70); semer(2200, lm+2.9+.4*n16[H//2], .30, .75, (.05, .45), [(.10, .075, .045), (.24, .20, .15), (.06, .045, .025)], 74); semer(2600, np.full(W, 24.4), 1.7, .2, (.08, .22), [(.17, .095, .035), (.24, .15, .05), (.075, .055, .025), (.09, .11, .03)], 78); semer(1500, np.full(W, 16.0), 4.5, .3, (.06, .20), [(.20, .13, .06), (.12, .09, .05), (.30, .25, .18)], 82)
    a = couche[..., 3:].clip(0, 1); c = c*(1-a)+couche[..., :3]/np.maximum(couche[..., 3:], 1e-3)*a; hau = hau+.02*a[..., 0]
    # traces de pas et sillon de la pirogue
    emp = np.zeros((H, W), f4); px, pv, pa = PIROGUE
    def marche(P, g, creux=1.0):
        q = np.random.default_rng(g); P = np.array(P, float); t = np.linspace(0, len(P)-1, 400); C = np.stack([gaussian_filter(np.interp(t, np.arange(len(P)), P[:, i]), 14, mode="nearest") for i in (0, 1)], 1); s = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; k = 0; d = .2
        while d < s[-1]: p = np.array([np.interp(d, s, C[:, i]) for i in (0, 1)]); p2 = np.array([np.interp(min(d+.3, s[-1]), s, C[:, i]) for i in (0, 1)]); a = np.arctan2(*(p2-p)[::-1]); co = (-1)**k*.13+q.normal(0, .025); tamp(emp, p[0]-np.sin(a)*co, p[1]+np.cos(a)*co, .30, .13, a+(-1)**k*.10, creux*q.uniform(.75, 1.1)); d += q.uniform(.62, .80); k += 1
    marche([(33, 27), (36, 21), (41, 15.5), (45.5, 12.5)], 1); marche([(34.5, 27), (38, 20), (42, 16.5), (48, 14.4), (50, 11)], 2); marche([(32, 27), (35, 22.5), (40, 17), (44.4, 11.6), (45.5, 8)], 3); marche([(46, 12.4), (41, 14.8), (37, 19), (33.5, 27)], 4); marche([(-112, 7.4), (-80, 8.6), (-46, 11.8), (-10, 9.2), (20, 8.4), (43, 9.6)], 5, .85); marche([(51, 9.5), (70, 7.2), (95, 8.1), (150, 7.0)], 6, .8); marche([(-86, 27), (-84, 20), (-79, 14), (-70, 9.5), (-52, 8.2), (-34, 7.0), (-8, 7.4), (14, 6.8), (40, 8.8)], 8, .9); marche([(8, 27), (6, 20), (10, 14), (22, 12), (36, 12.6), (44, 12)], 9, .95); marche([(9.5, 27), (7, 19.5), (11.5, 15), (24, 13), (37, 11.6), (43, 10.5)], 10, .9); marche([(-38, 27), (-41, 18), (-44, 12.5), (-60, 12), (-80, 15), (-112, 13)], 7, .8)
    e1 = gaussian_filter(emp, .7); pist = np.clip(gaussian_filter(emp, 7)*3.2, 0, 1); hau = hau-.055*np.clip(e1, 0, 1)+.022*np.clip(gaussian_filter(emp, 2.6)-e1*.6, 0, 1); c = c*(1-.56*np.clip(e1, 0, 1)-.11*pist*(1+.5*n1))[..., None]
    a = np.radians(pa); dx, dv = X-px, v-pv; s, t = dx*np.cos(a)+dv*np.sin(a), -dx*np.sin(a)+dv*np.cos(a); t = t+.25*np.sin(s*.35); lg = pas_(-s, 2.0, 5.0)*pas_(v, 1.0, 3.0); g = np.exp(-(t/.30)**2)*lg; bo = (np.exp(-((np.abs(t)-.62)/.16)**2))*lg; hau = hau-.07*g+.035*bo; c = c*(1-.24*g-.05*bo)[..., None]
    # ondulations larges de la plage
    hau = hau+.042*n4*pas_(v, 4, 9)+.055*n16*pas_(v, 6, 12); h16 = np.clip((hau+.16)/H_MAX, 0, 1); print("hauteur", hau.min(), hau.max(), "albédo moyen du sable sec", c[int(18/M):int(28/M)].reshape(-1, 3).mean(0))
    cv2.imwrite(D+"/plage_c.png", (srgb(c)[::-1, :, ::-1]*255+.5).astype(np.uint8)); cv2.imwrite(D+"/plage_h.png", (gaussian_filter(h16, .5)[::-1]*65535).astype(np.uint16))
def math_log(x): return float(np.log(x))
def tamp(C, x, v, l, w, a, co):
    """tache elliptique (longueur l, largeur w, angle a) fondue sur la carte C : couleur prémultipliée, ou simple intensité"""
    i, j = (x-X0)/M-.5, (v-VB)/M-.5; R = l/2/M+1.5; i0, i1, j0, j1 = int(max(0, i-R)), int(min(W, i+R+2)), int(max(0, j-R)), int(min(H, j+R+2))
    if i1 <= i0 or j1 <= j0: return
    yy, xx = np.mgrid[j0:j1, i0:i1]; dx, dy = (xx-i)*M, (yy-j)*M; s, t = dx*np.cos(a)+dy*np.sin(a), -dx*np.sin(a)+dy*np.cos(a); d = np.sqrt((s/(l/2))**2+(t/(w/2))**2); k = np.clip((1-d)*(w/2)/M+.5, 0, 1).astype(f4)
    if C.ndim == 2: C[j0:j1, i0:i1] = np.maximum(C[j0:j1, i0:i1], k*co)
    else: q = C[j0:j1, i0:i1]; q[..., :3] = q[..., :3]*(1-k[..., None])+k[..., None]*np.asarray(co, f4); q[..., 3] = q[..., 3]*(1-k)+k
MER = os.environ.get("MER", D+"/mer")
CIEL = K.RACINE+"/lib/hdri/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky_4k.hdr"
def ciel():
    im = np.maximum(cv2.imread(CIEL, cv2.IMREAD_UNCHANGED)[..., :3], 0); h, w = im.shape[:2]; y, x = np.mgrid[0:h, 0:w]; u, z = (x+.5)/w*2*np.pi, np.pi/2-(y+.5)/h*np.pi; us, zs = np.radians(214.19), np.radians(47.9); c = np.sin(z)*np.sin(zs)+np.cos(z)*np.cos(zs)*np.cos(u-us); a = np.degrees(np.arccos(c.clip(-1, 1)))
    top = np.where(a < 16, 2.2, 6.0)[..., None]; im = np.minimum(im, top).astype(f4); bas = z < 0; im[bas] = np.array((.20, .24, .22), f4)*.9; im = cv2.resize(im, (1024, 512), interpolation=cv2.INTER_AREA); cv2.imwrite(D+"/lumiere.hdr", im)
    y = np.pi/2-(np.arange(512)+.5)/512*np.pi; k = (np.cos(y)*np.maximum(np.sin(y), 0))[:, None, None]*(np.pi/512)*(2*np.pi/1024); print("éclairement du ciel au sol (RVB)", (im*k).sum((0, 1))[::-1])
def fond():
    """fond marin de la simulation : pente, barre irrégulière au large, croissants de plage"""
    NX, NY, DX, V0 = 1200, 200, .2, -33.0; v = V0+(np.arange(NY)+.5)*DX; u = (np.arange(NX)+.5)*DX
    def b(L, s): n = np.random.default_rng(s).normal(size=(NY, NX)); n = gaussian_filter(n, (L/DX, L/DX), mode=("nearest", "wrap")); return (n-n.mean())/n.std()
    z = np.where(v > -19, v*K.PENTE, -19*K.PENTE)[:, None]*np.ones(NX); prof = .44+.20*np.clip(b(7.0, 3)[100], -1.2, 1.6); bo = np.exp(-((v[:, None]+9.0+1.0*b(11., 8)[60])/1.45)**2); z = np.maximum(z, z*(1-bo)-prof*bo); k = np.clip((v[:, None]+16)/6, 0, 1); z = z+(.035*b(2.6, 11)+.05*b(6., 12))*k; z = z+(.016*np.sin(2*np.pi*13*u/240+1.1*b(12., 21)[100])+.030*b(4.5, 22))*np.exp(-((v[:, None]-.6)/2.8)**2); os.makedirs(MER, exist_ok=True); z.astype(f4).tofile(MER+"/fond.f32")
def mer(): fond(); ex = K.RACINE+"/out/n10b_mer"; subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-o", ex, os.path.join(K.RACINE, "plans/n10b_mer.c"), "-lm"], check=True); subprocess.run([ex, MER, "440", "260", ".56"], check=True)
if __name__ == "__main__":
    for n in sys.argv[1:] or ["plage", "ciel", "mer"]: globals()[n]()
