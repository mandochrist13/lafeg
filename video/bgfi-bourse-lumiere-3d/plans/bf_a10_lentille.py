"""A10, couche de l'optique : la même scène (bf_a10.py), mais seule la fenêtre où quelque chose tourne est calculée (verre, armature, galets). Le reste de l'image, presque immobile, vient d'une image entière sur quatre (bf_a10_film.py)."""
import os, sys
os.environ["BORD"] = os.environ.get("FENETRE", ".305,0,.695,.825")
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "tools")); sys.path.insert(0, H)
s = open(os.path.join(H, "bf_a10.py")).read().replace('run("bf_a10", ', 'run("bf_a10_lentille", ')
exec(compile(s, os.path.join(H, "bf_a10.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(H, "bf_a10.py")})
