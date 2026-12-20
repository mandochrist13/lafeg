#!/usr/bin/env python3
"""Portrait d'Alain-Claude Kouakoua, version 3 : « tout part d'un point ».

Film de 65,2 s en 1920 × 1080 à 60 images par seconde, dessiné image par image
en Python et Skia avec les outils de Cinetic v3 (stage, fx, kinetic, lettering).
La voix du film court (C01 à C10) donne le minutage ; les mots à l'écran portent
le récit sans le son.

Depuis la racine du dépôt :

  PY=<environnement Cinetic>/bin/python
  $PY video/feg-portrait-cinetic/film.py still 4.3 12.6 --out video/feg-portrait-cinetic/work/stills
  $PY video/feg-portrait-cinetic/film.py proof 3.9 4.8 --out video/feg-portrait-cinetic/work/proof.mp4
  $PY video/feg-portrait-cinetic/film.py picture --out video/feg-portrait-cinetic/work/picture.mp4 --workers 4
"""
import argparse
import functools
import json
import math
import multiprocessing as mp
import sys
import tempfile
import time
from pathlib import Path

import cv2 as cv
import numpy as np
import skia as sk

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/cinetic-studio/scripts"))
import fx  # noqa: E402
import kinetic as kt  # noqa: E402
import lettering as lt  # noqa: E402
import stage as st  # noqa: E402

W, H, FPS = 1920, 1080, 60
SECONDS = 65.2
TOTAL = round(SECONDS * FPS)

KIT = ROOT / "video/feg-portrait-kit"
IMG = KIT / "assets/img"
LOGO = IMG / "logos"
FONTS = ROOT / "public/Police Feg/Police Feg"
HEAD = str(FONTS / "HyundaiSansHeadOffice-Regular.ttf")
TEXT = str(FONTS / "HyundaiSansTextOffice-Regular.ttf")

# Couleurs (charte FEG et logos du groupe ACK).
PAPER = (244, 242, 234)
INK = (26, 26, 26)
GREY = (112, 111, 104)
RULE = (196, 193, 182)
GREEN = (6, 61, 33)
GREEN2 = (10, 117, 55)
BRONZE = (174, 174, 125)
ORANGE = (255, 148, 0)
NAVY = (0, 74, 125)
SEA = (225, 230, 231)
YELLOW = (255, 230, 0)

SLOT = 188 / 1080  # centre vertical de la ligne de lecture
SUB = 262 / 1080  # ligne secondaire, plus petite


# --------------------------------------------------------------------------- outils

def col(c, a=1.0):
    return sk.Color(int(round(c[0])), int(round(c[1])), int(round(c[2])), int(round(255 * min(1, max(0, a)))))


def lerp(a, b, p):
    return a + (b - a) * p


def lerpc(c1, c2, p):
    return tuple(lerp(x, y, p) for x, y in zip(c1, c2))


def ph(t, a, b):
    return st.phase(t, a, b)


def arr(t, a, b):
    return st.arrive(t, a, b)


def trv(t, a, b, power=2.15):
    return st.travel(t, a, b, power)


def fast(t, a, b):
    """Départ vif, longue arrivée (la courbe des mots de Cinetic)."""
    return kt._ease(ph(t, a, b))


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def pulse(t, at, charge=4 / 60, fall=15 / 60):
    """Lumière au contact : montée de 3 à 5 images, retombée de 10 à 18."""
    if t < at - charge or t > at + fall:
        return 0.0
    if t < at:
        return smooth((t - (at - charge)) / charge)
    return (1 - (t - at) / fall) ** 2


def fill(c, a=1.0):
    return sk.Paint(AntiAlias=True, Color=col(c, a))


def stroke(c, w, a=1.0, cap=sk.Paint.kRound_Cap):
    return sk.Paint(AntiAlias=True, Color=col(c, a), Style=sk.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=cap)


def svg_path(d, sx=1.0, sy=None, dx=0.0, dy=0.0):
    """Chemins M/L/Z des cartes (geo/*.json), mis à l'échelle de l'écran."""
    sy = sx if sy is None else sy
    p = sk.Path()
    tok = d.replace("M", " M ").replace("L", " L ").replace("Z", " Z ").split()
    i = 0
    while i < len(tok):
        k = tok[i]
        if k == "Z":
            p.close()
            i += 1
        elif k in ("M", "L"):
            x, y = float(tok[i + 1]) * sx + dx, float(tok[i + 2]) * sy + dy
            (p.moveTo if k == "M" else p.lineTo)(x, y)
            i += 3
        else:  # suite implicite de L
            x, y = float(tok[i]) * sx + dx, float(tok[i + 1]) * sy + dy
            p.lineTo(x, y)
            i += 2
    return p


def load_rgba(path):
    a = cv.imread(str(path), cv.IMREAD_UNCHANGED)
    if a is None:
        raise FileNotFoundError(path)
    if a.ndim == 2:
        a = cv.cvtColor(a, cv.COLOR_GRAY2BGRA)
    elif a.shape[2] == 3:
        a = cv.cvtColor(a, cv.COLOR_BGR2BGRA)
    return np.ascontiguousarray(cv.cvtColor(a, cv.COLOR_BGRA2RGBA))


def to_image(rgba):
    img = sk.Image.fromarray(np.ascontiguousarray(rgba), colorType=sk.ColorType.kRGBA_8888_ColorType,
                             alphaType=sk.AlphaType.kUnpremul_AlphaType)
    return img.withDefaultMipmaps()


LIN = sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear)
CUB = sk.SamplingOptions(sk.CubicResampler.Mitchell())


def draw_img(c, img, cx, cy, w, alpha=1.0, blur=0.0, sampling=LIN, tint=None):
    h = w * img.height() / img.width()
    p = sk.Paint(AntiAlias=True)
    p.setAlphaf(max(0.0, min(1.0, alpha)))
    if blur > 0.2:
        p.setImageFilter(sk.ImageFilters.Blur(blur, blur))
    if tint is not None:
        color, amount = tint
        if amount > 0:
            p.setColorFilter(sk.ColorFilters.Lerp(amount, sk.ColorFilters.Matrix([
                1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0]),
                sk.ColorFilters.Blend(col(color), sk.BlendMode.kSrcIn)))
    c.drawImageRect(img, sk.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h), sampling, p)
    return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)


@functools.cache
def images():
    names = {
        "colas": LOGO / "colas.png", "bouygues": LOGO / "bouygues.png", "mika": LOGO / "mika-services.png",
        "soleo": LOGO / "soleo.png", "transform": LOGO / "transform.png", "ack": LOGO / "holding-ack.png",
        "feg": IMG / "feg-logo.png", "portrait": ROOT / "public/images/président2.png",
        "officiel": ROOT / "public/images/président.jpg",
    }
    out = {k: load_rgba(v) for k, v in names.items()}
    # Soleo est un JPEG sur fond blanc : le blanc devient transparent.
    s = out["soleo"].astype(np.float32)
    white = np.clip((s[..., :3].min(axis=2) - 200) / 55, 0, 1)
    out["soleo"][..., 3] = np.round(255 * (1 - white)).astype(np.uint8)
    # Logo FEG sans ses 71 points (ils volent séparément avant de se poser).
    letters = out["feg"].copy()
    yy, xx = np.mgrid[0:letters.shape[0], 0:letters.shape[1]]
    for p in feg_dots_local():
        letters[..., 3][np.hypot(xx - p[0], yy - p[1]) < 20.5] = 0
    out["feg-letters"] = letters
    return out


@functools.cache
def skimg(name):
    return to_image(images()[name])


@functools.cache
def feg_dots_local():
    return [(d["x"], d["y"]) for d in json.loads((IMG / "feg-logo-dots.json").read_text())]


@functools.cache
def geo(name):
    return json.loads((KIT / "geo" / name).read_text())


# --------------------------------------------------------------------------- les mots

@functools.cache
def run(text, size=80, y=SLOT, face=HEAD):
    return kt.title(face, text, size=size, center=(0.5, y))


@functools.cache
def mika_runs():
    return kt.alternates(HEAD, ["Mika Transports", "Mika Services"], prefix="Mika", size=80, center=(0.5, SLOT))


