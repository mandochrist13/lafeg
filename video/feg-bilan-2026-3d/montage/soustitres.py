"""soustitres.py : sous-titres calés sur la voix montée (edl.VOIX) → soustitres.srt et .ass. Une ligne, bande noire du bas, police de la FEG. JOINT : phrases (texte exact) à réunir avec la précédente ; COUPE : phrase à couper en deux (instant dans la prise)."""
import os, sys
from PIL import ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from edl import *
JOINT = {"avec les créateurs d’avenir,": 1, "mes voisins se sont posé la question.": 0, "toujours la même planche.": 1, "avec la nouvelle Fiche unique.": 1, "apprendre à investir.": 1, "ça ne dit rien.": 1, "réservée aux membres :": 1, "à réserver en ligne.": 1, "la FEG a coprésidé les travaux du Haut Conseil pour l’Investissement.": 0, "le Conseil des ministres approuvait la feuille de route.": 1, "on parlera encore de vous.": 1, "président de la FEG :": 1, "des outils.": 0, "et ses quarante recommandations.": 1, "allait d’une table à l’autre.": 1, "une compagnie de navigation.": 1, "joyeuses fêtes,": 1, "et bonne année !": 1, "la Déclaration de Libreville.": 1, "dans le formulaire de la FEG.": 1}
COUPE = {"Autour du Guichet unique, des gens du métier ont dit comment on importe vraiment.": [(26.70, "Autour du Guichet unique,"), (None, "des gens du métier ont dit comment on importe vraiment.")]}
CT = 4.18                                                                  # dans la prise de juin : la fin de « les travaux »
MUR = ("Une chaise de plus.", "Pour bâtir ensemble une économie forte,", "pour garantir la souveraineté nationale.")      # dites la nuit du réveillon et écrites nulle part sur le mur : elles restent dans les sous-titres
GRAND = "--grand" in sys.argv                                             # copie WhatsApp : lettres plus grandes, les trois phrases trop larges sont coupées en deux
if GRAND: JOINT["allait d’une table à l’autre."] = 0; JOINT["le Conseil des ministres approuvait la feuille de route."] = 0; COUPE.update({"la FEG a coprésidé les travaux du Haut Conseil pour l’Investissement.": [(CT, "la FEG a coprésidé les travaux"), (None, "du Haut Conseil pour l’Investissement.")]})
D, T = debuts(); S = []; tc = [d for d, _ in D.values() if d > 0]
VO = [[D[p][0] + r + .05, D[p][0] + r + fin_, x, 1] for p, r, _, fin_, x in VOISINE]
for p, r, a, b, x in VOIX:
    t = D[p][0] + r
    if x in COUPE:
        u = a
        for v, y in COUPE[x]: v = v or b; S.append([t + u - a, t + v - a, y, 0]); u = v
    elif JOINT.get(x): S[-1][1] = t + b - a; S[-1][2] += " " + x
    else: S.append([t, t + b - a, x, 0])
S = sorted(S + VO, key=lambda q: q[0]); R = []
for i, (a, b, x, k) in enumerate(S):
    d = a - .08; suiv = S[i + 1][0] - .08 if i + 1 < len(S) else T; f = min(max(b + .45, d + len(x) / 17.), suiv - .04)
    for c in tc:
        if b + .10 <= c < f and f - c < .45: f = c
        if c - .12 < d < c: d = c                                          # commence avec le plan, pas une image avant
    R.append([round(d, 2), round(f - .005, 2), x.replace(" :", "\u00a0:").replace(" ?", "\u00a0?").replace(" »", "\u00a0»").replace("« ", "«\u00a0").replace(" ;", "\u00a0;").replace(" !", "\u00a0!"), k])
for i, r in enumerate(R):                                                  # phrases trop vite dites : un peu d'avance
    if len(r[2]) / (r[1] - r[0]) > 19: r[0] = round(max(R[i - 1][1] + .04 if i else 0, r[0] - (.20 if len(r[2]) / (r[1] - r[0]) > 21 else .12), max([c for c in tc if c <= r[0] + .01] or [0])), 2)
CORPS = 62 if GRAND else 52; f = ImageFont.truetype(H + "/polices/HyundaiSansHeadOffice-Regular.ttf", 1000); asc, desc = f.getmetrics(); NOM = f.getname()[0]
t = lambda s, k: "%d:%02d:%05.2f" % (s // 3600, s // 60 % 60, s % 60) if k == "ass" else ("%02d:%02d:%06.3f" % (s // 3600, s // 60 % 60, s % 60)).replace(".", ",")
TETE = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: V,%s,%d,&H00F4F6F8,&H00F4F6F8,&H00000000,&H00000000,0,0,0,0,100,100,0.2,0,1,0,0,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
if __name__ == "__main__":
    k = (asc + desc) / 1000; open(H + "/soustitres%s.ass" % ("_grand" if GRAND else ""), "w").write(TETE % (NOM, round(CORPS * 1.236)) + "".join("Dialogue: 0,%s,%s,V,,0,0,0,,{\\pos(960,1011)\\fad(100,100)}%s%s\n" % (t(a, "ass"), t(b, "ass"), "{\\i1}" if v else "", x) for a, b, x, v in R if a < D["f21_voeux"][0] - .01 or v or x in MUR))      # incrustés : sur les deux derniers plans, seulement ce qui ne s'écrit pas déjà sur le mur : la voisine et la réponse de Charles ; le fichier .srt garde tout
    if not GRAND: open(H + "/soustitres.srt", "w").write("".join("%d\n%s --> %s\n%s\n\n" % (i + 1, t(a, "srt"), t(b, "srt"), x) for i, (a, b, x, v) in enumerate(R)))
    for p, q in zip(R, R[1:]): assert p[1] < q[0], (p, q)
    print(NOM, "métriques", asc, desc)
    for a, b, x, v in R:
        l = f.getlength(x) * CORPS / 1000; assert l < (1800 if GRAND else 1720), (x, l); q = len(x) / (b - a); print("%6.2f → %6.2f %4.1f s %4.1f car/s %5.0f px  %s%s" % (a, b, b - a, q, l, x, "   ← RAPIDE" if q > 21 else ""))
