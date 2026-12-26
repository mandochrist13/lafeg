"""controle.py [--parole] : mesure la bande son finie et écrit controle/ (tableau.txt, spectre-1.png, spectre-2.png, audibilite).
Niveau et crête du mixage ; pour chaque phrase, la voix face à tout le reste, en tout et dans les trois bandes de la parole ; pour chaque bruitage, l'instant mesuré de son attaque face au geste, et s'il s'entend.
--parole : à part, et seulement quand la machine est libre (650 Mo et 10 à 20 minutes) : fait transcrire (whisper.cpp, en local) le mixage comme dans un téléphone (mono, 300–3400 Hz) et la voix seule, compte les mots perdus, écrit controle/parole.txt et s'arrête là."""
import sys, os, json, re, subprocess, difflib, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
attend_memoire()
import pyloudnorm as pyln
import soustitres as ST
sys.path.insert(0, H + "/../plans")
import bf_commun as K
C = H + "/controle"; os.makedirs(C, exist_ok=True); PAS = 48
def mots(x): x = unicodedata.normalize("NFKC", x.lower()).replace("’", "'").replace("bgfi bourse", "bgfibourse").replace("bgfi-bourse", "bgfibourse").replace("bgfi bank", "bgfibank"); x = re.sub(r"(\d) (\d)", r"\1\2", x); return re.findall(r"[a-zàâäéèêëîïôöùûüç0-9]+(?:,\d+)?", x)
def libre(): return int(re.search(r"MemAvailable:\s+(\d+)", open("/proc/meminfo").read()).group(1)) / 1e6
def parole():
    """ce qu'une machine comprend ; rien ne reste en mémoire pendant que whisper travaille"""
    if libre() < 6: sys.exit("--parole : %.1f Go libres, il en faut 6 (des rendus tournent) ; rien n'a été lancé" % libre())
    W_ = "/root/.cache/hyperframes/whisper/"; ref = mots(" ".join(x for _, _, x in ST.R)); L = ["PAROLE COMPRISE PAR UNE MACHINE (whisper « small », en local ; %d mots attendus)" % len(ref)]
    for nom, src, tel_ in (("telephone", "mix.wav", True), ("voix-seule", "pistes/voix.wav", False)):
        x = lit(H + "/" + src).mean(1); x = signal.sosfiltfilt(signal.butter(4, [300, 3400], "bp", fs=SR, output="sos"), x) if tel_ else x; y = signal.resample_poly(x, 1, 3); f = "%s/_%s.wav" % (C, nom); sf.write(f, y / np.abs(y).max() * .7, 16000, subtype="PCM_16"); del x, y
        h = mots(subprocess.run(["nice", "-n", "19", W_ + "whisper.cpp/build/bin/whisper-cli", "-m", W_ + "models/ggml-small.bin", "-f", f, "-l", "fr", "-t", "2", "-nt", "-nf", "-bs", "1", "-bo", "1", "-mc", "0"], capture_output=True, text=True).stdout); os.remove(f)
        q = difflib.SequenceMatcher(None, ref, h, autojunk=False); ok = sum(m.size for m in q.get_matching_blocks()); L.append("%-11s %3d mots retrouvés sur %d (%.0f %%) ; différences : %s" % (nom, ok, len(ref), 100 * ok / len(ref), " ; ".join("%s → %s" % (" ".join(ref[a:b]) or "∅", " ".join(h[c:e]) or "∅") for o, a, b, c, e in q.get_opcodes() if o != "equal") or "aucune")); print(L[-1], flush=True); open(C + "/parole.txt", "w").write("\n".join(L) + "\n")
