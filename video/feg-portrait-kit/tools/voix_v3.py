"""Version prudente des portraits court et long (26 décembre 2026) : refait les six phrases changées.

  C02 (court) : coupée après « Bouygues. » (« Un homme en a pris le contrôle » retiré).
  C10 (court) : « Alain-Claude Kouakoua. » d'origine, puis « Un nom qui se suffit à lui-même. » (N12 du film 3D).
  C05 (court) : « Il y a quelques années, il débute modestement, » (raw/v4-quelques-annees), puis la suite (raw/v3-naissance).
  L10 (long)  : « Il y a quelques années, il lance ses entreprises. » (raw/v4-quelques-annees) avant L10 d'origine.
  L13 (long)  : C06 du court (« En deux mille neuf, à Lambaréné… »), à la place de L13 et L14.
  L30 (long)  : N12, puis « Un modèle pour les entrepreneurs gabonais de demain. » d'origine, à la même place.

Les prises d'origine sont lues dans l'historique git (REV) : le script peut être relancé sans dégrader la voix.
Écrit aussi les temps des mots dans audio_meta.json. L03, L09, L14 et C04 (l'année de naissance) ne sont plus lues.
Usage, depuis la racine du dépôt : python3 video/feg-portrait-kit/tools/voix_v3.py
"""
import io, json, subprocess, wave
import numpy as np

REV = "6d8b348"
SR = 48000
COURT, LONG = "video/feg-portrait-court", "video/feg-portrait-long"
N12 = "video/feg-portrait-3d/son-complet/voix/N12.wav"
N12_IN, N12_OUT = 0.44, 2.085  # attaque à 0,47 s, dernière syllabe éteinte à 2,04 s
N12_MOTS = [("Un", .48, .62), ("nom", .62, .84), ("qui", .88, 1.0), ("se", 1.0, 1.14), ("suffit", 1.16, 1.50), ("à", 1.50, 1.62), ("lui-même.", 1.62, 2.02)]


def lire(data):
    with wave.open(io.BytesIO(data)) as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (SR, 1, 2)
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768


def orig(p):
    return lire(subprocess.check_output(["git", "show", f"{REV}:{p}"]))