LINES = [
    dict(text="Il y a des forteresses", groups=["Il y a des", "forteresses"], at=[1.00, 1.42], until=2.28),
    dict(text="que l'on croit imprenables.", groups=["que l'on croit", "imprenables."], at=[2.28, 2.78],
         until=4.04, out="fade"),
    dict(text="Colas Gabon", at=[4.55], until=5.42),
    dict(text="filiale du groupe Bouygues", groups=["filiale du", "groupe Bouygues"], at=[5.42, 6.54], until=7.90),
    dict(text="Un homme en a pris le contrôle.", groups=["Un homme", "en a pris", "le contrôle."],
         at=[7.90, 8.68, 9.82], until=10.72, out="fade"),
    dict(text="Alain-Claude Kouakoua", at=[12.99], until=14.98, out="roll"),
    dict(text="le patron des patrons", roll=(14.98, 15.22), until=16.80, out="fade"),
    dict(text="Né en 1959", groups=["Né en", "1959"], at=[17.72, 17.95], until=20.25, out="fade"),
    dict(text="Débuts modestes", at=[20.74], until=22.28),
    dict(text="Mika Transports", mika=0, at=[22.28], until=25.98, out="alt"),
    dict(text="Mika Services", mika=1, alt=(25.98, 26.22), until=29.40, out="fade"),
    dict(text="2009 · Lambaréné", groups=["2009", "· Lambaréné"], at=[30.42, 31.52], until=32.55),
    dict(text="le pays découvre son savoir-faire", groups=["le pays découvre", "son savoir-faire"],
         at=[32.55, 33.22], until=35.74, out="fade"),
    dict(text="Trois ans plus tard", at=[36.28], until=37.87),
    dict(text="ses sociétés sous une seule bannière", groups=["ses sociétés", "sous une seule bannière"],
         at=[37.87, 38.48], until=41.96, out="fade"),
    dict(text="Carrefour Acaé", at=[42.92], until=43.95),
    dict(text="Échangeur du Camp de Gaulle", groups=["Échangeur du", "Camp de Gaulle"], at=[43.95, 44.60],
         until=45.64),
    dict(text="Front de mer", at=[45.64], until=46.73),
    dict(text="le nouveau visage de la capitale", groups=["le nouveau visage", "de la capitale"],
         at=[47.21, 48.23], until=49.76, out="fade"),
    dict(text="À la tête de la FEG", groups=["À la tête", "de la FEG"], at=[50.31, 50.98], until=53.12),
    dict(text="il porte la voix des entreprises", groups=["il porte la voix", "des entreprises"],
         at=[53.12, 53.71], until=55.19),
    dict(text="258 recommandations en 2026", groups=["258 recommandations", "en 2026"], at=[55.19, 56.29],
         until=58.97, out="fade"),
    dict(text="Alain-Claude Kouakoua", at=[59.19], until=60.82),
    dict(text="Un nom qui suffit à lui-même.", groups=["Un nom", "qui suffit", "à lui-même."],
         at=[60.82, 61.16, 61.70], until=63.22, out="roll"),
    dict(text="Alain-Claude Kouakoua", roll=(63.22, 63.48), until=99.0, out="hold"),
]

SUBS = [
    dict(text="produits pétroliers et gaz", at=23.34, until=25.95),
    dict(text="hydrocarbures et BTP", at=27.18, until=29.40),
]


def line_run(L):
    if "mika" in L:
        return mika_runs()[L["mika"]]
    return run(L["text"])


@functools.cache
def phrase(i):
    L = LINES[i]
    groups = L.get("groups") or [L["text"]]
    return kt.Phrase(line_run(L), groups)


def draw_lines(c, t):
    """Une seule place pour lire : la ligne au tiers haut, puis une ligne secondaire."""
    ink = col(INK)
    clear = col(INK, 0)
    for i, L in enumerate(LINES):
        start = L["at"][0] if "at" in L else (L.get("roll") or L.get("alt"))[0]
        out = L.get("out", "cut")
        end = L["until"] + (0.16 if out == "fade" else 0)
        if not (start <= t < end):
            continue
        if "roll" in L and t < L["roll"][1]:
            prev = LINES[i - 1]
            p = trv(t, *L["roll"])
            kt.roll(c, line_run(prev), line_run(L), p, sk.Paint(AntiAlias=True, Color=ink))
            continue
        if "alt" in L and t < L["alt"][1]:
            a, b = mika_runs()
            c.drawPath(a.select("Mika").path, sk.Paint(AntiAlias=True, Color=ink))
            p = trv(t, *L["alt"])
            kt.roll(c, a.select("Transports"), b.select("Services"), p, sk.Paint(AntiAlias=True, Color=ink))
            continue
        if "roll" in L or "alt" in L:
            r = line_run(L)
            a = 1 - ph(t, L["until"], L["until"] + 0.16) if out == "fade" else 1
            c.save()
            c.translate(0, -10 * (1 - a))
            c.drawPath(r.path, sk.Paint(AntiAlias=True, Color=col(INK, a)))
            c.restore()
            continue
        a = 1 - ph(t, L["until"], L["until"] + 0.16) if out == "fade" else 1.0
        c.save()
        c.translate(0, -10 * (1 - a))
        for rd in phrase(i).read(t, L["at"], half=0.048, offset=(0.0, 20.0)):
            rd.draw(c, col(INK, a), start_color=col(INK, 0), blur=5)
        c.restore()
    for S in SUBS:
        if S["at"] <= t < S["until"] + 0.16:
            r = run(S["text"], size=46, y=SUB, face=TEXT)
            a = min(arr(t, S["at"], S["at"] + 0.22), 1 - ph(t, S["until"], S["until"] + 0.16))
            c.save()
            c.translate(0, 12 * (1 - arr(t, S["at"], S["at"] + 0.3)))
            c.drawPath(r.path, sk.Paint(AntiAlias=True, Color=col(GREY, a)))
            c.restore()
    del clear


# --------------------------------------------------------------------------- 1. la forteresse

FP, FR0, FR1 = 24, 8.5, 12.7


@functools.cache
def fort_cells():
    cells = []
    for r in range(20):
        for cc in range(46):
            tower = (cc <= 7 or cc >= 38) and r <= 15
            tower_cren = (cc <= 7 or cc >= 38) and 16 <= r <= 17 and (cc % 8) in (0, 1, 3, 4, 6, 7)
            wall = 6 <= cc <= 39 and r <= 11
            wall_cren = 8 <= cc <= 37 and 12 <= r <= 13 and (cc - 8) % 4 in (0, 1) and not 15 <= cc <= 30
            keep = 16 <= cc <= 29 and r <= 16
            keep_cren = 16 <= cc <= 29 and 17 <= r <= 18 and (cc - 16) % 3 != 2
            gate = (20 <= cc <= 25 and r <= 6) or (21 <= cc <= 24 and r == 7)
            if (tower or tower_cren or wall or wall_cren or keep or keep_cren) and not gate:
                cells.append((cc, r))
    return cells


def fort_xy(cc, r):
    return 960 + (cc - 22.5) * FP, 930 - r * FP


def draw_fort(c, t):
    p = fill(INK)
    for cc, r in fort_cells():
        x, y = fort_xy(cc, r)
        land = -0.10 + 0.062 * r + 0.0045 * abs(cc - 22.5)
        if t < land - 0.06:
            continue
        drop = 1 - arr(t, land - 0.06, land + 0.16)
        a = ph(t, land - 0.06, land - 0.01)
        grow = trv(t, 2.80 + 0.011 * r, 2.98 + 0.011 * r)
        rad = lerp(FR0, FR1, grow)
        p.setColor(col(INK, a))
        c.drawCircle(x, y - 64 * drop, rad, p)


# --------------------------------------------------------------------------- 2. Colas, filiale de Bouygues

COLAS_A = (960, 612, 860)
COLAS_B = (1322, 640, 540)
BOUY_X, BOUY_Y, BOUY_W = 594, 640, 470
LINK_Y = 640


def colas_pose(t):
    p = trv(t, 5.42, 6.00)
    return tuple(lerp(a, b, p) for a, b in zip(COLAS_A, COLAS_B))


