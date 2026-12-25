# Film 3D complet : note de reprise

Écrite le 25/12/2026 à 10 h 40 UTC, avant une pause due à la limite d'utilisation. À lire en entier à la reprise (15 h à Libreville, 14 h UTC). Demande en cours, mot pour mot : « Ok, l'extrait me plaît. Maintenant, fais le film complet. Ta carte blanche. », puis « je veux que tu continues tout seul à 15h après la limte ».

## 1. Où sont les choses
- Atelier (hors dépôt, peut disparaître avec la machine) : `/tmp/claude-0/s/484716051818/scratchpad/b3d` (noté `$B`). Dépôt : `/home/user/lafeg/video/feg-portrait-3d`, branche `claude/bold-tesla-4ih0ae`.
- `$B/fiches/<plan>.md` (copie dans `fiches/`) : ce que doit être chaque plan ; la mise à jour la plus haute dans le fichier l'emporte.
- `$B/plans/<plan>.py`, `<plan>_fini.py`, `<plan>.md` (copie dans `plans/`) : scène, finition, mode d'emploi avec commandes du rendu final.
- `$B/son2/` : montage.json, voix, musique, mixage, sous-titres. `$B/flux/` : construire.js, reprendre.js, revue_film.js.
- `$B/fini/<plan>/fini_%04d.png` : images finies (1920 x 1080, bandes comprises). p1 à p5 sont définitives.

## 2. Le film : 1884 images, 78,5 s, 24 i/s
p1 0 s · n1 5,000 · p2 9,000 · p3 12,750 · n2 18,250 · n3 22,958 · n4 28,708 · n5 31,917 · n6 37,000 · n7 43,375 · n8 49,750 · p4 54,208 · n9a 58,708 · n9b ou n9c 63,167 · n10b 66,375 · p5 72,750 · fin 78,500.
Pour passer de n9b à n9c : remplacer `n9b` par `n9c` dans `son2/montage.json` (les scripts du son le comprennent). n10 est abandonné, n10b est la fin choisie.

## 3. État des plans (à compléter au fil de l'eau, voir aussi la section « Journal »)
| plan | état au moment d'écrire | reste à faire |
|---|---|---|
| p1 à p5 | définitifs, validés par le client | rien |
| n1 mur COLAS GABON | validé 9/10 par le jury | une seule ligne gravée (COLAS GABON), pas de lame de soleil sur le joint de la porte, essai de mouvement, rendu final |
| n2 montre 2026 → 1959 | validé 9/10 | deux pas de trotteuse vers l'avant (images 101 et 109), rayon de soleil doux ; toutes les images à calculer |
| n3 camion MIKA TRANSPORTS | nom entier et lisible, très beau | roue avant à droite moins « jouet », essai de mouvement, rendu final |
| n4 rouleau MIKA SERVICES | version de jour faite, vapeur en rubans | essai de NUIT demandé (images 13 et 46), rouleau qui passe à droite, fin toute blanche |
| n5 fleuve à Lambaréné | image 122 validée | début plus clair, bancs de sable, rendu en deux couches (25 images de paysage + 72 de cimes) |
| n6 plaques des sociétés | mouvement complet fait en laiton | passer au noir satiné à lettres blanches, logo Holding ACK entier |
| n7 mille salariés et familles | foule en forme de carte du Gabon, faite de loin | zoom de 50 à 360 mm, familles révélées par les ombres |
| n8 maquette | trois vues faites | échangeur conforme au projet, bois plus clair, arbres irréguliers |
| n9a salle, il porte la voix | faite, crâne trop lisse | vague inversée (son anneau en dernier), cheveux courts grisonnants |
| n9b document 258 | solution de secours, belle | finir simplement si n9c n'est pas bon |
| n9c grande table, 258 feuilles | en construction | première épreuve |
| n10b porte puis drapeau forêt, sable, mer | la vue du ciel marche | vol face à la côte, moins saturé, écume plus fine |

## 4. Reprendre, dans l'ordre
1. `cd $B; ls; df -h /; cat file/journal.txt; ls final fini epreuves; ps aux | grep blender`. Si `$B` existe encore, tout continue ; sinon voir la section 6.
2. Flux interrompus : lancer `flux/reprendre.js` (outil Workflow, `scriptPath`, args `{"plans": ["n3","n4"]}` etc., au plus dix agents par flux). Il reprend chaque plan là où ses fichiers en sont, puis critique, correction, second avis.
3. Dès qu'un plan est bon : commandes de son `plans/<plan>.md`, déposées dans `$B/file/NN_<plan>.sh` (la file `./file.sh` les exécute une par une ; `NICE=-3 ./rendu.sh …` pour ne pas être étouffé par les essais), puis `./controle_final.sh <plan> 1-N` et regarder `out/qualite/<plan>/planche.jpg` et les raccords.
4. Raccords à regarder image contre image : n1→p2, p3→n2, n2→n3, n3→n4, n4→n5, n8→p4, n9→n10b, n10b→p5.
5. Son : `venv/bin/python son2/mix.py --sortie son2/mix.wav --pistes out/pistes`, puis `venv/bin/python tools/audible.py out/pistes` (doit dire 0 événement faible).
6. `tools/clignotements.py` sur le film (moins de trois éclairs par seconde), `flux/revue_film.js` (revue par des regards neufs), corrections.
7. `film_livrer.sh` → `FEG-portrait-Kouakoua-3D-complet.mp4`, `-sous-titres.mp4`, `-whatsapp.mp4` (ne pas écraser les trois fichiers de l'extrait). Compléter README, REVIEW, CREDITS (`out/README-complet.md`, `out/REVIEW-complet.md`, `tools/credits_complet.py`), `livraison/paquet_complet.py` doit finir par « à corriger : rien », commit, push, envoi des vidéos.
8. Message de fin en français simple : ce qui est livré, points « À valider par la FEG » (en premier : la preuve écrite que le rachat de Colas Gabon est conclu), liste « Sources ».

## 5. Règles à ne pas oublier
- Jamais le visage du président en 3D, jamais retoucher sa photo ; de dos ou en contre-jour, oui. 1959 sans lien avec la République. Pas de logo Colas ni Bouygues. Camp de Gaulle : seulement en maquette, avec le mot PROJET, et le camp militaire reste un bloc sans détail. Aucun bâtiment officiel reconnaissable.
- Les images d'étude d'autres créateurs restent hors du film et du dépôt. L'adresse du client et les clés ne sortent jamais.
- Voix : la limite du jour du service de voix est atteinte, ne pas relancer de génération ; `voix.wav` est définitif.
- Son à citer : « Metal Scrape 1.wav » par Benboncan (CC BY 4.0). Pas de demande de fusion (pull request) sans que le client la demande.

## 6. Si la machine a été remplacée (l'atelier n'existe plus)
Le dépôt garde : les plans, fiches, outils, réglages, la voix et la musique, les bruitages utilisés, l'extrait final (24,5 s : ce sont les cinq plans p1 à p5, dans l'ordre p1, p2, p3, p4, p5). Il faut alors réinstaller Blender 5.3.1 et l'environnement Python (voir README.md), retélécharger les modèles et textures libres d'après CREDITS.md et les `plans/*_prep.py`, puis reprendre au point 4.2. Pour les cinq plans définitifs, repartir du fichier vidéo de référence de l'extrait plutôt que de tout recalculer.

## 7. Journal
- 10 h 34 UTC : planche des seize plans envoyée au client. Aucun retour encore.
- 10 h 36 UTC : reprise programmée à 15 h (Libreville), avec un filet de sécurité à 15 h 20.
