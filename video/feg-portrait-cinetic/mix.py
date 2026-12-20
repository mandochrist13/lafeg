#!/usr/bin/env python3
"""Son du portrait Cinetic v3 : montage d'« Eunoia », voix du film court, bruitages.

À lancer depuis ce dossier avec l'interpréteur qui a servi à l'image (numpy, skia-python, etc.) :

  python mix.py sheet                                   # feuille des repères son (secondes, images)
  python mix.py stems --out work/stems                  # musique, voix, bruitages et prémix en WAV
  python mix.py master --picture work/picture.mp4 --out renders/FEG-portrait-Kouakoua-cinetic.mp4

Tous les temps sont en secondes du film (60 i/s). La musique est montée sur sa grille de mesures
(95 BPM, mesure de 2,526 s) : les barres tombent à 16,85 s, 29,48 s, 42,12 s, 49,70 s, c'est-à-dire
sur les grandes transitions de l'image, et l'accord final à 62,32 s, sur l'arrivée du logo FEG.
"""

import argparse
import json
import math
import subprocess as sp
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/cinetic-studio/scripts"))
sys.path.insert(0, str(HERE))

import stage as st  # noqa: E402

FPS = 60
SECONDS = 65.2
RATE = st.RATE
N = round(SECONDS * RATE)
W = 1920

AUDIO = HERE / "audio"
SFX = AUDIO / "sfx"
COURT = ROOT / "video/feg-portrait-court/assets"

# --------------------------------------------------------------------------- musique

# « Eunoia », Nihilore (CC BY 4.0). Le fichier du dépôt réunit deux extraits du morceau,
# coupés sans réencodage : 0–58,6 s et 327,5–342,7 s. Table : temps du morceau -> temps du fichier,
# mesurée par corrélation avec l'original (décalage exact sur le premier extrait).
MUSIC = AUDIO / "eunoia-extraits.mp3"
MUSIC_MAP = ((0.0, 58.6, 0.0), (327.8, 342.6, -268.87838))


def music_at(t):
    for a, b, shift in MUSIC_MAP:
        if a <= t <= b:
            return t + shift
    raise ValueError(f"{t} s n'est pas dans les extraits de la musique.")


# (image de destination, temps du morceau). Grille du morceau : temps k à 0,008 + 0,63158 k s.
MUSIC_EDITS = (
    (0, 0.7886),  # le coup de grosse caisse de 0,799 s tombe à 0,010 s : le film démarre sur un temps
    (24, 1.2396),  # à 0,40 s, calage principal : film = morceau - 0,8396 s (barres à 16,85, 29,48…)
    (3435, 328.4126),  # à 57,25 s, saut vers la fin du morceau : film = morceau - 271,1626 s
)

# --------------------------------------------------------------------------- voix (film court)

VOICE_GAIN_LUFS = -16.0
MUSIC_LUFS = -20.0
DUCK_DB = 8.0
DUCK_LEAD, DUCK_RELEASE = 0.15, 0.40


def court_cues():
    text = (COURT / "cues.js").read_text(encoding="utf8")
    body = text[text.index("=") + 1 :].strip().rstrip(";")
    return json.loads(body)


def voice_clips():
    cues = court_cues()
    return [(COURT / "voice" / f"{k}.wav", cues["lines"][k]) for k in cues["order"]]


def phrases(gap=0.35):
    """Plages où la voix parle, d'après les temps des mots."""
    spans = []
    for _, line in voice_clips():
        for w in line["words"]:
            if spans and w["s"] - spans[-1][1] < gap:
                spans[-1][1] = max(spans[-1][1], w["e"])
            else:
                spans.append([w["s"], w["e"]])
    return [tuple(s) for s in spans]


