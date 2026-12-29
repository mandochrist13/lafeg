"""musique.py : montage de « Clothe the Fields With Plenty » (Axletree, CC BY 4.0) sur le film, d'après musique/AVIS.md → musique.flac (48 kHz stéréo) et musique.json (tonique, temps, instants utiles).
La musique naît avec le premier rai de lumière (3,20 s), saute quatre mesures à 47,62 s, est coupée net par le clic de la lampe (son grand accord ne vient pas), revient avec la carte du Gabon (grand ré à 120,78 s), se pose, et tient son dernier accord sous l'adresse."""
import os, sys, json, subprocess, numpy as np, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from edl import debuts
SR = 48000; D, DUR = debuts(); SRC = H + "/../musique/fma-axletree-clothe-the-fields-with-plenty/axletree-clothe-the-fields-with-plenty.mp3"
CLIC = json.load(open(H + "/gestes.json")).get("f14_clic", 2.1) if os.path.exists(H + "/gestes.json") else 2.1; CLIC += D["f14_lampe"][0]
# (début dans le film, début dans le morceau, fin dans le morceau, fondu d'entrée, fondu de sortie)
SEG = [(3.176, 5.055, 49.500, .012, .020), (47.621, 65.534, CLIC + 17.913 - .012, .020, .012), (116.862, 205.720, 225.178, 2.2, .95), (136.320, 162.240, 193.970, .95, .018), (168.050, 225.178, 225.178 + DUR - 168.050, .018, .0)]
def monte():
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True); x = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64); n = int(round(DUR * SR)); y = np.zeros((n, 2))
    for f, a, b, e, s in SEG:
        c = e < 2; i = int(round((a - e / 2 if c else a) * SR)); j = int(round((b + s / 2) * SR)); z = x[i:j].copy(); k = int(round(f * SR)) - (int(round(a * SR)) - i)
        m = max(1, int(e * SR)); u = np.linspace(0, 1, m)[:, None]; z[:m] *= np.sin(u * np.pi / 2) if c else np.sin(u * np.pi / 2) ** 2
        m = int(s * SR)
        if m: z[-m:] *= np.cos(np.linspace(0, np.pi / 2, m))[:, None]
        z = z[:n - k]; y[k:k + len(z)] += z
    m = int(1.0 * SR); y[-m:] *= np.cos(np.linspace(0, np.pi / 2, m))[:, None] ** 1.5; return y
if __name__ == "__main__":
    y = monte(); T = json.load(open(H + "/../musique/_avis-monteur/mes/plans.json"))["clothe"]["temps_film"] if os.path.exists(H + "/../musique/_avis-monteur/mes/plans.json") else json.load(open(H + "/musique.json"))["temps"]
    sf.write(H + "/musique.flac", y, SR, subtype="PCM_24"); json.dump(dict(tonique=62, temps=T, clic=CLIC, grand_accord=120.778, accord_final=168.077), open(H + "/musique.json", "w"))
    d = np.abs(np.diff(y, axis=0)).max(1); print("durée %.3f, crête %.2f" % (len(y) / SR, np.abs(y).max()))
    for f, a, b, e, s in SEG[1:]: q = d[int((f - .05) * SR):int((f + .05) * SR)].max(); r = np.percentile(d[int((f - 1) * SR):int((f + 1) * SR)], 99.9); print("raccord %.2f s : saut %.4f, pour %.4f autour" % (f, q, r))
    sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/b3d/son3"); from outils import pondere
    p = (pondere(y) ** 2).sum(1); L = [-.691 + 10 * np.log10(p[int(t * SR):int((t + 2) * SR)].mean() + 1e-12) for t in range(0, int(DUR) - 1, 2)]; print(" ".join("%d:%.0f" % (2 * i, v) for i, v in enumerate(L)))
