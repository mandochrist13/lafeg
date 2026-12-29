"""finish.py : finition « cinéma » des images EXR de Cycles, hors de Blender (numpy + OpenCV + OCIO).

Chaîne, en lumière linéaire de scène puis en affichage :
  brume volumétrique (marche de rayons sur la passe Position, carte d'ombre du soleil facultative)
  → halo (somme de gaussiennes) → rayons d'écran facultatifs → vignette, aberration
  → AgX (configuration OCIO livrée avec Blender) → grain → cadre 1920 x 1080 (image 2,39:1 entre deux bandes).

Rien n'est aléatoire d'une exécution à l'autre : le grain dépend du numéro d'image.
"""
import json, math, os
import numpy as np, cv2, OpenEXR
import PyOpenColorIO as ocio

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.environ.get("BLENDER_DIR", os.path.join(HERE, "..", "blender-5.3.1-linux-x64"))
OCIO_CFG = os.path.join(BLENDER, "5.3/datafiles/colormanagement/config.ocio")
cv2.setNumThreads(2)


# ------------------------------------------------------------------ lecture
def read_exr(path):
    """→ {'rgb', 'alpha', 'pos', 'mist', 'depth', 'vec', 'normal', ...} selon les passes présentes (float32)."""
    with OpenEXR.File(path, separate_channels=True) as f:
        # Blender 5 écrit une partie par passe
        ch = {k: np.asarray(v.pixels, np.float32) for q in f.parts for k, v in q.channels.items() if "Noisy" not in k}
    out = {}

    def grab(names, suffix):
        for n in names:
            for k in ch:
                if k.lower().endswith((n + "." + suffix).lower()) or k.lower() == (n + "." + suffix).lower():
                    return ch[k]
        return None

    def stack(names, suf):
        c = [grab(names, s) for s in suf]
        return None if any(x is None for x in c) else np.stack(c, -1)

    out["rgb"] = stack(["Combined", "Composite.Combined"], "RGB")
    if out["rgb"] is None and "R" in ch:
        out["rgb"] = np.stack([ch["R"], ch["G"], ch["B"]], -1)
    a = grab(["Combined"], "A")
    out["alpha"] = a if a is not None else ch.get("A")
    out["pos"] = stack(["Position"], "XYZ")
    out["normal"] = stack(["Normal"], "XYZ")
    for n, key in (("Mist", "mist"), ("Depth", "depth")):
        for s in ("Z", "V", "X"):
            g = grab([n], s)
            if g is not None:
                out[key] = g
                break
    for extra in ("Emission", "Shadow Catcher", "Diffuse Color"):
        g = stack([extra], "RGB")
        if g is not None:
            out[extra.lower()] = g
    return {k: v for k, v in out.items() if v is not None}


# ------------------------------------------------------------------ caméra
def cam_rays(cam, h, w):
    """cam : {'matrix': 4x4 (caméra → monde), 'fx': focale / largeur capteur, 'shift': [x, y]} → directions unitaires (h, w, 3)"""
    M = np.asarray(cam["matrix"], np.float32)
    fx = cam["fx"]
    sx, sy = cam.get("shift", (0, 0))
    u = ((np.arange(w, dtype=np.float32) + 0.5) / w - 0.5) + sx
    v = -((np.arange(h, dtype=np.float32) + 0.5) - h / 2) / w + sy
    d = np.stack(np.broadcast_arrays(u[None, :] / fx, v[:, None] / fx, np.float32(-1)), -1)
    d = d @ M[:3, :3].T
    return d / np.linalg.norm(d, axis=-1, keepdims=True), M[:3, 3]


# ------------------------------------------------------------------ bruit pour les nappes de brume
_noise = {}


def noise3(seed=1, n=64):
    """volume de bruit périodique n^3 en 0..1, trois octaves (lecture trilinéaire par sample3)."""
    if (seed, n) not in _noise:
        r = np.random.default_rng(seed)
        f = np.fft.rfftn(r.normal(size=(n, n, n)))
        k = np.sqrt(np.add.outer(np.add.outer(np.fft.fftfreq(n) ** 2, np.fft.fftfreq(n) ** 2), np.fft.rfftfreq(n) ** 2)) * n
        amp = np.where(k > 0, 1.0 / np.maximum(k, 1) ** 1.75, 0) * (k < n / 3)
        v = np.fft.irfftn(f * amp, s=(n, n, n))
        v = (v - v.mean()) / v.std()
        _noise[(seed, n)] = (0.5 + 0.5 * np.tanh(v * 0.8)).astype(np.float32)
    return _noise[(seed, n)]


