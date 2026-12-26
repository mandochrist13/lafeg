# bf_a19 « Le logo » (86,00 → 94,00 s, 192 images)

Finition pure (numpy, cv2, Pillow), en 1920 x 1080. Il faut d'abord les photos de A18 :
1. `venv/bin/python plans/bf_a18_film.py photos 85-114 final/bf_a18 --jobs 2` (écrit `lib/bf_a18/photos/`)
2. `venv/bin/python plans/bf_a19.py 1-192 final/bf_a19_v` (écrit `fini_%04d.png`)

- **Version sans les trois lignes du règlement** : `venv/bin/python plans/bf_a19.py 1-192 final/bf_a19_v_sans --sans-mentions` (le logo et ses deux lignes redescendent alors au milieu de la page).
- `page(t, mentions=True)` : la page seule, indépendante du reste.
- Logo : le fichier officiel, réduit à 60 %, jamais redessiné ni retouché ; à partir de l'image 23, l'image EST le fichier posé sur la couleur de son propre fond.
- Fond de la page : (253, 254, 255), la valeur lue dans le fichier du logo.
- Réglages en tête du fichier : place du logo (`ECH`, `X_LOGO`, `Y_LOGO`), textes, instants, départ et arrivée des pavés (`T_PART`, `T_POSE`).
- Les bandes noires s'ouvrent en blanc de 85,98 à 86,30 s : la fin de A18 (image 90) porte déjà le voile (`bf_a19.voile`).

## Coût et contrôles
- Une demi-seconde de calcul par image pendant le passage, presque rien ensuite (page fixe) : les 192 images en moins d'une minute, même machine chargée.
- `venv/bin/python plans/a18_vues/controle19.py` : écart nul avec le fichier officiel dans le logo, fond exact partout, aucune couture pendant le passage.
