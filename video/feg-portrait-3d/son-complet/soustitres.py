"""soustitres.py : sous-titres du film complet, calés sur les mots prononcés (phrases.json + minutage des mots), et mention de la carte.
Écrit soustitres.ass et soustitres.srt, posés dans la bande noire du bas (138 px), et mention.ass, dans la bande noire du haut, pendant n8 (son-complet/CORRECTIONS.md, points 3, 5, 6 et 7)."""
import os, json
from PIL import ImageFont
H = os.path.dirname(os.path.abspath(__file__)); V = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..") + "/video/feg-portrait-")
META = {}
for p in (V+"court/audio_meta.json", V+"long/audio_meta.json", H+"/../voix2/audio_meta.json", H+"/../voix3/audio_meta.json"):
    if not os.path.exists(p): continue
    L_ = json.load(open(p))["lines"]
    for k, v in (L_.items() if isinstance(L_, dict) else [(q["id"], q) for q in L_]): META[k] = v
F = json.load(open(H+"/montage.json"))["plans"]; DEB, n = {}, 0
for k, c in F: DEB[k] = n/24; n += c
for a_, b_ in (("n9b", "n9c"), ("n10", "n10b")): DEB.setdefault(a_, DEB.get(b_))      # deux plans ont une autre version : même place dans le film
DUR = n/24
META.setdefault("N12", dict(words=[dict(text=m, start=a, end=b) for m, a, b in (("Un", .48, .62), ("nom", .62, .84), ("qui", .88, 1.0), ("se", 1.0, 1.14), ("suffit", 1.16, 1.50), ("à", 1.50, 1.62), ("lui-même.", 1.62, 2.02))]))      # mesuré sur le son ; remplacé par le minutage automatique s'il existe
META["N13"] = dict(words=[dict(text=m, start=a, end=b) for m, a, b in (("Il", .02, .11), ("y", .11, .18), ("a", .18, .26), ("quelques", .30, .66), ("années,", .66, 1.15))])
A_ = __import__("json").loads(__import__("subprocess").check_output(["git", "-C", H, "show", "6d8b348:video/feg-portrait-court/audio_meta.json"]))["lines"]; META.update({k: A_[k] for k in ("C02", "C05", "C10")})      # prises d'origine (son-complet/voix) : le film court a changé depuis
# (plan, fichier, premier mot, dernier mot, texte affiché)
L = [("p1", "C01", 0, 8, "Il y a des forteresses que l’on croit imprenables."),
     ("n1", "C02", 0, 1, "Colas Gabon,"), ("n1", "C02", 2, 7, "filiale du puissant groupe français Bouygues."),
     ("p2", "C02", 9, 14, "Un homme en a pris le contrôle."),
     ("p3", "C03", 0, 4, "Cet homme, c’est Alain-Claude Kouakoua."), ("p3", "C03", 5, 8, "Le patron des patrons."),
     ("n2", "L08", 0, 7, "Pour le comprendre, il faut remonter le temps."), ("n2", "N13", 0, 4, "Il y a quelques années,"),
     ("n3", "C05", 0, 5, "il débute modestement, avec Mika Transports :"), ("n3", "C05", 6, 9, "produits pétroliers et gaz."),
     ("n4", "C05", 10, 15, "Puis Mika Services : hydrocarbures et BTP."),
     ("n5", "C06", 0, 5, "En 2009, à Lambaréné,"), ("n5", "C06", 6, 10, "le pays découvre son savoir-faire."),
     ("n6", "C07", 0, 7, "Trois ans plus tard, il réunit ses sociétés"), ("n6", "C07", 8, 14, "sous une seule bannière : la Holding ACK."),
     ("n7", "N06", 0, 3, "Près de mille salariés."), ("n7", "N06", 4, 11, "Et, derrière eux, des milliers de familles gabonaises."),
     ("n8", "C08", 0, 1, "Carrefour Acaé,"), ("n8", "C08", 2, 6, "échangeur du Camp de Gaulle,"), ("n8", "C08", 7, 9, "front de mer :"),
     ("p4", "L23", 1, 2, "chantier après chantier,"), ("p4", "L23", 3, 10, "le nouveau visage de la capitale se dessine."),
     ("n9a", "C09", 0, 9, "À la tête de la Fédération des Entreprises du Gabon,"), ("n9a", "C09", 10, 15, "il porte la voix des entreprises :"), ("n9a", "C09", 16, 23, "258 recommandations en 2026."),
     ("n10", "N10", 0, 1, "Colas Gabon."), ("n10", "N10", 2, 6, "Bien plus qu’une opération financière :"), ("n10", "N10", 7, 11, "un acte de souveraineté économique."),
     ("p5", "C10", 0, 1, "Alain-Claude Kouakoua."), ("p5", "N12", 0, 6, "Un nom qui se suffit à lui-même.")]
