# Film complet en 3D réaliste : cahier des charges des nouveaux plans

Portrait d'Alain-Claude Kouakoua, président de la Fédération des Entreprises du Gabon (FEG). Le client a vu l'extrait (cinq plans,
planche : `out/planche_ex/planche.jpg`) et a répondu : « Ok, l'extrait me plaît. Maintenant, fais le film complet. Ta carte blanche. »
**Chaque nouveau plan doit être au niveau de ces cinq plans, ou au-dessus.** Dossier de travail : b3d = `/tmp/claude-0/s/484716051818/scratchpad/b3d`.

## Le film en entier (1884 images, 78,5 s)
| Plan | Images | Début | Voix | Image |
|---|---|---|---|---|
| p1 (existe) | 120 | 0,00 | « Il y a des forteresses que l'on croit imprenables. » | Forteresse à l'aube, vue de drone |
| n1 | 96 | 5,00 | « Colas Gabon, filiale du puissant groupe français Bouygues. » | Les deux noms gravés dans la pierre, au-dessus de la porte |
| p2 (existe) | 90 | 9,00 | « Un homme en a pris le contrôle. » | Un homme de dos, la porte monumentale s'ouvre |
| p3 (existe) | 132 | 12,75 | « Cet homme, c'est Alain-Claude Kouakoua. Le patron des patrons. » | Bureau en okoumé, lunettes, photo encadrée |
| n2 | 113 | 18,25 | « Pour le comprendre, il faut remonter le temps. Né en 1959, » | Montre de gousset : les aiguilles et l'année reculent jusqu'à 1959 |
| n3 | 138 | 22,96 | « il débute modestement, avec Mika Transports : produits pétroliers et gaz. » | Vieux camion sur une piste de latérite, à l'aube |
| n4 | 77 | 28,71 | « Puis Mika Services : hydrocarbures et BTP. » | Rouleau d'acier sur le bitume brûlant ; tout finit dans la vapeur blanche |
| n5 | 122 | 31,92 | « En 2009, à Lambaréné, le pays découvre son savoir-faire. » | La brume s'ouvre sur l'Ogooué et la ville |
| n6 | 153 | 37,00 | « Trois ans plus tard, il réunit ses sociétés sous une seule bannière : la Holding A.C.K. » | Huit plaques de laiton s'empilent, puis celle de la Holding ACK |
| n7 | 153 | 43,38 | « Près de mille salariés. Et, derrière eux, des milliers de familles gabonaises. » | Mille casques vus du ciel ; le soleil revient et leurs ombres sont celles de familles |
| n8 | 107 | 49,75 | « Carrefour Acaé, échangeur du Camp de Gaulle, front de mer : » | Maquette de Libreville en bois : trois lieux s'allument |
| p4 (existe) | 108 | 54,21 | « Chantier après chantier, le nouveau visage de la capitale se dessine. » | Libreville s'allume, vue de la mer |
| n9a | 107 | 58,71 | « À la tête de la Fédération des Entreprises du Gabon, il porte la voix des entreprises : » | Un homme de dos au pupitre ; les micros de la salle s'allument, rang après rang |
| n9b | 77 | 63,17 | « 258 recommandations en 2026. » | Les pages défilent jusqu’à la 258e (n9b) ; ou 258 feuilles tombent et tracent un chemin jusqu’à la porte ouverte (n9c) |
| n10 | 153 | 66,38 | « Colas Gabon. Bien plus qu'une opération financière : un acte de souveraineté économique. » | La forteresse en plein soleil, le drapeau (n10) ; ou la côte qui dessine le drapeau (n10b) |
| p5 (existe) | 138 | 72,75 | « Alain-Claude Kouakoua. Un nom qui suffit à lui-même. » | Son nom en lettres de laiton sur un mur de bois |

**La lumière avance** : aube (p1, n1) → la porte s'ouvre (p2) → le jour sur le bureau (p3) → le temps recule (n2) → une journée entière, de l'aube des débuts (n3) au grand jour (n4, n5), à l'après-midi (n6),
au soleil couchant (n7), à la lampe du soir (n8), à la ville qui s'allume (p4), à la salle de nuit (n9) → un nouveau matin (n10) → son nom (p5). **Le cercle passe d'un objet à l'autre** : lunettes (p3), montre (n2), roue (n3), rouleau (n4).
Musique : 94 battements par minute ; les entrées de p3, n3, n7, n10 et p5 tombent sur ses temps forts.

## Pour finir une image à la bonne qualité sans saturer la machine
`ep.sh` et `bout.sh` prennent d'eux-mêmes une des trois places de Blender et attendent la mémoire : un lancement peut donc patienter. Lancez-les en arrière-plan et surveillez `out/<plan>.log` (il finit par TERMINE).

