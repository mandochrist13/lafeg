"""Plan A07, le dehors : la passe de A05 vue du bateau pilote, quatre-vingt-dix mètres en arrière (fond flou derrière la vitre de bf_a07.py). Mêmes décors et mêmes lampes que A05 ; les trois feux passent au vert, le cordon s'ouvre. Petite taille : 800x335 suffit, l'objectif le brouille (./rendu.sh bf_a07_fond 1-60 1 800x335 8 3000)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bf_a05 import *; import bf_a07_commun as D
cam.data.lens = D.FOC; cam.data.shift_y = 0.0
def anime(f):
    t = D.T(f); m = Matrix(D.camera_port(t)["matrix"]); cam.location = m.to_translation(); cam.rotation_quaternion = m.to_quaternion(); pose_etoile(t); F.place(t, D.ouverture(t)); balance(BT, t); a, b = C.lampes(t)
    for l, x in zip(P["lampes"], a): l.data.energy = C.W_P * float(x)
    for l, x in zip(H["facade"], b): l.data.energy = C.W_F * float(x)
def couleurs(sc, dg=None): colore(S, D.vert(D.T(sc.frame_current)))                       # la couleur n'est pas une clé de run()
bpy.app.handlers.frame_change_post.append(couleurs)
if __name__ == "__main__": run("bf_a07_fond", D.N, anime, [cam, *ET, ec, *F.objets, *BT], bounces=(4, 2, 2, 2, 6))
