# Relecture : portraits d'Alain-Claude Kouakoua (film court et version libre)

Deux films, une seule boîte à outils (`video/feg-portrait-kit`) :

| Film | Projet | Durée | Rendu |
| --- | --- | --- | --- |
| Court | `video/feg-portrait-court` | 65,1 s | `renders/FEG-portrait-Kouakoua-court.mp4` (+ `-sous-titres`, `-sous-titres-whatsapp`) |
| Version libre | `video/feg-portrait-long` | 3 min 47 s | `renders/FEG-portrait-Kouakoua-long.mp4` (+ `-sous-titres`, `-sous-titres-whatsapp`) |

Scénario retenu : « Le bâtisseur » (`STORYLINES.md`), forme décrite dans `SPEC.md`. Les deux autres pistes
(« Les huit pierres », « La route rouge ») sont décrites mais pas construites.

## Version 3, prudente (26 décembre 2026)

Pourquoi : aucune preuve que la vente de Colas Gabon soit close, et les mots « marchés publics » et « fêtes
tournantes » rappellent au Gabon une affaire de fonds détournés (sources : `video/feg-portrait-3d/REVIEW.md`,
« À valider », points 1, 2 et 11). Durées, musique et scènes gardent leur place.

| Film | Avant | Maintenant |
| --- | --- | --- |
| Court | « Un homme en a pris le contrôle. » | retiré ; la musique respire de 8,0 à 11,8 s. La porte s'ouvre au même moment qu'avant (9,87 s) |
| Long | L03, « Ce que beaucoup tenaient pour impensable… » | retiré ; à l'image, de 10,6 à 16,1 s : « 2026. La Holding ACK signe le rachat de Colas Gabon ». L04 commence 1 s plus tôt (16,1 s) |
| Long | L13 et L14, fêtes tournantes et marchés publics | « En deux mille neuf, à Lambaréné, le pays découvre son savoir-faire. » (prise C06 du court), à 77,2 s |
| Long | feux d'artifice et documents tamponnés | cinq pictogrammes de chantier (grue, barrière, casque, cône, pelle) et « une série de chantiers », de 82,0 à 84,4 s, sur la musique seule. Aucun ouvrage précis n'est montré |
| Court | « Né en 1959, il débute modestement, avec Mika Transports… » | « Né en 1959. Des années plus tard, il débute modestement, avec Mika Transports… », voix, image (« Des années plus tard ») et sous-titres |
| Long | « 1959. Alain-Claude Kouakoua voit le jour. Ses débuts sont modestes… » | « Des années plus tard, il lance ses entreprises. » ajouté devant « Ses débuts sont modestes… », voix, image et sous-titres |
| Les deux | carte du final « fêtes de l'indépendance » | « une série de chantiers » |
| Les deux | « Un nom qui suffit (désormais) à lui-même » | « Un nom qui se suffit à lui-même » (prise N12 du film 3D), voix, image et sous-titres |

- Les lignes 1959 / Mika répondent à une remarque du 26 décembre 2026 : l'ancienne phrase laissait croire que Mika
  avait commencé en 1959. Aucune année n'est donnée pour Mika : la biographie n'en donne pas.
- « Il naît en 1959 » a été écarté : il s'entend « Il n'est en 1959 ».
- Dans le long, L10 à L13 sont décalées de 0 à 2,7 s ; L15 et la suite, et toute la musique, ne bougent pas.
- Les six phrases refaites sortent de `tools/voix_v3.py`, qui part des prises d'origine (historique git).
- Repères déplacés : `fo.homme`, `fo.ctrl` et `fo.signe` sont comptés depuis la fin de la phrase précédente ;
  `lb.chantiers` remplace `lb.fetes`, `lb.marches` et `lb.decroche`.
- « Un modèle pour les entrepreneurs gabonais de demain » reste à la même place.

À VALIDER (v3) :

1. L'image garde l'homme qui entre dans la forteresse COLAS GABON (court et long), comme la variante prudente du
   film 3D. Sans la phrase, est-ce que cette image vous convient ?