def sample3(vol, p):
    """lecture au plus proche, avec tramage sous-pixel fait par l'appelant (rapide, la marche moyenne les pas)."""
    n = vol.shape[0]
    i = np.floor(p).astype(np.int32) % n
    return vol[i[..., 0], i[..., 1], i[..., 2]]


# ------------------------------------------------------------------ brume volumétrique
def fog(rgb, pos, hit, cam, F, sun=None, frame=0, scale=2):
    """F : density (1/m), z0, falloff (m), color (ambiante), sun_color, sun_dir (vers le soleil), g (anisotropie),
           noise {'scale' m, 'amount' 0..1, 'wind' m/image}, steps, far (m)
       sun : {'depth': carte (N, N), 'matrix': monde → uvz} ou None : ombres portées dans la brume."""
    H, W = rgb.shape[:2]
    h, w = H // scale, W // scale
    rays, o = cam_rays(cam, h, w)
    P = cv2.resize(np.where(hit[..., None], pos, 0), (w, h), interpolation=cv2.INTER_NEAREST)
    hh = cv2.resize(hit.astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST) > 0
    far = F.get("far", 1500.0)
    dist = np.where(hh, np.linalg.norm(P - o, axis=-1), far).clip(0, far).astype(np.float32)
    n = F.get("steps", 40)
    rng = np.random.default_rng(1000 + frame)
    jit = rng.random((h, w), dtype=np.float32)
    T = np.ones((h, w), np.float32)
    L = np.zeros((h, w, 3), np.float32)
    amb = np.asarray(F["color"], np.float32)
    sc = np.asarray(F.get("sun_color", (0, 0, 0)), np.float32)
    sd = np.asarray(F.get("sun_dir", (0, 0, 1)), np.float32)
    sd = sd / np.linalg.norm(sd)
    g = F.get("g", 0.6)
    mu = (rays @ sd).clip(-1, 1)
    phase = (1 - g * g) / (4 * math.pi * np.power(1 + g * g - 2 * g * mu, 1.5))
    N = F.get("noise")
    vol = noise3(F.get("seed", 1)) if N else None
    # pas resserrés près de la caméra (répartition quadratique)
    for i in range(n):
        a, b = (i / n) ** 1.7, ((i + 1) / n) ** 1.7
        s = dist * (a + (b - a) * jit)
        ds = dist * (b - a)
        q = o + rays * s[..., None]
        z = q[..., 2]
        rho = F["density"] * np.exp(-np.maximum(z - F.get("z0", 0), -F.get("floor", 30.0)) / F.get("falloff", 20.0))
        if N:
            wv = np.asarray(N.get("wind", (0, 0, 0)), np.float32) * frame
            rho = rho * (1 - N["amount"] + N["amount"] * 2 * sample3(vol, (q + wv) / N["scale"] * np.array([1, 1, N.get("flat", 2.0)], np.float32)))
        tau = rho * ds
        tr = np.exp(-tau)
        vis = 1.0
        if sun is not None:
            m = sun["matrix"]
            uvz = q @ m[:3, :3].T + m[:3, 3]
            D = sun["depth"]
            k = D.shape[0]
            iu = np.clip((uvz[..., 0] * k).astype(np.int32), 0, k - 1)
            iv = np.clip((uvz[..., 1] * k).astype(np.int32), 0, k - 1)
            inside = (uvz[..., 0] > 0) & (uvz[..., 0] < 1) & (uvz[..., 1] > 0) & (uvz[..., 1] < 1)
            vis = np.where(inside, (uvz[..., 2] <= D[iv, iu] + sun.get("bias", 0.2)).astype(np.float32), 1.0)[..., None]
        if F.get("edge"):  # limite d'ombre plane (le jour qui descend) : (normale, seuil, largeur de pénombre)
            en, ec, ew = F["edge"]
            k = np.clip((q @ np.asarray(en, np.float32) - ec) / ew + 0.5, 0, 1)
            vis = vis * (k * k * (3 - 2 * k))[..., None]
        src = amb + sc * (phase[..., None] * vis * 4 * math.pi)
        L += (T * (1 - tr))[..., None] * src
        T *= tr
    # lissage guidé par la profondeur : le tramage disparaît sans baver sur les contours
    ld = np.log1p(dist)
    L = joint_blur(L, ld, 5, 0.08)
    T = joint_blur(T[..., None], ld, 5, 0.08)[..., 0]
    up = lambda x: joint_up(x, ld, np.log1p(np.where(hit, np.linalg.norm(pos - o, axis=-1), far).clip(0, far).astype(np.float32)))
    L, T = up(L), up(T[..., None])
    return rgb * T + L


