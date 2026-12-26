"""A14 « L'entrée » (192 images) : point d'entrée Blender. Rien n'est calculé image par image : le plan est fait de couches de lumière rendues à quelques instants, puis tout est assemblé par bf_a14_fini.py.
    JEU=salle (par défaut) | navire14 | pilote      blender -b … --python plans/bf_a14.py -- --still 1,2,3 --res 1600x670 --spp 16
Rendu final : plans/bf_a14_final.sh, puis venv/bin/python plans/bf_a14_film.py a14 1-192 final/bf_a14_v --jobs 2"""
import os
J = os.environ.setdefault("JEU", "salle"); p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bf_a14_salle.py" if J == "salle" else "bf_a14_rade.py"); exec(compile(open(p).read(), p, "exec"), {"__file__": p, "__name__": "__main__"})