2. Dans le court, « Cet homme, c'est Alain-Claude Kouakoua » suit maintenant « … Bouygues » : c'est l'image qui
   présente l'homme.
3. Le titre de l'acte I, en haut à gauche, dit toujours « L'impensable ».
4. À écouter : les raccords de voix (court, 7,7, 19,5 et 60,4 s ; long, 48,5, 51,6, 77,2 et 218,6 s) et les passages où la
   musique est seule (long, 10,1 à 16,1 s et 81,1 à 87,3 s).

5. Détail qui existait déjà, laissé tel quel : dans le court, vers 18,6 s, le compteur passe un très bref instant par
   1960 alors que « né en » apparaît, avant de s'arrêter sur 1959.

Mesures sur les fichiers exportés (les tableaux « Rendus » plus bas décrivent la version 2) :

| Fichier | Durée | Taille | Son |
| --- | --- | --- | --- |
| `…-court.mp4` | 65,1 s (1 954 images) | 22 Mo | −16,4 LUFS, crête −2,8 dBFS |
| `…-court-sous-titres.mp4` | idem | 14 Mo | idem |
| `…-court-sous-titres-whatsapp.mp4` | idem | 13 Mo | −16,4 LUFS, crête −2,7 dBFS |
| `…-long.mp4` | 3 min 47 s (6 821 images) | 65 Mo | −16,8 LUFS, crête −3,1 dBFS |
| `…-long-sous-titres.mp4` | idem | 42 Mo | idem |
| `…-long-sous-titres-whatsapp.mp4` | idem, 1280 × 720 | 15 Mo | −16,9 LUFS, crête −3,1 dBFS |

Les 22 et 78 sous-titres ont été relus à l'image, un par un, et les passages changés sur des planches de 2 à 6 images
par seconde. Les nouvelles phrases ont été passées à la reconnaissance vocale. Le son n'a pas été écouté.

## Version 2 (décembre 2026)

Demandes : installer Cinetic v3 et s'en servir pour mieux animer, surtout les transitions ; montrer la
silhouette du président avec ses lunettes ; ajouter les vrais logos de ses sociétés et des institutions ; ne
plus relier sa naissance (1959) à la République gabonaise (née en 1960).

### Cinetic Studio v3

- Installé dans `.agents/skills/cinetic-studio` (lien `.claude/skills/cinetic-studio`, entrée dans
  `skills-lock.json`). Source : https://github.com/Leonxlnx/cinetic, commit 3f7836b, licence MIT.
