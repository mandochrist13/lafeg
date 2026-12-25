# Démos « réalistes » faites avec Claude Opus 5.6 : ce qu'on y voit, comment c'est fait, quoi éviter

Notes de repérage, 25 décembre 2026. Rien ici n'est destiné à être publié.

## 0. À lire d'abord : ce qui est sûr et ce qui ne l'est pas

- **Les deux vidéos YouTube n'ont pas été vues.** Je pars des sujets des miniatures donnés dans la consigne, puis je cherche les démos publiques qui leur correspondent. Pour la vidéo d'Erwan, un résultat de recherche en donne le propos : fort en jeux 3D, en cinéma fait par du code et en objets 3D Builds, plus faible en bureautique. Pour celle de Baptiste Simard, je n'ai trouvé aucun résumé public.
- **Tous les temps et tous les coûts sont ceux que déclarent les auteurs.** Je n'en ai vérifié aucun.
- **« Vu »** veut dire : j'ai regardé des images extraites du clip public (planches de 8 à 12 images, parfois une image en pleine taille). Je n'ai pas regardé les films en continu et je n'ai écouté aucun son ; j'en ai seulement mesuré le niveau.
- Opus 5.6 ne génère pas de vidéo directement : il écrit du code (Blender/Cycles, Three.js/WebGL, ou son propre moteur de rendu), et c'est ce code qui calcule les images.

## 1. Les dix sujets des miniatures

| Sujet | Démo correspondante | Certitude |
|---|---|---|
| Vague géante et surfeur | « Big wave surfing in raw WebGL », Leo | Identifiée |
| Vue subjective d'un écureuil | « The world through a squirrel's eyes », Daniel Zambrini | Identifiée, mais décor différent |
| Cycliste à New York | « Bike Around NYC », Anmol Tukrel (Anthropic) | Identifiée |
| Tireur de nuit sous la pluie | « Blackout District », Binkg | Probable |
| Robot sous-marin jaune, studio noir | « Angler », Chase Hannegan | Probable |
| Glaçage au chocolat | Gâteau glacé au chocolat fondant, auteur inconnu | Probable |
| Pélican à vélo imprimé en 3D | Lancement de Claude 3D Builds | Probable |
| New York vu du ciel, effet maquette | « New York Clay Map » ou survol de Bike Around NYC | Incertaine |
| Voiture à New York | Aucune certaine | Non identifiée |
| Montgolfières sur un village isométrique | Aucune | Non identifiée |

### 1.1 Vague géante et surfeur (identifiée)
- **Vu :** mur d'eau turquoise translucide éclairé par derrière, brume de soleil, embruns flous dans le mouvement, surfeur minuscule qui donne l'échelle. Les nuages, eux, ont l'air découpés.
- **Technique :** JavaScript et moteur WebGL2 écrit sur mesure, sans moteur de jeu.
- **Temps / coût :** environ 1 h à l'effort maximal / non donné. Consigne non publiée.
- **Sources :** https://agentplugins.pro/ai-games/claude-opus-5-6/big-wave-surfing/ ; https://x.com/Leo_Elory/status/2135137966590984366

### 1.2 Écureuil (identifiée, avec un écart)
- **Vu :** sous-bois de chênes **en automne**, pas un champ doré. Pattes rousses floues au premier plan, feuilles tachées, gland brillant, mousse, brume entre les troncs, soleil bas. Les « coupes » sont des battements de paupières.
- **Technique :** Python et Blender Cycles. Objectif « fisheye » de 100°, profondeur de champ, flou de mouvement, ciel physique. Ensuite : réduction du bruit le long du trajet de caméra, rayons de lumière, poussière, éblouissement, courbe de tons, grain. Le son est calculé à partir de la même animation : « every footfall lands on its frame ».
- **Temps / coût :** 10 h 40 à l'effort maximal, 2 479 lignes en 28 scripts ; environ 16 s par image, 4 h de rendu sur un M3 Pro / coût non donné.
- **Incident signalé par l'auteur :** des membres sortaient parfois tout noirs ; il limite à 50 images par processus Blender et contrôle chaque image.
- **À savoir :** c'est « la nouvelle version ». La première, faite avec Fable 5.2, utilisait des photos de matières libres de Poly Haven (lu dans un résultat de recherche seulement). La miniature peut montrer l'une ou l'autre.
- **Sources :** https://agentplugins.pro/ai-videos/claude-opus-5-6/world-through-a-squirrels-eyes/ ; https://github.com/Zambrini/squirrel-view-opus-5-6 ; https://x.com/DanielZambrini/status/2135352552531108343

