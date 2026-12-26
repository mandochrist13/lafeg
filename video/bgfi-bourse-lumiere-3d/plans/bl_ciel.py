"""Le vrai ciel d'Afrique centrale : étoiles du Yale Bright Star Catalogue (domaine public), Voie lactée NASA SVS 4851 (domaine public).
Repère local : x = est, y = nord, z = zénith. lst = heure sidérale locale en heures (12,5 h : la Croix du Sud passe au méridien, plein sud, à 29,6° de hauteur vue de Libreville)."""
import sys, os, math
sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/b3d/tools")
from finish import *
N_ = "/tmp/claude-0/s/484716051818/scratchpad/b3d/lib/nasa/"


def couleur_bv(bv):
    t = 4600 * (1 / (.92 * bv + 1.7) + 1 / (.92 * bv + .62)); t = np.clip(t, 2600, 25000) / 100      # température puis couleur du corps noir (approximation usuelle), désaturée comme à l'œil
    r = np.where(t <= 66, 255, 329.7 * np.maximum(t - 60, 1e-3) ** -.1332); g = np.where(t <= 66, 99.47 * np.log(t) - 161.1, 288.1 * np.maximum(t - 60, 1e-3) ** -.0755); b = np.where(t >= 66, 255, 138.5 * np.log(np.maximum(t - 10, 1e-3)) - 305.0)
    c = (np.stack([r, g, b], -1).clip(0, 255) / 255) ** 2.2; return .35 + .65 * c / c.max(-1, keepdims=True)


class Ciel:
    def __init__(s, lat=.39, fond=True):
        s.lat = math.radians(lat); s.et = np.load(N_ + "bsc5/etoiles.npy"); s.co = couleur_bv(s.et[:, 3]); s.fl = 10 ** (-.4 * s.et[:, 2]); s.vl = np.load(N_ + "etoiles/milkyway_2020_8k.npy").astype(np.float32) if fond else None
        # étoiles faibles : placées au hasard, plus serrées là où la Voie lactée est claire
        g = np.random.default_rng(7); n = 420000; z = g.uniform(-1, 1, n); a = g.uniform(0, 2 * math.pi, n); de = np.arcsin(z); h, w = 4096, 8192
        if fond: v = s.vl[np.clip(((.5 - de / math.pi) * h).astype(int), 0, h - 1), (((.5 - a / (2 * math.pi)) % 1) * w).astype(int) % w].mean(-1); k = g.random(n) < np.clip(.10 + v * 9, 0, 1)
        else: k = g.random(n) < .2
        m = 6.6 + 3.2 * g.random(k.sum()) ** .55; s.fa = (np.degrees(a[k]), np.degrees(de[k]), 10 ** (-.4 * m), couleur_bv(g.normal(.65, .4, k.sum())))
    def local(s, ra, de, lst):
        H = math.radians(lst * 15) - np.radians(ra); d = np.radians(de); sl, cl = math.sin(s.lat), math.cos(s.lat)
        return np.stack([-np.cos(d) * np.sin(H), np.sin(d) * cl - np.cos(d) * np.cos(H) * sl, np.sin(d) * sl + np.cos(d) * np.cos(H) * cl], -1)
    def equatorial(s, v, lst):
        sl, cl = math.sin(s.lat), math.cos(s.lat); x, y, z = v[..., 0], v[..., 1], v[..., 2]; sd = y * cl + z * sl; ch = z * cl - y * sl
        return (np.degrees(math.radians(lst * 15) - np.arctan2(-x, ch))) % 360, np.degrees(np.arcsin(np.clip(sd, -1, 1)))
    def vue(s, az, alt, fov, W=1600, H=670, lst=12.5, roulis=0., expo=1., psf=.62, voie=1., haze=1., t=0., faibles=1.):
        a, e, r_ = math.radians(az), math.radians(alt), math.radians(roulis); f = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), -math.sin(a), 0.]); u = np.cross(r, f); r, u = r * math.cos(r_) + u * math.sin(r_), u * math.cos(r_) - r * math.sin(r_)
        k = math.tan(math.radians(fov) / 2); X = ((np.arange(W) + .5) / W * 2 - 1) * k; Y = -((np.arange(H) + .5) - H / 2) / (W / 2) * k; d = f + X[None, :, None] * r + Y[:, None, None] * u; d /= np.linalg.norm(d, axis=-1, keepdims=True)
        im = np.zeros((H, W, 3), np.float32); si = np.maximum(d[..., 2], .02)
        if s.vl is not None:
            ra, de = s.equatorial(d, lst); h, w = s.vl.shape[:2]; v = cv2.remap(s.vl, ((.5 - np.radians(ra) / (2 * math.pi)) % 1 * w - .5).astype(np.float32), ((.5 - np.radians(de) / math.pi) * h - .5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP); v = np.maximum(v, 0); y_ = v.mean(-1, keepdims=True); im += v * (y_ / .045) ** .55 * .42 * voie
        def pose(ra, de, fl, co, g):
            v = s.local(ra, de, lst); z = v @ f; ok = (z > .1) & (v[:, 2] > -.02); v, z = v[ok], z[ok]; x = ((v @ r) / z / k + 1) * W / 2 - .5; y = H / 2 - (v @ u) / z / k * W / 2 - .5; ex = np.exp(-.18 / np.maximum(v[:, 2], .03)); c = co[ok] * (fl[ok] * ex * g)[:, None]
            q = (x > 3) & (x < W - 4) & (y > 3) & (y < H - 4); x, y, c = x[q], y[q], c[q]; ix, iy = np.floor(x).astype(int), np.floor(y).astype(int); L = np.zeros((H, W, 3), np.float32)
            for j in range(-2, 4):
                for i in range(-2, 4): p = np.exp(-((ix + i - x) ** 2 + (iy + j - y) ** 2) / (2 * psf * psf)) / (2 * math.pi * psf * psf); np.add.at(L, (iy + j, ix + i), c * p[:, None])
            return L
        g = 46.0 * (W / 1600) ** 2 * (60 / fov); im += pose(s.et[:, 0], s.et[:, 1], s.fl, s.co, g)
        if faibles: im += pose(*s.fa, g * faibles)
        # air humide près de l'horizon : le ciel s'éclaircit et les étoiles s'éteignent
        im *= np.exp(-.10 / si)[..., None]; im += np.array([.0010, .0020, .0050], np.float32) + haze * np.exp(-np.maximum(d[..., 2], 0) / .11)[..., None] * np.array([.0085, .0120, .0190], np.float32)
        return im * expo, d, (f, r, u, k)
    def carte(s, chemin, L=8192, lst=12.5, psf=.75, expo=1., voie=1.):
        """image équirectangulaire du ciel local (pour les reflets dans Blender) ; +Y du monde Blender = la direction regardée (sud)"""
        H = L // 2; im = np.zeros((H, L, 3), np.float32); a = ((np.arange(L) + .5) / L - .5) * 2 * math.pi; e = (.5 - (np.arange(H) + .5) / H) * math.pi; A, E = np.meshgrid(a, e); raise NotImplementedError


if __name__ == "__main__":
    C = Ciel(); im, d, b = C.vue(181, 20, 52); im = bloom(im, .10, (2, 6, 18, 50), 40); im = vignette(im, .20)
    o = frame_1080(to_display(im, "AgX - Medium High Contrast", float(os.environ.get("EXPO", "1.8"))), 1, .012); cv2.imwrite("/tmp/claude-0/s/484716051818/scratchpad/b3d/bgfi/vue8.jpg", (o[138:942, :, ::-1] * 255).astype(np.uint8), [1, 90])