- Utilisé pour la boîte à effets (cache qui avance, couture, bandes, mise au point, objet qui passe d'un plan
  à l'autre, filé), pour la revue de rythme (`scripts/tempo.py`) et pour relire chaque raccord image par image.
- Le rendu reste fait par HyperFrames. Les raccords sont codés dans le kit (`assets/kit.js`, fonctions `K.tx`).
  `tools/build.mjs` fait chevaucher deux scènes : `xin` (durée du chevauchement) et `xover` (la scène qui part
  reste au-dessus), dans `tools/film.json`.

### Raccords

Chaque passage d'une scène à l'autre transporte une forme, un objet ou un mouvement. Un souffle court
(`whoosh-short.mp3`) accompagne la plupart d'entre eux ; les cartes du final tombent sur trois bruits de papier.

Film court :

| Raccord | Ce qui passe d'un plan à l'autre |
| --- | --- |
| forteresse → nom | la lumière de la porte envahit l'écran, puis se resserre en projecteur sur la silhouette |
| nom → rewind | filé horizontal |
| rewind → route | les lignes se couchent en horizon et le jour se lève ; la route s'ouvre sur la même aube |
| route → lambarene | le chantier se réduit en vignette encadrée et se pose sur Lambaréné, sur la carte déjà en place |
| lambarene → holding | les huit points les plus proches quittent la carte et deviennent les pierres de l'arche |
| holding → capitale | la caméra fonce dans l'arche ; Libreville apparaît dans son ouverture |
| capitale → feg | les 71 lumières de la ville deviennent les 71 points du logo FEG, aux mêmes places de part et d'autre de la coupe |
| feg → fin | les cartes du récapitulatif tombent sur le logo, puis le fond du final se pose |

Version libre (en plus des raccords communs) :

| Raccord | Ce qui passe d'un plan à l'autre |
| --- | --- |
| nom → question | mise au point : la silhouette recule et se floute, la question devient nette |
| question → rewind | filé horizontal |
| route → triptyque | la caméra bascule vers le sol : la latérite devient le plan suivant |
| dans le triptyque | glissement vertical du premier au deuxième panneau ; le niveau à bulle devient l'horizon du troisième |
| triptyque → services | la nuit se lève, le soleil monte et le chantier se construit (grue, immeuble, citerne) |
| services → lambarene | la vignette du chantier se pose sur Lambaréné |
| holding → secteurs | traversée de l'arche, qui s'ouvre sur les rayons des secteurs |
| secteurs → familles | les tuiles des secteurs convergent et deviennent les familles |
| familles → cercle | la scène se referme dans un anneau doré, qui devient le cercle restreint |
| cercle → republique | la caméra plonge dans l'anneau, qui s'ouvre sur la scène de la Vᵉ République |
| republique → capitale | les rideaux se ferment, une couture s'ouvre sur la carte de Libreville |
| capitale → institutions | l'iris se referme sur le projecteur |
| institutions → feg | six bandes ; les pairs montent pendant que les bandes se posent |
| feg → forums | filé vertical |
| forums → fin | la feuille de route se vide et devient le miroir ovale, à la même place |

Les durées ne changent pas (65,123 s et 227,361 s) : la musique garde son calage.

### Rythme (revue Cinetic `tempo.py`, sur les rendus finaux)

L'outil compare des images espacées de 0,2 s et mesure la part du cadre qui change.

| Film | Changement médian | Comparaisons à fort changement (≥ 8 %) | Passages calmes (total) | Plus long passage calme |
| --- | --- | --- | --- | --- |
| Court, v1 → v2 | 1,4 % → 2,0 % | 14 % → 22 % | 44 s → 38 s | 5,2 s → 5,0 s |
| Long, v1 → v2 | 0,4 % → 0,6 % | 11 % → 15 % | 184 s → 168 s | 10,8 s → 9,9 s |

- Le passage le plus figé de la v1, la liste des chantiers de Libreville (148,9 → 159,7 s du long), a maintenant
  une caméra qui va de l'échangeur au front de mer, puis recule pour montrer les trois épingles.
- Restent calmes, et c'est voulu : la silhouette puis la photo sous le projecteur (24 → 32 s du long), l'arche
  qui se monte société après société (87 → 97 s) et la scène de la Vᵉ République (126 → 134 s). La voix y porte
  le récit, et chaque nom ajoute une pierre, une étiquette ou une épingle.

### Silhouette du président

- Photo : `public/images/président2.png`, sur le site de la FEG (lafeg.ga). C'est la seule image en haute
  définition où l'on voit nettement ses lunettes rondes.
- Détourage : `npx hyperframes remove-background` → `assets/img/president-cut.png`.
- Silhouette : la découpe remplie de bleu nuit, avec un liseré or (`assets/img/president-silhouette.png`).
  Les montures rondes, relevées sur la photo, s'allument dans le faisceau.
- Scène `nom` : la lumière de la porte se resserre en projecteur sur la silhouette à contre-jour ; sur son nom,
  la lumière de face révèle la photo. La version libre en garde un reflet qui recule dans la scène `question`.
- La figure dessinée qui le représente ailleurs (forteresse, Vᵉ République, institutions, miroir) reprend sa photo :
  costume bleu marine, crâne rasé, barbiche blanche, lunettes rondes à monture bleue, épinglette.

### Logos

Seulement des logos réels, sur plaque blanche, jamais redessinés (`assets/img/logos/`).

| Logo | Fichier | Source | Où |
| --- | --- | --- | --- |
| Colas | `colas.png` | Wikipédia, Fichier:Colas_logo_vector.png (vérifié contre le logo officiel de la page LinkedIn de Colas et la publicité Colas Gabon d'avril 2026) | forteresse |
| Bouygues | `bouygues.png` | Wikimedia Commons, File:Bouygues_logo.svg (source déclarée : document de référence Bouygues 2016) | forteresse |
| Mika Services | `mika-services.png`, `mika-services-blanc.png` | holding-ack.org, site officiel du groupe | carte, panneau du chantier, arche |
| Holding ACK | `holding-ack.png` | holding-ack.org | carte de la Holding, plaque du cercle |
| Soleo | `soleo.png` | holding-ack.org (JPEG CMJN converti en PNG sRGB) | arche |
| Trans'Form | `transform.png` | holding-ack.org | arche |
| CNSS, CNAMGS | `cnss.png`, `cnamgs.png` | fichiers déjà dans le dépôt (`video/festac-iso`), conformes à cnss.ga et cnamgs.ga | institutions |
| GEF | `gef.png` | fichier déjà dans le dépôt (`video/feg-promo`) | forums |

- Non trouvés, gardés en étiquettes : Mika Transports, LSA, GME, Smith Services, La Ruche Assurances, MBA, HCI.
- Le relevé complet (adresses exactes, preuves du lien avec le groupe, couleurs) est dans `LOGOS.md`.

### 1959

- Voix : C04 (court) est coupée après « cinquante-neuf, » ; dans L09 (long), « Comme la jeune République
  gabonaise, dont il porte les couleurs, » est retiré (0,40 s de silence à la place). Les prises d'origine restent
  dans l'historique git.
- Sous-titres : « Né en 1959. » (court) et « 1959. » (long).
- Image : plus de drapeau sur cette date. Les lignes, neutres, se couchent en horizon et le jour se lève. Le mur
  final dit « né en 1959 ».

### Carton final (mise à jour du 20 décembre 2026)

- Demande : « Prendre président.jpg », puis « Mettre à jour v2 ».
- Le carton final des deux films montre le médaillon de `président.jpg` (la photo et son anneau vert), cerclé
  d'or comme le miroir. Il remplace le recadrage rectangulaire de `président2.png` (`president-officiel.jpg`,
  retiré). Détails dans « À valider », point 1.
- Seul le carton change. Les deux films ont été rendus de nouveau, puis comparés image par image aux rendus
  précédents (PSNR) :
  - les écarts commencent à l'entrée du médaillon (62,67 s dans le court, 221,0 s dans le long) ;
  - avant ce moment, les images sont identiques au bruit d'encodage près (PSNR ≥ 43,9 dB).
- Long, copie sous-titrée : sur une ligne, le dernier sous-titre (« Un modèle pour les entrepreneurs gabonais
  de demain. ») mordait sur la devise du logo FEG, en bas à droite du carton. Le défaut existait déjà dans la
  v2 livrée. Ce groupe passe sur deux lignes (voir « Sous-titres »).
- Dans le court, le dernier sous-titre s'efface (62,59 s) avant l'entrée du carton : rien à changer.

## Ce qui a été vérifié

- **Version 2** :
  - **`hyperframes check`** : aucune erreur dans les deux films. Restent :
    - les avertissements `line_unread` des cartes du mur final, comme en version 1 (voulu) ;
    - dans le court, un avertissement de contraste sur le titre « Lambaréné » (32,56 s). C'est un faux positif :
      l'outil mesure une seule image contre la carte du Gabon. Sur les images rendues à 32,45, 32,56 et 32,68 s,
      le titre or (217, 196, 138) reste sur le fond opaque de la carte (28, 35, 41), soit un contraste d'environ
      9,2:1 ;
  - chaque raccord relu en images successives, puis à nouveau après correction ;
  - corrigés pendant cette relecture :
    - les cartes d'une scène sortante passaient devant la scène entrante (136,5 s et 173,8 s du long) :
      chaque scène isole maintenant son empilement (`isolation: isolate`) ;
    - le cadre doré du miroir (forums → fin) n'apparaissait pas pendant la transformation ;
    - court, feg → fin : l'en-tête « ACTE V » restait affiché sous « ÉPILOGUE » ;
    - court, feg : les points attendaient 1 s après la coupe ; ils convergent maintenant dès le raccord ;
    - long, institutions → feg : 1,1 s de cadre vide après les bandes ; les pairs montent maintenant pendant
      que les bandes se posent ;
    - vignette du chantier : ses textes, réduits à 3 px, s'effacent au début de la réduction ;
    - traversée de l'arche : la carte et les étiquettes s'effacent au départ au lieu de grossir ;
    - citation du GEF : le flou d'arrivée du logo, juste dessous, est réduit, et la carte reste 0,2 s de plus ;
    - court, compteur des années : « né en » s'affichait avec 2026 au départ du compteur ; il n'arrive plus
      qu'avec 1959 ;
    - long, copie sous-titrée, de 173,6 à 192,6 s : le cartouche cachait le centre de la rangée des pairs.
      Ces 8 groupes passent à droite, au-dessus de la rangée (voir « Sous-titres ») ;
  - copies sous-titrées relues à raison d'une image par groupe (22 dans le court, 83 dans le long) : aucun
    autre élément utile n'est masqué. Le cartouche couvre seulement le bas de décors (route, carte, grille des
    salariés, pied de l'arche).
- **Version 1** :
  - **`hyperframes check`** : aucune erreur sur les deux films (structure, exécution, mise en page, mouvement,
    contraste, son).
    - Restent des avertissements `line_unread` sur les cartes du mur final (3 dans le court, 5 dans le long) :
      chaque carte y reste 1,0 à 1,6 s. Ce récapitulatif reprend des cartes déjà vues, et c'est voulu : on les
      reconnaît plus qu'on ne les lit.
    - Corrigés pendant la relecture :
      - chevauchements de texte ;
      - textes trop brefs : « le terrain », le thème du GEF, « une scène à la mesure de ses ambitions », la
        sous-ligne du « patron des patrons », la légende « GEF 2026 · 40 », le surtitre du final ;
      - deux plans figés de plus de 3 s (la succession à la FEG, le miroir) ;
      - le surtitre et le nom du final, qui arrivaient sous les cartes encore en vol ;
      - les légendes du total, qui s'effaçaient encore pendant que la page « Feuille de route » montait ;
      - le tampon « Libreville · Vᵉ République » : le « e » passait en capitale (« VE ») ; il est maintenant en
        exposant minuscule, comme sur la carte de la scène république.
    - Avertissements intermittents dans le long (thème du GEF, surtitre « un nom qui suffit désormais à
      lui-même ») : l'outil perd parfois un échantillon entre deux images où le texte est bien là, et coupe
      alors sa durée en deux. L'instant change d'un passage à l'autre (201,6 s, 201,9 s, 203,1 s, 220,1 s).
      Mesurés image par image sur le rendu final, la citation reste visible 3,1 s sans interruption
      (201,1 → 204,2 s) et le surtitre 2,35 s (218,45 → 220,8 s), au-dessus des seuils de l'outil (2,85 s et
      2,17 s).
    - Faux positif levé : la carte « Lambaréné » était mesurée contre le bleu de la mer à travers son fond
      légèrement transparent. Le titre restait net et contrasté à l'image ; le fond est désormais opaque.
  - **Images** : chaque scène relue en planche-contact, puis les moments corrigés image par image.
