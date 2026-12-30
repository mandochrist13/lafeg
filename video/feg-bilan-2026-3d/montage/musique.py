"""musique.py [dossier] : montage de « Clothe the Fields With Plenty » (Axletree, CC BY 4.0) sur le film, d'après musique/AVIS.md → musique.flac (48 kHz stéréo) et musique.json (tonique, temps, instants utiles).
Version 4 : jusqu'à 105,2 s, la musique est celle de la version 3 à l'échantillon près. Elle naît avec le premier rai de lumière (3,20 s). En juin, un plan de plus : six mesures sont rejouées au lieu de cinq, toujours d'un seul raccord (105,22 s, juste après « quarante recommandations ») ; ensuite, sous les plans déjà approuvés, les temps tombent où ils tombaient, à 5 ms près. Elle court jusqu'au clic de la lampe, qui la coupe net (son grand accord ne vient pas), revient avec la carte du Gabon (grand ré), se pose.
La fin : les vœux d'abord, puis le président. Après quatre mesures calmes, la montée d'origine passe sous « Apportez votre chaise. » et mène, sans autre raccord, au grand ré : la lampe s'allume, « 2027 ». La suite est le morceau tel quel : le plus grand ré après « Une chaise de plus. », la mesure douce, un accord posé sur « vingt-sept ». Il résonne encore quand la musique calme reprend, deux temps plus tard : une respiration, pas une fin. Elle est sous le président à la même place qu'en version 3.
La vraie fin : la mesure d'orchestre qui, dans le morceau, amène le grand ré monte sous la dernière mesure calme (mêmes accords, temps pour temps) : on enfle, on ne saute pas. Elle mène, sans raccord, au grand ré, quand le soleil gagne le mur. Deux temps plus tard, là où cette mesure et la suivante se ressemblent le plus, on passe aux deux temps qui mènent au plus grand ré du morceau (la, puis ré : une vraie cadence). Et lui, cette fois, ne repart plus : l'orchestre, qui le lâche aussitôt dans le morceau, le tient deux temps ; puis sa salle et le ré qui termine le morceau prennent le relais et s'éteignent avec l'image. L'accord des vœux est doux et vient après un decrescendo ; celui-ci est joué par tout l'orchestre, après un élan."""
import os, sys, json, subprocess, numpy as np, soundfile as sf; from scipy.signal import find_peaks, hilbert, butter, sosfiltfilt
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, "/tmp/claude-0/s/484716051818/scratchpad/b3d/son3"]; from edl import debuts; from outils import salle, filt, pondere
SR = 48000; D, DUR = debuts(); SRC = H + "/../musique/fma-axletree-clothe-the-fields-with-plenty/axletree-clothe-the-fields-with-plenty.mp3"
CLIC = json.load(open(H + "/gestes.json")).get("f14_clic", 2.1) if os.path.exists(H + "/gestes.json") else 2.1; CLIC += D["f14_lampe"][0]
F15, F20, F21 = (D[p][0] for p in ("f15_gabon", "f20_president", "f21_voeux")); JUIN = 5.8053      # JUIN : après le raccord de juin, film = morceau + 5,8053
RET = F15 + 2.8203; SUI = RET + 19.458; MON = F21 + 1.632 - (209.636 - 205.740)      # retour de la musique sous la carte ; suite ; montée : quatre temps avant le grand ré, qui tombe 7 ms après la lampe
QUI = F20 - 2.2487; VIS = F20 + 13.5083; FIN = VIS + 1.943 + 217.403 - 215.459     # la musique calme reprend ; le soleil gagne le mur (grand ré) ; quatre temps plus tard, le dernier accord
# (début dans le film, début dans le morceau, fin dans le morceau, fondu d'entrée, fondu de sortie, niveau en dB selon l'instant du morceau) ; les fondus sont centrés sur les raccords et finis avant l'attaque de la note
SEG = [(3.176, 5.055, 49.500, .012, .020, None), (47.621, 65.534, 123.133, .020, .030, None), (105.220, 105.220 - JUIN, CLIC - JUIN - .012, .030, .012, [(99.42, 3), (104.4, 0)]),      # juin : ce qu'on retrouve est 3 dB plus bas que ce qu'on quitte ; compensé, puis rendu en cinq secondes
       (RET, 205.720, 225.178, 2.2, .95, None), (SUI, 162.240, 178.191, .95, .050, None),
       (MON - .022, 205.718, 228.372, .050, 2.4, [(205.7, -6), (206.6, -6.5), (207.55, -6), (208.2, -2.6), (208.9, -1), (209.4, 0)]),      # la montée part au niveau de la musique calme et rend tout son élan au grand ré ; au bout, l'accord des vœux s'efface en 2,4 s sous la reprise
       (QUI - .020, 178.193, 193.970, .024, .018, [(180.5, 0), (192., -2)]), (VIS - 3.889, 205.720, 211.552, .500, .060, [(205.7, -24), (206.4, -18), (206.8, -14), (207.5, -12), (207.9, -6.5), (208.6, -4.5), (209.1, -2), (209.6, -.8), (209.8, -2)]),      # la levée, posée sous la dernière mesure calme, grandit de temps en temps ; puis le grand ré et son deuxième temps
       (VIS + 1.943, 215.459, 218.198, .060, .350, [(215.46, -4), (216.3, -1.5), (217.3, -1.5), (217.4, -2)])]      # 2 dB de moins sur la fin, pour loger le dernier accord et sa salle ; l'approche part plus bas et grandit : le sommet, c'est lui
