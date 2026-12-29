"""f20_commun : cotes du dernier plan (mètres), partagées par la scène et la finition. Mur : plan y = 0, x vers la droite, z vers le haut ; on regarde depuis -y."""
PX, PZ = -.352, .004                                                    # centre du cadre
FL, FH = .4660, .3666                                                   # photo visible (rapport 1120 x 881)
MARGE, BOIS, EP = .019, .021, .022                                      # passe-partout, baguette, épaisseur du cadre
YP = -.0105                                                             # la photo, en retrait
LX, LZ, LH = .285, .128, .236                                           # logo : centre et hauteur totale sur le mur
MX0, MX1, MZ0, MZ1 = -.10, .70, -.30, .30                               # partie du mur où l'on imprime les textes
T = dict(nom=(.5, 13.95), date1=(4.10, 10.25), date2=(10.40, 13.95), logo=13.9, balaie=(13.5, 15.0), vision=14.35, vision1=15.55, vision2=15.75, fin=16.5)
# la vision de la FEG, mot pour mot celle du site (« Vision FEG 2030 »), s'écrit d'un coup quand la voix la commence : entière plus de 4 s, on la lit même sans le son ; puis l'invitation et l'adresse, 3 s, redites 5,7 s sur la dernière page ; les vœux sont passés au plan suivant (f21_voeux)
VISION = [("vision", "La vision de la FEG", -.054, .0150, "Medium"), ("vision1", "Bâtir ensemble une économie forte", -.097, .0198, "Bold"), ("vision2", "pour garantir la souveraineté nationale", -.137, .0198, "Bold")]
# les phrases du président, écrites par le soleil au moment où elles sont dites (montage/edl.py) : (début, fin, texte, hauteur de la ligne z, hauteur des capitales)
# la première est écrite d'un coup, en entier : elle se lit aussi sans le son ; ce qu'il faut retenir est écrit plus grand (relecture du 29 décembre)
MOTS = [(4.10, 10.25, "« Vous pouvez avoir des artisans,", -.090, .0185), (4.10, 10.25, "des petites et moyennes entreprises.", -.127, .0185), (4.10, 10.25, "L’adhésion est ouverte", -.173, .0228), (4.10, 10.25, "à tout le monde. »", -.216, .0228),
        (10.40, 13.95, "« Venez à la FEG.", -.118, .0255), (11.80, 13.95, "Ne restez pas seuls. »", -.172, .0255)]
IPS, LAST = 24, 480
