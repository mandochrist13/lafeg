"""A16 « La même fenêtre, à l'aube » (168 images) : point d'entrée Blender. Même salle et même caméra que A14 (couche « aube » de bf_a14_salle.py) ; ici le navire à quai, le portique et la grappe.
    JEU=navire16 (par défaut) | panier16 | salle      Rendu final : plans/bf_a14_final.sh, puis venv/bin/python plans/bf_a14_film.py a16 1-168 final/bf_a16_v --jobs 2"""
import os
J = os.environ.setdefault("JEU", "navire16"); p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bf_a14_salle.py" if J == "salle" else "bf_a14_rade.py"); exec(compile(open(p).read(), p, "exec"), {"__file__": p, "__name__": "__main__"})