### 1.3 Cycliste à New York (identifiée)
- **Vu (image de partage) :** guidon au premier plan en grand-angle, Cinquième Avenue face au Flatiron, route floue en bas, brume, soleil bas, marquages au sol usés.
- **Technique :** three.js, plus de 100 agents aux tâches très étroites (un seul pour les arbres, un autre pour les 670 stations de vélos), un cycliste-robot qui cherche les endroits où l'on reste coincé. Données réelles : OpenStreetMap, Overture, NYC Open Data, stations Citi Bike. **Ce n'est pas du tout-code :** photos de ciels et de matières, modèles Sketchfab modifiés, captures de mouvement, sons enregistrés.
- **Temps / coût :** non publiés. L'attente avant de rouler est passée de 48 s à moins de 20 s.
- **Sources :** https://bikearoundnyc.com ; https://www.invenglobal.com/articles/30341/100-claude-opus-56-agents-rebuild-manhattan-and-you-can-bike-through-it ; https://www.notebookcheck.net/Anthropic-staffer-used-100-Claude-Opus-5-6-agents-to-build-a-rideable-3D-Manhattan-with-670-bike-docks.1486897.0.html

### 1.4 Tireur de nuit sous la pluie (probable)
- **Vu :** néons reflétés dans la rue inondée, gouttes sur l'objectif, fumée éclairée par le feu, habillage de caméra-piéton (« REC », heure incrustée).
- **Technique :** modèles scriptés dans Blender, sons écrits en code, page web de 42 Mo ; fusil de 154 308 triangles, scène de 2,16 millions.
- **Temps / coût :** 44 min avec 20 sous-agents / environ 4 % du quota hebdomadaire de l'offre Ultra.
- **Sources :** https://agentplugins.pro/ai-games/claude-opus-5-6/blackout-district/ ; https://x.com/dummerspast39/status/2135111025188065743 ; https://blocktempo.com/claude-opus-56-user-demos-3d-games-x-community-showcase

### 1.5 Robot sous-marin (probable)
- **D'après l'article (image non confirmée) :** « Angler », drone de grands fonds de 401 pièces et 47 articulations, qui se démonte au défilement de la page. L'article ne dit ni la couleur ni le fond.
- **Technique :** Claude 3D Builds, puis Three.js ou Blender.
- **Temps / coût :** environ 6 h 30 et 135 $ en Three.js ; environ 12 h 30 et 358 $ avec Blender, plus des crédits de rendu. L'auteur juge les deux « nearly identical » ; Blender donne une couleur et une usure un peu meilleures.
- **Source :** https://chaseai.io/blog/build-3d-websites-claude-3d-builds
- **Autre piste :** « Slopwater », le petit sous-marin de Theo (t3.gg), un jeu.

### 1.6 Glaçage au chocolat (probable)
- **D'après un résultat de recherche seulement :** chocolat qui coule sur un gâteau glacé, 13 agents Opus 5.6, 4 h, plus de 100 images de référence, tout en code Blender, 16,9 k vues au 23 décembre. Je n'ai pas trouvé la page de cette fiche, ni l'auteur, ni le coût.
- **Index où elle est citée :** https://www.evalcases.com/models/claude-opus-5-6?lang=en
- **Cousine que j'ai vue :** la publicité au sirop d'Anthropic (20 s), avec simulateur de fluide et moteur de lumière écrits de zéro, sans fichier externe. On y voit le reflet d'une fenêtre dans la goutte, une couleur qui fonce avec l'épaisseur, les alvéoles inégales des pancakes, des ronds de lumière flous sur fond sombre, de la vapeur, des miettes. https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6

### 1.7 Pélican à vélo imprimé en 3D (probable)
- **D'après un résumé de recherche seulement :** le pélican de Simon Willison réussi du premier coup dans Claude 3D Builds et réellement imprimé, avec liste de pièces, étapes de montage et animation. Photo non vue, temps et coût inconnus. https://x.com/ClaudeDevs/status/2135106428486791660
- La page officielle de 3D Builds montre deux autres objets, pas ce pélican : https://claude.com/resources/articles/claude-3d-builds

