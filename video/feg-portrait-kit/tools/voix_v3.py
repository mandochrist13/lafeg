"""Version prudente des portraits court et long (26 décembre 2026) : refait les quatre phrases changées.

  C02 (court) : coupée après « Bouygues. » (« Un homme en a pris le contrôle » retiré).
  C10 (court) : « Alain-Claude Kouakoua. » d'origine, puis « Un nom qui se suffit à lui-même. » (N12 du film 3D).
  L13 (long)  : C06 du court (« En deux mille neuf, à Lambaréné… »), à la place de L13 et L14.
  L30 (long)  : N12, puis « Un modèle pour les entrepreneurs gabonais de demain. » d'origine, à la même place.

Les prises d'origine sont lues dans l'historique git (REV) : le script peut être relancé sans dégrader la voix.
Écrit aussi les temps des mots dans audio_meta.json. L03 et L14 ne sont plus lues par le film.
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

for p, m in ((COURT, mc), (LONG, ml)):
    m["lines"] = dict(sorted(m["lines"].items()))
    json.dump(m, open(f"{p}/audio_meta.json", "w"), ensure_ascii=False, indent=1)
