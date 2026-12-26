"""bf_a13_film.py <a-b[:pas] | 1,20,40> <dossier de 0001.exr> <sortie> [largeur x hauteur] : toutes les images du plan à partir de l'unique image calculée."""
import sys, os, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "tools")]
from finish import frame_1080, save_png
import bf_a13_fini as F
a, d, o = sys.argv[1:4]; ta = tuple(int(x) for x in sys.argv[4].split("x")) if len(sys.argv) > 4 else None; os.makedirs(o, exist_ok=True)
if "-" in a: r, _, p = a.partition(":"); x, y = r.split("-"); I = range(int(x), int(y) + 1, int(p or 1))
else: I = [int(x) for x in a.split(",")]
for f in I:
    t = time.time(); im = F.fini(None, None, f, d, ta); p = "%s/fini_%04d.png" % (o, f); save_png(p + ".tmp.png", frame_1080(im, f, F.GRAIN)); os.replace(p + ".tmp.png", p); print("FINI bf_a13", f, "%.1f s" % (time.time() - t), flush=True)
print("TERMINE", flush=True)
