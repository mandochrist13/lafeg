"""fini.py <plan> <images 1,2,…|a-b[:pas]> [dossier des EXR] [dossier de sortie] : finition d'un plan.
Chaque plan a son fichier plans/<plan>_fini.py avec fini(E, cam, f, d) → image d'affichage (0..1) ;
option : GRAIN = 0.013 dans ce fichier. Écrit fini_%04d.png en 1920 x 1080 (image 2,39:1 entre deux bandes)."""
import sys, os, time, importlib.util
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from finish import read_exr, load_cam, frame_1080, save_png
plan = sys.argv[1]; a = sys.argv[2]
if "-" in a:
    r, _, p = a.partition(":"); x, y = r.split("-"); fr = range(int(x), int(y)+1, int(p or 1))
else:
    fr = [int(x) for x in a.split(",")]
d = sys.argv[3] if len(sys.argv) > 3 else os.path.join(H, "..", "epreuves", plan)
o = sys.argv[4] if len(sys.argv) > 4 else d
os.makedirs(o, exist_ok=True)
sp = importlib.util.spec_from_file_location("fini_"+plan, os.path.join(H, "..", "plans", plan+"_fini.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
for f in fr:
    p = "%s/%04d.exr" % (d, f)
    if not os.path.exists(p):
        print("absente", p); continue
    t = time.time(); im = m.fini(read_exr(p), load_cam(d+"/cams.json", f), f, d)
    save_png("%s/fini_%04d.png" % (o, f), frame_1080(im, f, getattr(m, "GRAIN", .013))); print("FINI", plan, f, "%.1f s" % (time.time()-t))
q = os.path.join(H, "..", "fiches", plan + ".md"); q = q if os.path.exists(q) else os.path.join(H, "..", "fiches", plan.split("_")[0] + ".md")
if os.path.exists(q) and "Mise à jour du 25/12" in open(q).read():                       # une fiche a pu changer pendant le travail : on le dit à celui qui finit l'image
    print("NOTE : la fiche fiches/%s a été mise à jour à %s (voir « Mise à jour » en tête du fichier)" % (os.path.basename(q), time.strftime("%H:%M", time.localtime(os.path.getmtime(q)))))