def bouy_x(t):
    if t < 8.99:
        return lerp(-330, BOUY_X, arr(t, 5.52, 6.10))
    return lerp(BOUY_X, -420, trv(t, 8.99, 9.42, 2.6))


def link_ends(t):
    cx, cy, cw = colas_pose(t)
    xb = cx - cw / 2 - 20
    xa = BOUY_X + BOUY_W / 2 + 20
    return xa, xb


def man_org(t):
    """Le point orange : apparition sur le lien, puis place de la maison mère."""
    xa, xb = link_ends(max(t, 6.2))
    mx = (xa + xb) / 2
    if t < 9.08:
        return mx, LINK_Y, 17
    p = trv(t, 9.08, 9.84)
    return lerp(mx, BOUY_X, p), LINK_Y, lerp(17, 30, smooth(ph(t, 9.30, 9.84)))


def draw_org(c, t, with_man=False):
    cx, cy, cw = colas_pose(t)
    draw_img(c, skimg("colas"), cx, cy, cw)
    bx = bouy_x(t)
    if t >= 5.52 and bx > -400:
        draw_img(c, skimg("bouygues"), bx, BOUY_Y, BOUY_W)
    xa, xb = link_ends(t)
    if t >= 6.05:
        line = stroke(INK, 3.2)
        if t < 8.99:
            end = lerp(xa, xb, trv(t, 6.05, 6.42))
            c.drawLine(xa, LINK_Y, end, LINK_Y, line)
        else:
            mx, my, mr = man_org(t)
            # coupé net à 8,99 s : la part gauche repart avec Bouygues
            left_end = lerp(mx - 22, xa, trv(t, 8.99, 9.18))
            shift = bx - BOUY_X
            if left_end + shift > xa + shift + 1 and bx > -380:
                c.drawLine(xa + shift, LINK_Y, left_end + shift, LINK_Y, line)
            c.drawLine(mx + mr + 9, LINK_Y, xb, LINK_Y, line)
    if 6.25 <= t < 8.40:
        a = min(arr(t, 6.25, 6.45), 1 - ph(t, 8.18, 8.36))
        r = run("filiale", size=36, y=(LINK_Y - 36) / 1080, face=TEXT)
        c.save()
        c.translate((xa + xb) / 2 - 960, 0)
        c.drawPath(r.path, fill(GREY, a))
        c.restore()


def org_light(rgb, t):
    """« le contrôle » : la lumière part du point et touche Colas."""
    k = pulse(t, 10.00, 5 / 60, 18 / 60)
    if k <= 0:
        return rgb
    cx, cy, cw = colas_pose(t)
    x0, x1 = int(cx - cw / 2 - 60), int(cx + cw / 2 + 60)
    y0, y1 = int(cy - 200), int(cy + 200)
    crop = rgb[y0:y1, x0:x1]
    mask = np.zeros(crop.shape[:2], np.float32)
    colas = images()["colas"]
    h = int(round(cw * colas.shape[0] / colas.shape[1]))
    al = cv.resize(colas[..., 3], (int(round(cw)), h), interpolation=cv.INTER_AREA).astype(np.float32) / 255
    ox, oy = int(round(cx - cw / 2)) - x0, int(round(cy - h / 2)) - y0
    mask[oy:oy + h, ox:ox + al.shape[1]] = al[: mask.shape[0] - oy, : mask.shape[1] - ox]
    rgb = rgb.copy()
    rgb[y0:y1, x0:x1] = fx.spill(np.ascontiguousarray(crop), mask * k, ORANGE, radius=46, gain=1.1)
    return rgb


# --------------------------------------------------------------------------- 3. le portrait

PORT_C = (960, 625)
PORT_R = 285
RING_R = 338
RING_N = 48


def man_portrait_pose(t):
    """Centre et rayon du point devenu portrait, de 10,70 s à 17,40 s."""
    if t < 11.80:
        p = trv(t, 10.70, 11.70)
        return lerp(BOUY_X, PORT_C[0], p), lerp(LINK_Y, PORT_C[1], p), lerp(30, 34, p)
    if t < 16.85:
        g = fast(t, 11.80, 12.42)
        return PORT_C[0], PORT_C[1], lerp(34, PORT_R, g)
    p = trv(t, 16.85, 17.38)
    return lerp(PORT_C[0], ROAD_X0 - 60, p), lerp(PORT_C[1], ROAD_Y, p), lerp(PORT_R, 14, p ** 0.8)


@functools.cache
def portrait_crop():
    """Carré centré sur le visage dans président2.png."""
    a = images()["portrait"]
    cx, cy, side = 562, 385, 700
    x0, y0 = int(cx - side / 2), int(cy - side / 2)
    pad = np.zeros((side, side, 4), np.uint8)
    xs0, ys0 = max(0, x0), max(0, y0)
    xs1, ys1 = min(a.shape[1], x0 + side), min(a.shape[0], y0 + side)
    pad[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0] = a[ys0:ys1, xs0:xs1]
    pad[..., 3] = np.where(pad[..., 3] > 0, pad[..., 3], 0)
    return to_image(pad)


def draw_man_disc(c, x, y, r, photo=1.0, blur=0.0, zoom=1.0, ring=ORANGE):
    if r <= 0.5:
        return
    c.drawCircle(x, y, r, fill(ORANGE))
    if photo > 0.01 and r > 20:
        path = sk.Path()
        path.addCircle(x, y, r - 3)
        c.save()
        c.clipPath(path, doAntiAlias=True)
        side = 2 * PORT_R * 1.04 * zoom
        img = portrait_crop()
        p = sk.Paint(AntiAlias=True)
        p.setAlphaf(min(1, photo))
        if blur > 0.2:
            p.setImageFilter(sk.ImageFilters.Blur(blur, blur))
        c.drawImageRect(img, sk.Rect.MakeXYWH(x - side / 2, y - side / 2, side, side), LIN, p)
        c.restore()
        c.drawCircle(x, y, r - 1.5, stroke(ring, 6, min(1, photo)))


@functools.cache
def ring_points():
    pts = []
    for k in range(RING_N):
        a = -math.pi / 2 + 2 * math.pi * k / RING_N
        pts.append((PORT_C[0] + RING_R * math.cos(a), PORT_C[1] + RING_R * math.sin(a)))
    return pts


ROAD_X0, ROAD_X1, ROAD_Y = 360, 1311, 660


@functools.cache
def road_points():
    return [(lerp(ROAD_X0, ROAD_X1, k / (RING_N - 1)), ROAD_Y) for k in range(RING_N)]


@functools.cache
def ring_to_road():
    """Les points du cercle se rangent sur la route, de gauche à droite."""
    order = sorted(range(RING_N), key=lambda k: (ring_points()[k][0], ring_points()[k][1]))
    dest = [0] * RING_N
    for slot, k in enumerate(order):
        dest[k] = slot
    return dest


@functools.cache
def patron_starts():
    """Points de départ des 48 patrons : partout dans le cadre, loin du portrait et de la ligne de lecture."""
    rng = np.random.default_rng(21)
    out = []
    while len(out) < RING_N:
        x, y = rng.uniform(110, W - 110), rng.uniform(340, H - 70)
        if math.dist((x, y), PORT_C) > 430 and all(math.dist((x, y), q) > 70 for q, _ in out):
            out.append(((float(x), float(y)), float(rng.uniform(0, 0.55))))
    # le plus proche de son point d'arrivée part en premier : pas de croisements inutiles
    pts = ring_points()
    order = sorted(range(RING_N), key=lambda k: math.atan2(pts[k][1] - PORT_C[1], pts[k][0] - PORT_C[0]))
    starts = sorted(out, key=lambda s: math.atan2(s[0][1] - PORT_C[1], s[0][0] - PORT_C[0]))
    res = [None] * RING_N
    for k, s in zip(order, starts):
        res[k] = s
    return res


ROAD_C = (166, 162, 148)  # plots de la route : plus présents que le filet


def road_wave(t, j):
    """Naissance (18,46 s) : un éclair orange court sur toute la route, de gauche à droite."""
    at = 18.46 + 0.85 * j / (RING_N - 1)
    return math.exp(-((t - at) / 0.075) ** 2)