if "--parole" in sys.argv: parole(); sys.exit()
E = json.load(open(H + "/pistes/evenements.json")); mix = lit(H + "/mix.wav"); T = {k: lit("%s/pistes/%s.wav" % (H, k)) for k in ("voix", "musique", "effets", "ambiances")}; n = len(mix); out = []
def dit(*a): x = " ".join(str(q) for q in a); print(x, flush=True); out.append(x)
mt = pyln.Meter(SR); kp = lambda x: (pondere(x) ** 2).sum(1); lufs = lambda e: -.691 + 10 * np.log10(e + 1e-14)
cs = lambda v: np.concatenate([[0], np.cumsum(v)]); cum = {k: cs(kp(x)) for k, x in T.items()}; cum["reste"] = cs(kp(T["musique"] + T["effets"] + T["ambiances"])); cum["mix"] = cs(kp(mix)); cm = lambda v: cs(v)[::PAS].copy()       # bandes : une valeur par milliseconde, pour tenir sous 1,5 Go
def moy(k, a, b): i, j = int(a * SR), int(b * SR); return lufs((cum[k][j] - cum[k][i]) / max(1, j - i))
def glisse(k, d): m = int(d * SR); return lufs((cum[k][m:] - cum[k][:-m]) / m)
def stoi(pur, mele, sr=10000, N=256, K_=512, J=15, M=30):
    """indice d'intelligibilité STOI (Taal, Hendriks, Heusdens, Jensen 2011) : 1 = la voix seule ; au-dessus de 0,75 à peu près tous les mots sont compris"""
    x, y = (signal.resample_poly(q, sr, SR) for q in (pur, mele)); w = np.hanning(N + 2)[1:-1]; I = range(0, len(x) - N, N // 2); X, Y = (np.stack([q[i:i + N] * w for i in I]) for q in (x, y)); e = 20 * np.log10(np.linalg.norm(X, axis=1) + 1e-12); k = e > e.max() - 40; X, Y = (np.abs(np.fft.rfft(q[k], K_)) ** 2 for q in (X, Y)); f = np.arange(K_ // 2 + 1) * sr / K_; c = 150 * 2 ** (np.arange(J) / 3); A = np.stack([(f >= q * 2 ** (-1 / 6)) & (f < q * 2 ** (1 / 6)) for q in c]).astype(float); X, Y = np.sqrt(A @ X.T), np.sqrt(A @ Y.T); d = []
    for m in range(M, X.shape[1] + 1):
        a, b = X[:, m - M:m], Y[:, m - M:m]; b = b * (np.linalg.norm(a, axis=1, keepdims=True) / (np.linalg.norm(b, axis=1, keepdims=True) + 1e-12)); b = np.minimum(b, a * (1 + 10 ** (15 / 20))); a, b = a - a.mean(1, keepdims=True), b - b.mean(1, keepdims=True); d.append(((a * b).sum(1) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1) + 1e-12)).mean())
    return float(np.mean(d)) if d else float("nan")
tel = lambda x: signal.sosfiltfilt(signal.butter(4, [300, 3400], "bp", fs=SR, output="sos"), x.mean(1))
# ---------------------------------------------------------------- 1. le mixage entier
s3 = glisse("mix", 3.0); s04 = glisse("mix", .4); q = s3[::4800]; q = q[q > mt.integrated_loudness(mix) - 20]
dit("MIXAGE   durée %.3f s, %d Hz, %d voies" % (n / SR, SR, mix.shape[1])); dit("niveau intégré      %.2f LUFS   (voulu −16,0 ± 0,3)" % mt.integrated_loudness(mix)); dit("crête vraie         %.2f dBTP   (voulu ≤ −1,5)" % crete_vraie(mix)); dit("le plus fort        %.1f LUFS sur 3 s (à %.1f s), %.1f sur 0,4 s (à %.1f s)" % (s3.max(), s3.argmax() / SR + 1.5, s04.max(), s04.argmax() / SR + .2)); dit("étendue             %.1f LU" % (np.percentile(q, 95) - np.percentile(q, 10)))
so = sum(T.values()); dit("somme des pistes − mixage : %.1f dB (écart dû au limiteur et au fondu de fin)" % (rms(so[:n] - mix) - rms(mix))); mono = np.repeat(mix.mean(1, keepdims=True), 2, 1); dit("en mono             %.2f LUFS (perte %.1f dB) ; corrélation gauche/droite %.2f" % (mt.integrated_loudness(mono), mt.integrated_loudness(mix) - mt.integrated_loudness(mono), np.corrcoef(mix.T)[0, 1])); dit("silence ou clic : %d échantillons à pleine échelle ; valeur moyenne %.1e" % ((np.abs(mix) > .999).sum(), np.abs(mix.mean(0)).max()))
# ---------------------------------------------------------------- 2. la voix, phrase par phrase
B2 = {}
for lo, hi, _ in BANDES:
    for k, x in (("voix", T["voix"]), ("reste", T["musique"] + T["effets"] + T["ambiances"]), ("musique", T["musique"])): B2[k, lo] = cm((bande(x, lo, hi) ** 2).mean(1))