def joint_blur(x, guide, r, sig):
    """flou en croix, séparable, pondéré par la ressemblance de profondeur."""
    for ax in (0, 1):
        num, den = np.zeros_like(x), np.zeros(x.shape[:2], np.float32)
        for d in range(-r, r + 1):
            xs = np.roll(x, d, ax)
            gs = np.roll(guide, d, ax)
            w = np.exp(-((gs - guide) / sig) ** 2 - (d / (r * 0.6)) ** 2).astype(np.float32)
            if d:      # np.roll enroule : un bord de l'image ne doit pas recevoir la lumière du bord opposé
                w[(slice(None),) * ax + (slice(0, d) if d > 0 else slice(d, None),)] = 0
            num += xs * w[..., None]
            den += w
        x = num / den[..., None]
    return x


def joint_up(x, glow, ghigh):
    """agrandissement : bilinéaire, sauf aux ruptures de profondeur (plus proche voisin de même profondeur)."""
    H, W = ghigh.shape
    bil = cv2.resize(x, (W, H), interpolation=cv2.INTER_LINEAR)
    if bil.ndim == 2:
        bil = bil[..., None]
    gb = cv2.resize(glow, (W, H), interpolation=cv2.INTER_LINEAR)
    bad = np.abs(gb - ghigh) > 0.06
    if bad.any():
        h, w = glow.shape
        yy, xx = np.nonzero(bad)
        by, bx = np.clip((yy * h) // H, 0, h - 1), np.clip((xx * w) // W, 0, w - 1)
        best = np.full(len(yy), 1e9, np.float32)
        val = bil[yy, xx].copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                cy, cx = np.clip(by + dy, 0, h - 1), np.clip(bx + dx, 0, w - 1)
                e = np.abs(glow[cy, cx] - ghigh[yy, xx])
                m = e < best
                best[m] = e[m]
                val[m] = x[cy, cx][m] if x.ndim == 3 else x[cy, cx][m][:, None]
        bil[yy, xx] = val
    return bil


# ------------------------------------------------------------------ optique
def bloom(rgb, strength=0.05, radii=(3, 9, 28, 80), clip=60.0):
    """halo d'objectif : une petite part de la lumière est étalée ; l'énergie totale est conservée."""
    H, W = rgb.shape[:2]
    k = W / 1600.0
    src = np.minimum(rgb, clip)
    acc = np.zeros_like(rgb)
    wt = np.array([0.42, 0.28, 0.18, 0.12][: len(radii)], np.float32)
    wt /= wt.sum()
    for r, a in zip(radii, wt):
        s = max(1, int(r * k // 4))
        small = cv2.resize(src, (max(8, W // s), max(8, H // s)), interpolation=cv2.INTER_AREA)
        b = cv2.GaussianBlur(small, (0, 0), max(0.6, r * k / s), borderType=cv2.BORDER_REPLICATE)
        acc += a * cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)
    return rgb * (1 - strength) + acc * strength


def shafts(rgb, mask, center, strength=0.35, length=0.55, n=40, tint=(1.0, 0.86, 0.66)):
    """rayons d'écran : flou radial de la lumière visible (mask) depuis center (x, y en fraction de l'image)."""
    H, W = rgb.shape[:2]
    s = 4
    m = cv2.resize(mask, (W // s, H // s), interpolation=cv2.INTER_AREA).astype(np.float32)
    h, w = m.shape[:2]
    cx, cy = center[0] * w, center[1] * h
    acc = np.zeros_like(m)
    tot = 0
    for i in range(n):
        z = 1 - length * i / n
        wt = 1 - i / n
        M = np.float32([[1 / z, 0, cx - cx / z], [0, 1 / z, cy - cy / z]])
        acc += wt * cv2.warpAffine(m, M, (w, h), flags=cv2.INTER_LINEAR)
        tot += wt
    acc = cv2.GaussianBlur(acc / tot, (0, 0), 2)
    return rgb + strength * cv2.resize(acc, (W, H), interpolation=cv2.INTER_LINEAR) * np.asarray(tint, np.float32)


def vignette(rgb, amount=0.22):
    H, W = rgb.shape[:2]
    y, x = np.ogrid[:H, :W]
    r2 = ((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (W / 2)) ** 2
    return rgb * (1 / (1 + amount * 1.6 * r2) ** 2)[..., None].astype(np.float32)


def aberration(rgb, px=0.6):
    """léger décalage radial du rouge et du bleu aux bords."""
    H, W = rgb.shape[:2]
    out = rgb.copy()
    for c, s in ((0, 1), (2, -1)):
        k = 1 + s * px / (W / 2)
        M = np.float32([[k, 0, (1 - k) * W / 2], [0, k, (1 - k) * H / 2]])
        out[..., c] = cv2.warpAffine(rgb[..., c], M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    return out


# ------------------------------------------------------------------ couleur
_proc = {}


def to_display(rgb, look="AgX - Medium High Contrast", exposure=0.0, view="AgX", display="sRGB"):
    key = (look, view, display)
    if key not in _proc:
        cfg = ocio.Config.CreateFromFile(OCIO_CFG)
        t = ocio.DisplayViewTransform(src="Linear Rec.709", display=display, view=view)
        lt = ocio.LegacyViewingPipeline()
        lt.setDisplayViewTransform(t)
        if look:
            lt.setLooksOverrideEnabled(True)
            lt.setLooksOverride(look)
        _proc[key] = lt.getProcessor(cfg).getOptimizedCPUProcessor(ocio.BIT_DEPTH_F32, ocio.BIT_DEPTH_F32, ocio.OPTIMIZATION_DEFAULT)
    im = np.ascontiguousarray(np.maximum(rgb, 0) * (2.0 ** exposure), np.float32)
    H, W = im.shape[:2]
    _proc[key].apply(ocio.PackedImageDesc(im, W, H, 3))
    return im.clip(0, 1)


def grain(img, frame, amount=0.022, size=1.25):
    """grain de pellicule : plus fort dans les tons moyens et sombres, corrélé sur ~1 pixel, en partie commun aux trois couleurs."""
    H, W = img.shape[:2]
    r = np.random.default_rng(7919 * frame + 13)
    h, w = int(H / size) + 2, int(W / size) + 2
    g = r.normal(size=(h, w, 4)).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 0.6)
    g /= g.std()
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)
    n = 0.8 * g[..., 3:4] + 0.45 * g[..., :3]
    y = img @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    k = amount * (0.35 + 1.0 * np.sqrt(np.clip(y, 0, 1)) * (1 - np.clip(y, 0, 1)) * 2.2)
    return (img + n * k[..., None]).clip(0, 1)


# ------------------------------------------------------------------ cadre
BAR = 138  # 1920 x 804 (2,388:1) centré dans 1080


def frame_1080(img, f=0, grain_amount=0.02, bars=True):
    """image d'affichage (0..1) → 1920 x 1080 : agrandissement, netteté légère, grain à la taille finale, bandes noires."""
    W, H = 1920, 1080 - 2 * BAR if bars else 1080
    if img.shape[1] != W or img.shape[0] != H:
        up = img.shape[1] < W
        img = cv2.resize(img, (W, H), interpolation=cv2.INTER_LANCZOS4 if up else cv2.INTER_AREA)
        if up:
            img = img + 0.35 * (img - cv2.GaussianBlur(img, (0, 0), 1.1))
    img = grain(img.clip(0, 1), f, grain_amount) if grain_amount else img.clip(0, 1)
    if not bars:
        return img
    out = np.zeros((1080, 1920, 3), np.float32)
    out[BAR:BAR + H] = img
    return out


def save_png(path, img, bits=8):
    a = (img.clip(0, 1) * (65535 if bits == 16 else 255) + 0.5).astype(np.uint16 if bits == 16 else np.uint8)
    cv2.imwrite(path, a[..., ::-1])


# ------------------------------------------------------------------ stabilité dans le temps
def temporal(frames, i, r=2, sig=0.10):
    """moyenne de l'image i et de ses voisines recalées par flot optique ; un pixel qui ne correspond pas est écarté.
    frames : liste d'images linéaires (H, W, 3). Réduit le grouillement du débruiteur sans traînées."""
    def lum(x):
        y = np.log1p(np.maximum(x @ np.array([0.2126, 0.7152, 0.0722], np.float32), 0) * 8)
        return y
    ref = frames[i]
    H, W = ref.shape[:2]
    la = lum(ref)
    m = max(la.max(), 1e-6)
    a8 = (la / m * 255).clip(0, 255).astype(np.uint8)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    acc, wt = ref.copy(), np.ones((H, W, 1), np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for d in range(-r, r + 1):
        j = i + d
        if d == 0 or j < 0 or j >= len(frames) or frames[j] is None:
            continue
        lb = lum(frames[j])
        fl = dis.calc(a8, (lb / m * 255).clip(0, 255).astype(np.uint8), None)
        wa = cv2.remap(frames[j], xx + fl[..., 0], yy + fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        e = np.abs(lum(wa) - la)
        e = cv2.GaussianBlur(e, (0, 0), 1.5)
        k = (np.exp(-(e / sig) ** 2) * (0.85 if abs(d) == 1 else 0.6))[..., None].astype(np.float32)
        acc += np.maximum(wa, 0) * k
        wt += k
    return acc / wt


def between(a, b, t=0.5):
    """image intermédiaire entre deux images calculées (mouvements de quelques pixels) : flots dans les deux sens."""
    def lum8(x, m):
        return (np.log1p(np.maximum(x @ np.array([0.2126, 0.7152, 0.0722], np.float32), 0) * 8) / m * 255).clip(0, 255).astype(np.uint8)
    m = max(np.log1p(max(a.max(), b.max()) * 8) * 0.8, 1e-6)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    A, B = lum8(a, m), lum8(b, m)
    fab, fba = dis.calc(A, B, None), dis.calc(B, A, None)
    H, W = A.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # flots ramenés à l'instant t (approximation linéaire, bidirectionnelle)
    ft0 = -(1 - t) * t * fab + t * t * fba
    ft1 = (1 - t) * (1 - t) * fab - t * (1 - t) * fba
    wa = cv2.remap(a, xx + ft0[..., 0], yy + ft0[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    wb = cv2.remap(b, xx + ft1[..., 0], yy + ft1[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return np.maximum(wa * (1 - t) + wb * t, 0)


def load_cam(path, frame):
    d = json.load(open(path))
    return d[str(frame)] if str(frame) in d else d


def lisse_bords(im, bas=.16, haut=.34, longueur=2.2, fois=2):
    """anticrénelage des contours très contrastés (silhouette devant une porte de lumière) : moyenne le long du contour, jamais en travers.
    im : image affichable 0..1. Les textures, moins contrastées, ne sont pas touchées."""
    im = im.astype(np.float32); h, w = im.shape[:2]; gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); k = np.ones((3, 3), np.uint8)
    for _ in range(fois):
        L = im @ np.array([.2126, .7152, .0722], np.float32); c = cv2.dilate(L, k) - cv2.erode(L, k); m = np.clip((cv2.GaussianBlur(cv2.dilate(c, k), (0, 0), 1.0) - bas) / (haut - bas), 0, 1); m = (m * m * (3 - 2 * m))[..., None]
        if m.max() < .01: return im
        B = cv2.GaussianBlur(L, (0, 0), .8); X, Y = cv2.Sobel(B, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(B, cv2.CV_32F, 0, 1, ksize=3); g = lambda q: cv2.GaussianBlur(q, (0, 0), 2.0); a, b, d = g(X * X), g(X * Y), g(Y * Y)
        th = .5 * np.arctan2(2 * b, a - d); coh = np.sqrt((a - d) ** 2 + 4 * b * b) / (a + d + 1e-8); tx, ty = -np.sin(th), np.cos(th); acc = im.copy(); n = 1.0
        for t, q in ((.5, .9), (1.0, .7), (1.6, .45), (longueur, .25)):
            for s_ in (-1, 1): acc += q * cv2.remap(im, gx + tx * t * s_, gy + ty * t * s_, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); n += q
        m = m * np.clip((coh[..., None] - .25) / .45, 0, 1); im = im * (1 - m) + acc / n * m
    return im
