"""Vue de contrôle de la couche des cimes seule (la vraie finition est dans n5_fini.py, qui pose cette couche devant le paysage)."""
from finish import *
GRAIN = 0.0
def fini(E, cam, f, d): a = np.clip(E["alpha"], 0, 1)[..., None]; return to_display(E["rgb"]+(1-a)*np.array([.55, .58, .62], np.float32))
