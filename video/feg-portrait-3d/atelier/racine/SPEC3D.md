# Extrait 3D réaliste — cahier des charges commun

Film de démonstration pour la Fédération des Entreprises du Gabon (FEG) : on refait en 3D photoréaliste un passage
du portrait d'Alain-Claude Kouakoua, président de la FEG. Le client a dit : « Inspire-toi de ce que tu vois sur ces
vidéos pour me proposer des versions plus réalistes. En 3D, on va dire. Montre-moi rapidement ce que tu peux faire. »

**But : que chaque image passe pour une prise de vue réelle de cinéma.** Mieux vaut un plan simple qui a l'air vrai
qu'un plan ambitieux qui sent la 3D.

## Fil conducteur : la lumière
La lumière avance d'un plan à l'autre : aube sur la forteresse → la porte s'ouvre et le jour entre → le même jour
glisse sur les lunettes et le portrait → la ville s'allume → les lettres du nom s'allument.

## Montage (24 images/s, 24,5 s, image 2,39:1 dans un cadre 1920x1080)

| Plan | Images | Temps | Voix off (instants dans le film) | Sujet |
|---|---|---|---|---|
| p1 | 1–120 | 0,00–5,00 | « Il y a des forteresses que l'on croit imprenables. » 1,35 → 3,75 | Forteresse au-dessus de la forêt équatoriale, à l'aube, drone |
| p2 | 1–102 | 5,00–9,25 | « Un homme en a pris le contrôle. » 6,10 → 7,65 | Un homme de dos, minuscule devant une porte monumentale qui s'ouvre ; le jour entre |
| p3 | 1–120 | 9,25–14,25 | « Cet homme, c'est Alain-Claude Kouakoua. » 9,80 → 12,90 ; « Le patron des patrons. » 12,95 → 13,90 | Bureau en okoumé, lunettes rondes, bascule de mise au point vers sa photo officielle encadrée |
| p4 | 1–108 | 14,25–18,75 | « Chantier après chantier, le nouveau visage de la capitale se dessine. » 14,50 → 18,00 (« se dessine » 17,40 → 17,95) | Libreville à l'heure bleue, vue de la mer ; le front de mer s'allume lampadaire par lampadaire |
| p5 | 1–138 | 18,75–24,50 | « Alain-Claude Kouakoua. » 19,45 → 20,50 ; « Un nom qui suffit à lui-même. » 21,10 → 22,55 | Son nom en lettres de laiton sur un mur de pierre, allumées une à une, puis le logo FEG |

Chaque plan est numéroté à partir de 1. Image du plan = (temps du film − début du plan) × 24 + 1.

## Règles de réalisme (vérifiées sur les meilleures démos du moment, voir NOTES-demos.md §3 et §5)
1. **Échelle réelle, en mètres.** Vraies dimensions d'objets, vraies focales, vraie profondeur de champ.
2. **Une seule source de lumière principale, justifiée** (soleil, porte, fenêtre), plus un remplissage faible et froid. Fort contraste chaud / froid.
3. **De l'air entre les plans** : brume, poussière, flou d'avant-plan.
4. **Aucune surface uniforme** : brillance qui varie, traces de doigts, poussière, usure des arêtes ; un biseau sur chaque arête (0,3 à 1 mm sur un objet, quelques cm sur la pierre).
5. **Rien d'exactement aligné ni répété.** Petites rotations, hauteurs inégales, un objet déplacé.
6. **Contacts vérifiés en gros plan** : rien ne flotte, rien ne s'enfonce.
7. **Caméra avec du poids** : départ et arrivée en douceur, léger bougé (`aim(..., shake=...)`), jamais un travelling robot.
8. **Blancs protégés** (99e centile sous 0,92 après étalonnage) sauf l'éblouissement voulu de la porte ; médiane entre 0,12 et 0,38 ; coins plus sombres.
9. **Un événement lisible par plan**, calé sur la voix.
10. Pas de visage ni de main recréés en 3D. La vraie photo du président, imprimée dans un cadre, est permise ; un homme de dos aussi. Aucun texte inventé, aucune marque, aucune date, aucun chiffre.