### 1.8 New York vu du ciel, effet maquette (incertaine)
- **Meilleure piste :** « New York Clay Map » de nate parrott : ville miniature en pâte à modeler vue de biais, trains, avions et ferries en direct, jour, heure dorée, nuit, pluie, neige. Technique, temps et coût non donnés. https://agentplugins.pro/ai-3d/claude-opus-5-6/clay-map-of-new-york/
- **Autres pistes :** le survol d'ouverture de Bike Around NYC ; « New York at golden hour », un seul fichier HTML de 2 920 lignes sans texture. https://agentplugins.pro/ai-videos/claude-opus-5-6/new-york-at-golden-hour/
- Aucune source n'emploie l'expression « tilt-shift ».

### 1.9 Voiture à New York (non identifiée)
Pistes faibles : le plan de taxi au ras de la rue dans « New York at golden hour » ; un projet « City Drive: New York from the driver's seat », vu seulement dans un résultat de recherche et non ouvert.

### 1.10 Montgolfières sur un village isométrique (non identifiée)
Plusieurs recherches, aucun résultat solide. Piste faible : « Tiny planet with a living city » d'EVGENIA (faite en 4 min, petits ballons visibles). https://x.com/evgenia_vibes/status/2135107707115819052

## 2. Les démos les plus utiles pour nous

1. **« The Egg and the Hammer », lucas g (1:04).** Pour moi, la plus photographique de toutes celles que j'ai vues, et la plus proche de ce que nous pouvons faire. Une table en bois, un œuf, une fenêtre hors champ, un fond de cuisine sombre et flou. À chaque plan, une seule chose impossible : le marteau éclate sur l'œuf, le bois ondule comme de l'eau, le soleil se perce comme un jaune. Détails vus : éclat sur le bord de la tasse, taches sur la coquille, pores du béton, coulure de rouille, ombre nette et chaude. Environ 6 s par plan. 8 à 12 h de travail, coût non donné, 646,7 k vues au 24 décembre. https://agentplugins.pro/ai-videos/claude-opus-5-6/the-egg-and-the-hammer/ ; https://www.evalcases.com/cases/surreal-kitchen-physics-film
2. **« Marble run across a messy desk », Deepu (0:14).** Bille de verre sur un bureau, une lampe chaude contre un rideau bleu de lune, fond noir, livres usés, premier plan flou, puis passage en fil de fer. 8 h de travail, 2,35 $ de rendu. **Sa consigne publiée est le meilleur mode d'emploi du réalisme que j'aie trouvé.** https://agentplugins.pro/ai-videos/claude-opus-5-6/one-take-marble-run/
3. **« One desert, two prompts » et « Samurai village », Semichenko.** Même modèle, même cadrage : seule la consigne change. La première version est plate et ressemble à un jouet ; la finale a un contre-jour, des plans séparés par la poussière, un tissu usé, des débris. À montrer au client : c'est l'exemple le plus parlant de ce qu'apporte une demande structurée. Temps et coût non donnés. https://agentplugins.pro/ai-videos/claude-opus-5-6/desert-traveler-two-prompts/ ; https://agentplugins.pro/ai-videos/claude-opus-5-6/samurai-village-two-prompts/
4. **Maison de famille au Jiangnan, Gary (0:46).** On croit à une vidéo de téléphone : porte surexposée, pièce sombre, journal, lunettes et tasse émaillée sur la table, plâtre qui tombe, flou quand la caméra tourne. 10 sous-agents, 7 h 30, matières et plantes gratuites, son mixé à partir de 34 vrais enregistrements. https://agentplugins.pro/ai-videos/claude-opus-5-6/old-home-in-jiangnan/
5. **« Backyard, through your own eyes », Rez (1:00).** Même principe dans un pavillon américain, 20 agents. https://agentplugins.pro/ai-videos/claude-opus-5-6/backyard-through-your-own-eyes/
6. **Course de nuit sous la pluie, Alex Albert (0:30).** Filmée comme un direct télé : longue focale, incrustation du classement, gerbes d'eau qui cachent le décor. Environ 11 h avec le rendu. https://agentplugins.pro/ai-videos/claude-opus-5-6/rainy-night-race-broadcast/
7. **Ralentis d'Anthropic :** ballon d'eau percé, goutte dans le lait, allumette, pop-corn. Fond uni ou noir, un objet, un événement. https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6
8. **« A walk back through an old house », AgentPlugins (0:37).** Pièces reconstruites à partir de photos d'archives de 1942 : 1 h 50, environ 10 $ (page lue, film non vu). Intéressant pour un sujet patrimonial. https://agentplugins.pro/ai-videos/claude-opus-5-6/a-walk-back-through-an-old-house/

