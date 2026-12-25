"""Outil de préparation du plan n3 : dimensions et nombre de faces des modèles téléchargés."""
import sys, os; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
import numpy as np
reset()
for a in sys.argv[sys.argv.index("--")+1:]:
    try: O = ph_model(a, "")
    except Exception as e: print("INFO", a, "ERREUR", e); continue
    for n, o in O.items():
        if o.type != "MESH": print("INFO", a, n, o.type, [round(x, 2) for x in o.location]); continue
        b = np.array([list(c) for c in o.bound_box]); print("INFO", a, "|", n, "| faces", len(o.data.polygons), "| min", b.min(0).round(3), "max", b.max(0).round(3), "loc", [round(x, 2) for x in o.location], "sc", [round(x, 2) for x in o.scale], "mats", [m.name for m in o.data.materials], "UV", len(o.data.uv_layers))
