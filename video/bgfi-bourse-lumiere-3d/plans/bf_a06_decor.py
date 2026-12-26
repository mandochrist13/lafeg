"""Range les couches calculées par bf_a06_decor.sh dans lib/bf_a06/decor/<couche>.npz (demi-précision)."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import read_exr; import bf_a06_commun as C
os.makedirs(C.DECOR, exist_ok=True); c = sys.argv[1]; E = read_exr(sys.argv[2]); d = dict(rgb=E["rgb"].astype(np.float16)); d.update(dict(alpha=E["alpha"].astype(np.float16), pos=E["pos"].astype(np.float32)) if c == "nuit" else {}); np.savez(os.path.join(C.DECOR, c + ".tmp.npz"), **d); os.replace(os.path.join(C.DECOR, c + ".tmp.npz"), os.path.join(C.DECOR, c + ".npz")); print("INFO couche rangée", c, E["rgb"].shape)