FLOWS = (27.52, 28.16)  # arrivées au dôme sur les temps 28,22 et 28,86


def flow_wave(t, j):
    """« Hydrocarbures et BTP » : deux impulsions marine (couleur Mika) coulent vers le dôme."""
    return max(math.exp(-((t - a - 0.70 * j / (RING_N - 1)) / 0.08) ** 2) for a in FLOWS)


def draw_ring_and_road(c, t):
    """Les patrons convergent (13,2 s) et se posent autour de lui (15,04 s), puis la route de sa vie (16,85 s)."""
    if t < 13.2:
        return
    pts, road, dest = ring_points(), road_points(), ring_to_road()
    p = fill(BRONZE)
    for k in range(RING_N):
        pop_at = 15.04 + 0.70 * k / RING_N
        x, y = pts[k]
        if t < pop_at:
            (sx, sy), delay = patron_starts()[k]
            t0 = 13.2 + delay
            if t < t0:
                continue
            q = trv(t, t0, pop_at, 2.4)
            bend = ((sx + x) / 2 + (y - sy) * 0.18, (sy + y) / 2 - (x - sx) * 0.18)
            x, y = st.arc(q, (sx, sy), bend, (x, y))
            p.setColor(col(BRONZE, smooth(ph(t, t0, t0 + 0.35))))
            c.drawCircle(x, y, lerp(3.2, 5.0, q), p)
            continue
        s = st.settle(t, pop_at, pop_at + 0.24)
        r = 5 + 3 * s
        colr = BRONZE
        if t >= 16.85:
            j = dest[k]
            a0 = 16.85 + 0.22 * j / RING_N
            q = trv(t, a0, a0 + 0.46)
            mid = ((x + road[j][0]) / 2, min(y, road[j][1]) - 60)
            x, y = st.arc(q, (x, y), mid, road[j])
            r = lerp(8, 5.4, q)
            colr = lerpc(BRONZE, ROAD_C, q)
            if 18.2 < t < 19.6:
                w = road_wave(t, j)
                colr = lerpc(colr, ORANGE, 0.85 * w)
                r *= 1 + 0.75 * w
            colr = road_color(t, j, colr)
            r *= road_pop(t, j)
            if 27.3 < t < 29.2:
                w = flow_wave(t, j)
                colr = lerpc(colr, NAVY, 0.9 * w)
                r *= 1 + 0.55 * w
        p.setColor(col(colr))
        c.drawCircle(x, y, r, p)


HOPS = (21.034, 21.350, 21.665)  # « débuts modestes » : atterrissages sur les demi-temps 21,274 · 21,589 · 21,905 (barre)
HOP_LEN = 0.24


def man_road_y(t):
    for h in HOPS:
        if h <= t < h + HOP_LEN:
            return ROAD_Y - 16 * math.sin(math.pi * ph(t, h, h + HOP_LEN))
    return ROAD_Y


def man_road_x(t):
    if t < HOPS[0]:
        return ROAD_X0 - 60
    if t < 22.28:
        step = sum(arr(t, h, h + HOP_LEN) for h in HOPS)
        return ROAD_X0 - 60 + 40 * step / len(HOPS)
    if t < 25.98:
        return lerp(ROAD_X0 - 20, 1000, trv(t, 22.28, 24.90, 1.8))
    return lerp(1000, MIKA_DOT[0], trv(t, 25.98, 26.40, 2.4))


def road_color(t, j, base):
    x = road_points()[j][0]
    if t < 22.28:
        return base
    passed = man_road_x(t) - x
    return lerpc(base, ORANGE, smooth(passed / 18))


@functools.cache
def pass_times():
    """Instant où le point orange passe chaque plot de la route."""
    out = []
    for x, _ in road_points():
        at = next((u for u in np.arange(22.28, 26.41, 0.005) if man_road_x(u) >= x), None)
        out.append(at)
    return out


def road_pop(t, j):
    at = pass_times()[j]
    if at is None or t < at:
        return 1.0
    return 1 + 0.5 * math.sin(math.pi * ph(t, at, at + 0.18))


MIKA_C = (1250, 556, 560)


@functools.cache
def mika_dot():
    cx, cy, w = MIKA_C
    s = w / 787
    return cx - w / 2 + 521.7 * s, cy - 377 * s / 2 + 335.0 * s


MIKA_DOT = (1341.2, 660.0)


def man_pose(t):
    """(x, y, r, photo, blur, zoom) du personnage-point, ou None."""
    if 8.29 <= t < 10.70:
        x, y, r = man_org(t)
        return x, y, r * st.settle(t, 8.29, 8.55), 0, 0, 1
    if 10.70 <= t < 17.40:
        x, y, r = man_portrait_pose(t)
        if t < 16.85:
            photo = smooth(ph(t, 11.86, 12.20))
            blur = lerp(14, 0, fast(t, 11.80, 12.55))
            zoom = lerp(1.14, 1.0, fast(t, 11.80, 12.9))
        else:
            photo = smooth((r - 40) / 120)
            blur, zoom = 0, 1.0
        return x, y, r, photo, blur, zoom
    if 17.40 <= t < 26.62:
        x = man_road_x(t)
        y = man_road_y(t)
        r = 14
        if t >= 26.40:
            r = 14 * (1 - smooth(ph(t, 26.40, 26.60)))
        return x, y, r, 0, 0, 1
    if 29.48 <= t < 35.82:
        p = trv(t, 30.95, 31.52)
        x, y = st.arc(p, MIKA_DOT, ((MIKA_DOT[0] + LAMB[0]) / 2, min(MIKA_DOT[1], LAMB[1]) - 140), LAMB)
        r = 14 * smooth(ph(t, 29.70, 29.95)) * (1 - smooth(ph(t, 35.62, 35.80)))
        return x, y, r, 0, 0, 1
    return None


def draw_man(c, t):
    pose = man_pose(t)
    if pose is None:
        return
    x, y, r, photo, blur, zoom = pose
    draw_man_disc(c, x, y, r, photo, blur, zoom)
    # onde de naissance (18,42 s) et contact à Lambaréné (31,52 s)
    for at, rr in ((18.42, 70), (31.52, 64)):
        if at <= t < at + 0.5:
            q = ph(t, at, at + 0.5)
            c.drawCircle(x, y, lerp(r, rr, arr(t, at, at + 0.5)), stroke(ORANGE, 3, 0.7 * (1 - q)))


def draw_portrait_ring(c, t):
    if t >= 17.05:
        # la route elle-même, fine, sous les plots
        e = lerp(ROAD_X0, ROAD_X1, trv(t, 17.05, 17.70))
        c.drawLine(ROAD_X0, ROAD_Y, e, ROAD_Y, stroke((184, 180, 168), 2.0))
    draw_ring_and_road(c, t)


# --------------------------------------------------------------------------- 4. Mika Services

def draw_mika(c, t):
    draw_portrait_ring(c, t)
    if t >= 26.30:
        cx, cy, w = MIKA_C
        q = ph(t, 26.30, 26.62)
        # matte circulaire depuis le point de contact (révélation en 19 images)
        c.save()
        path = sk.Path()
        path.addCircle(MIKA_DOT[0], MIKA_DOT[1], lerp(0, 520, fast(t, 26.30, 26.62)))
        if q < 1:
            c.clipPath(path, doAntiAlias=True)
        draw_img(c, skimg("mika"), cx, cy, w)
        c.restore()


def mika_light(rgb, t):
    k = max(pulse(t, 26.40, 4 / 60, 16 / 60), *(0.5 * pulse(t, a + 0.72, 3 / 60, 12 / 60) for a in FLOWS))
    if k <= 0:
        return rgb
    x0, y0 = int(MIKA_DOT[0] - 160), int(MIKA_DOT[1] - 120)
    crop = rgb[y0:y0 + 240, x0:x0 + 320]
    yy, xx = np.mgrid[0:240, 0:320]
    m = (np.hypot(xx - 160, yy - 120) < 16).astype(np.float32) * k
    rgb = rgb.copy()
    rgb[y0:y0 + 240, x0:x0 + 320] = fx.spill(np.ascontiguousarray(crop), m, ORANGE, radius=60, gain=1.4)
    return rgb


