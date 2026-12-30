"""f12_v3.py : fabrique les scripts de la version 3 du passage de juin (f12a3, f12b3, f12c3) à partir de ceux de la version 1, sans toucher aux anciens.
f12a3, f12c3 : mêmes images 1 à 117 (75), la caméra finit son mouvement au même rythme. f12b3 : mêmes images 1 à 34, puis le soir tombe plus tard (la voix prend son temps) ; 22 juin | nuit | 23 | nuit | 24 | nuit | 25 : la lumière chaude du quatrième matin reste (trois nuits, « trois jours après »)."""
import os
H = os.path.dirname(os.path.abspath(__file__)); lit = lambda n: open(H + "/" + n, encoding="utf-8").read()
def change(t, *paires):
    for a, b in paires: assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    return t
a = change(lit("f12a.py"), ("LAST = 118;", "LAST = 156;"), ("ease(f, -30, LAST + 30)", "ease(f, -30, 148)"), ('run("f12a",', 'run("f12a3",')); open(H + "/f12a3.py", "w", encoding="utf-8").write(a)
c = change(lit("f12c.py"), ("LAST = 80;", "LAST = 108;"), ("ease(f, -20, LAST + 20)", "ease(f, -20, 100)"), ('run("f12c",', 'run("f12c3",')); open(H + "/f12c3.py", "w", encoding="utf-8").write(c)
b = change(lit("f12b.py"), ("LAST = 126; TR, J0, J1, TP = 25, 49, 78, 107;", "LAST = 196; TR, J0, J1, TP, NJ = 25, 74, 102, 131, 2;"), ("JD, AZ0, AZ1 = 42,", "JD, AZ0, AZ1 = 67,"), ("u = ((f - J0) / (J1 - J0) * 3) % 1.", "u = ((f - J0) / (J1 - J0) * NJ) % 1."),
           ("k = ease(f, -20, LAST + 20);", "k = ease(f, -20, 146) if f <= 34 else K34 + (1 - K34) * (1 - (1 - min(1., (f - 34) / T34)) ** 2);"),
           ("cam = camera(50, E_(\"FST\", 2.8))\n", "cam = camera(50, E_(\"FST\", 2.8))\nK34 = ease(34, -20, 146); T34 = 2 * (1 - K34) / (ease(34.5, -20, 146) - ease(33.5, -20, 146))      # après l'image 34, la caméra garde sa vitesse puis s'arrête tout doucement\n"),
           ('run("f12b",', 'run("f12b3",')); open(H + "/f12b3.py", "w", encoding="utf-8").write(b)
for x in "abc": open(H + "/f12%s3_fini.py" % x, "w", encoding="utf-8").write(lit("f12%s_fini.py" % x))
print("faits")
