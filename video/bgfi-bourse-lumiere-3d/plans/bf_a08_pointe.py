"""A08, dernière retouche : la pointe de l'aiguille dorée fonçait d'un coup à l'image 46, puis de 52 à 64 (un petit triangle de laiton y reflétait un coin sombre de la pièce). Sur ces quatorze images, la pointe (30 pixels) vient de l'image saine
la plus proche, recalée à une fraction de pixel et accordée à la clarté de l'image ; entre 55 et 61, on passe doucement de l'image 51 à l'image 65.
    venv/bin/python plans/bf_a08_pointe.py final/bf_a08_pointe      # lit final/bf_a08_avant ; puis ./ranger.sh final/bf_a08_pointe bf_a08 46-46 et 52-64"""
import sys, os, cv2, numpy as np
B = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); X, Y = 735, 470; R = 90; f4 = np.float32
lit = lambda f: cv2.imread("%s/final/bf_a08_avant/fini_%04d.png" % (B, f)); N = 2 * R; yy, xx = np.mgrid[0:N, 0:N].astype(f4)
PT = np.clip(1.5 - np.maximum(np.abs(xx - R) / 17, np.abs(yy - R) / 19) * 1.0, 0, 1); PT = cv2.GaussianBlur(np.clip(PT * 2, 0, 1).astype(f4), (0, 0), 1.5)              # la pointe et le peu de cadran qui l'entoure
LOIN = (np.maximum(np.abs(xx - R) / 24, np.abs(yy - R) / 26) > 1).astype(np.uint8)                                      # ce qui sert à recaler : tout sauf la pointe
def or_(v):
    """1 sur le laiton, 0 sur le cadran crème : le cadran garde sa propre lumière"""
    v = cv2.GaussianBlur(v, (0, 0), .7); return np.clip(((v[..., 2] - v[..., 0]) / np.maximum(v[..., 2], 1) - .30) / .12, 0, 1)
def pointe(f, s):
    """la pointe de l'image s, à la place et à la clarté qu'elle aurait dans l'image f"""
    a, b = (lit(k)[Y - R:Y + R, X - R:X + R].astype(f4) for k in (f, s)); g = lambda v: cv2.GaussianBlur(cv2.cvtColor(v, cv2.COLOR_BGR2GRAY), (0, 0), .8); M = np.eye(2, 3, dtype=f4)
    c, M = cv2.findTransformECC(g(a), g(b), M, cv2.MOTION_TRANSLATION, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), LOIN, 3); b = cv2.warpAffine(b, M, (N, N), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    k = (LOIN > 0) & (np.maximum(np.abs(xx - R), np.abs(yy - R)) < 46) & (or_(a) > .9) & (or_(b) > .9); return b * (a[k].mean(0) / b[k].mean(0)), M[:, 2], c, or_(b)
if __name__ == "__main__":
    O = sys.argv[1]; os.makedirs(O, exist_ok=True)
    for f in [46] + list(range(52, 65)):
        u = 0. if f < 55 else 1. if f > 61 else (f - 54) / 8; L = [(45, .5), (47, .5)] if f == 46 else [(51, 1 - u), (65, u)]; P = [(w,) + pointe(f, s) for s, w in L if w > 0]; n = sum(w * p[0] for w, *p in P); o = sum(w * p[3] for w, *p in P); im = lit(f); z = im[Y - R:Y + R, X - R:X + R].astype(f4); m = (PT * cv2.GaussianBlur(np.maximum(o, or_(z) * PT).astype(f4), (0, 0), .6))[..., None]
        im[Y - R:Y + R, X - R:X + R] = np.clip(z * (1 - m) + n * m + .5, 0, 255).astype(np.uint8); cv2.imwrite("%s/fini_%04d.png" % (O, f), im); print("POINTE", f, " ".join("%.0f %% décalage (%.2f, %.2f) accord %.4f" % (w * 100, *d, c) for w, _, d, c, _ in P), flush=True)
