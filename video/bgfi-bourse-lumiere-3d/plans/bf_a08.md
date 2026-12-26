# bf_a08 « Achat, vente » (39,50 → 42,75 s, 78 images)

Un transmetteur d'ordres de navire : lunette de laiton tourné, cadran d'émail, verre bombé, timbre et marteau. L'aiguille dorée donne l'ordre, l'aiguille noire vient se loger dedans, le timbre sonne : ACHAT, puis VENTE. Aucune main.

| Fichier | Rôle |
|---|---|
| `bf_a08.py` | la scène. Réglages par variable d'environnement (`LAMPE`, `LUNE`, `ECLAT`, `REFLET`, `PIECE`, `ROT`, `OUV`…) |
| `bf_a08_lois.py` | instants et mouvements, sans Blender : `ORDRES` (départ des aiguilles), `COUPS` (40,66 et 42,42 s : le marteau touche le timbre, à donner au son), `aiguilles(t)`, `marteau(t)`, `course(s)` (passage de l'éclat, repris par A09) |
| `bf_a08_textures.py` | une fois, déjà fait : émail et mots (`a08_email.png`), relief (`a08_relief.png`), doigts et poussière du verre (`a08_traces.png`). `venv/bin/python plans/bf_a08_textures.py` |
| `bf_a08_fini.py` | halo, coins, balance (`WB`, la même que A09), exposition (`EXPO`) |
| `bf_objets.py` | matières et formes communes à A08, A09, A11 |

## Rendu final
1. `./rendu.sh bf_a08 1-78 1 1600x670 16 3000` : toutes les images, car les aiguilles vont vite (images 12 à 32 et 64 à 78 en mouvement).
2. `venv/bin/python tools/suivi.py bf_a08 1-78` en même temps : la finition suit le calcul.

Ne pas sauter d'images. À vérifier après un changement : aucun mot barré par une aiguille (elles s'arrêtent à ± 38°, sous les pavés).

Dernière retouche, la pointe de l'aiguille (elle fonçait d'un coup sur quatorze images) : copier les images 40 à 70 de `fini/bf_a08` dans `final/bf_a08_avant`, puis `venv/bin/python plans/bf_a08_pointe.py final/bf_a08_pointe && ./ranger.sh final/bf_a08_pointe bf_a08 46-46 && ./ranger.sh final/bf_a08_pointe bf_a08 52-64`.
