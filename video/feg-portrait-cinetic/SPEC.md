# Portrait d'Alain-Claude Kouakoua, version 3 : « tout part d'un point »

## La demande

> « Refait avec cinétic V3 change complètement le style. Utilise les transitions que te propose Cinétic V3. Je veux
> une autre version de la vidéo, mais calée sur ce skill. »

Choix retenus :

- **Un seul film de 65,2 s**, sur le récit et la voix du film court (C01 à C10). La version longue pourra suivre.
- **Format** : 1920 × 1080, 60 images par seconde progressives (le format par défaut de Cinetic v3). Le film est
  dessiné image par image en Python et Skia avec les outils de Cinetic (`stage.py`, `fx.py`, `kinetic.py`,
  `lettering.py`).
- **Un style entièrement nouveau** par rapport aux versions 1 et 2 :
  - un papier clair (`#F4F2EA`) à la place des illustrations de documentaire animé ;
  - aucun personnage dessiné : l'homme est un point orange ;
  - une seule ligne de texte, centrée, en Hyundai Sans (la police de la FEG) ;
  - les transitions de Cinetic (`coarse_cut`, `bands`, `Front`, `PixelPass`) à la place des fondus ;
  - une nouvelle musique (« Eunoia », Nihilore) et de nouveaux bruitages.
- **Sans le son**, la ligne de lecture porte le récit. Il n'y a pas de bandeau de sous-titres.
- **Carton final** : `président.jpg` (visuel officiel), en médaillon rond, comme demandé.

## La règle visuelle : tout part d'un point

Le logo de la FEG est fait de 71 points qui dessinent le Gabon. Le logo de Mika Services (et de la Holding ACK)
finit par trois points orange. Le film en tire une règle : **chaque idée est faite de points, et l'homme est un
point orange.** La règle se développe de plusieurs façons :

1. les points montent un rempart (la forteresse) ;
2. un point orange coupe le lien Colas–Bouygues ;
3. les patrons convergent en anneau autour de son portrait ;
4. l'anneau se déroule en route, et une onde orange la parcourt à sa naissance ;
5. trois petits sauts : les débuts modestes ;
6. le point trace la route jusqu'au dôme de Mika, et deux impulsions marine y coulent (les hydrocarbures) ;
7. un front orange part du dôme et découvre la carte du Gabon ;
8. une onde verte s'étend sur le pays depuis Lambaréné ;
9. les points des logos se transfèrent sous la bannière ACK ;
10. le réseau de Libreville s'allume en orange ;
11. ses points s'envolent et deviennent le logo FEG ; « À la tête de la FEG » allume en orange le point du sommet ;
12. l'onde « il porte la voix des entreprises » part de ce point ;
13. les 71 points, plus 187 nouveaux, font 258, comptés en vert ; le point orange prend la case centrale ;
14. la grille se resserre sur lui, à l'endroit exact du médaillon du carton final.

## Les deux premières secondes : trois esquisses

| Esquisse | Ce qu'on voit à 0–2 s | Verdict |
| --- | --- | --- |
| A. Sur le résultat | La grille des 258 points verts se resserre en un point orange qui devient son portrait. | Écartée : la fin est donnée d'emblée, et « 258 » ne veut encore rien dire. |
| B. Une action interrompue | Le trait Colas–Bouygues se tend ; un point orange le coupe. | Forte, mais il faut d'abord lire deux logos : trop lent pour l'ouverture. Gardée pour 8–9 s. |
| C. Un détail qui devient la composition | Dès l'image 0, des points tombent rangée par rangée et montent un rempart, un claquement par rangée. | **Retenue** : le mouvement commence à l'image 0, colle à « Il y a des forteresses », et installe le point comme matériau de tout le film. |

## Les mots

Une seule ligne de lecture, Hyundai Sans HeadOffice, centrée en haut du cadre. Les groupes de mots arrivent
avec la voix. Deux sous-lignes en TextOffice, plus petites, précisent les métiers de Mika.

| Ligne | Arrivée (s) | Jusqu'à (s) |
| --- | --- | --- |
| Il y a des forteresses | 1,00 | 2,28 |
| que l'on croit imprenables. | 2,28 | 4,04 |
| Colas Gabon | 4,55 | 5,42 |
| filiale du groupe Bouygues | 5,42 | 7,90 |
| Un homme en a pris le contrôle. | 7,90 | 10,72 |
| Alain-Claude Kouakoua | 12,99 | 14,98 |
| le patron des patrons | 14,98 | 16,80 |
| Né en 1959 | 17,72 | 20,25 |
| Débuts modestes | 20,74 | 22,28 |
| Mika Transports | 22,28 | 25,98 |
| *produits pétroliers et gaz* (sous-ligne) | 23,34 | 25,95 |
| Mika Services | 25,98 | 29,40 |
| *hydrocarbures et BTP* (sous-ligne) | 27,18 | 29,40 |
| 2009 · Lambaréné | 30,42 | 32,55 |
| le pays découvre son savoir-faire | 32,55 | 35,74 |
| Trois ans plus tard | 36,28 | 37,87 |
| ses sociétés sous une seule bannière | 37,87 | 41,96 |
| Carrefour Acaé | 42,92 | 43,95 |
| Échangeur du Camp de Gaulle | 43,95 | 45,64 |
| Front de mer | 45,64 | 46,73 |
| le nouveau visage de la capitale | 47,21 | 49,76 |
| À la tête de la FEG | 50,31 | 53,12 |
| il porte la voix des entreprises | 53,12 | 55,19 |
| 258 recommandations en 2026 | 55,19 | 58,97 |
| Alain-Claude Kouakoua | 59,19 | 60,82 |
| Un nom qui suffit à lui-même. | 60,82 | 63,22 |
| Alain-Claude Kouakoua (signature) | 63,22 | fin |