def mb(k, lo, i, j): i, j = i // PAS, max(i // PAS + 1, j // PAS); return 10 * np.log10((B2[k, lo][j] - B2[k, lo][i]) / ((j - i) * PAS) + 1e-14)
p = parle(T["voix"], 480, -46, 0); d = np.diff(np.concatenate([[0], p, [0]])); ph = [[a / 100, b / 100] for a, b in zip(np.where(d > 0)[0], np.where(d < 0)[0])]; F_ = []
for a, b in ph:
    if F_ and a - F_[-1][1] < .16: F_[-1][1] = b
    elif b - a > .12: F_.append([a, b])
dit(); dit("VOIX, PHRASE PAR PHRASE (niveaux en LUFS ; écart = voix − tout le reste ; bandes en Hz ; pire = le plus petit écart sur 0,4 s, 900–2500 Hz, là où elle parle ; clarté = indice STOI du mixage, puis dans un téléphone : 1 = voix seule, au-dessus de 0,75 tout se comprend)"); dit("%-15s %6s %8s %7s %6s %8s %9s %10s %6s  %11s  %s" % ("instants", "voix", "musique", "reste", "écart", "300–900", "900–2500", "2500–5200", "pire", "clarté", "texte")); L_ = []; TV, TM = tel(T["voix"]), tel(mix); CL = []
for a, b in F_:
    if moy("voix", a, b) < -28: continue                                    # une respiration
    i, j = int(a * SR), int(b * SR); g_ = [mb("voix", lo, i, j) - mb("reste", lo, i, j) for lo, _, _ in BANDES]; w = []
    for u in range(i, max(i + 1, j - int(.4 * SR)), 2400):
        z = min(j, u + int(.4 * SR)); v = mb("voix", 900, u, z)
        if v > mb("voix", 900, i, j) - 12: w.append(v - mb("reste", 900, u, z))
    tx = " / ".join(x for q, r, x in ST.R if min(b, r) - max(a, q) > .25 * min(b - a, r - q)) or "…"; i0, j0 = max(0, i - 4800), min(n, max(j, i + int(.55 * SR)) + 4800); CL.append((stoi(T["voix"][i0:j0].mean(1), mix[i0:j0].mean(1)), stoi(TV[i0:j0], TM[i0:j0]))); L_.append((a, b, moy("voix", a, b), moy("musique", a, b), moy("reste", a, b), g_, min(w)))
    dit("%6.2f → %6.2f %6.1f %8.1f %7.1f %6.1f %8.1f %9.1f %10.1f %6.1f  %5.2f %5.2f  %s" % (a, b, L_[-1][2], L_[-1][3], L_[-1][4], L_[-1][2] - L_[-1][4], *g_, min(w), *CL[-1], tx[:88]))