def decode(path, start=0.0, duration=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-ss", str(start), "-i", str(path)]
    if duration:
        cmd += ["-t", str(duration)]
    cmd += ["-map", "0:a:0", "-f", "f32le", "-ar", str(RATE), "-ac", "2", "pipe:1"]
    return np.frombuffer(sp.check_output(cmd), "<f4").reshape(-1, 2).astype(np.float32)


def lufs(bus):
    """Sonie intégrée (EBU R128) et crête vraie d'un bus stéréo."""
    run = sp.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", "pipe:0",
         "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"],
        input=np.ascontiguousarray(bus, "<f4").tobytes(), stderr=sp.PIPE, check=True,
    )
    log = run.stderr.decode(errors="replace")
    summary = log[log.rindex("Summary:") :]
    i = float(summary.split("I:")[1].split("LUFS")[0])
    tp = float(summary.split("Peak:")[1].split("dBFS")[0])
    return i, tp


def gain_db(db):
    return 10.0 ** (db / 20.0)


def voice_bus():
    bus = np.zeros((N, 2), np.float32)
    for path, line in voice_clips():
        y = decode(path)
        k = round(line["start"] * RATE)
        bus[k : k + len(y)] += y[: N - k]
    level, _ = lufs(bus)
    return bus * gain_db(VOICE_GAIN_LUFS - level)


def music_bus():
    edits = [(f, music_at(t)) for f, t in MUSIC_EDITS]
    bus = st.music_cut(str(MUSIC), edits, SECONDS, FPS)
    level, _ = lufs(bus)
    return bus * gain_db(MUSIC_LUFS - level)


def duck_curve():
    """Gain (dB) de la musique : -8 dB sous la voix, 0,15 s d'avance, 0,4 s de relâche."""
    merged = []
    spans = phrases()
    for n, (a, b) in enumerate(spans):
        # après le dernier mot, la musique remonte en 30 ms : l'accord final (62,32 s) reste entier
        release = 0.03 if n == len(spans) - 1 else DUCK_RELEASE
        a, b = a - DUCK_LEAD, b + release
        if merged and a - merged[-1][1] < 0.6:
            merged[-1][1:] = [b, release]
        else:
            merged.append([a, b, release])
    t = np.arange(N) / RATE
    depth = np.zeros(N)
    for a, b, release in merged:
        down = np.clip((t - a) / DUCK_LEAD, 0, 1)
        up = np.clip((b - t) / release, 0, 1)
        depth = np.maximum(depth, np.minimum(down, up))
    depth = 0.5 - 0.5 * np.cos(np.pi * depth)
    return -DUCK_DB * depth, merged


def limit(bus, ceiling_db):
    """Limiteur à anticipation (alimiter de ffmpeg, délai compensé) : seules les crêtes rares bougent."""
    run = sp.run(
        ["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", "pipe:0",
         "-af", f"alimiter=limit={gain_db(ceiling_db):.5f}:attack=5:release=60:level=0:latency=1",
         "-f", "f32le", "-ar", str(RATE), "-ac", "2", "pipe:1"],
        input=np.ascontiguousarray(bus, "<f4").tobytes(), stdout=sp.PIPE, check=True,
    )
    y = np.frombuffer(run.stdout, "<f4").reshape(-1, 2)
    out = np.zeros_like(bus)
    out[: min(len(y), len(bus))] = y[: len(bus)]
    return out


BED_CEILING_DB = -5.0  # crêtes du lit (RMS -18 dBFS) : après le gain final (≈ +1 dB), ≈ -2,3 dBTP


def beds():
    """Voix et musique baissée, mises à l'échelle que mix_audio appliquera (RMS du lit à -18 dBFS)."""
    voice, music = voice_bus(), music_bus()
    curve, _ = duck_curve()
    music = music * gain_db(curve)[:, None].astype(np.float32)
    premix = voice + music
    rms = float(np.sqrt(np.mean(premix.astype(np.float64) ** 2)))
    k = gain_db(-18) / rms
    return voice * k, music * k, limit(premix * k, BED_CEILING_DB)


# --------------------------------------------------------------------------- bruitages