**Autres ordres de grandeur :** film japonais de 20 s, 7 h et 219 $ ; piqué de faucon en Three.js, 44 min et 13 $ ; film de phare de 12 s, 23 min et 2,83 $ (https://moelueker.com/blog/claude-opus-5-6) ; tricératops de Jeremy Berman, environ 32 h et 40 retours (https://claude.dev/blog/getting-the-most-out-of-opus-5-6/).

## 3. Les 12 procédés qui rendent ces images crédibles

« Départ » = réglage que je propose pour Blender, à tester ; ce n'est pas une valeur donnée par les sources.

1. **Décider quel appareil filme.** Téléphone, caméra de cinéma, direct télé, caméscope, caméra de voiture : ce choix fixe l'objectif, la hauteur, le grain et les défauts permis. La caméra a un poids, prend les virages un peu tard, corrige sa mise au point et ne traverse jamais un objet. *Départ : 24 images/s, focale de 50 à 100 mm pour une table, 24 à 28 mm pour un téléphone.*
2. **Construire à l'échelle réelle.** Vitesse, taille des gouttes et profondeur de champ doivent raconter la même taille ; c'est, selon Deepu, le défaut le plus courant des scènes miniatures. *Départ : 1 unité = 1 mètre, un œuf = 0,057 ; ouverture de f/2,8 à f/5,6, mise au point sur le sujet.*
3. **Garder le flou de mouvement.** Il est visible dans presque toutes les démos crédibles, parfois sur la moitié de l'image. *Départ : obturateur à 0,5 image (180°).*
4. **Une seule source de lumière principale, justifiée.** Fenêtre, lampe ou soleil bas, sur le côté ou derrière le sujet, avec ombres de contact et rebond. Le contraste chaud contre froid (lampe contre lune) suffit à construire un plan.
5. **Protéger les blancs.** Les hautes lumières s'éteignent en douceur au lieu de brûler. *Départ : AgX, blancs sous 0,9.* Exception : une porte ou une fenêtre surexposée quand on imite un téléphone.
6. **De l'air entre les plans.** Brume, poussière, embruns, vapeur : l'œil lit la distance, et le lointain n'a plus besoin de détails. Coûteux sur processeur : à rendre à part ou à simuler en deux dimensions.
7. **Aucune surface uniforme.** Brillance qui varie, traces de doigts, poussière, micro-rayures, éclats, arêtes arrondies et usées. *Départ : biseau de 0,3 à 1 mm partout, une carte de variation sur chaque brillance.*
8. **La lumière entre dans la matière.** Coquille, cire, lait, feuille, pâte : lumière diffusée sous la surface. Sirop, verre, eau : couleur qui fonce avec l'épaisseur. Sol mouillé et métal : vrais reflets de quelque chose.
9. **Un lieu habité, montré en partie.** Quelques objets précis et légèrement abîmés, un avant-plan flou, un fond sombre. Le détail se dépense sur le trajet de la caméra, « and nowhere else ».
10. **Du poids et une cause.** Chaque mouvement vient d'un choc, d'une pente ou d'un vent visibles ; l'objet perd de l'énergie, roule sans glisser, touche vraiment le sol. Simulation physique, puis retouche invisible.
11. **Le son vient de l'image.** Chaque contact de la simulation (instant, force, matière) déclenche son bruit, sur un fond d'ambiance discret, avec de vrais silences. Autre voie : de vrais enregistrements à la licence vérifiée. Le film doit aussi tenir sans le son.
12. **Une finition légère.** Halo discret, bords un peu doux et plus sombres, grain fin, étalonnage retenu. Cela soutient un bon rendu, « not cover for weak ones ».

**La méthode compte autant que les réglages :**
- Aller du moins cher au plus cher : maquette grise animée, puis images fixes en qualité finale, puis courts essais en mouvement, puis rendu complet.
- Regarder les images en pleine taille, et aussi des suites d'images : les défauts de mouvement ne se voient pas sur une image fixe.
- Montrer les images à un relecteur neuf, sans rien expliquer : « Est-ce une photo, une image d'IA ou de la 3D ? Qu'est-ce qui la trahit ? » Corriger le défaut le plus gros, puis recommencer avec un autre relecteur.
- Ne garder une nouvelle version que si elle gagne à l'aveugle contre la précédente.
- Un plan qui résiste : le simplifier, le sortir du cadre ou le mettre dans le flou. « A simpler shot that looks completely real beats an ambitious one that looks like CG. »

Consigne de méthode d'Alex Albert, mot pour mot : « Get a rough version working end to end. Then spend most of your time looking at what you made and improving it. Render it, zoom in, and fix whatever looks worst. […] When you think you're done, treat that as your first draft. Have a fresh subagent critique it like a picky expert would, and then take another full pass. At the end, tell me what's still weak or what you couldn't check. » Ses scènes ont pris de 5 à 13 h. https://claude.dev/blog/getting-the-most-out-of-opus-5-6/

## 4. Mesures que j'ai faites sur les clips publics

24 images par clip, luminance de 0 à 1 sur l'image encodée. Ces copies sont compressées : le grain n'y est pas mesurable.

| Clip | Médiane | Blancs (99e centile) | Pixels presque noirs | Saturation moyenne | Coins / centre |
|---|---|---|---|---|---|
| Œuf et marteau | 0,28 | 0,84 | 6 % | 0,44 | 0,73 |
| Bille sur le bureau | 0,18 | 0,78 | 30 % | 0,38 | 0,68 |
| Sirop | 0,38 | 0,87 | 0 % | 0,56 | 0,84 |
| Ralentis | 0,31 | 0,89 | 9 % | 0,38 | 0,56 |
| Écureuil | 0,29 | 0,91 | 6 % | 0,46 | 0,88 |
| Maison au Jiangnan (style téléphone) | 0,36 | 0,99 | 5 % | 0,25 | 0,89 |
| Jardin (style téléphone) | 0,42 | 0,97 | 3 % | 0,30 | 0,92 |
| Course sous la pluie | 0,33 | 0,91 | 1 % | 0,14 | 0,55 |

- **Repère d'étalonnage :** pour une table ou un studio, médiane de 0,18 à 0,38, blancs sous 0,9 et coins plus sombres que le centre.
- **Durée des plans :** environ 6 s dans « L'œuf et le marteau » (de 4,4 à 12,8 s) ; 9,5 puis 4,8 puis environ 6 s pour le sirop ; de 2,4 à 5,5 s pour la course.
- **Son :** de -12 à -18 LUFS ; la bille, dont tout le son vient des chocs, est à -18,3 LUFS avec 11,6 LU de dynamique. Les fichiers du sirop, des ralentis et du tricératops n'ont pas de piste son.
- **Tremblement de caméra :** un auteur a mesuré, sur la vue de cockpit d'un clip de rallye d'OpenAI en 1080p, 2,3 px à l'horizontale et 5,8 px à la verticale, surtout vers 5,6 Hz. Sa propre version, trop lisse, paraissait moins bonne en mouvement qu'en image fixe. Une table filmée à la main demande bien moins, à mon avis. https://www.riskyrecipe.com/en/posts/rally-simulator/

## 5. Les défauts reprochés, à éviter chez nous

1. **Les êtres vivants.** C'est la critique que j'ai le plus rencontrée : « completely incapable of modeling or animating living things », « Even the walk animations look absolutely horrible ». Anmol Tukrel reconnaît que les passants n'étaient pas sa priorité. *Chez nous : pas de visage, de main ni de marcheur en 3D.*
2. **Un lieu réel inventé de travers.** Un ancien New-Yorkais : « very uncanny valley for the places I know well ». Boutiques et façades fausses sautent aux yeux de ceux qui connaissent. *Chez nous : un lieu réel se fait avec de vraies références, ou pas du tout.*
3. **Trop propre, trop net, éclairé partout pareil, animé trop doucement** (Deepu). Éclairage plat, textures qui se répètent, matières en plastique, formes « procédurales » (Semichenko).
4. **Objets qui flottent ou s'enfoncent.** Relevés par des commentateurs sur une démo jouable. L'auteur d'un essai raté l'explique par des coordonnées écrites sans regarder le rendu. *Chez nous : contrôler chaque contact en gros plan.*
5. **Cadrages ratés et facettes visibles :** une lampe coupée, 14 feuilles sans tige dans un essai de bureau (https://roo.beehiiv.com/p/opus-5-6-blender).
6. **Pas de vraie direction artistique** (« zero "art direction" »), effets empilés, plaisanteries générées qui distraient.
7. **Images techniquement cassées :** membres noirs (écureuil), cockpit noir à cause d'un seul pixel invalide (rallye). *Chez nous : contrôle automatique des images noires, puis relecture.*
8. **Démos triées.** La légende du pont Golden Gate dit que c'est le meilleur de plusieurs essais, et la presse parle de démos choisies. Il ne faut pas promettre ce niveau en un seul jet.

**Ce que j'ai remarqué moi-même :** nuages découpés dans la vague ; contact des pattes peu lisible dans l'écureuil ; roues qui semblent détachées de la carrosserie sur l'image de la course que j'ai agrandie ; ville japonaise très belle mais qui fait « jeu vidéo ».

Fils de discussion : https://news.ycombinator.com/item?id=51000559 et https://news.ycombinator.com/item?id=50999634

## 6. Ce que notre machine permet (chiffres des auteurs, pas les miens)

- Deepu a testé une machine de même taille que la nôtre (4 cœurs et 15 Go, vérifiés ici ; sans carte graphique ; Blender 5.3.1) : scène de verre très simple, 10 s en 540x540 à 64 échantillons, environ 50 s en 1080x1350 ; une vraie scène, plusieurs fois plus. EEVEE n'a pas fini une petite image en 45 s : prévisualiser avec Workbench ou Cycles à peu d'échantillons.
- **Calcul :** 20 s à 24 images/s = 480 images. À 30 s l'image, 4 h ; à 1 min, 8 h ; à 2 min, 16 h.
- Les plus chers d'après Deepu : fumée, vapeur, verre, liquides ; j'y ajoute la fourrure et les forêts. À rendre à part, à cacher ou à éviter.
- Images numérotées, reprise possible, graines fixes, simulations enregistrées.
- Joignables depuis cette session (vérifié) : Poly Haven, ambientCG, Freesound. Les deux premières sont en CC0 d'après la consigne de Deepu ; sur Freesound, vérifier la licence de chaque son.

## 7. Ce que j'en déduis pour nos 15 à 30 secondes (avis, à trancher)

- **Le choix le plus sûr :** une nature morte en gros plan, une seule lumière, fond sombre, 3 ou 4 plans de 4 à 6 s, un événement physique clair par plan. C'est le terrain de l'œuf, de la bille, du sirop et des ralentis.
- **À éviter pour cette fois :** personnages, ville réelle, forêt, grande vague.
- **Économie possible, non testée :** caméra fixe et seule la zone qui bouge recalculée, sur un fond rendu une fois en haute qualité.
- **Bonne fin :** 2 s de passage en fil de fer, comme Deepu et Semichenko. Le client voit que c'est de la 3D fabriquée, et rien n'est présenté comme de vraies images filmées.

### Pour que la prochaine demande soit plus structurée
Les points 1 à 9 sont ceux que précisent les consignes publiées de Deepu et de Semichenko ; le point 10 est mon ajout.
1. Une phrase d'idée : qui ou quoi, où, que se passe-t-il.
2. L'appareil qui filme et le cadrage.
3. La source de lumière et l'heure.
4. Les matières et leur usure.
5. L'événement physique et sa cause.
6. Le début (accroche dès la première image) et la fin.
7. Le son : bruits, ambiance, musique ou non.
8. Ce qui est interdit : texte, logos, visages, marques.
9. Durée, format et temps de calcul accepté.
10. Deux ou trois images de référence, et la date de livraison.

## 8. Accès refusés et limites

- X répond 402 : aucun message lu directement, et les liens X cités n'ont pas été ouverts ; Codrops, AGI Hunt et uxplanet répondent 403 à certains accès ; Reddit non lisible. Je n'ai pas insisté.
- J'ai demandé l'ajout, en lecture, de deux dépôts GitHub publics (Zambrini/squirrel-view-opus-5-6 et JackChen-me/awesome-claude-opus-5.6-videos) : **refusé par le contrôle automatique**. J'avais lu leurs pages de présentation avant ce refus et je n'y suis pas retourné ensuite. **Le code du film de l'écureuil n'a donc pas été lu.** À l'utilisateur de dire s'il veut l'ouvrir.
- Extraits d'étude : `/tmp/claude-0/s/484716051818/scratchpad/b3d/src/videos/`, planches dans `/tmp/claude-0/s/484716051818/scratchpad/b3d/src/planches/`, images en pleine taille dans `/tmp/claude-0/s/484716051818/scratchpad/b3d/src/images/`. **Ces images appartiennent à leurs auteurs : à regarder, jamais à réutiliser dans notre film.**