def ecrire(p, y):
    with wave.open(p, "wb") as w:
        w.setparams((1, 2, SR, 0, "NONE", ""))
        w.writeframes(np.rint(np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())


def cut(y, a, b, fi=.01, fo=.03):
    z = y[round(a * SR):round(b * SR)].copy()
    n, m = round(fi * SR), round(fo * SR)
    z[:n] *= np.linspace(0, 1, n)
    z[-m:] *= np.linspace(1, 0, m)
    return z


def niveau(y):
    """RMS (dB) des tranches parlées seulement (au-dessus de -30 dB)."""
    h = round(.04 * SR)
    p = np.array([np.mean(y[i:i + h] ** 2) for i in range(0, len(y) - h, h)])
    return 10 * np.log10(p[p > 1e-3].mean())


def poser(dst, z, t):
    k = round(t * SR)
    dst[k:k + len(z)] += z[: len(dst) - k]


def mots(liste, dt):
    return [{"text": w, "start": round(a + dt, 3), "end": round(b + dt, 3)} for w, a, b in liste]


n12 = lire(open(N12, "rb").read())
mc = json.load(open(f"{COURT}/audio_meta.json"))
ml = json.load(open(f"{LONG}/audio_meta.json"))
m0c = json.loads(subprocess.check_output(["git", "show", f"{REV}:{COURT}/audio_meta.json"]))["lines"]
m0l = json.loads(subprocess.check_output(["git", "show", f"{REV}:{LONG}/audio_meta.json"]))["lines"]


def phrase(meta, proj, lid, y, words, note):
    ecrire(f"{proj}/assets/voice/{lid}.wav", y)
    meta["lines"][lid] = {"path": f"assets/voice/{lid}.wav", "duration": round(len(y) / SR, 3), "text": " ".join(w["text"] for w in words), "words": words}
    meta["manual_fixes"][lid] = note
    print(f"{lid} {len(y) / SR:.3f} s  {meta['lines'][lid]['text']}")


# C02
y = cut(orig(f"{COURT}/assets/voice/C02.wav"), 0, 3.40, .001, .12)
w = [dict(x) for x in m0c["C02"]["words"][:8]]
w[-1]["end"] = 3.18
phrase(mc, COURT, "C02", y, w, "v3 : coupée après « Bouygues. » (3,40 s, dans le silence). Original : 6,403 s.")

# C10
o = orig(f"{COURT}/assets/voice/C10.wav")
g = niveau(o[round(1.68 * SR):]) - niveau(n12[round(.44 * SR):])
y = np.zeros(len(o))
poser(y, cut(o, 0, 1.45, .001), 0)
dt = 1.60 - .47
poser(y, cut(n12, N12_IN, N12_OUT) * 10 ** (g / 20), N12_IN + dt)
phrase(mc, COURT, "C10", y, [dict(x) for x in m0c["C10"]["words"][:2]] + mots(N12_MOTS, dt), f"v3 : la deuxième phrase est N12 du film 3D (« Un nom qui se suffit à lui-même. »), {g:+.1f} dB. Même durée.")

# L13
y = orig(f"{COURT}/assets/voice/C06.wav")
g = niveau(orig(f"{LONG}/assets/voice/L12.wav")) - niveau(y)
print(f"écart L12 − C06 : {g:+.1f} dB")
phrase(ml, LONG, "L13", y * 10 ** (g / 20), [dict(x) for x in m0c["C06"]["words"]], f"v3 : C06 du film court ({g:+.1f} dB), à la place de L13 et L14.")
ml["lines"].pop("L14", None)
ml["lines"].pop("L03", None)

# L30
o = orig(f"{LONG}/assets/voice/L30.wav")
g = niveau(o[round(.66 * SR):round(2.5 * SR)]) - niveau(n12[round(.44 * SR):])
y = np.zeros(len(o))
dt = .90 - .47
poser(y, cut(n12, N12_IN, N12_OUT) * 10 ** (g / 20), N12_IN + dt)
poser(y, cut(o, 2.75, len(o) / SR, .05, .001), 2.75)
phrase(ml, LONG, "L30", y, mots(N12_MOTS, dt) + [dict(x) for x in m0l["L30"]["words"][7:]], f"v3 : N12 du film 3D ({g:+.1f} dB) à la place de « Un nom qui suffit désormais à lui-même. » ; la suite est d'origine, à la même place.")

# C05 : les morceaux de la nouvelle prise, posés pour que « Mika » tombe comme avant (22,28 s du film)
T5 = 19.28  # début de la phrase dans le film
src = lire(open(f"{COURT}/assets/voice/raw/v3-naissance-Sadaltager.wav", "rb").read())
g = niveau(orig(f"{COURT}/assets/voice/C05.wav")) - niveau(src[round(2.9 * SR):])
y = np.zeros(round(9.79 * SR))
new = lire(open(f"{COURT}/assets/voice/raw/v4-quelques-annees-Sadaltager.wav", "rb").read())
gn = niveau(orig(f"{COURT}/assets/voice/C05.wav")) - niveau(new[:round(2.5 * SR)])
w = []
for a, b, t, ms in (
    (0.0, 2.54, 19.28, [("Il", .02, .11), ("y", .11, .18), ("a", .18, .26), ("quelques", .30, .66), ("années,", .66, 1.15), ("il", 1.27, 1.40), ("débute", 1.40, 1.78), ("modestement,", 1.78, 2.46)]),
    (5.71, 7.06, 21.96, [("avec", 5.75, 6.00), ("Mika", 6.02, 6.28), ("Transports", 6.30, 7.00)]),
    (7.56, 9.24, 23.64, [("produits", 7.60, 7.98), ("pétroliers", 7.98, 8.52), ("et", 8.64, 8.70), ("gaz.", 8.70, 9.14)]),
    (9.77, 11.24, 25.79, [("Puis", 9.81, 10.08), ("Mika", 10.10, 10.44), ("Services", 10.46, 11.14)]),
    (11.48, 13.09, 27.41, [("hydrocarbures", 11.52, 12.34), ("et", 12.42, 12.50), ("BTP.", 12.50, 13.00)]),
):
    dt = t - T5 - a
    poser(y, cut(new, a, b, .003) * 10 ** (gn / 20) if a == 0 else cut(src, a, b) * 10 ** (g / 20), a + dt)
    w += mots(ms, dt)
phrase(mc, COURT, "C05", y, w, f"v4 : « Il y a quelques années, … » ({gn:+.1f} dB), suite de la prise v3 ({g:+.1f} dB), pauses resserrées à la main. Original : 8,642 s.")

# L10
src = lire(open(f"{LONG}/assets/voice/raw/v4-quelques-annees-Sadaltager.wav", "rb").read())
o = orig(f"{LONG}/assets/voice/L10.wav")
g = niveau(o) - niveau(src[:round(2.7 * SR)])
D10 = 3.0
y = np.zeros(round(D10 * SR) + len(o))
poser(y, cut(src, 0, 2.72, .003) * 10 ** (g / 20), 0)
y[round(D10 * SR):] += o
w = mots([("Il", .02, .12), ("y", .12, .19), ("a", .19, .27), ("quelques", .31, .62), ("années,", .62, 1.20), ("il", 1.44, 1.55), ("lance", 1.55, 1.88), ("ses", 1.88, 2.08), ("entreprises.", 2.08, 2.62)], 0)
phrase(ml, LONG, "L10", y, w + mots([(x["text"], x["start"], x["end"]) for x in m0l["L10"]["words"]], D10), f"v4 : « Il y a quelques années, il lance ses entreprises. » ({g:+.1f} dB) ajouté devant la prise d'origine.")

for m, ids in ((mc, ["C04"]), (ml, ["L09"])):
    for i in ids:
        m["lines"].pop(i, None)
        m["manual_fixes"].pop(i, None)

for p, m in ((COURT, mc), (LONG, ml)):
    m["lines"] = dict(sorted(m["lines"].items()))
    json.dump(m, open(f"{p}/audio_meta.json", "w"), ensure_ascii=False, indent=1)