def tenue(x, d, a=217.603, b=218.103, tient=1.85, lache=.45):
    """d secondes du dernier accord (temps 217,403 du morceau) tenu par l'orchestre, qui le lâche au bout de 0,7 s dans le morceau : le ré grave et, sous 500 Hz, ses notes mêmes, prolongés en phase, qui s'en vont doucement ; au-dessus, son spectre, phases au hasard (le grain d'un pupitre)"""
    n = int(round(d * SR)); t = np.arange(n) / SR; y = np.zeros((n, 2)); s = x[int(round(a * SR)):int(round(b * SR))]; h = np.hanning(len(s)); ts = a - 217.403 + np.arange(len(s)) / SR; S = np.abs(np.fft.rfft(s.sum(1) * h, 1 << 19)); f = np.fft.rfftfreq(1 << 19, 1 / SR); q = (f > 120) & (f < 500)
    v = hilbert(sosfiltfilt(butter(3, (45, 110), 'bandpass', fs=SR, output='sos'), x[int(216.403 * SR):int(219.403 * SR)], axis=0), axis=0); c = v[int(1.7 * SR)]; y += np.real(np.exp(2j * np.pi * 73.42 * (t - .7))[:, None] * c / np.abs(c)) * np.sqrt((np.abs(v[int(1.2 * SR):int(1.75 * SR)]) ** 2).mean(0))      # le ré grave : une seule hauteur (dans le morceau, deux voisines qui battent)
    for k in find_peaks(S * q, height=S[q].max() / 30, distance=int(9 / f[1]))[0]: c = 2 * (s * (h * np.exp(-2j * np.pi * f[k] * ts))[:, None]).sum(0) / h.sum(); y += np.real(np.exp(2j * np.pi * f[k] * t)[:, None] * c)
    y *= ((lambda u: u * u * (3 - 2 * u))(np.clip((t - .66) / .26, 0, 1)) * 10 ** ((np.interp(t, [.8, tient, 5.1], [-1.5, -5, -50]) - 2) / 20))[:, None]; r = np.random.default_rng(7); L = 22080; w = np.hanning(L); z = np.zeros((n + 2 * L, 2)); g = np.clip((np.fft.rfftfreq(L, 1 / SR) - 485) / 30, 0, 1) ** .5
    for i in range(0, n + L, L // 4): p = int(round((a + r.uniform(0, b - a - L / SR)) * SR)); G = np.fft.rfft(x[p:p + L] * w[:, None], axis=0) * (g * np.exp(2j * np.pi * r.random(len(g))))[:, None]; z[i:i + L] += np.fft.irfft(G, L, axis=0) * w[:, None] / .75
    return y + z[L:L + n] * (np.sin(np.clip((t - .62) / .35, 0, 1) * np.pi / 2) * 10 ** ((np.interp(t, [.8, tient], [0, -2.5]) - 2) / 20) * np.cos(np.clip((t - tient) / lache, 0, 1) * np.pi / 2))[:, None]
def monte():
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True); x = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64); n = int(round(DUR * SR)); y = np.zeros((n, 2))
    for f, a, b, e, s, g in SEG:
        c = e < 2; i = int(round((a - e / 2 if c else a) * SR)); j = int(round((b + s / 2) * SR)); z = x[i:j].copy(); k = int(round(f * SR)) - (int(round(a * SR)) - i)
        m = max(1, int(e * SR)); u = np.linspace(0, 1, m)[:, None]; z[:m] *= np.sin(u * np.pi / 2) if c else np.sin(u * np.pi / 2) ** 2
        m = int(s * SR)
        if m: z[-m:] *= np.cos(np.linspace(0, np.pi / 2, m))[:, None]
        if g: z *= 10 ** (np.interp((i + np.arange(len(z))) / SR, *zip(*g)) / 20)[:, None]
        z = z[:n - k]; y[k:k + len(z)] += z
    # le dernier accord : l'orchestre, tenu deux temps ; quand il le lâche, sa salle et le ré tenu qui termine le morceau prennent le relais, de plus en plus bas
    k = int(round(FIN * SR)); m = n - k; t = np.arange(m) / SR; y[k:] += tenue(x, m / SR)[:m]; o = y[k:].copy(); force = lambda v: np.sqrt((pondere(v) ** 2).sum(1).mean())
    w = filt(salle(o, 5., 1., 3600, .012, 12)[:m], 140, None, 2); w *= .5 * force(o[int(.1 * SR):int(.6 * SR)]) / force(w[int(1.45 * SR):int(1.85 * SR)]); j = int(round(225.205 * SR))
    h = x[j:j + m] * 10 ** (np.interp(t, [0, 1.6, 2.2, 3., 3.7, 4.3, 5.1], [-20, -8, 2, 0, -5, -10, -17]) / 20)[:, None]; y[k:] += (w + h) * np.sin(np.clip(t - .9, 0, 1) * np.pi / 2)[:, None]
    m = int(.6 * SR); y[-m:] *= np.cos(np.linspace(0, np.pi / 2, m))[:, None] ** 1.5; return y
