# Revue : portrait d'Alain-Claude Kouakoua, version 3 « tout part d'un point »

Revue du 20 décembre 2026, sur les fichiers exportés.

## Version prudente (26 décembre 2026)

Même demande que pour le court et le long (`video/feg-portrait-kit/REVIEW.md`, « Version 3, prudente ») :

- « Un homme en a pris le contrôle. » est retiré de la voix et de l'image. « filiale du groupe Bouygues » reste
  jusqu'à 8,24 s, puis la musique est seule jusqu'à 11,8 s.
- La dernière phrase devient « Un nom qui se suffit à lui-même. » (voix du court, mots recalés : 60,75 · 61,15 · 61,77 s).
- « Des années plus tard » s'ajoute entre « Né en 1959 » et « Débuts modestes » (19,54 s), voix et image : Mika ne
  semble plus commencer en 1959. « produits pétroliers et gaz » et « hydrocarbures et BTP » sont recalés de 0,3 s.
- Rien d'autre ne change : plans, musique, bruitages, durée.

**À valider en priorité** : de 8,3 à 10,5 s, l'image montre encore le point orange (M. Kouakoua) couper le lien
entre Bouygues et Colas, puis prendre la place de Bouygues. Sans un mot, elle dit toujours qu'il a pris la suite.
Elle est gardée parce que la demande portait sur la voix et les textes. Si la vente n'est pas close, mieux vaut
la changer avant de diffuser.

Mesures : film 65,2 s, 3 912 images à 60 i/s, 13 Mo ; copie WhatsApp 1 956 images, 5 Mo ; −14,4 LUFS, crête −2,3 dBFS.
Les mesures détaillées plus bas datent de la version du 20 décembre.

## Livrables

| Fichier | Format | Taille |
| --- | --- | --- |
| `renders/FEG-portrait-Kouakoua-cinetic.mp4` | 1920 × 1080, 60 i/s progressif, H.264 yuv420p BT.709, AAC 48 kHz stéréo 320 kb/s, 65,2 s | 13 Mo |
| `renders/FEG-portrait-Kouakoua-cinetic-whatsapp.mp4` | 1280 × 720, 30 i/s (une image sur deux du master), AAC 160 kb/s | 4,1 Mo |

Les rendus ne sont pas versionnés (`.gitignore`) : `README.md` explique comment les reconstruire.

## Mesures sur le master

- **Image** : 3 912 images décodées pour 65,2 s, à 60 i/s. Étiquettes BT.709 (conteneur et flux H.264), plage
  limitée, pixels carrés, balayage progressif.
- **`review.py --web --launch --strict-cadence`** : aucune erreur, aucun horodatage irrégulier, aucune image
  doublée.
- **Son** : −14,4 LUFS intégrés, LRA 3,1 LU, crête vraie −2,3 dBTP après AAC, décalage audio 0 ms. Le gain de
  normalisation est constant (+2,0 dB, mode linéaire).
- **Copie WhatsApp** : 1 956 images à 30 i/s, −14,5 LUFS, −2,4 dBTP. Les traits fins des cartes et les points
  restent nets.

Points signalés par la revue automatique, tous voulus :

| Image | Temps | Ce que c'est |
| --- | --- | --- |
| 254 | 4,23 s | Coupe en gros pixels, de la forteresse vers Colas |
| 2182–2262 | 36,4–37,7 s | Défilé des logos, un toutes les neuf images |
| 2532 | 42,2 s | Bandes horizontales qui découpent le logo ACK vers Libreville (« éclair » local : les fragments bleus et orange) |
| 3551 | 59,18 s | Coupe en gros pixels vers le carton final |

## Les pistes, avant le master

| Piste | Intensité | Crête vraie |
| --- | --- | --- |
| Voix | −14,6 LUFS | −2,9 dBTP |
| Musique (après retrait sous la voix) | −23,3 LUFS | −7,8 dBTP |
| Bruitages | −36,9 LUFS | −11,6 dBTP |
| Prémix (limité à −5 dBFS) | −16,4 LUFS | −4,2 dBTP |

Calage des 70 bruitages, mesuré sur la piste isolée (`mix.py stems`) :

- les 58 claquements, points et coups de crayon attaquent entre +0,0 et +1,1 ms de leur image, avec une crête
  entre +0,1 et +3,7 ms ;
- les ciseaux culminent à +8,8 ms, l'obturateur à +2,0 ms ;
- les souffles et le sable sont des approches voulues : leur crête tombe entre −1,8 et +28,5 ms ;
- le seul contact « multiple » est le trait de crayon continu de 47,10 s.

