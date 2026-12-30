"""f20_commun : cotes du dernier plan (mètres), partagées par la scène et la finition. Mur : plan y = 0, x vers la droite, z vers le haut ; on regarde depuis -y."""
PX, PZ = -.352, .004                                                    # centre du cadre
FL, FH = .4660, .3666                                                   # photo visible (rapport 1120 x 881)
MARGE, BOIS, EP = .019, .021, .022                                      # passe-partout, baguette, épaisseur du cadre
YP = -.0105                                                             # la photo, en retrait
LX, LZ, LH = .285, .128, .236                                           # logo : centre et hauteur totale sur le mur ; exactement sur la carte en points de soleil, qui devient le logo
MX0, MX1, MZ0, MZ1 = -.10, .70, -.30, .30                               # partie du mur où l'on imprime les textes
T = dict(nom=(.5, 13.95), date1=(4.10, 10.25), date2=(10.40, 13.95), logo=13.9, balaie=(13.5, 15.0), invite=14.75, contact=15.45)
# version 3 (30 décembre) : la vision de la FEG n'est plus annoncée ni écrite ici ; Charles la dit à sa voisine au plan suivant (f21_voeux). Il reste le logo, l'invitation et l'adresse, plus grandes, seules avec la musique : 5 s pour les lire
FIN = [("invite", "Rejoignez la FEG en 2027", -.108, .0262, "Bold"), ("contact", "+241 11 77 55 95   ·   www.lafeg.ga", -.168, .0185, "Medium")]
# les phrases du président, écrites par le soleil au moment où elles sont dites (montage/edl.py) : (début, fin, texte, hauteur de la ligne z, hauteur des capitales)
# la première est écrite d'un coup, en entier : elle se lit aussi sans le son ; ce qu'il faut retenir est écrit plus grand (relecture du 29 décembre)
MOTS = [(4.10, 10.25, "« Vous pouvez avoir des artisans,", -.090, .0185), (4.10, 10.25, "des petites et moyennes entreprises.", -.127, .0185), (4.10, 10.25, "L’adhésion est ouverte", -.173, .0228), (4.10, 10.25, "à tout le monde. »", -.216, .0228),
        (10.40, 13.95, "« Venez à la FEG.", -.118, .0255), (11.80, 13.95, "Ne restez pas seuls. »", -.172, .0255)]
IPS, LAST = 24, 480                                                     # la caméra s'arrête à l'image 480
FILM = 540                                                              # version 4 : le film finit ici ; la page tient 2,5 s de plus, seules les ombres de palmes bougent
AUBE = int(__import__("os").environ.get("AUBE", "17"))                              # version 4 : le jour se lève sur les 16 premières images (f20_president_fini.aube)