PH = json.load(open(H+"/phrases.json")); COUPES = [i for i in DEB.values()]
AVANCE = .333                                                              # point 3 : « un acte de souveraineté économique » est dit 8 images plus tôt
def temps(plan, fic, a, b):
    """instants réels d'un groupe de mots. N10 est coupé en deux dans phrases.json : chaque moitié y a sa place ; tant que ce n'est pas fait, l'avance est appliquée ici."""
    w = META[fic]["words"]; g = lambda i, k: w[i].get(k, w[i].get(k[0])); u, v = g(a, "start"), g(b, "end")
    N = [q for q in PH if q["plan"] in (plan, plan+"b") and q["fichier"].startswith(fic)]
    q = next((q for q in N if q["fichier"] == fic+".wav" and q["coupe"][0]-.05 <= v-.02 and u < q["coupe"][1]-.05 and min(v, q["coupe"][1])-max(u, q["coupe"][0]) > .5*(v-u)), None)
    if q is None:                                                          # moitié enregistrée dans un fichier à part : calée sur le début du texte
        q = next(q for q in N if any(m["text"].strip(".,: ").lower() in q["texte"].lower() for m in w[b:b+1])); d = q["debut"]-next(m["start"] for m in w if q["texte"].lower().startswith(m["text"].strip(".,: ").lower()))
    else: d = q["pose"]-q["coupe"][0]
    if fic == "N10" and a >= 7 and len(N) == 1: return d+u-AVANCE, d+v-AVANCE
    fin = min(d+v, q["fin"])
    if fic == "N10" and b < 7 and len(N) == 1: fin = min(fin, d+g(7, "start")-AVANCE)
    return max(d+u, q["debut"]), fin
S = [[*temps(p, f, a, b), x] for p, f, a, b, x in L]
R = []
for i, (a, b, x) in enumerate(S):
    d = a-.07; f = b+.55; suiv = S[i+1][0]-.07 if i+1 < len(S) else DUR
    f = max(f, d+len(x)/17.0); f = min(f, suiv-.04, DUR-.3)
    R.append([round(d, 2), round(f, 2), x])
# réglages à la main : « Chantier » commence à 0,92 s dans L23 (minutage automatique faux) ; « 258 » apparaît à la coupe
def fixe(debut_texte, a=None, b=None):
    i = next(i for i, r in enumerate(R) if r[2].startswith(debut_texte))
    if a is not None:
        R[i][0] = round(a, 2)
        if i and R[i-1][1] > a-.04: R[i-1][1] = round(a-.04, 2)
    if b is not None: R[i][1] = round(b, 2)
fixe("chantier après", DEB["p4"]+.08, DEB["p4"]+1.57); fixe("le nouveau visage", DEB["p4"]+1.61, DEB["p4"]+4.30)
fixe("258 recommandations", DEB["n9b"]+.01); R[next(i for i, r in enumerate(R) if r[2].startswith("il porte"))][1] = round(DEB["n9b"]-.03, 2)
# point 6 : à ces coupes, le sous-titre du plan qui finit s'éteint avec la dernière image de ce plan (fondu compris)
for c in (9.000, 18.250, 22.958, 66.375, 72.750):
    for r in R:
        if r[0] < c-.2 and r[1] > c: r[1] = int(c*100)/100
# lisibilité : un groupe trop court prend sur le blanc qui suit, sans passer une de ces coupes
for i in range(len(R)-1):
    m = max(.80, len(R[i][2])/17); lim = min([R[i+1][0]-.04]+[int(c*100)/100 for c in (9.000, 18.250, 22.958, 66.375, 72.750) if c > R[i][0]+.2]); R[i][1] = round(max(R[i][1], min(R[i][0]+m, lim)), 2)
police = next(os.path.join(r, n) for r, _, N in os.walk(H+"/../son/police/") for n in N if "Medium" in n and n.lower().endswith((".ttf", ".otf"))) if os.path.isdir(H+"/../son/police") else None
T = 74; ft = ImageFont.truetype(police, 1000) if police else None
t = lambda s, k: "%d:%02d:%05.2f" % (s//3600, s//60 % 60, s % 60) if k == "ass" else ("%02d:%02d:%06.3f" % (s//3600, s//60 % 60, s % 60)).replace(".", ",")
A = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: V,Hyundai Sans Head Office Medium,74,&H00F2F4F6,&H00F2F4F6,&H00000000,&H00000000,0,0,0,0,100,100,0.4,0,1,0,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
if __name__ == "__main__":
    open(H+"/soustitres.ass", "w").write(A + "".join("Dialogue: 0,%s,%s,V,,0,0,0,,{\\pos(960,1010)\\fad(120,120)}%s\n" % (t(a, "ass"), t(b, "ass"), x) for a, b, x in R))
    open(H+"/soustitres.srt", "w").write("".join("%d\n%s --> %s\n%s\n\n" % (i+1, t(a, "srt"), t(b, "srt"), x) for i, (a, b, x) in enumerate(R)))
    M = A.replace("Style: V,Hyundai Sans Head Office Medium,74,&H00F2F4F6,&H00F2F4F6", "Style: V,Inter,21,&H00A8A8A8,&H00A8A8A8").replace(",5,60,60,0,1", ",6,60,60,0,1")
    open(H+"/mention.ass", "w").write(M + "Dialogue: 0,%s,%s,V,,0,0,0,,{\\pos(1888,69)\\fad(300,300)}Cartes : © les contributeurs d’OpenStreetMap, openstreetmap.org/copyright\n" % (t(DEB["n8"]+.15, "ass"), t(54.15, "ass")))
    for (a, b, x), (c, d, y) in zip(R, R[1:]): assert b < c, "sous-titres qui se chevauchent : %s / %s" % (x, y)
    for a, b, x in R:
        l = ft.getlength(x)*T/1000*.74 if ft else 0                        # la taille des sous-titres compte toute la hauteur de la police (rapport mesuré plus bas)
        print("%6.2f → %6.2f  %4.1f s  %4.1f car/s  %5.0f px  %s%s" % (a, b, b-a, len(x)/(b-a), l, x, "   ← RAPIDE" if len(x)/(b-a) > 20 else ""))