« Né en 1959 » reste une date de naissance : aucun lien n'est fait avec la République (née en 1960).

## Le découpage (images à 60 i/s)

| Plan | Secondes | Images | Ce qui se passe | Raccord vers le plan suivant |
| --- | --- | --- | --- | --- |
| 1. Forteresse | 0,00–4,10 | 0–246 | Six rangées de points montent un rempart. À 3,00 s, les murs se soudent. | `coarse_cut` (cases de 96 px), 4,10–4,40 s |
| 2. Colas | 4,40–10,45 | 264–627 | Logo Colas Gabon, puis Bouygues qui s'y relie. À 8,29 s, un point orange apparaît (« Un homme ») et coupe le lien à 8,99 s. Bouygues sort, la lumière touche Colas. | `bands` verticales alternées, ordonnées depuis le trait coupé, 10,45–10,85 s |
| 3. Portrait et route | 10,85–25,90 | 651–1554 | Médaillon (`président2.png`) et nom. À 13,2 s, 48 patrons convergent de tout le cadre en anneau (15,04 s). À 16,85 s, le portrait redevient un point et l'anneau se déroule en route. Onde orange à 18,46 s (naissance). Trois sauts posés sur les demi-temps (21,27 · 21,59 · 21,91 s). À 22,28 s, le point trace la route. | continu : même composition, le logo Mika entre dans le cadre |
| 4. Mika | 25,90–29,48 | 1554–1769 | Élan du point dans le dôme de Mika Services (26,40 s). Le logo se révèle en cercle depuis le point. Deux impulsions marine coulent vers le dôme, sur les temps 28,22 et 28,86 s. | `Front` orange qui part du dôme, 29,48–29,98 s |
| 5. Gabon | 29,98–35,80 | 1799–2148 | Carte du Gabon en points. Lambaréné (31,52 s). L'onde verte gagne tout le pays (32,62–35,1 s). | `PixelPass` depuis Lambaréné, 35,80–36,20 s |
| 6. Holding ACK | 36,20–42,12 | 2172–2527 | Défilé des logos, un toutes les neuf images. Transfert des points (39,36 s). Trois dômes ACK (40,93–41,20 s). | `bands` horizontales, 42,12–42,52 s |
| 7. Libreville | 42,52–49,70 | 2551–2982 | Le réseau pâle apparaît (42,40–45,30 s), puis les grands axes s'allument en orange. Carrefour Acaé, Camp de Gaulle et front de mer sont pointés. | les points du réseau s'envolent vers le logo FEG, 49,70–50,10 s |
| 8. FEG | 50,10–59,05 | 3006–3543 | Logo FEG. À 51,20 s, le point du sommet devient orange (« À la tête »). À 53,42 s, une onde part de lui et parcourt les points (« il porte la voix »). À 54,40 s, les 71 points prennent leur case, lui la case centrale, et 187 nouveaux s'ajoutent : 258. Ils s'allument en vert, colonne par colonne (55,30–56,50 s). Halo sur le point orange à 57,90 s (temps de la musique), puis la grille se resserre sur lui à partir de 58,30 s. | `coarse_cut` (cases de 64 px), 59,05–59,37 s |
| 9. Carton final | 59,37–65,20 | 3562–3912 | Médaillon `président.jpg` cerclé de vert. Un éclat parcourt le cercle à 59,80 s. Logo FEG à 62,30 s, sur le dernier coup de la musique. Image fixe de 63,5 à 65,2 s. | fin |

Flou de bougé (3 échantillons par image) pendant les déplacements rapides seulement : 9,00–9,42, 10,45–10,85,
16,85–17,40 s.

## Le son

- **Voix** : C01 à C10 du film court, telles quelles, à −16 LUFS.
- **Musique** : « Eunoia » (Nihilore, CC BY 4.0), à 95 battements par minute. Elle a été choisie par analyse
  (tempo, accents, couleur harmonique, fin réelle), pas à l'écoute. Elle est montée en trois points
  (`audio/CREDITS.md`), sous la voix à −20 LUFS avec un retrait de −8 dB pendant la parole. Le dernier accord
  reste entier.
- **Bruitages** (CC0) : claquements pour le rempart et le défilé des logos, ciseaux pour le lien coupé, papier
  bulle pour chaque point qui se pose, crayon qui suit le point dans l'espace stéréo, souffles pour les
  raccords, sable pour le transfert des points, obturateur pour le carton final. Chaque attaque est calée
  à l'image près (`work/*.cues.json`).
- **Master** : −14,5 LUFS visés, crête vraie sous −1,8 dBTP avant AAC.
