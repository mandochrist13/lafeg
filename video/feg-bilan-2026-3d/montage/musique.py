"""musique.py : montage de « Clothe the Fields With Plenty » (Axletree, CC BY 4.0) sur le film, d'après musique/AVIS.md → musique.flac (48 kHz stéréo) et musique.json (tonique, temps, instants utiles).
Version 3 : jusqu'au passage de juin, la musique est celle de la version 1 à l'échantillon près (même raccord à 47,62 s). Le passage de juin dure une mesure de plus et la version 2 avait ajouté quatre mesures : cinq mesures sont rejouées, d'un seul raccord (105,25 s, sous « quarante recommandations ») ; ensuite, sous les plans déjà approuvés, les temps tombent où ils tombaient, à un centième de seconde près. Il naît avec le premier rai de lumière (3,20 s), court jusqu'au clic de la lampe, qui le coupe net (son grand accord ne vient pas), revient avec la carte du Gabon (grand ré), se pose ; puis, sur le logo, il va chercher sa vraie fin : grand ré (le soleil gagne le mur), le plus grand ré du morceau (« 2027 » s'allume), deux mesures de plus prises au grand ré précédent (Charles répond à sa voisine), encore le plus grand ré, une mesure douce, le dernier accord (« vingt-sept »)."""
import os, sys, json, subprocess, numpy as np, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from edl import debuts
SR = 48000; D, DUR = debuts(); SRC = H + "/../musique/fma-axletree-clothe-the-fields-with-plenty/axletree-clothe-the-fields-with-plenty.mp3"
CLIC = json.load(open(H + "/gestes.json")).get("f14_clic", 2.1) if os.path.exists(H + "/gestes.json") else 2.1; CLIC += D["f14_lampe"][0]
F15, F20 = D["f15_gabon"][0], D["f20_president"][0]; RET = F15 + 2.8203; SUI = RET + 19.458; VIS = F20 + 13.5083      # retour de la musique sous la carte ; suite ; grand accord quand le soleil gagne le mur
QUI = VIS + 218.366 - 209.609                                              # un temps après l'accord de « 2027 » : retour de huit temps (218,366 → 210,599 : mêmes notes, même timbre, même niveau)
# (début dans le film, début dans le morceau, fin dans le morceau, fondu d'entrée, fondu de sortie)
SEG = [(3.176, 5.055, 49.500, .012, .020), (47.621, 65.534, 123.159, .020, .018), (105.246, 103.404, CLIC - 1.842 - .012, .018, .012), (RET, 205.720, 225.178, 2.2, .95), (SUI, 162.240, 162.240 + VIS - SUI, .95, .018), (VIS, 209.609, 218.366, .018, .018), (QUI, 210.599, 228.171, .018, .018), (QUI + 17.572, 229.169, 229.169 + DUR - QUI - 17.572, .018, .0)]      # dernier raccord : un temps de moins dans l'accord final tenu, pour qu'il ait le temps de s'éteindre
def monte():
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True); x = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64); n = int(round(DUR * SR)); y = np.zeros((n, 2))
    for f, a, b, e, s in SEG:
        c = e < 2; i = int(round((a - e / 2 if c else a) * SR)); j = int(round((b + s / 2) * SR)); z = x[i:j].copy(); k = int(round(f * SR)) - (int(round(a * SR)) - i)
        m = max(1, int(e * SR)); u = np.linspace(0, 1, m)[:, None]; z[:m] *= np.sin(u * np.pi / 2) if c else np.sin(u * np.pi / 2) ** 2
        m = int(s * SR)
        if m: z[-m:] *= np.cos(np.linspace(0, np.pi / 2, m))[:, None]
        z = z[:n - k]; y[k:k + len(z)] += z
    m = int(1.0 * SR); y[-m:] *= np.cos(np.linspace(0, np.pi / 2, m))[:, None] ** 1.5; return y
def temps():
    """les temps du morceau, à leur place dans le film"""
    B = json.load(open(H + "/../musique/_avis-monteur/mes/clothe.temps.json")) if os.path.exists(H + "/../musique/_avis-monteur/mes/clothe.temps.json") else None
    if B is None: return json.load(open(H + "/musique.json"))["temps"]
    return [round(t - 1.879, 3) for t in B if 1.9 < t < 5.05] + [round(f + t - a, 3) for f, a, b, e, s in SEG for t in B if a <= t < b - .03]
def film(t, i): f, a = SEG[i][:2]; return round(f + t - a, 3)                 # instant du film d'un instant t du morceau, dans le segment i
if __name__ == "__main__":
    y = monte(); T = temps(); assert all(b - a > .85 for a, b in zip(T, T[1:])), "temps en désordre"
    J = dict(tonique=62, temps=T, clic=CLIC, grand_accord=film(209.636, 3), accord_table=film(217.403, 3), accord_mur=film(209.636, 5), accord_2027=film(217.403, 5), accord_reponse=film(217.403, 6), mesure_douce=film(221.309, 6), accord_final=film(225.205, 6))
    sf.write(H + "/musique.flac", y, SR, subtype="PCM_24"); json.dump(J, open(H + "/musique.json", "w")); print({k: v for k, v in J.items() if k != "temps"})
    d = np.abs(np.diff(y, axis=0)).max(1); print("durée %.3f, crête %.2f" % (len(y) / SR, np.abs(y).max()))
    for f, a, b, e, s in SEG[1:]: q = d[int((f - .05) * SR):int((f + .05) * SR)].max(); r = np.percentile(d[int((f - 1) * SR):int((f + 1) * SR)], 99.9); print("raccord %.2f s : saut %.4f, pour %.4f autour" % (f, q, r))
    sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/b3d/son3"); from outils import pondere
    p = (pondere(y) ** 2).sum(1); L = [-.691 + 10 * np.log10(p[int(t * SR):int((t + 2) * SR)].mean() + 1e-12) for t in range(0, int(DUR) - 1, 2)]; print(" ".join("%d:%.0f" % (2 * i, v) for i, v in enumerate(L)))
    S = D["f12d_route"][0]; print("temps dans le passage ajouté :", " ".join("%.2f" % (t - S) for t in T if S - .1 < t < S + 16.2)); S = D["f21_voeux"][0]; print("temps dans f21 :", " ".join("%.2f" % (t - S) for t in T if S - .1 < t < S + 14))