v_ = np.array([q[2] for q in L_]); dit("voix : de %.1f à %.1f LUFS ; écart voix/musique : moyen %.1f dB, le plus petit %.1f ; écart voix/tout le reste : moyen %.1f dB, le plus petit %.1f" % (v_.min(), v_.max(), np.mean([q[2] - q[3] for q in L_]), min(q[2] - q[3] for q in L_), np.mean([q[2] - q[4] for q in L_]), min(q[2] - q[4] for q in L_)))
dit("clarté : mixage de %.2f à %.2f (moyenne %.2f) ; téléphone de %.2f à %.2f (moyenne %.2f)" % (min(q[0] for q in CL), max(q[0] for q in CL), np.mean([q[0] for q in CL]), min(q[1] for q in CL), max(q[1] for q in CL), np.mean([q[1] for q in CL]))); dit(); dit("LA MUSIQUE ENTRE LES PHRASES"); trous = [(a1, b0) for (_, a1, *_x), (b0, *_y) in zip(L_, L_[1:]) if b0 - a1 > .45]
for a, b in trous: dit("%6.2f → %6.2f   musique %6.1f   effets %6.1f   ambiances %6.1f" % (a, b, moy("musique", a, b), moy("effets", a, b), moy("ambiances", a, b)))
dit("85,60 → 91,00   musique %6.1f (final)" % moy("musique", 85.6, 91))
# ---------------------------------------------------------------- 3. les bruitages
OCT = [(60, 125), (125, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000)]; O = {}
for lo, hi in OCT:
    for k, x in (("e", T["effets"]), ("r", T["voix"] + T["musique"] + T["ambiances"]), ("a", T["ambiances"]), ("ra", T["voix"] + T["musique"] + T["effets"])): O[k, lo] = cm((bande(x, lo, hi) ** 2).mean(1))
def ob(k, lo, i, j): i = max(0, i) // PAS; j = max(i + 1, min(n, j) // PAS); return 10 * np.log10((O[k, lo][j] - O[k, lo][i]) / ((j - i) * PAS) + 1e-13)
fx = T["effets"]; e1 = np.convolve((bande(fx, 150, 9000) ** 2).mean(1), np.ones(144) / 144, "same")
def frappe_mesuree(t, avant=.05, apres=.16):
    """dans la piste effets entière : premier instant où le niveau (blocs de 2 ms) passe 5 dB au-dessus de ce qui précède et à moins de 9 dB du plus fort qui suit ; None s'il est noyé dans un autre bruitage"""
    a, b = max(0, int((t - avant) * SR)), min(n, int((t + apres) * SR)); q = e1[a:b:96]; av = np.median(e1[max(0, a - int(.05 * SR)):a + 1]) + 1e-12; k = np.where((q > av * 3.2) & (q > q.max() / 8))[0]; return a / SR + k[0] * 96 / SR if len(k) else None
dit(); dit("BRUITAGES (niveau ressenti posé ; geste = instant à l'image ; son = attaque mesurée sur le son posé seul ; piste = attaque retrouvée dans la piste mélangée, « – » si un autre bruitage la recouvre ; ressort = de combien il dépasse tout le reste dans sa meilleure bande)"); dit("%8s %9s %8s %9s %7s %13s  %-8s %s" % ("geste", "son", "écart", "piste", "niveau", "ressort", "", "bruitage"))
EV = sorted(E["evenements"], key=lambda e: e["t"]); A_ = []
for e in EV:
    if e["piste"] != "effets": continue
    t, m = e["t"], frappe_mesuree(e["attaque"]); i = int((e["attaque"] - .01) * SR); best = max(((ob("e", lo, i + u, i + u + int(.10 * SR)) - ob("r", lo, i + u, i + u + int(.10 * SR)), lo) for lo, _ in OCT for u in range(0, int(.35 * SR), 2400) if ob("e", lo, i + u, i + u + int(.10 * SR)) > -62), default=(-99, 0)); A_.append((best[0], e)); dit("%8.3f %9.3f %+5.0f ms %9s %7.0f %+7.1f @%-5d %-8s %s" % (e["geste"], e["attaque"], (e["attaque"] - e["geste"]) * 1000, "–" if m is None else "%.3f" % m, e["niveau"], best[0], best[1], "" if best[0] > 3 else "discret" if best[0] > -4 else "COUVERT", e["nom"]))