POP = SFX / "papier-bulle.flac"  # 7 éclats secs (attaques mesurées)
POPS = (0.364, 1.558, 2.660, 3.767, 4.784, 5.705, 6.622)
CLAP = SFX / "clap.flac"  # 7 claquements de bois très courts
CLAPS = (0.358, 2.656, 5.176, 7.901, 10.725, 13.506, 16.179)
SNIP = SFX / "ciseaux.flac"  # coup de ciseaux isolé : attaque 8,726 s
PEN = SFX / "crayon.flac"  # traits de crayon : débuts mesurés
PEN_A, PEN_B, PEN_C, PEN_D, PEN_E = 0.3512, 1.4138, 2.0946, 4.5148, 5.3838
AIR = SFX / "souffle.flac"  # passage d'air, crête 0,364 s
AIR_SHORT = SFX / "souffle-court.flac"  # passage d'air court, crête 0,313 s
SAND = SFX / "sable.mp3"  # sable versé sur du métal, crête 5,50 s
SHUTTER = SFX / "obturateur.mp3"  # obturateur argentique, déclic principal 0,5207 s


def fr(t):
    return round(t * FPS)


def pan_x(x):
    return round(0.65 * (2 * min(max(x, 0), W) / W - 1), 3)


def pop(t, v, db, speed=1.0, pan=0.0, action="point"):
    a = POPS[v % len(POPS)]
    return st.Cue(str(POP), fr(t), a * 1000, a - 0.012, 0.20, db, action, pan, speed)


def clap(t, v, db, speed=1.0, pan=0.0, action="bois"):
    a = CLAPS[v % len(CLAPS)]
    return st.Cue(str(CLAP), fr(t), a * 1000, a - 0.010, 0.12, db, action, pan, speed)


def air(t, db, short=False, reverse=False, pan=0.0, action="souffle"):
    """Un passage d'air dont la crête tombe sur l'image t (à l'envers : une aspiration vers t)."""
    if short:
        return st.Cue(str(AIR_SHORT), fr(t), 313, 0.0, 0.88, db, action, pan, 1.0, reverse, 0.06)
    return st.Cue(str(AIR), fr(t), 364, 0.0, 0.80, db, action, pan, 1.0, reverse, 0.06)


def pen(t, onset, length, db, speed=1.0, pan=0.0, action="crayon", tail=0.08):
    return st.Cue(str(PEN), fr(t), onset * 1000, onset - 0.02, length + 0.02, db, action, pan, speed, False, tail)


