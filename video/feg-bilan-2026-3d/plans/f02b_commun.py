"""f02b_commun.py : repères de f02b_perce partagés entre la scène, les traits de crayon et la finition (sans Blender)."""
P = 26.72                                                                # pas des trous (mm), le même que sur la vraie planche
TROUS_F = [(-1, 0), (-2, 0), (-1, 1), (0, 1), (-3, 1)]                   # déjà percés (colonne vers la droite, rang vers le fond), autour du trou que l'on perce en (0, 0)
CROIX = [(0, 0), (1, 0), (1, -1)]                                        # croix au crayon : celle que l'on perce, puis les deux prochaines
RT = 7.48; PE = 9.8                                                      # rayon des trous, épaisseur de la planche (mm)
CW, CH, CK = 280, 220, 18                                                # image du crayon : largeur, hauteur (mm), pixels par mm
IMG = "/tmp/claude-0/s/484716051818/scratchpad/b3d/lib/f02/crayon_perce.png"