Les trois sauts de « Débuts modestes » se posent sur les demi-temps de la musique (21,27 · 21,59 · 21,91 s). Le
troisième tombe sur la barre de mesure.

## Le rythme : revue `tempo.py` du premier montage au rendu final

`tempo.py` mesure la part du cadre qui change en 200 ms. Ici, de petits points bougent sur un grand papier :
la moyenne reste faible (0,3 à 0,5 %) même quand l'action est lisible. Ses signalements ont servi à repérer les
plans fixes, puis chaque plan a été revu à l'œil.

| Passage signalé (montage 1) | Correction |
| --- | --- |
| Portrait, 12,4–16,8 s (13,3–14,7 s figé) | 48 patrons convergent de tout le cadre vers l'anneau, dès 13,2 s |
| Route, 17,2–26,3 s (18,8–20,2 s figé) | Onde orange à la naissance (18,46 s) ; trois sauts ; route plus marquée |
| Libreville, 42,5–49,8 s | Réseau pâle révélé plus vite (jusqu'à 45,3 s), puis grands axes en orange |
| Grille des 258, figée de 55,3 à 58,3 s | Comptage en vert, colonne par colonne (55,30–56,50 s) |
| Mika, 27,4–28,8 s figé (montage 2) | Deux impulsions marine coulent vers le dôme, sur les temps 28,22 et 28,86 s |
| Gabon, 34,2–35,6 s figé (montage 2) | L'onde verte part de Lambaréné plus lentement et finit à 35,1 s |
| Logo FEG, 51,3–52,7 s, et grille verte, 56,8–58,2 s (montage 3) | Le point orange : au sommet du logo (« À la tête »), source de l'onde (« il porte la voix »), puis au centre des 258, sur lequel la grille se resserre |

Restent signalés au montage 5, et gardés :

- **40,1–41,5 s** : les trois dômes ACK se posent ; le mouvement est réel mais petit.
- **51,6–53,0 s** : le temps de lire « À la tête de la FEG » devant le logo, après l'éclat du point orange.

Les fenêtres « calmes » restent aux mêmes endroits, car elles sont calculées sur la surface qui change.

## Revue à l'œil

- **Planches contact** toutes les 0,5 s sur tout le film ; les six transitions vues une image sur deux
  (`coarse_cut` ×2, `bands`, `bands_y`, `Front`, `PixelPass`, envol vers le logo FEG).
- **Images consécutives** aux passages modifiés : sauts, impulsions Mika, onde du Gabon, point orange de la
  FEG, comptage vert, resserrement final, mention de la musique. Aucun saut ni accroc.
- **Sans le son** : le film promet (une forteresse imprenable, un homme entre en scène), prouve (de
  débuts modestes à Mika, Lambaréné, la Holding ACK et les routes de Libreville) et conclut (la FEG, 258
  recommandations, son nom).
- **À la largeur d'un téléphone** (390 px) : la ligne de lecture se lit bien ; les sous-lignes de Mika sont
  petites mais lisibles. Les mentions de carte et de musique ne se lisent pas à cette taille : elles doivent
  aussi figurer dans la description de la publication.
- **Fin** : image fixe de 63,5 à 65,2 s (médaillon, nom, logo FEG, mention de la musique), sans dérive ni
  scintillement.

## Limites

- **Pas d'écoute directe** dans cet environnement. La musique a été choisie et montée par mesure (tempo, accents,
  couleur harmonique, fin réelle). Les niveaux sont mesurés, pas écoutés.
- **La voix** est la voix de synthèse du film court, sans modification.

## À valider

1. **À l'écoute** : le choix d'« Eunoia », son niveau sous la voix, la présence des bruitages, le dernier accord.
2. **Photos** : le portrait du plan 3 utilise `président2.png` (lunettes bien visibles) ; le carton final
   utilise `président.jpg`, comme demandé.
3. **Logos** : Colas, Bouygues, Mika Services, Holding ACK, Soleo et Trans'Form sont des marques de leurs
   propriétaires (voir `video/feg-portrait-kit/LOGOS.md`). Mika Transports n'a pas de logo trouvé : son nom est
   écrit.
4. **Voix de synthèse** : faut-il le signaler en publication ?
5. **Sous-titres** : il n'y a pas de bandeau de sous-titres. Les mots à l'écran portent le récit sans le son.
   Une version avec la transcription complète de la voix peut être ajoutée.
6. **Crédits en publication** : reprendre la mention de la musique (CC BY 4.0) et celle des cartes
   (OpenStreetMap) dans la description.