def cues():
    import film as F  # positions à l'écran, pour le placement stéréo

    out = []
    # 1. la forteresse se monte rangée par rangée (contact visuel ≈ land + 0,036 s)
    for n, (t, db) in enumerate(((0.06, -23), (0.25, -22), (0.43, -22), (0.62, -21), (0.80, -20), (0.99, -20))):
        out.append(clap(t, n + 1, db, speed=0.86 + 0.03 * (n % 3), action="rangée de la forteresse"))
    out.append(clap(3.00, 4, -16, speed=0.52, action="les murs se soudent (« imprenables »)"))
    # coupe en gros pixels vers l'organigramme : bascule à 4,226 s
    out.append(air(4.233, -14, reverse=True, action="coupe gros pixels"))
    # 2. Colas, filiale de Bouygues
    out.append(air(5.62, -20, short=True, pan=-0.45, action="Bouygues entre"))
    out.append(pen(6.05, PEN_A, 0.40, -25, pan=pan_x(800), action="le lien se trace"))
    out.append(pop(8.29, 2, -17, speed=0.9, pan=pan_x(F.man_org(8.29)[0]), action="un homme : le point orange"))
    out.append(st.Cue(str(SNIP), fr(8.99), 8726, 8.700, 0.24, -12, "le lien est coupé", pan_x(F.man_org(8.99)[0]), 1.0, False, 0.05))
    out.append(air(9.30, -19, pan=-0.5, action="Bouygues sort"))
    out.append(pop(10.00, 5, -21, speed=0.75, pan=pan_x(F.colas_pose(10.0)[0]), action="la lumière touche Colas"))
    out.append(air(10.62, -17, short=True, action="bandes vers le portrait"))
    # 3. le portrait et le cercle des patrons (sept éclats autour de l'anneau)
    pts = F.ring_points()
    for n, k in enumerate((0, 8, 16, 24, 32, 40, 47)):
        t = 15.04 + 0.70 * k / F.RING_N
        out.append(pop(t, n, -25, speed=1.12 + 0.03 * n, pan=pan_x(pts[k][0]), action="patrons autour de lui"))
    out.append(air(17.30, -17, reverse=True, action="le portrait redevient un point"))
    out.append(pop(18.42, 4, -22, speed=0.6, pan=pan_x(F.ROAD_X0 - 60), action="naissance (onde)"))
    # « Débuts modestes » : trois petits sauts, un tic à chaque atterrissage (demi-temps de la musique)
    for n, h in enumerate(F.HOPS):
        t = h + F.HOP_LEN
        out.append(clap(t, n + 2, -30 - n, speed=1.6 + 0.05 * n, pan=pan_x(F.man_road_x(t)), action="petit saut"))
    # 4. la route : le crayon suit le point (pan suivi), puis l'élan vers Mika
    road = pen(22.28, PEN_C, 2.20, -24, speed=0.84, action="la route se dessine")
    path = [(f, F.man_road_x(f / FPS)) for f in range(fr(22.28), fr(24.95), 3)]
    out.append(road.follow(path, W))
    dash = pen(25.98, PEN_B, 0.42, -25, action="élan vers Mika", tail=0.05)
    out.append(dash.follow([(f, F.man_road_x(f / FPS)) for f in range(fr(25.98), fr(26.42), 2)], W))
    out.append(pop(26.40, 1, -15, speed=0.85, pan=pan_x(F.MIKA_DOT[0]), action="le point entre dans le dôme Mika"))
    # 5. Lambaréné
    out.append(air(29.66, -17, pan=pan_x(F.MIKA_DOT[0]), action="front lumineux vers la carte"))
    out.append(pop(31.52, 5, -17, speed=0.8, pan=pan_x(F.LAMB[0]), action="Lambaréné"))
    out.append(air(35.98, -17, short=True, pan=pan_x(F.LAMB[0]), action="pixels vers les logos"))
    # 6. Holding ACK : défilé des logos (une image sur neuf), transfert, trois dômes
    for k in range(11):
        out.append(clap(36.20 + 9 * k / FPS, k, -30, speed=1.35 + 0.05 * (k % 3), pan=0.06 * (-1) ** k, action="défilé des logos"))
    out.append(st.Cue(str(SAND), fr(39.36), 5500, 5.20, 0.70, -19, "transfert des points", 0.0, 1.0, False, 0.12))
    for n, ((x, _), at) in enumerate(zip(F.ack_domes(), (40.93, 41.06, 41.20))):
        out.append(pop(at, (0, 2, 3)[n], -20 + n, speed=1.0 + 0.12 * n, pan=pan_x(x), action="dômes ACK"))
    out.append(air(42.30, -16, action="bandes vers Libreville"))
    # 7. Libreville
    out.append(pop(42.92, 3, -17, speed=0.9, pan=pan_x(F.PLACES["acae"][0]), action="Carrefour Acaé"))
    out.append(pop(44.60, 4, -17, speed=0.95, pan=pan_x(F.PLACES["gaulle"][0]), action="Camp de Gaulle"))
    out.append(pen(45.64, PEN_D, 0.66, -23, pan=pan_x(F.PLACES["mer"][0]), action="front de mer"))
    out.append(pen(47.10, PEN_E, 1.65, -25, speed=0.92, action="il dessine la capitale", tail=0.2))
    # 8. FEG : les points convergent, puis les 258 recommandations
    out.append(air(50.48, -15, reverse=True, action="les points rejoignent le logo FEG"))
    first, rest = F.grid_assign()
    cells = F.grid_points()
    for i in range(12):
        n = round(i * (len(rest) - 1) / 11)
        t = 54.62 + 0.62 * n / len(rest)
        out.append(pop(t, i, -27 + (i % 3), speed=1.0 + 0.035 * i, pan=pan_x(cells[rest[n]][0]), action="258 recommandations"))
    # lui, parmi les points : il s'allume au sommet du logo, sa voix part, il attend son nom (temps de la musique)
    hx = F.feg_xy(*F.feg_dots_local()[F.HEAD_DOT])[0]
    for at, db, speed, x, what in ((F.HALOS[0], -19, 1.05, hx, "à la tête de la FEG : le point orange"),
                                   (F.HALOS[1], -24, 0.9, hx, "sa voix part dans les points"),
                                   (F.HALOS[2], -22, 0.8, 960, "lui, au centre des 258")):
        out.append(pop(at, 6, db, speed=speed, pan=pan_x(x), action=what))
    # 9. carton final : déclic d'obturateur sur la bascule (59,17 s) ; l'accord final de la musique
    #    tombe seul à 62,32 s avec le logo FEG
    out.append(st.Cue(str(SHUTTER), fr(59.17), 520.7, 0.40, 0.30, -13, "coupe vers le carton final", 0.0, 1.0, False, 0.06))
    return out