def temps():
    """les temps du morceau, à leur place dans le film (un raccord coupe la liste ; après le dernier accord, ceux du ré tenu ; la levée, segment 7, passe sous la musique calme, dont les temps comptent seuls)"""
    B = json.load(open(H + "/../musique/_avis-monteur/mes/clothe.temps.json")) if os.path.exists(H + "/../musique/_avis-monteur/mes/clothe.temps.json") else None
    if B is None: return json.load(open(H + "/musique.json"))["temps"]
    S = SEG[:7] + [(VIS, 209.609, 211.552)] + SEG[8:] + [(FIN, 225.205, 225.205 + DUR - FIN)]; bout = [s[0] - .4 for s in S[1:]] + [DUR]
    return [round(t - 1.879, 3) for t in B if 1.9 < t < 5.05] + [round(s[0] + t - s[1], 3) for s, z in zip(S, bout) for t in B if s[1] <= t < s[2] - .03 and s[0] + t - s[1] < z]
def film(t, i): f, a = SEG[i][:2]; return round(f + t - a, 3)                 # instant du film d'un instant t du morceau, dans le segment i
if __name__ == "__main__":
    y = monte(); T = temps(); assert all(b - a > .85 for a, b in zip(T, T[1:])), "temps en désordre"
    J = dict(tonique=62, temps=T, clic=CLIC, grand_accord=film(209.636, 3), accord_table=film(217.403, 3), accord_mur=film(209.636, 7), accord_2027=film(209.636, 5), accord_reponse=film(217.403, 5), mesure_douce=film(221.309, 5), accord_final=film(225.205, 5), fin_accord=film(217.403, 8))
    S_ = sys.argv[1] if len(sys.argv) > 1 else H; sf.write(S_ + "/musique.flac", y, SR, subtype="PCM_24"); json.dump(J, open(S_ + "/musique.json", "w")); print({k: v for k, v in J.items() if k != "temps"})
    d = np.abs(np.diff(y, axis=0)).max(1); print("durée %.3f, crête %.2f" % (len(y) / SR, np.abs(y).max()))
    for f, *_ in SEG[1:]: q = d[int((f - .05) * SR):int((f + .05) * SR)].max(); r = np.percentile(d[int((f - 1) * SR):int((f + 1) * SR)], 99.9); v = [t for t in T if f - 2.1 < t < f + 2.1]; print("raccord %.2f s : saut %.4f, pour %.4f autour ; écarts entre les temps (ms) : %s" % (f, q, r, " ".join("%.0f" % (1000 * (b - a)) for a, b in zip(v, v[1:]))))
    p = (pondere(y) ** 2).sum(1); L = [-.691 + 10 * np.log10(p[int(t * SR):int((t + 2) * SR)].mean() + 1e-12) for t in range(0, int(DUR) - 1, 2)]; print(" ".join("%d:%.0f" % (2 * i, v) for i, v in enumerate(L)))
    for q in ("f12d_route", "f21_voeux", "f20_president"): S = D[q][0]; print("temps dans %s :" % q, " ".join("%.2f" % (t - S) for t in T if S - .1 < t < S + D[q][1]))