z = [abs(e["attaque"] - e["geste"]) * 1000 for _, e in A_]; dit("calage sur le geste : écart moyen %.0f ms, le plus grand %.0f ms (une image = 42 ms)" % (np.mean(z), max(z)))
dit(); dit("FONDS (niveau ressenti moyen posé ; ressort = médiane de leur meilleure bande face au reste)")
for e in EV:
    if e["piste"] != "ambiances": continue
    i, j = int((e["t"] + .1) * SR), int(min(n / SR, e["fin"] - .1) * SR); z = [max(ob("a", lo, u, u + 9600) - ob("ra", lo, u, u + 9600) for lo, _ in OCT) for u in range(i, max(i + 1, j - 9600), 9600)]; dit("%6.2f → %6.2f %6.0f  ressort %+5.1f (entre %+.0f et %+.0f)   %s" % (e["t"], e["fin"], e["niveau"], np.median(z), np.percentile(z, 10), np.percentile(z, 90), e["nom"]))
# ---------------------------------------------------------------- 4. les spectrogrammes
from PIL import Image, ImageDraw, ImageFont
import cv2
PO = ImageFont.truetype(H + "/../lib/bl/polices/Lato-400.ttf", 13)
def spectre(x, a, b, w, h, fmin=50, fmax=12000, bas=-92, haut=-30):
    m = x[int(a * SR):int(b * SR)].mean(1); nf = 4096; hop = max(1, (len(m) - nf) // w); f, t, S = signal.spectrogram(np.pad(m, (nf // 2, nf // 2)), SR, "hann", nf, nf - hop, mode="magnitude", scaling="spectrum"); S = 20 * np.log10(S + 1e-9); y = np.geomspace(fmin, fmax, h); S = np.stack([np.interp(y, f, S[:, k]) for k in range(S.shape[1])], 1); S = cv2.resize(S.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA); return cv2.cvtColor(cv2.applyColorMap((np.clip((S[::-1] - bas) / (haut - bas), 0, 1) * 255).astype(np.uint8), cv2.COLORMAP_INFERNO), cv2.COLOR_BGR2RGB)
for num, (a, b) in enumerate(((0, 32), (31, 63), (62, 94)), 1):
    W, HH = 1840, 176; im = Image.new("RGB", (W + 60, 5 * (HH + 6) + 200), (18, 18, 22)); dr = ImageDraw.Draw(im); X = lambda t: 56 + (t - a) / (b - a) * W
    for r, (k, x) in enumerate((("mixage", mix), ("voix", T["voix"]), ("musique", T["musique"]), ("effets", T["effets"]), ("fonds", T["ambiances"]))):
        y0 = 4 + r * (HH + 6); im.paste(Image.fromarray(spectre(x, a, b, W, HH)), (56, y0)); dr.text((4, y0 + 4), k, font=PO, fill=(255, 240, 120))
        for f_ in (100, 1000, 5000): y = y0 + HH * (1 - np.log(f_ / 50) / np.log(12000 / 50)); dr.line((50, y, 56, y), fill=(200, 200, 200)); dr.text((20, y - 8), "%g" % (f_ if f_ < 1000 else f_ / 1000) + ("k" if f_ >= 1000 else ""), font=PO, fill=(200, 200, 200))
    y1 = 5 * (HH + 6) + 4
    for k, v in K.PLANS.items():
        if a <= v[0] < b: dr.line((X(v[0]), 0, X(v[0]), y1), fill=(90, 200, 255)); dr.text((X(v[0]) + 3, y1), k, font=PO, fill=(90, 200, 255))
    for t in range(int(np.ceil(a)), int(b) + 1): dr.line((X(t), y1 + 16, X(t), y1 + 20), fill=(220, 220, 220)); dr.text((X(t) - 6, y1 + 21), str(t), font=PO, fill=(220, 220, 220)) if t % 2 == 0 else None
    c = [0] * 9
    for e in EV:
        if e["piste"] == "effets" and a <= e["t"] < b:
            r = next((k for k in range(9) if c[k] <= X(e["t"])), 8); dr.text((X(e["t"]), y1 + 38 + r * 16), "|" + e["nom"][:44], font=PO, fill=(255, 220, 160)); c[r] = X(e["t"]) + PO.getlength(e["nom"][:44]) + 14
    im.save("%s/spectre-%d.png" % (C, num))
open(C + "/tableau.txt", "w").write("\n".join(out) + "\n")