# --------------------------------------------------------------------------- commandes


def write_wav(path, bus):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.rint(np.clip(bus, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
        w.writeframes(pcm.tobytes())


def sfx_bus(cue_list):
    bus = np.zeros((N, 2), np.float32)
    for c in cue_list:
        y, hit = c.sound(fps=FPS)
        k = round((c.frame / FPS - hit) * RATE)
        a, b = max(0, k), min(N, k + len(y))
        bus[a:b] += y[a - k : b - k]
    return bus


def cmd_sheet(args):
    curve, merged = duck_curve()
    print("musique : montage", [(f, round(f / FPS, 3), t) for f, t in MUSIC_EDITS])
    print("voix : plages baissées", [(round(a, 2), round(b, 2)) for a, b, _ in merged])
    for c in cues():
        print(f"{c.frame / FPS:7.3f} s  img {c.frame:5d}  {Path(c.file).stem:14} {c.db:+5.0f} dB  x{c.speed:.2f}"
              f"{'  inversé' if c.reverse else ''}  {c.action}")


def cmd_stems(args):
    voice, music, premix = beds()
    cue_list = cues()
    fx = sfx_bus(cue_list)
    out = Path(args.out)
    for name, bus in (("voix", voice), ("musique", music), ("bruitages", fx), ("premix", premix + fx)):
        write_wav(out / f"{name}.wav", bus)
        level, peak = lufs(bus)
        print(f"{name:10} {level:6.1f} LUFS  crête {peak:5.1f} dBTP")
    for c in cue_list:
        info = c.contact(fps=FPS)
        print(f"{c.frame / FPS:7.3f} s {Path(c.file).stem:14} attaque {info['rise_ms']:+6.1f} ms crête {info['peak_ms']:+6.1f} ms {info['status']:9} {c.action}")


def cmd_master(args):
    voice, music, premix = beds()
    cue_list = cues()
    log = Path(args.log) if args.log else Path(args.out).with_suffix(".cues.json")
    st.finish(args.picture, args.out, SECONDS, FPS, premix, cue_list, (), 0.7, -14.5, log=log)
    print("master", args.out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("sheet")
    s = sub.add_parser("stems")
    s.add_argument("--out", required=True)
    m = sub.add_parser("master")
    m.add_argument("--picture", required=True)
    m.add_argument("--out", required=True)
    m.add_argument("--log")
    args = ap.parse_args()
    {"sheet": cmd_sheet, "stems": cmd_stems, "master": cmd_master}[args.cmd](args)


if __name__ == "__main__":
    main()
