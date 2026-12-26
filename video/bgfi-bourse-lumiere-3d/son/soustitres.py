"""soustitres.py : sous-titres de « Le port, la nuit », calés sur les mots prononcés (minutage de la voix + instants VOIX de bf_commun.py).
Écrit soustitres.srt et soustitres.ass : une ligne, centrée dans la bande noire du bas, police Lato (libre, déjà celle du film ; fontsdir = lib/bl/polices)."""
import os, sys, json
from PIL import ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../plans")
import bf_commun as K
META = {v["id"]: v["words"] for v in json.load(open("/home/user/lafeg/video/bgfi-bourse-lumiere/audio_meta.json"))["voices"]}; COUPES = [a for a, _ in K.PLANS.values() if a > 0]
# phrase, premier mot, dernier mot (numéros dans le minutage), texte affiché ; coupes au sens, une seule ligne à la fois
L = [("L01", "La", "étoiles", "La nuit, on lève les yeux vers les étoiles"), ("L01", "pour", "chemin.", "pour trouver son chemin."),
     ("L02", "En", "centrale,", "En Afrique centrale,"), ("L02", "chaque", "lumière.", "chaque épargne est une petite lumière."), ("L02", "Seule,", "peu.", "Seule, elle brille peu."),
     ("L03", "Réunies,", "financent", "Réunies, ces lumières financent"), ("L03", "les", "États", "les projets des entreprises et des États :"), ("L03", "des#3", "logements.", "des usines, des routes, des logements."),
     ("L04", "Elles", "commune", "Elles se rencontrent sur la Bourse commune"), ("L04", "aux", "Cémac :", "aux six pays de la CEMAC :"), ("L04", "la#3", "Douala.", "la BVMAC, à Douala."),
     ("L05", "Pour", "agréé", "Pour y accéder, il faut un intermédiaire agréé"), ("L05", "par", "Cosumaf.", "par le régulateur, la COSUMAF."),
     ("L06", "Cet", "Bourse,", "Cet intermédiaire, c’est BGFIBourse,"), ("L06", "la", "Bank.", "la société de bourse du groupe BGFIBank."), ("L06", "Elle", "six.", "Elle est agréée depuis 2006."),
     ("L07", "Elle", "exécute", "Elle transmet et exécute"), ("L07", "vos", "vente,", "vos ordres d’achat et de vente,"), ("L07", "conserve", "sécurité,", "conserve vos titres en sécurité,"), ("L07", "et#3", "OPC,", "et rassemble l’épargne de chacun dans des fonds (OPC),"), ("L07", "gérés", "professionnels.", "gérés par des professionnels."),
     ("L08", "Elle", "objectifs,", "Elle vous conseille selon vos objectifs,"), ("L08", "et", "États", "et accompagne les entreprises et les États"), ("L08", "qui", "fonds :", "qui lèvent des fonds :"), ("L08", "plus", "CFA,", "plus de 1 600 milliards de francs CFA,"), ("L08", "à", "Cémac.", "à travers 20 opérations de référence en CEMAC."),
     ("L09", "Elle", "Bourse", "Elle a conduit l’entrée en Bourse"), ("L09", "de", "Corporation,", "de BGFI Holding Corporation,"), ("L09", "la", "groupe :", "la maison mère du groupe :"), ("L09", "quarante-cinq", "levés,", "45,32 milliards de francs CFA levés,"), ("L09", "auprès", "pays.", "auprès de souscripteurs de 24 pays."),
     ("L09b", "Puis,", "2026,", "Puis, en 2026,"), ("L09b", "une", "capital", "une deuxième augmentation de capital"), ("L09b", "a", "CFA :", "a mobilisé plus de 100 milliards de francs CFA :"), ("L09b", "le", "désormais", "le public détient désormais"), ("L09b", "dix", "capital.", "plus de 10 % du capital."),
     ("L10", "BGFI", "l'avenir.", "BGFIBourse : votre partenaire pour l’avenir.")]
def mot(ph, m, depuis=0):
    """numéro du mot m dans la phrase ; « des#3 » = troisième « des »"""
    m, _, n = m.partition("#"); I = [i for i, w in enumerate(META[ph]) if w["text"].strip().lower() == m.lower() and i >= depuis]; return I[int(n) - 1 if n else 0]
S, vus = [], {}
for ph, a, b, x in L:
    i = mot(ph, a, 0 if "#" in a else vus.get(ph, 0)); j = mot(ph, b, i); vus[ph] = j + 1; u, v = META[ph][i]["start"], META[ph][j]["end"]
    if ph == "L09b" and i >= mot(ph, "dix"): u, v = 7.600, v + .234                    # voix corrigée (L09b_plus.wav) : « plus de » commence à 7,60 s, la suite est décalée de 0,234 s
    elif ph == "L09b" and v > 7.57: v = 7.57
    S.append([K.VOIX[ph] + u, K.VOIX[ph] + v, x])