- **Faits** : chaque date, chiffre et nom affichés ou dits viennent de la biographie fournie (les logos, en
  v2, viennent des sources listées dans `LOGOS.md`).
  - 1959 ; Colas Gabon, filiale de Bouygues ; Mika Transports ; Mika Services ; Lambaréné 2009 ; « trois
    années plus tard », la Holding ACK ; près de mille salariés ; Henri-Claude Oyima et Jean-Baptiste Bikalou ;
    la Vᵉ République ; Acaé, échangeur du Camp de Gaulle, front de mer, un complexe sportif (« près du CESEC » : non affiché) ;
    CNSS et CNAMGS ; HCI de juin 2026 ; GEF du 27 juin 2026, au palais des congrès, et son thème ;
    258 recommandations, dont 218 du HCI et 40 du GEF.
  - Aucune année n'est affichée pour la Holding (la biographie dit seulement « trois années plus tard »).
- **Son** : mesuré, pas écouté.
  - Le premier rendu du court sortait à −13,3 LUFS. Le moteur joue les fichiers mono (la voix, quatre bruitages
    du long) à plein niveau sur chaque canal ; ma simulation les abaissait de 3 dB au passage en stéréo.
  - Correction : voix à 0,71 (`voiceVolume`), bruitages mono multipliés par 0,71, simulation corrigée. Elle
    retombe à 0,1 dB près sur le rendu.
  - La musique reste 16 à 20 dB sous la voix dans le court, 12 à 23 dB dans le long (médiane 17 dB). Les
    bruitages culminent entre −12 et −31 dBFS, sous les crêtes de la voix (−4,5 dBFS).
  - Mesures sur les fichiers rendus : voir « Rendus » plus bas.