# --------------------------------------------------------------------------- 5. Lambaréné

GA = dict(s=0.885, left=626.5, top=298.0, x0=752.9, y0=134.1)


def ga_xy(x, y):
    return GA["left"] + (x - GA["x0"]) * GA["s"], GA["top"] + (y - GA["y0"]) * GA["s"]


LAMB = ga_xy(951.1, 526.3)
MAP_PITCH, MAP_R = 15, 4.8


@functools.cache
def gabon_dots():
    s = GA["s"]
    path = svg_path(geo("gabon.json")["gabon"], s, s, GA["left"] - GA["x0"] * s, GA["top"] - GA["y0"] * s)
    surf = sk.Surface(W, H)
    cv_ = surf.getCanvas()
    cv_.clear(sk.Color(0, 0, 0))
    cv_.drawPath(path, sk.Paint(AntiAlias=True, Color=sk.Color(255, 255, 255)))
    mask = surf.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255
    mask = cv.blur(mask, (7, 7))
    pts = []
    for y in np.arange(GA["top"] + 4, GA["top"] + 740, MAP_PITCH):
        for x in np.arange(GA["left"] + 4, GA["left"] + 700, MAP_PITCH):
            if mask[int(y), int(x)] > 0.5:
                pts.append((float(x), float(y)))
    pts = np.array(pts)
    d = np.hypot(pts[:, 0] - LAMB[0], pts[:, 1] - LAMB[1])
    return pts, d / d.max()


def draw_gabon(c, t):
    pts, d = gabon_dots()
    p = fill(BRONZE)
    for (x, y), dd in zip(pts, d):
        ta = 32.62 + 2.30 * dd
        q = smooth(ph(t, ta, ta + 0.20))
        rim = math.exp(-((t - ta - 0.06) / 0.07) ** 2)
        colr = lerpc(BRONZE, GREEN2, q)
        colr = lerpc(colr, (255, 214, 140), 0.65 * rim)
        p.setColor(col(colr))
        c.drawCircle(x, y, MAP_R * (1 + 0.45 * rim), p)
    credit(c, "© les contributeurs d’OpenStreetMap · Natural Earth")


@functools.cache
def label(text, size, x, y, align=0.0, face=TEXT):
    """Petite légende posée sur sa ligne de base (mentions, crédits)."""
    return lt.shape(face, text).place(size, x, y, align=align)


def credit(c, text):
    c.drawPath(label(text, 22, 1818, 1016, 1.0).path, fill(GREY))


# --------------------------------------------------------------------------- 6. la Holding ACK

ROW = [("mika", 560), ("soleo", 960), ("transform", 1360)]
BOX_W, BOX_H = 340, 170
ACK_C = (960, 612, 640)


def fit_w(name, bw, bh):
    a = images()[name]
    return min(bw, bh * a.shape[1] / a.shape[0])


def holding_logo_poses(t):
    """Position, largeur et teinte de chaque logo de société."""
    out = []
    for i, (name, x) in enumerate(ROW):
        w = fit_w(name, BOX_W, BOX_H)
        spread = arr(t, 37.80, 38.16)
        x1 = lerp(960, x, spread)
        pull = trv(t, 38.52, 39.10)
        x2 = lerp(x1, 960 + (x - 960) * 0.52, pull)
        w2 = w * lerp(1, 0.86, pull)
        out.append((name, x2, 640, w2, pull))
    return out


@functools.cache
def transfer():
    """Masques du transfert d'encre (cadrage serré, coordonnées locales)."""
    x0, y0, cw, ch = 560, 420, 800, 400
    src = np.zeros((ch, cw), np.float32)
    for name, x, y, w, _ in holding_logo_poses(39.10):
        a = images()[name][..., 3]
        h = int(round(w * a.shape[0] / a.shape[1]))
        m = cv.resize(a, (int(round(w)), h), interpolation=cv.INTER_AREA).astype(np.float32) / 255
        ox, oy = int(round(x - w / 2)) - x0, int(round(y - h / 2)) - y0
        src[oy:oy + h, ox:ox + m.shape[1]] = np.maximum(src[oy:oy + h, ox:ox + m.shape[1]], m)
    cx, cy, w = ACK_C
    a = images()["ack"][..., 3]
    h = int(round(w * a.shape[0] / a.shape[1]))
    m = cv.resize(a, (int(round(w)), h), interpolation=cv.INTER_AREA).astype(np.float32) / 255
    dst = np.zeros_like(src)
    ox, oy = int(round(cx - w / 2)) - x0, int(round(cy - h / 2)) - y0
    dst[oy:oy + h, ox:ox + m.shape[1]] = m
    return (x0, y0), fx.Transfer(src, dst, count=5200, seed=7, stagger=0.3, bend=(0, -34), spread=9)


PASSING = ["mika", "soleo", "transform"]


def draw_holding(c, t):
    if t < 37.80:
        k = int((t - 36.20) * FPS / 9)
        name = PASSING[k % 3]
        w = fit_w(name, 520, 260)
        draw_img(c, skimg(name), 960, 640, w)
        return
    if t < 39.10:
        for name, x, y, w, pull in holding_logo_poses(t):
            draw_img(c, skimg(name), x, y, w, tint=(NAVY, pull))
        return
    if t >= 39.62:
        cx, cy, w = ACK_C
        draw_img(c, skimg("ack"), cx, cy, w, tint=(NAVY, 1 - smooth(ph(t, 39.62, 40.10))))


def holding_post(rgb, t):
    if 39.10 <= t < 39.62:
        (x0, y0), tr = transfer()
        cov = tr.at(ph(t, 39.10, 39.62))
        layer = np.zeros(cov.shape + (4,), np.uint8)
        a = np.clip(cov, 0, 1)
        for i in range(3):
            layer[..., i] = np.rint(NAVY[i] * a)
        layer[..., 3] = np.rint(255 * a)
        rgb = fx.over(rgb, layer, (x0, y0))
    for at, (lx, ly) in zip((40.93, 41.06, 41.20), ack_domes()):
        k = pulse(t, at, 4 / 60, 15 / 60)
        if k > 0:
            x0, y0 = int(lx - 120), int(ly - 100)
            crop = rgb[y0:y0 + 200, x0:x0 + 240]
            yy, xx = np.mgrid[0:200, 0:240]
            m = (np.hypot(xx - 120, yy - 100) < 18).astype(np.float32) * k
            rgb = rgb.copy()
            rgb[y0:y0 + 200, x0:x0 + 240] = fx.spill(np.ascontiguousarray(crop), m, ORANGE, radius=50, gain=1.3)
    return rgb


@functools.cache
def ack_domes():
    cx, cy, w = ACK_C
    s = w / 909
    left, top = cx - w / 2, cy - 454 * s / 2
    return [(left + x * s, top + y * s) for x, y in ((510.9, 446.7), (624.3, 441.2), (738.5, 435.5))]


# --------------------------------------------------------------------------- 7. Libreville

LBV_DY = 60
LBV_CENTER = (847.5, 445.4 + LBV_DY)


def lbv(x, y):
    return x, y + LBV_DY


@functools.cache
def lbv_paths():
    g = geo("libreville.json")
    land = svg_path(g["land"], 1, 1, 0, LBV_DY)
    roads = {k: svg_path(v, 1, 1, 0, LBV_DY) for k, v in g["roads"].items()}
    sea = svg_path(g["seafront"], 1, 1, 0, LBV_DY)
    return land, roads, sea


@functools.cache
def lbv_layers():
    """Fond (mer, terre) et deux états du réseau routier, rendus une fois."""
    land, roads, _ = lbv_paths()
    out = {}
    s = sk.Surface(W, H)
    c = s.getCanvas()
    c.clear(col(SEA))
    c.drawPath(land, fill(PAPER))
    out["ground"] = s.makeImageSnapshot()
    # « il dessine le nouveau visage de la capitale » : le réseau fort est tracé à sa couleur, l'orange
    for key, ink, a_main, a_sec, a_ter, w_main, w_sec in (("faint", INK, 0.62, 0.38, 0.18, 2.0, 1.3),
                                                         ("strong", ORANGE, 1.0, 0.9, 0.0, 3.4, 1.8)):
        s2 = sk.Surface(W, H)
        c2 = s2.getCanvas()
        c2.clear(sk.Color(0, 0, 0, 0))
        if a_ter:
            c2.drawPath(roads["tertiary"], stroke(ink, 1.0, a_ter))
        c2.drawPath(roads["secondary"], stroke(ink, w_sec, a_sec))
        c2.drawPath(roads["motorway_trunk_primary"], stroke(ink, w_main, a_main))
        out[key] = s2.makeImageSnapshot()
    return out