R = []
for i, (a, b, x) in enumerate(S):
    d, suiv = a - .07, S[i + 1][0] - .07 if i + 1 < len(S) else 85.95                  # à 85,98 la page blanche ouvre les bandes noires : plus aucun sous-titre
    f = min(max(b + .55, d + len(x) / 17.0), suiv - .04)
    for c in COUPES:
        if b + .10 <= c < f and f - c < .45: f = c                                      # ne déborde pas de quelques images sur le plan suivant
    R.append([round(d, 2), int(f * 100) / 100, x])
# groupes dits trop vite pour être lus : le texte prend un peu d'avance (0,25 s au plus, sans remonter avant la coupe) et le suivant attend un peu (0,12 s au plus)
for i, r in enumerate(R):
    if len(r[2]) / (r[1] - r[0]) <= 19.5: continue
    a = S[i][0]; plancher = max([R[i - 1][1] + .04 if i else 0] + [c + .04 for c in COUPES if c < a]); r[0] = round(max(plancher, a - .25), 2)
    if len(r[2]) / (r[1] - r[0]) > 19.5 and i + 1 < len(R): n = R[i + 1]; m = min(S[i + 1][0] + .12, n[1] - max(.9, len(n[2]) / 18.7)); n[0] = round(max(n[0], min(m, r[0] + len(r[2]) / 19.0 + .04)), 2); r[1] = round(n[0] - .04, 2)
# instants repris à la main, mesurés dans la piste de voix elle-même (là où le minutage automatique des mots se trompe, jusqu'à une seconde dans L03), et phrases trop brèves recoupées
FIXE = {"Réunies, ces lumières financent": (12.10, 13.85), "les projets des entreprises et des États :": (13.89, 16.54), "des usines, des routes, des logements.": (16.58, 19.50), "Elles se rencontrent sur la Bourse commune": (19.87, 21.97), "aux six pays de la CEMAC :": (22.01, 23.54), "la BVMAC, à Douala.": (23.58, 25.24),
        "Cet intermédiaire, c’est BGFIBourse,": (None, 34.39), "la société de bourse du groupe BGFIBank.": (34.43, None), "Elle transmet et exécute": (None, 41.06), "vos ordres d’achat et de vente,": (41.10, 42.75), "une deuxième augmentation de capital": (None, 75.90), "a mobilisé plus de 100 milliards de francs CFA :": (75.94, 78.67)}
for r_ in R: a, b = FIXE.pop(r_[2], (None, None)); r_[0], r_[1] = r_[0] if a is None else a, r_[1] if b is None else b
assert not FIXE, FIXE
for r_ in R: r_[2] = r_[2].replace(" :", "\u00a0:").replace("1 600", "1\u00a0600").replace("10 %", "10\u00a0%")            # espaces insécables : un lecteur de .srt en gros caractères ne coupera ni un nombre, ni un deux-points
NOM, FICHIER, CORPS, ECH = "Lato", H + "/../lib/bl/polices/Lato-400.ttf", 70, .8333      # ECH : le corps d'un .ass compte toute la hauteur de la police (Lato : 1,2 fois le corps)
t = lambda s, k: "%d:%02d:%05.2f" % (s // 3600, s // 60 % 60, s % 60) if k == "ass" else ("%02d:%02d:%06.3f" % (s // 3600, s // 60 % 60, s % 60)).replace(".", ",")
TETE = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: V,%s,%d,&H00F2F4F6,&H00F2F4F6,&H00000000,&H00000000,0,0,0,0,100,100,0.4,0,1,0,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
if __name__ == "__main__":
    open(H + "/soustitres.ass", "w").write(TETE % (NOM, CORPS) + "".join("Dialogue: 0,%s,%s,V,,0,0,0,,{\\pos(960,1010)\\fad(120,120)}%s\n" % (t(a, "ass"), t(b, "ass"), x) for a, b, x in R))
    open(H + "/soustitres.srt", "w").write("".join("%d\n%s --> %s\n%s\n\n" % (i + 1, t(a, "srt"), t(b, "srt"), x) for i, (a, b, x) in enumerate(R)))
    for (a, b, x), (c, d, y) in zip(R, R[1:]): assert b < c, "sous-titres qui se chevauchent : %s / %s" % (x, y)
    police = ImageFont.truetype(FICHIER, 1000)
    for a, b, x in R:
        l, v = police.getlength(x) * CORPS / 1000 * ECH + .4 * len(x), len(x) / (b - a); assert l < 1800, "ligne trop large : %s (%d px)" % (x, l)
        print("%6.2f → %6.2f  %4.1f s  %4.1f car/s  %4.0f px  %s%s" % (a, b, b - a, v, l, x, "   ← RAPIDE" if v > 21 else ""))