## Voix

- Voix de synthèse Gemini TTS (voix « Sadaltager »). Les prises brutes sont dans `assets/voice/raw` ; chaque
  phrase en est découpée, puis calée mot à mot par whisper (`tools/voice_align.py`, `audio_meta.json`).
- Corrigés à la main, d'après l'enveloppe du son : les temps des mots de C10 (court) et de L29 (long).
  Whisper y avait mal placé le silence de tête. Un nouveau calage automatique écraserait ces corrections
  (elles sont notées dans `audio_meta.json`, clé `manual_fixes`).

## Musique

- **« Crossing the Divide »**, Kevin MacLeod (incompetech.com), licence CC BY 3.0.
  - Licence vérifiée sur Free Music Archive (page dans `assets/music/CREDITS.md`). incompetech.com était
    injoignable le jour du choix.
  - Le crédit est affiché sur le carton final et doit être repris dans la description de chaque publication.
- Montage refait par `tools/mkmusic.py` (gain de l'introduction, coupes sur les barres de 3,33 s, fondus de
  0,12 s). Les deux montages se refont ainsi depuis le MP3 d'origine (`SRC`) :

  ```bash
  python3 -I tools/mkmusic.py "$SRC" court.wav 0.12 61.573:108.240 168.240:193.07
  python3 -I tools/mkmusic.py "$SRC" long.wav 0.12 0:68.240 41.573:118.240 108.240:193.07
  ```