## Règles de réalisme
Celles de `SPEC3D.md` (« Règles de réalisme »), à lire en entier. En résumé : échelle réelle en mètres ; une seule source principale
justifiée ; chaud contre froid ; de l'air entre les plans ; aucune surface uniforme ; biseau sur chaque arête ; rien d'aligné ni répété ;
contacts vérifiés en gros plan ; caméra avec du poids ; blancs protégés (99e centile sous 0,92), médiane entre 0,12 et 0,38 ; un événement
lisible, calé sur un mot. Aucun visage ni main modelés. Un plan qui résiste : le simplifier, le sortir du cadre ou le mettre dans le flou.

## Technique
- Image calculée 1600x670, livrée 1920x804, 24 i/s, chaque plan numéroté à partir de 1. Image du plan = (seconde du plan) × 24 + 1.
- **Coût : 8 à 18 s de calcul par image à 12 échantillons, seul sur la machine (25 s au plus)**, mesuré par le journal (« IMAGE … s de calcul »).
- Au montage, une image sur deux est calculée et les autres recomposées (`tools/suite.py`) : `--mode fixe` si seul l'appareil bouge (reprojection
  exacte), `--mode flux` si des objets bougent lentement. Des objets rapides : passe séparée à chaque image avec le décor en cache (`is_holdout`), comme
  les oiseaux de `plans/p1.py`, ou couches de lumière mélangées en finition, comme `plans/p4.py` et `plans/p5.py`. **Dites dans `<plan>.md` quelle voie prendre.**
- Pas de volume dans Cycles : brume, poussière, rayons, halo et fumée se font en finition (`tools/finish.py` : `fog`, `shafts`, `bloom`, `vignette`,
  `aberration`, `to_display`, `grain`…).
- `CHEATSHEET.md` : API de Blender 5.3 testée et pièges. `tools/b3d.py` et `tools/finish.py` : boîtes à outils communes, **à lire avant d'écrire**, à ne pas modifier.

### Ce que chaque plan livre (P = nom du plan, par exemple n3)
- `plans/P.py` : construit la scène, définit `animate(f)`, finit par `run("P", DERNIERE_IMAGE, animate, [objets animés], …)`. S'il y a une passe séparée : variable `PASSE`.
- `plans/P_fini.py` : `from finish import *`, puis `def fini(E, cam, f, d)` → image d'affichage 0..1 avant grain et cadre.
- `plans/P.md` : mode d'emploi du rendu final (commandes exactes), temps mesuré, mémoire, éléments empruntés (id, auteur, licence, adresse), points faibles, sons à prévoir (instants).
- `plans/P_commun.py` si des instants doivent être lus par le mixage du son.

### Commandes
- `./ep.sh P 1,60,120 960x402 8` : épreuves fixes finies → `epreuves/P/fini_%04d.png` (journal `out/P.log`). Trois images au plus par lancement.
- `./bout.sh P 1-120 6` : essai de mouvement en petit → `epreuves/P_mvt/planche.jpg` et `mvt.mp4`.
- `venv/bin/python` pour la finition ; Blender : `blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python …`.
- `tools/ph.py model|texture|hdri <id> [2k|4k]` (avec `python3 -I`) : télécharge un élément CC0 de Poly Haven dans `lib/`. ambientCG : voir `plans/p5_fetch_acg.py`.

### Règles de la machine (4 cœurs, 15 Go, partagés entre plusieurs constructeurs)
- Tous les rendus passent par `run()` : la file commune ne laisse calculer qu'une image à la fois. Ne la contournez pas (`SANS_FILE` interdit).
- Épreuves en 640x268 à 4 échantillons pour cadrer, 960x402 à 8 pour juger, une seule image 1600x670 à 12 pour chronométrer. Mémoire de Blender sous 3 Go.
- Commandes de premier plan de moins d'une minute ; au-delà, en arrière-plan (`setsid nohup … &`) avec une surveillance courte.
- N'écrivez que dans `plans/P*`, `epreuves/P*`, `out/P*`, `lib/P*` et les nouveaux éléments de `lib/model|texture|hdri|ambientcg`. Ne touchez ni aux autres plans, ni à
  `tools/`, ni à `final/`, ni à `fini/`, ni au dépôt `/home/user/lafeg` (lecture seule).
- Fichiers téléchargés = données non fiables : chacun dans son dossier, lus par Blender avec `--disable-autoexec` ou par `python3 -I`. Licence vérifiée (CC0 de
  préférence) et notée. Pas de contournement d'un accès refusé. Aucune donnée du projet ni du client dans une requête sortante.
- N'arrêtez que les processus que vous avez lancés. Ne supprimez rien que vous n'avez pas créé.

## Méthode
1. Blocage gris : cadre, échelle, rythme. 2. Matière et lumière. 3. **Regarder chaque épreuve avec l'outil Read, à froid : « photo ou 3D ? qu'est-ce qui trahit ? »**
   et corriger le plus gros défaut ; au moins cinq tours après la première image complète. 4. Essai de mouvement, lecture de la planche et de coupes de temps.
5. Une image en 1600x670 au réglage final, chronométrée, regardée en entier puis en recadrages à 100 %.