PLACES = {
    "acae": lbv(976.7, 689.6),
    "gaulle": lbv(789.0, 312.2),
    "mer": lbv(841.6, 505.5),
}


def radial_reveal(c, image, center, radius, soft=140):
    """Matte qui avance depuis un point (révèle une couche rendue)."""
    if radius <= 0:
        return
    c.saveLayer()
    c.drawImage(image, 0, 0)
    rr = radius + soft
    shader = sk.GradientShader.MakeRadial(sk.Point(*center), rr, [col((0, 0, 0), 1), col((0, 0, 0), 1),
                                                                   col((0, 0, 0), 0)],
                                          [0.0, max(0.0, radius / rr - 0.001), 1.0])
    p = sk.Paint(Shader=shader)
    p.setBlendMode(sk.BlendMode.kDstIn)
    c.drawRect(sk.Rect.MakeWH(W, H), p)
    c.restore()


def draw_libreville(c, t, fade_out=0.0):
    L = lbv_layers()
    c.drawImage(L["ground"], 0, 0)
    radial_reveal(c, L["faint"], LBV_CENTER, lerp(0, 1500, trv(t, 42.40, 45.30, 1.6)))
    radial_reveal(c, L["strong"], PLACES["acae"], lerp(0, 1700, trv(t, 47.10, 48.90, 1.7)))
    _, _, sea = lbv_paths()
    if t >= 45.64:
        m = sk.PathMeasure(sea, False)
        seg = sk.Path()
        m.getSegment(0, m.getLength() * trv(t, 45.64, 46.30), seg, True)
        c.drawPath(seg, stroke(ORANGE, 7))
    for key, at in (("acae", 42.92), ("gaulle", 44.60)):
        if t >= at:
            x, y = PLACES[key]
            c.drawCircle(x, y, 12 * st.settle(t, at, at + 0.26), fill(ORANGE))
            if t < at + 0.5:
                q = ph(t, at, at + 0.5)
                c.drawCircle(x, y, lerp(12, 64, arr(t, at, at + 0.5)), stroke(ORANGE, 3, 0.7 * (1 - q)))
    # la ligne de lecture garde un fond calme
    g = sk.GradientShader.MakeLinear([sk.Point(0, 110), sk.Point(0, 330)], [col(PAPER, 1), col(PAPER, 0)])
    c.drawRect(sk.Rect.MakeLTRB(0, 0, W, 330), sk.Paint(Shader=g))
    credit(c, "© les contributeurs d’OpenStreetMap")
    if fade_out > 0:
        c.drawRect(sk.Rect.MakeWH(W, H), fill(PAPER, fade_out))


# --------------------------------------------------------------------------- 8. la FEG et ses 258 recommandations

FEG_S = 0.65
FEG_C = (960, 640)


def feg_xy(x, y):
    return FEG_C[0] - 866 * FEG_S / 2 + x * FEG_S, FEG_C[1] - 800 * FEG_S / 2 + y * FEG_S


@functools.cache
def flight_sources():
    """71 points pris sur la ville (les trois lieux, puis des carrefours du réseau)."""
    rng = np.random.default_rng(11)
    L = lbv_layers()
    a = L["strong"].toarray(colorType=sk.kRGBA_8888_ColorType)[..., 3]
    ys, xs = np.nonzero(a > 160)
    keep = (np.hypot(xs - 900, ys - 560) < 420) & (ys > 340)
    xs, ys = xs[keep], ys[keep]
    pick = rng.choice(len(xs), 68, replace=False)
    pts = [PLACES["acae"], PLACES["gaulle"], PLACES["mer"]] + [(float(xs[i]), float(ys[i])) for i in pick]
    dots = [feg_xy(x, y) for x, y in feg_dots_local()]
    # appariement glouton : chaque point de la ville va au point du logo le plus proche encore libre
    order = sorted(range(71), key=lambda i: pts[i][1])
    free = set(range(71))
    match = {}
    for i in order:
        j = min(free, key=lambda j: math.dist(pts[i], dots[j]))
        match[i] = j
        free.remove(j)
    return [(pts[i], dots[match[i]]) for i in range(71)]


GRID_COLS, GRID_ROWS, GRID_P = 43, 6, 36
HEAD_DOT = 1  # le point du sommet du logo : « À la tête de la FEG »
HEAD_CELL = 2 * GRID_COLS + 21  # case (960, 632) : au centre du médaillon du carton final
HALOS = (51.20, 53.42, 57.90)  # il s'allume, sa voix part, il attend son nom (temps de la musique)


