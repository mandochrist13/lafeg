"""soustitres.py → soustitres.ass, .srt et mention.ass : le texte de la voix, posé dans la bande noire du bas (hauteur 138 px)."""
import os
H = os.path.dirname(os.path.abspath(__file__))
L = [(1.30, 4.40, "Il y a des forteresses que l’on croit imprenables."), (6.05, 8.05, "Un homme en a pris le contrôle."), (9.75, 12.60, "Cet homme, c’est Alain-Claude Kouakoua."), (12.90, 14.20, "Le patron des patrons."),
     (14.33, 15.82, "Chantier après chantier,"), (15.86, 18.55, "le nouveau visage de la capitale se dessine."), (19.42, 20.90, "Alain-Claude Kouakoua."), (21.05, 23.40, "Un nom qui suffit à lui-même.")]
t = lambda s, k: "%d:%02d:%05.2f" % (s//3600, s//60 % 60, s % 60) if k == "ass" else ("%02d:%02d:%06.3f" % (s//3600, s//60 % 60, s % 60)).replace(".", ",")
A = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: V,Hyundai Sans Head Office Medium,58,&H00F2F4F6,&H00F2F4F6,&H00000000,&H00000000,0,0,0,0,100,100,0.4,0,1,0,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(H+"/soustitres.ass", "w").write(A + "".join("Dialogue: 0,%s,%s,V,,0,0,0,,{\\pos(960,1010)\\fad(120,120)}%s\n" % (t(a, "ass"), t(b, "ass"), x) for a, b, x in L))
open(H+"/soustitres.srt", "w").write("".join("%d\n%s --> %s\n%s\n\n" % (i+1, t(a, "srt"), t(b, "srt"), x) for i, (a, b, x) in enumerate(L)))
# mention légale de la carte (plan de Libreville), au générique de fin : dans la bande noire du bas, à droite, sur toutes les versions
M = A.replace("Style: V,Hyundai Sans Head Office Medium,58,&H00F2F4F6,&H00F2F4F6", "Style: V,Inter,21,&H00A8A8A8,&H00A8A8A8").replace(",5,60,60,0,1", ",6,60,60,0,1")
open(H+"/mention.ass", "w").write(M + "Dialogue: 0,%s,%s,V,,0,0,0,,{\\pos(1888,1010)\\fad(300,0)}Carte : © les contributeurs d’OpenStreetMap\\Nopenstreetmap.org/copyright\n" % (t(21.60, "ass"), t(24.50, "ass")))
