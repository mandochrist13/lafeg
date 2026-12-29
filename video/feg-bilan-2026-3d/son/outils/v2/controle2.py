"""contrôle des sons de la version 2 : format, crête, attaque annoncée contre attaque mesurée, silence de tête, claquements de bord, décalage continu, mono, notices, droits"""
import sys, json; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/outils_sons/v2")
from base2 import *
J = json.load(open(S_ + "sons/sons-v2.json")); faux = 0; VOULU = {"jouet-roule": 4, "jouet-sciure": 4, "jouet-arret": .5, "vague-copeaux": 4, "quai": .8, "feuille-glisse-1": (.6, .9), "feuille-glisse-2": (.6, .9), "feuille-glisse-3": (.6, .9), "feuille-aligne": .4, "toc-1": .3, "toc-2": .3, "feux-loin": 16, "fete-loin": 16, "jouet-trajet": 6.95}
for k in VOULU:
    if k not in J: print("ABSENT", k); faux += 1; continue
    f = S_ + "sons/" + k + ".wav"; i = sf.info(f); x, _ = sf.read(f, always_2d=True); p = []; a = np.abs(x).max(1); d = len(x) / SR; v = VOULU[k]
    if (i.samplerate, i.channels, i.subtype) != (48000, 2, "PCM_24"): p.append("format")
    if abs(crete(x) + 3) > .02: p.append("crête %.2f" % crete(x))
    if abs(d - J[k]["duree"]) > .002: p.append("durée notice"); 
    if not (abs(d - v) < .02 if not isinstance(v, tuple) else v[0] - .011 <= d <= v[1] + .011): p.append("durée %.3f" % d)
    m = float(np.argmax(a >= .30 * a.max())) / SR
    if d < 1.5 and not k.startswith("feuille-glisse") and abs(m - J[k]["attaque"]) > .004: p.append("attaque mesurée %.4f" % m)
    if a[0] > db(-60) or a[-1] > db(-60): p.append("bord non nul %.0f %.0f" % (20 * np.log10(a[0] + 1e-9), 20 * np.log10(a[-1] + 1e-9)))
    dc = np.abs(x.mean(0)).max()
    if dc > 1e-4: p.append("continu %.1e" % dc)
    mono = 10 * np.log10((x.mean(1) ** 2).mean() / (x ** 2).mean() + 1e-12); cor = np.corrcoef(x[:, 0], x[:, 1])[0, 1]; g = 20 * np.log10(np.sqrt((x[:, 0] ** 2).mean() / (x[:, 1] ** 2).mean()))
    if mono < -3: p.append("mono")
    if not all(J[k].get(q) for q in ("source", "auteur", "licence", "page", "fait")): p.append("notice incomplète")
    if any(q in J[k]["licence"] for q in ("NC", "ND")): p.append("LICENCE")
    F = np.abs(np.fft.rfft(x.mean(1))) ** 2; fr = np.fft.rfftfreq(len(x), 1 / SR); c = np.exp((np.log(fr[1:] + 1) * F[1:]).sum() / F[1:].sum())
    faux += len(p); print("%-17s %6.3f s  attaque %.3f (mesurée %.3f)  moyen %.1f  centre %5.0f Hz  mono %+.1f dB  corr %.2f  G-D %+.1f dB  %s" % (k, d, J[k]["attaque"], m, rms(x), c, mono, cor, g, "OK" if not p else "!! " + ", ".join(p)))
print("défauts :", faux)