@functools.cache
def grid_points():
    x0 = 960 - (GRID_COLS - 1) * GRID_P / 2
    y0 = 650 - (GRID_ROWS - 1) * GRID_P / 2
    return [(x0 + (k % GRID_COLS) * GRID_P, y0 + (k // GRID_COLS) * GRID_P) for k in range(GRID_COLS * GRID_ROWS)]


@functools.cache
def grid_assign():
    """Les 71 points du logo prennent les cases les plus proches ; 187 nouveaux points s'ajoutent."""
    dots = [feg_xy(x, y) for x, y in feg_dots_local()]
    cells = grid_points()
    free = set(range(len(cells))) - {HEAD_CELL}
    first = {HEAD_DOT: HEAD_CELL}
    for i in sorted(range(71), key=lambda i: dots[i][0]):
        if i == HEAD_DOT:
            continue
        j = min(free, key=lambda j: math.dist(dots[i], cells[j]))
        first[i] = j
        free.remove(j)
    rng = np.random.default_rng(5)
    rest = sorted(free)
    rng.shuffle(rest)
    return first, rest


def gather(x, y, t):
    """Les points se resserrent vers le centre avant la coupe finale."""
    g = trv(t, 58.30, 59.17) * 0.36
    return lerp(x, 960, g), lerp(y, 650, g)


def draw_feg(c, t):
    dr = 18 * FEG_S
    if t < 51.0:
        if t >= 49.70:
            p = fill(ORANGE)
            for k, ((sx, sy), (dx, dy)) in enumerate(flight_sources()):
                a0 = 49.72 + 0.34 * (k / 71)
                q = trv(t, a0, a0 + 0.52)
                x, y = st.arc(q, (sx, sy), ((sx + dx) / 2 + 60, min(sy, dy) - 90), (dx, dy))
                p.setColor(col(lerpc(ORANGE, BRONZE, q)))
                c.drawCircle(x, y, lerp(5.5 if k >= 3 else 12, dr, q), p)
        if t >= 50.55:
            a = smooth(ph(t, 50.55, 51.0))
            draw_img(c, skimg("feg-letters"), FEG_C[0], FEG_C[1] + 14 * (1 - a), 866 * FEG_S, alpha=a)
        return
    hx, hy = feg_xy(*feg_dots_local()[HEAD_DOT])
    if t < 54.40:
        draw_img(c, skimg("feg"), FEG_C[0], FEG_C[1], 866 * FEG_S)
        # « il porte la voix des entreprises » : l'onde part de lui et parcourt les points
        if 53.40 <= t < 54.40:
            p = fill(BRONZE)
            dmax = max(math.dist(feg_xy(x, y), (hx, hy)) for x, y in feg_dots_local())
            for i, (x, y) in enumerate(feg_dots_local()):
                if i == HEAD_DOT:
                    continue
                X, Y = feg_xy(x, y)
                d = math.dist((X, Y), (hx, hy)) / dmax
                w = math.exp(-((t - 53.50 - 0.70 * d) / 0.09) ** 2)
                if w > 0.02:
                    p.setColor(col(lerpc(BRONZE, GREEN2, 0.6 * w)))
                    c.drawCircle(X, Y, dr * (1 + 0.32 * w), p)
        draw_head(c, t, hx, hy, dr)
        return
    first, rest = grid_assign()
    cells = grid_points()
    fade = 1 - smooth(ph(t, 54.40, 54.62))
    if fade > 0:
        draw_img(c, skimg("feg-letters"), FEG_C[0], FEG_C[1], 866 * FEG_S, alpha=fade)
    p = fill(BRONZE)
    head = None
    for i, (x, y) in enumerate(feg_dots_local()):
        X, Y = feg_xy(x, y)
        gx, gy = cells[first[i]]
        q = trv(t, 54.45 + 0.004 * i, 54.95 + 0.004 * i)
        X, Y = gather(lerp(X, gx, q), lerp(Y, gy, q), t)
        if i == HEAD_DOT:
            head = (X, Y, lerp(dr, 12, q))
            continue
        colr, bump = count_look(t, first[i])
        p.setColor(col(colr))
        c.drawCircle(X, Y, lerp(dr, 10, q) * bump, p)
    for n, j in enumerate(rest):
        at = 54.62 + 0.62 * n / len(rest)
        if t < at:
            continue
        X, Y = gather(*cells[j], t)
        colr, bump = count_look(t, j)
        p.setColor(col(colr))
        c.drawCircle(X, Y, 10 * st.settle(t, at, at + 0.22) * bump, p)
    draw_head(c, t, *head)


def draw_head(c, t, x, y, r):
    """Lui, parmi les points de la FEG : orange au sommet du logo (51,20 s), puis au centre des 258."""
    if t < HALOS[0]:
        return
    q = smooth(ph(t, HALOS[0], HALOS[0] + 0.12))
    bump = 1 + 0.55 * math.sin(math.pi * ph(t, HALOS[0], HALOS[0] + 0.24))
    c.drawCircle(x, y, r * bump, fill(lerpc(BRONZE, ORANGE, q)))
    for at in HALOS:
        if at <= t < at + 0.55:
            k = ph(t, at, at + 0.55)
            c.drawCircle(x, y, lerp(r, 5.2 * r, arr(t, at, at + 0.55)), stroke(ORANGE, 3, 0.7 * (1 - k)))


def count_look(t, j):
    """« 258 recommandations » : les points s'allument en vert FEG, colonne par colonne (55,30–56,50 s)."""
    if t < 55.30:
        return BRONZE, 1.0
    at = 55.30 + 1.15 * (j % GRID_COLS) / (GRID_COLS - 1) + 0.012 * (j // GRID_COLS)
    q = smooth(ph(t, at, at + 0.10))
    return lerpc(BRONZE, GREEN2, q), 1 + 0.35 * math.sin(math.pi * ph(t, at, at + 0.22))


# --------------------------------------------------------------------------- 9. le carton final

MED_C, MED_R = (960, 640), 232
OFF_C, OFF_R = (511.5, 404.5), 164.0


@functools.cache
def medallion():
    a = images()["officiel"]
    side = int(2 * OFF_R + 8)
    x0, y0 = int(round(OFF_C[0] - side / 2)), int(round(OFF_C[1] - side / 2))
    return to_image(np.ascontiguousarray(a[y0:y0 + side, x0:x0 + side])), side


def draw_end(c, t):
    img, side = medallion()
    scale = MED_R / OFF_R
    path = sk.Path()
    path.addCircle(*MED_C, MED_R - 4)
    c.save()
    c.clipPath(path, doAntiAlias=True)
    s = side * scale
    c.drawImageRect(img, sk.Rect.MakeXYWH(MED_C[0] - s / 2, MED_C[1] - s / 2, s, s), CUB, sk.Paint(AntiAlias=True))
    c.restore()
    c.drawCircle(*MED_C, MED_R - 2.5, stroke(GREEN2, 6))
    if t >= 62.30:
        a = smooth(ph(t, 62.30, 62.80))
        draw_img(c, skimg("feg"), 960, 958, 150, alpha=a, blur=lerp(6, 0, fast(t, 62.30, 62.9)))
    if t >= 62.90:  # crédit exigé par la licence CC BY 4.0 de la musique
        a = smooth(ph(t, 62.90, 63.40))
        c.drawPath(label("Musique : « Eunoia », Nihilore · CC BY 4.0", 22, 1818, 1016, 1.0).path, fill(GREY, a))


def end_light(rgb, t):
    k = pulse(t, 59.80, 4 / 60, 17 / 60)
    if k <= 0:
        return rgb
    x0, y0 = MED_C[0] - 340, MED_C[1] - 340
    crop = rgb[y0:y0 + 680, x0:x0 + 680]
    yy, xx = np.mgrid[0:680, 0:680]
    d = np.hypot(xx - 340, yy - 340)
    m = np.clip(1 - np.abs(d - (MED_R - 2.5)) / 4, 0, 1).astype(np.float32) * k
    rgb = rgb.copy()
    rgb[y0:y0 + 680, x0:x0 + 680] = fx.spill(np.ascontiguousarray(crop), m, (120, 220, 150), radius=56, gain=1.5)
    return rgb


# --------------------------------------------------------------------------- montage

def blank(c, t):
    pass


def draw_road_shot(c, t):
    draw_portrait_ring(c, t)


SHOTS = {
    "fort": (draw_fort, None),
    "org": (draw_org, org_light),
    "blank": (blank, None),
    "road": (draw_road_shot, None),
    "mika": (draw_mika, mika_light),
    "gabon": (draw_gabon, None),
    "holding": (draw_holding, holding_post),
    "lbv": (draw_libreville, None),
    "feg": (draw_feg, None),
    "end": (draw_end, end_light),
}

# (début, fin, plan) ou (début, fin, (transition, A, B, réglages))
TIMELINE = [
    (0.00, 4.10, "fort"),
    (4.10, 4.40, ("coarse", "fort", "org", dict(cell=96, peak=0.42))),
    (4.40, 10.45, "org"),
    (10.45, 10.85, ("bands", "org", "blank", dict())),
    (10.85, 25.90, "road"),
    (25.90, 29.48, "mika"),
    (29.48, 29.98, ("front", "mika", "gabon", dict())),
    (29.98, 35.80, "gabon"),
    (35.80, 36.20, ("pixel", "gabon", "holding", dict())),
    (36.20, 42.12, "holding"),
    (42.12, 42.52, ("bands_y", "holding", "lbv", dict())),
    (42.52, 49.70, "lbv"),
    (49.70, 50.10, ("fade_lbv", "lbv", "feg", dict())),
    (50.10, 59.05, "feg"),
    (59.05, 59.37, ("coarse", "feg", "end", dict(cell=64, peak=0.375))),
    (59.37, 99.0, "end"),
]

_SURF = {}


def surf(k):
    if k not in _SURF:
        _SURF[k] = sk.Surface(W, H)
    return _SURF[k]


def shot_rgb(name, t, k=0):
    draw, post = SHOTS[name]
    s = surf(k)
    c = s.getCanvas()
    c.clear(col(PAPER))
    draw(c, t)
    rgb = np.ascontiguousarray(s.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)[..., :3])
    return post(rgb, t) if post else rgb


@functools.cache
def band_cuts(axis):
    n = H if axis == "x" else W
    step = 54 if axis == "x" else 96
    return tuple(range(step, n, step))


@functools.cache
def front_field():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot(xx - MIKA_DOT[0], yy - MIKA_DOT[1])
    return fx.Front(d, cell=6, jitter=0.035, seed=3)


@functools.cache
def orange_plate():
    p = np.empty((H, W, 3), np.uint8)
    p[:] = ORANGE
    return p


@functools.cache
def pixel_pass():
    old = shot_rgb("gabon", 35.80, 1)
    new = shot_rgb("holding", 36.20, 2)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot(xx - LAMB[0], yy - LAMB[1])
    return kt.PixelPass(old, new, d, cell=12, jitter=0.08, seed=4)


def base(t):
    for a, b, what in TIMELINE:
        if a <= t < b:
            break
    if isinstance(what, str):
        return shot_rgb(what, t)
    kind, A, B, opts = what
    p = ph(t, a, b)
    if kind == "pixel":
        return pixel_pass().at(p, width=0.30)
    if kind == "fade_lbv":
        s = surf(0)
        c = s.getCanvas()
        c.clear(col(PAPER))
        draw_libreville(c, t, fade_out=smooth(ph(t, 49.70, 50.10)))
        draw_feg(c, t)
        return np.ascontiguousarray(s.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)[..., :3])
    x = shot_rgb(A, t, 1)
    y = shot_rgb(B, t, 2)
    if kind == "coarse":
        return fx.coarse_cut(x, y, p, cell=opts["cell"], origin=(960, 540), peak=opts["peak"])
    if kind == "bands":
        cuts = band_cuts("x")
        n = len(cuts) + 1
        order = [abs((k + 0.5) * 54 - LINK_Y) / H for k in range(n)]
        m = max(order)
        order = [o / m for o in order]
        signs = [1 if k % 2 else -1 for k in range(n)]
        return fx.bands(x, y, p, cuts=cuts, order=order, lag=0.5, direction=signs, axis="x", blur=36)
    if kind == "bands_y":
        cuts = band_cuts("y")
        n = len(cuts) + 1
        order = [abs((k + 0.5) * 96 - 960) / 960 for k in range(n)]
        signs = [1 if k % 2 else -1 for k in range(n)]
        return fx.bands(x, y, p, cuts=cuts, order=order, lag=0.45, direction=signs, axis="y", blur=14)
    if kind == "front":
        return front_field().cut(x, y, p, softness=0.012, width=0.014, ink=orange_plate())
    raise ValueError(kind)


def top(t):
    """Calque du dessus : le personnage-point et la ligne de lecture."""
    s = surf(3)
    c = s.getCanvas()
    c.clear(sk.Color(0, 0, 0, 0))
    draw_man(c, t)
    draw_lines(c, t)
    return s.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)


def composite(rgb, layer):
    a = layer[..., 3]
    rows = np.flatnonzero(a.any(axis=1))
    if not rows.size:
        return rgb
    cols = np.flatnonzero(a.any(axis=0))
    y0, y1, x0, x1 = rows[0], rows[-1] + 1, cols[0], cols[-1] + 1
    return fx.over(rgb, np.ascontiguousarray(layer[y0:y1, x0:x1]), (int(x0), int(y0)))


def scene(t, i=None):
    return composite(base(t), top(t))


# Flou de bougé seulement pendant les déplacements rapides (et jamais sur une coupe).
FAST = [(9.0, 9.42), (10.45, 10.85), (16.85, 17.40)]


def samples(t):
    return 3 if any(a <= t < b for a, b in FAST) else 1


def warm():
    images()
    for f in (fort_cells, pass_times, gabon_dots, transfer, lbv_layers, flight_sources, grid_assign, medallion, portrait_crop,
              front_field, orange_plate, pixel_pass):
        f()
    for L in range(len(LINES)):
        phrase(L)


# --------------------------------------------------------------------------- carte de montage (review.py)

# Plans et transitions sans ligne propre : (image, nature, libellé, ce qui fait le lien, mouvement)
EDIT_BEATS = [
    (0, "context", "La forteresse se monte, rangée par rangée", "les points de la forteresse", "build"),
    (246, "effect", "Coupe en gros pixels vers l'organigramme", "les blocs de pixels", "cut"),
    (264, "context", "Organigramme : le logo Colas se pose", "le logo Colas", "slide"),
    (627, "effect", "Bandes horizontales autour du point orange", "le point orange", "wipe"),
    (651, "action", "Le point orange devient le portrait", "le point orange", "grow"),
    (1011, "effect", "Le portrait redevient un point, le cercle devient la route", "les points du cercle", "travel"),
    (1769, "effect", "Front lumineux depuis le point Mika", "le point orange", "wipe"),
    (1799, "context", "Carte du Gabon en points", "le point orange", "hold"),
    (2148, "effect", "Pixels depuis Lambaréné vers les logos", "les pixels", "dissolve"),
    (2172, "action", "Défilé des logos des sociétés", "les logos", "cut"),
    (2527, "effect", "Colonnes vers Libreville", "les colonnes", "wipe"),
    (2551, "context", "Carte de Libreville", "les points de la ville", "reveal"),
    (2982, "effect", "Les points de la ville rejoignent le logo FEG", "les points", "travel"),
    (3006, "result", "Logo FEG", "les points du logo", "hold"),
    (3543, "effect", "Coupe en gros pixels vers le médaillon", "les blocs de pixels", "cut"),
]
LINE_KIND = ["context", "action", "context", "context", "action", "result", "result", "context", "action", "action",
             "result", "context", "result", "action", "result", "result", "result", "result", "result", "result",
             "action", "result", "brand", "brand", "brand"]
LINE_ROLE = ["accroche", "accroche", "contexte", "contexte", "bascule", "nom", "titre", "date", "étape", "étape",
             "étape", "date et lieu", "preuve", "étape", "preuve", "chantier", "chantier", "chantier", "preuve",
             "titre", "rôle", "preuve", "nom", "signature", "nom"]


def edit_map():
    beats = []
    for f, kind, label, carry, motion in EDIT_BEATS:
        beats.append(dict(frame=f, kind=kind, label=label, carry=carry, motion=motion))
    for i, L in enumerate(LINES):
        start = L["at"][0] if "at" in L else (L.get("roll") or L.get("alt"))[0]
        f = round(start * FPS)
        first = round((L.get("roll") or L.get("alt"))[1] * FPS) if ("roll" in L or "alt" in L) else f + 6
        until = min(TOTAL, round(L["until"] * FPS))
        beats.append(dict(frame=f, kind=LINE_KIND[i], label=L["text"], line=L["text"], role=LINE_ROLE[i],
                          readable=first, read_until=until, carry="la ligne de lecture", motion="type"))
    beats.sort(key=lambda b: b["frame"])
    return beats


# --------------------------------------------------------------------------- commandes

def _render_part(job):
    a, b, out = job
    st.render(scene, out, SECONDS, fps=FPS, samples=samples, start=a, stop=b, threads=1, crf=14)
    return out


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s1 = sub.add_parser("still")
    s1.add_argument("times", nargs="+", type=float)
    s1.add_argument("--out", required=True)
    s2 = sub.add_parser("proof")
    s2.add_argument("a", type=float)
    s2.add_argument("b", type=float)
    s2.add_argument("--out", required=True)
    s3 = sub.add_parser("picture")
    s3.add_argument("--out", required=True)
    s3.add_argument("--workers", type=int, default=4)
    s3.add_argument("--chunk", type=int, default=240)
    s4 = sub.add_parser("editmap")
    s4.add_argument("--out", required=True)
    o = ap.parse_args()
    if o.cmd == "editmap":
        Path(o.out).write_text(json.dumps(edit_map(), ensure_ascii=False, indent=1) + "\n", encoding="utf8")
        print("edit map", o.out)
        return
    if o.cmd == "still":
        Path(o.out).mkdir(parents=True, exist_ok=True)
        for t in o.times:
            t0 = time.time()
            f = round(t * FPS)
            img = st.expose(scene, f, FPS, samples, 0.42)
            cv.imwrite(str(Path(o.out) / f"f{f:05d}-{t:06.2f}.png"), cv.cvtColor(img, cv.COLOR_RGB2BGR))
            print(f"{t:6.2f}s frame {f} {time.time() - t0:.2f}s", flush=True)
    elif o.cmd == "proof":
        warm()
        st.render(scene, o.out, SECONDS, fps=FPS, samples=samples, start=round(o.a * FPS), stop=round(o.b * FPS),
                  threads=4)
    else:
        warm()
        out = Path(o.out).resolve()
        with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
            jobs = [(a, min(a + o.chunk, TOTAL), str(Path(tmp) / f"{a:05d}.mp4")) for a in range(0, TOTAL, o.chunk)]
            t0 = time.time()
            ctx = mp.get_context("fork")
            with ctx.Pool(o.workers) as pool:
                for k, done in enumerate(pool.imap(_render_part, jobs)):
                    print(f"part {k + 1}/{len(jobs)} {Path(done).name} {time.time() - t0:.0f}s", flush=True)
            st._assemble([(Path(p), b - a) for a, b, p in jobs], Path(tmp), out, FPS, TOTAL)
        print("picture", out, f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