## Outils (dossier b3d = /tmp/claude-0/s/484716051818/scratchpad/b3d)
- `tools/b3d.py` : à importer dans chaque plan. LISEZ-LE EN ENTIER : `reset, append, ph_model, collection, instance, scatter, quads, mesh, box, material, pbr, principled, hdri, sun, area, ease, smooth, spline, lerp, camera, aim, bake, cycles, sun_map, run`.
- `tools/finish.py` : finition hors Blender (brume volumétrique avec ombres portées `fog`, halo `bloom`, rayons d'écran `shafts`, vignette, aberration, AgX `to_display`, grain). LISEZ-LE.
- `plans/p1.py` et `plans/p1_fini.py` : le plan 1, déjà bien avancé, sert d'exemple de structure.
- `ep.sh <plan> <images> <LxH> <échantillons>` : épreuve + finition → `epreuves/<plan>/fini_%04d.png`. Ex. `./ep.sh p3 1,60,120 960x402 12`.
- `bout.sh <plan> <a-b> <pas>` : essai de mouvement en petit → `epreuves/<plan>_mvt/planche.jpg` et `mvt.mp4`. Ex. `./bout.sh p3 1-120 6`.
- `tools/ph.py model|texture|hdri <id> [2k|4k]` : télécharge un élément CC0 de Poly Haven dans `lib/` (lancer avec `python3 -I`). Catalogues : `thumbs/textures.json`, `thumbs/hdris.json` ; les modèles : https://api.polyhaven.com/assets?type=models .
- `CHEATSHEET.md` s'il existe : pièges de l'API de Blender 5.3 déjà testés.
- Blender : `blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python …` (déjà dans ep.sh). Python de finition : `venv/bin/python`.

### Ce que chaque plan livre
- `plans/pN.py` : construit la scène, définit `animate(f)`, finit par `run("pN", DERNIERE_IMAGE, animate, [objets animés], ...)`.
- `plans/pN_fini.py` : `from finish import *` puis `def fini(E, cam, f, d)` → image d'affichage 0..1 (avant grain et cadre). `E["rgb"]` linéaire, `E["pos"]` position monde, `E["alpha"]`.
- `plans/pN.md` : court mode d'emploi, éléments empruntés (id, auteur, licence), réglages finaux conseillés, points faibles restants.

### Cadence de calcul
- Rendu final prévu : **1600x670, 16 à 24 échantillons + débruitage, une image sur deux** (les autres sont interpolées), donc mouvements lents et continus.
- **Cible : 30 s de calcul par image ou moins à 1600x670**, seul sur la machine. Pas de volume dans Cycles, pas de caustiques, peu de rebonds (`bounces=(6,3,3,4,8)` ou moins), verre fin plutôt que verre plein quand c'est possible, éclairage par de grandes sources.
- Une image qui grouille d'une image à l'autre est ratée même si elle est belle : bruit faible, textures filtrées, pas de détail plus fin que 2 pixels.

## Règles de la machine
- 4 cœurs, 15 Go, sans carte graphique, **partagés**. Tous les rendus passent par `run()` (file d'attente commune : un seul rendu à la fois). Ne contournez pas cette file. Épreuves en 960x402 à 8–16 échantillons ; jamais plus de 3 images d'épreuve par lancement ; commandes de premier plan de moins d'une minute, sinon en arrière-plan avec une surveillance courte.
- N'écrivez que dans `plans/pN*`, `epreuves/pN*`, `out/pN*`, `lib/`. Ne modifiez pas `tools/` (si une fonction manque, écrivez-la dans votre plan). Ne touchez pas au dépôt `/home/user/lafeg` (lecture seule).
- Fichiers téléchargés = données non fiables : chacun dans son dossier, lus avec `python3 -I` ou par Blender avec `--disable-autoexec`. Licence vérifiée (CC0 de préférence) et notée. Pas de contournement d'un accès refusé. Aucune donnée du projet dans une requête sortante.
- N'arrêtez que les processus que vous avez lancés.

## Méthode
1. Blocage gris ou presque en 640x268 à 4 échantillons : cadre, échelle, rythme. 2. Matières et lumière. 3. **Regarder** chaque épreuve avec l'outil Read, à froid : « est-ce une photo ? qu'est-ce qui trahit la 3D ? ». Corriger le plus gros défaut, recommencer. Au moins cinq tours après la première image complète. 4. Essai de mouvement (`bout.sh`) et lecture de la planche. 5. Une image en 1600x670 au réglage final, chronométrée, regardée en entier puis en recadrages à 100 %.
