"""essai de la finition seule (vapeur, halo) sur fond gris, sans rendu : n4_essai.py 13,46,58,66"""
import sys, os, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+"/../tools", H]
import numpy as np, cv2, math, n4_commun as K, n4_fini as Z
def cam(f):
    (x, y, z), p, l = K.camera(f); a, b = math.radians(p), math.radians(l); v = np.array([math.sin(b)*math.cos(a), math.cos(b)*math.cos(a), math.sin(a)]); r = np.cross(v, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, v); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = r, u, -v, (x, y, z); return {"matrix": M.tolist(), "fx": K.FOCALE/36, "shift": [0, 0], "res": [640, 268]}
if __name__ == "__main__":
    out = []
    if not os.path.exists(Z.N4+"/rouleau.npz"): Z.detourage = lambda c, f, h, w: (lambda R: (lambda s: cv2.GaussianBlur((s < 1e5).astype(np.float32), (0, 0), 1))(Z.profondeur(R[0], R[1], f)))(Z.cam_rays(c, h, w))
    for f in [int(x) for x in sys.argv[1].split(",")]:
        t = time.time(); c = cam(f); E = {"rgb": np.full((268, 640, 3), .012, np.float32), "alpha": np.ones((268, 640), np.float32)}; im = Z.fini(E, c, f, None); print(f, "%.1f s" % (time.time()-t), (im.mean((0, 1))*255).round()); out.append(im)
    while len(out) % 3: out.append(out[0]*0)
    cv2.imwrite(H+"/../out/n4_vues/essai.jpg", np.vstack([np.hstack(out[i:i+3]) for i in range(0, len(out), 3)])[..., ::-1]*255)
