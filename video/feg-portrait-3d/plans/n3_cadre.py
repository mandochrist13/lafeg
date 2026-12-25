"""contrôle du cadre sans rendu : place des lettres et du moyeu dans l'image (0..1) à chaque image ; venv/bin/python plans/n3_cadre.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, n3_commun as K
def spline(keys, f):
    if f <= keys[0][0]: return np.array(keys[0][1], float)
    if f >= keys[-1][0]: return np.array(keys[-1][1], float)
    i = next(k for k in range(len(keys)-1) if keys[k][0] <= f <= keys[k+1][0]); P = [np.array(k[1], float) for k in keys]; T = [k[0] for k in keys]; h = T[i+1]-T[i]; t = (f-T[i])/h; tan = lambda j: 0*P[0] if j in (0, len(P)-1) else (P[j+1]-P[j-1])/(T[j+1]-T[j-1])
    return P[i]*(2*t**3-3*t**2+1)+tan(i)*h*(t**3-2*t**2+t)+P[i+1]*(-2*t**3+3*t**2)+tan(i+1)*h*(t**3-t**2)
def proj(X, p, c):
    d = (c-p)/np.linalg.norm(c-p); r = np.cross(d, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, d); q = np.asarray(X, float)-p; z = q@d; fx = K.FOCALE/36; return .5+q@r/z*fx, .5-q@u/z*fx*2.388, z
if __name__ == "__main__":
    pv = None
    for f in list(range(1, 139, 6))+[58, 80, 138]:
        p, c = spline([(k[0], k[1]) for k in K.CLES], f), spline([(k[0], k[2]) for k in K.CLES], f); L = [proj(X, p, c) for X in ((1.232, -1.0, 1.385), (1.232, -1.0, 1.73), (1.232, 3.56, 1.385), (1.232, 3.56, 1.73), (1.20, 0, .525), (1.0, 2.8, 2.0), (1.40, 5.14, 2.15))]
        s = K.SUN; so = proj(p+np.array(s)*1e4, p, c); print("%3d  M %.2f,%.2f  S %.2f,%.2f  moyeu %.2f,%.2f  bouteille %.2f,%.2f  rétro %.2f,%.2f  soleil %.2f,%.2f %s  pos %s" % (f, L[0][0], L[1][1], L[2][0], L[3][1], L[4][0], L[4][1], L[5][0], L[5][1], L[6][0], L[6][1], so[0], so[1], "devant" if so[2] > 0 else "derrière", np.round(p, 2)))
