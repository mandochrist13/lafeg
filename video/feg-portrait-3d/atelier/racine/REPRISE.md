# Film 3D complet : note de reprise

Mise à jour le 25/12/2026 à 18 h 50 UTC (la première version datait de 10 h 40). Demande en cours, mot pour mot : « Ok, l'extrait me plaît. Maintenant, fais le film complet. Ta carte blanche. », puis « je veux que tu continues tout seul à 15h après la limte ».

## 1. Où sont les choses
- Atelier (hors dépôt, peut disparaître avec la machine) : `/tmp/claude-0/s/484716051818/scratchpad/b3d` (noté `$B`). Dépôt : `/home/user/lafeg/video/feg-portrait-3d`, branche `claude/bold-tesla-4ih0ae`.
- `$B/fiches/<plan>.md` (copie dans `fiches/`) : ce que doit être chaque plan ; la mise à jour la plus haute dans le fichier l'emporte.
- `$B/plans/<plan>.py`, `<plan>_fini.py`, `<plan>.md` (copie dans `plans/`) : scène, finition, mode d'emploi avec commandes du rendu final.
- `$B/son2/` : montage.json, voix, musique, mixage, sous-titres. `$B/flux/` : revue_film.js.
- `$B/fini/<plan>/fini_%04d.png` : images finies (1920 x 1080, bandes comprises). 

## 2. Le film : 1884 images, 78,5 s, 24 i/s
p1 0 s · n1 5,000 · p2 9,000 · p3 12,750 · n2 18,250 · n3 22,958 · n4 28,708 · n5 31,917 · n6 37,000 · n7 43,375 · n8 49,750 · p4 54,208 · n9a 58,708 · n9c 63,167 · n10b 66,375 · p5 72,750 · fin 78,500.

## 3. État des plans au 25/12, 18 h 50 UTC
- **Finis et vérifiés** (images dans `$B/fini/<plan>/`) : p1, n1, p2, p3, n5, n6, p4, n9a, n9c, p5. Les légendes datées de n5 et n6 sont posées (`fini/n5_leg`, `fini/n6_leg`).
- **En calcul** : n2 (la montre). **En attente dans la file** (`$B/file/*.sh`, exécutés un par un par `$B/file.sh`, journal `$B/file/journal.txt`) : n3, n10b, n8, n7, n4.
- n9c remplace n9b dans le montage. Le son est terminé (`son2/mix.wav`, 79,5 s, −16 LUFS).

## 4. Reprendre, dans l'ordre
1. `cd $B; date -u; df -h /; tail file/journal.txt; ls file fini`. Si `file.sh` ne tourne plus (`pgrep -f file.sh`), le relancer : `cd $B && setsid nohup ./file.sh > out/file.log 2>&1 &` ; s'il reste un `file/en_cours` alors que rien ne tourne, le remettre d'abord dans la file (`mv file/en_cours file/00_reprise.sh`). Les images déjà calculées sont gardées.
2. Place disque : avant n3, effacer `final/n6` (images brutes d'un plan fini, 4,6 Go), puis au besoin `final/p1`, `final/p2`, `final/n9c`, `final/n9a`.
3. Après chaque plan : `./controle_final.sh <plan> 1-N`, regarder `out/qualite/<plan>/planche.jpg`, puis les points à surveiller écrits dans `plans/<plan>.md`. Quand n10b est fini : `venv/bin/python legendes.py n10b`.
4. Raccords : `venv/bin/python out/raccords.py out/raccords.jpg`.
5. `./film_livrer.sh out/livraison-complet` (trois vidéos), `venv/bin/python tools/revue_film.py <film> <dossier>`, `tools/clignotements.py <film>`, puis `flux/revue_film.js` (outil Workflow, args `{film, st, mesures}`) et corrections.
6. Documents : `python3 out/tableau.py` donne le tableau des plans à mettre à la place de `@@TABLEAU@@` dans `out/README-complet.md` ; compléter les « @@ » de `out/REVIEW-complet.md` ; `tools/credits_complet.py` ; `planche_film.py`.
7. `venv/bin/python livraison/paquet_complet.py` doit finir par « à corriger : rien » ; retirer `atelier/` du dépôt ; commit, push ; envoyer les trois vidéos et la planche ; message de fin d'après `out/message_final.md` (points « À valider », sources).
8. Supprimer la tâche programmée `trig_01VuojKR3CMyk25dJv6WdX8U` une fois le film livré.

## 5. Règles à ne pas oublier
- Jamais le visage du président en 3D, jamais retoucher sa photo ; de dos ou en contre-jour, oui. 1959 sans lien avec la République. Pas de logo Colas ni Bouygues. Camp de Gaulle : seulement en maquette, et le camp militaire reste un bloc sans détail. Aucun bâtiment officiel reconnaissable.
- Les images d'étude d'autres créateurs restent hors du film et du dépôt. L'adresse du client et les clés ne sortent jamais.
- Voix : la limite du jour du service de voix est atteinte, ne pas relancer de génération ; `voix.wav` est définitif.
- Son à citer : « Metal Scrape 1.wav » par Benboncan (CC BY 4.0). Pas de demande de fusion (pull request) sans que le client la demande.

## 6. Si la machine a été remplacée (l'atelier n'existe plus)
Le dépôt garde : les plans, fiches, outils, réglages, la voix et la musique, les bruitages utilisés, l'extrait final (24,5 s : ce sont les cinq plans p1 à p5, dans l'ordre p1, p2, p3, p4, p5). Il faut alors réinstaller Blender 5.3.1 et l'environnement Python (voir README.md), retélécharger les modèles et textures libres d'après CREDITS.md et les `plans/*_prep.py`, puis reprendre au point 4.2. Pour les cinq plans définitifs, repartir du fichier vidéo de référence de l'extrait plutôt que de tout recalculer.

## 7. Journal
Voir `atelier/file/journal.txt` (rendus) et l'historique git.