- Calage (vérifié sur les temps des mots) :
  - court : la musique s'ouvre sur le nom (13,4 s), culmine sur « la Holding » (40,1 s), et son accord final
    tombe sur « un nom » (60,7 s) ;
  - long : elle s'ouvre sur les secteurs (1 min 42), culmine sur la Vᵉ République (2 min 08), se relâche
    juste avant les forums (3 min 12), et son accord final tombe sur « un nom » (3 min 39).
- Sous la voix, le volume est réglé par section (`music.duckMap` dans `tools/film.json`).

## Bruitages

Peu nombreux, chacun sur une action visible (`sfx` dans `tools/film.json`) :

- la porte de la forteresse (basse) ;
- le retour en 1959 (souffle) ;
- les épingles (pop) ;
- la clé de voûte de la Holding (basse) ;
- l'envol des cartes du final (souffle court).

La version libre ajoute :

- les pictogrammes de chantier de Lambaréné (v3 ; avant : feux d'artifice et marchés tamponnés) ;
- la scène de la Vᵉ République ;
- la liste cochée de Libreville ;
- le cercle tracé au stylo sur le 27 juin et le sceau FEG ;
- le miroir et le mur de cartes.

Version 2 : un souffle court accompagne les raccords dessinés, six dans le court (porte, filé, vignette, points,
arche, logo) et quatorze dans le long (porte, filé, bascule, vignette, points, arche, repli, anneau, plongée,
rideau, lumière, bandes, panoramique, miroir). Chacun est calé sur le début de la scène qui arrive
(`"at": "scene:<id>"` et `offset` dans `sfx`). Dans le court, trois bruits de papier accompagnent la chute des
cartes du final.

Provenance : Pixabay et bruitages maison (`assets/sfx/CREDITS.md`).

## Sous-titres

- Copies sous-titrées par `sous-titres/sous-titrer.sh` : 22 groupes pour le court, 83 pour le long (85 en
  version 1, avant le retrait de la phrase sur la République), une ligne de 56 signes au plus. Les groupes sont
  dans `tools/captions.json` de chaque projet.
- Le cartouche est placé à 64 px du bas, au-dessus des crédits de carte.
- Exception dans le long (v2) : de 173,6 à 192,6 s (« Puis, par la confiance unanime de ses pairs » →
  « des entreprises gabonaises »), la rangée des pairs occupe le bas du cadre. Les 8 groupes y sont calés à
  droite, à 220 px du bas : au-dessus de la rangée, et à l'écart de l'étiquette « Président de la FEG », à
  gauche.
- Exception dans le long (20 décembre 2026) : le dernier groupe, sur le carton final, tient sur deux lignes
  (« Un modèle pour les entrepreneurs / gabonais de demain. »), pour rester à l'écart de la devise du logo FEG.
  `sous-titres/captions.mjs` accepte pour cela un « \n » dans le texte d'un groupe. Les pistes des autres films
  n'ont pas changé (fichiers régénérés identiques).

## À valider

1. **Photo officielle** (réglé le 20 décembre 2026) : le carton final utilise désormais `président.jpg`, le
   visuel officiel de la page « Président » du site, comme demandé. Seul son médaillon est repris (la photo et
   son anneau vert, sans le titre, le nom ni le pied de page du visuel), cerclé d'or comme le miroir :
   `tools/medaillon.py` → `assets/img/president-medaillon.png` (agrandi 1,45 fois, Lanczos). La silhouette de
   la scène `nom` vient toujours de `président2.png`, la même photo en plus grande définition.
2. **Autres photos du site** : `public/images/Mr_KOUAKOUA.jpg` et `public/images/presi.jpeg` montrent un homme
   aux lunettes rectangulaires, sans barbe, qui ne semble pas être la personne de `président.jpg` et de
   `président2.png` (lunettes rondes bleues, barbiche). La plaque du bureau, dans `presi.jpeg`, porte pourtant
   « Alain-Claude KOUAKOUA ». Les films suivent `président2.png`, cohérent avec la carte officielle
   `président.jpg` de la FEG. À confirmer.
3. **Protocole** : « S.E. Brice Clotaire Oligui Nguema, Président de la République, Chef de l'État, Chef du
   Gouvernement » reprend la biographie. Aucune image du Président de la République n'est montrée.
4. **Logos** (v2, détail dans `LOGOS.md`) :
   - droit d'afficher des marques tierces (Colas, Bouygues, CNSS, CNAMGS) dans un film de la FEG ;
   - « LSA » (biographie) ou « ELESA » (EcoMatin) ? Le film garde « LSA » ; « La Ruche Assurances » s'écrit
     « Laruche assurance » chez EcoMatin ;
   - non trouvés, restés en étiquettes : Mika Transports, LSA, GME, Smith Services, La Ruche Assurances, MBA,
     HCI. Les fichiers fournis par la FEG ou les sociétés pourront remplacer ces étiquettes ;
   - orange de Bouygues : #FF671D (Commons) contre ≈ #E75114 (LinkedIn) ;
   - le logo Colas vient de Wikipédia (fichier repris d'un site tiers) ; le fichier de colas.com serait préférable.
5. **Complexe sportif près du CESEC** : la biographie ne situe pas le complexe, et le CESEC n'a pas été trouvé
   sur la carte ouverte. Il est coché dans la liste, sans épingle.
6. **Jean-Baptiste Bikalou** : la plaque dit « Distribution pétrolière », version courte de « figure respectée
   de la distribution des produits pétroliers ».
7. **Calendrier de juin 2026** : il commence un lundi (vérifié). Le 27 tombe un samedi.
8. **Date d'arrivée à la tête de la FEG** : la biographie n'en donne pas, et le film n'en affiche aucune.
9. **Voix de synthèse** : faut-il le signaler en publication ?
10. **Musique sous licence CC BY 3.0** : faut-il garder le crédit à l'écran, ou seulement dans la description ?
    L'auteur demande le crédit. Kevin MacLeod est très utilisé : une plateforme peut signaler une
    correspondance, à contester avec la licence.
11. **Cartes** : les fonds de carte viennent d'OpenStreetMap (ODbL) et de Natural Earth. Le crédit est affiché
    en bas à droite des deux scènes de carte.
12. **Feux d'artifice** (Lambaréné, version libre) : retirés en v3, avec les mots « fêtes tournantes ».
13. **Son** : mesuré, pas écouté. Une écoute au casque est recommandée avant diffusion, surtout pour l'intro
    très douce de la musique, le niveau des bruitages et les deux coupes de la voix sur 1959 (C04 dans le
    court, L09 dans le long), faites dans la voix existante. Pour la v3, voir plus haut.

## Rendus

Mesures sur les fichiers (ffmpeg `ebur128`). Les rendus ne sont pas versionnés (`renders/` est ignoré).

| Fichier | Image | Taille | Son |
| --- | --- | --- | --- |
| `feg-portrait-court/renders/FEG-portrait-Kouakoua-court.mp4` | 1920 × 1080, 30 i/s, 65,1 s (1 954 images) | 20,1 Mo | −16,4 LUFS, plage 5,3 LU, crête vraie −3,3 dBFS |
| `…-court-sous-titres.mp4` | idem, sous-titres incrustés | 14,0 Mo | identique |
| `…-court-sous-titres-whatsapp.mp4` | 1920 × 1080, 1,5 Mb/s | 12,5 Mo | −16,5 LUFS, crête −3,3 dBFS |
| `feg-portrait-long/renders/FEG-portrait-Kouakoua-long.mp4` | 1920 × 1080, 30 i/s, 3 min 47 s (6 821 images) | 59,4 Mo | −16,7 LUFS, plage 5,3 LU, crête vraie −3,1 dBFS |
| `…-long-sous-titres.mp4` | idem, sous-titres incrustés | 43,0 Mo | identique |
| `…-long-sous-titres-whatsapp.mp4` | 1280 × 720, 0,53 Mb/s | 15,0 Mo | −16,8 LUFS, crête −2,4 dBFS |

- Les copies WhatsApp partent des versions sous-titrées (le son n'est pas toujours écouté). Celle du long
  est en 720p pour rester sous 16 Mo ; textes, cartes et grille y restent lisibles (vérifié à l'image).
- Les rendus finaux v2 ont été relus décodés : planches-contacts (16 images pour le court, 22 pour le long),
  une image par groupe de sous-titres dans les copies sous-titrées (22 et 83), et image par image aux instants
  corrigés (compteur du court, 16,9 → 19,4 s ; acte V du long sous-titré). Nombre d'images, cadence et
  balises de couleur BT.709 vérifiés sur chaque copie.
- Mise à jour du carton final (20 décembre 2026) : les six copies ont été refaites. Le carton final a été
  relu sur chacune (médaillon, nom, logo, crédit et sous-titre). Nombre d'images, cadence, balises BT.709 et
  son revérifiés ; sonie inchangée, tailles à 2 % près.
