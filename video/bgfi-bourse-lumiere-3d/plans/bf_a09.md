# bf_a09 « Le jeton » (42,75 → 45,00 s, 54 images)

Un vestiaire de petits casiers vitrés en okoumé. Dans chacun, un jeton de laiton noué d'un tissu différent ; au centre le nôtre, au nœud bleu et blanc du fanal, gravé TITRE. Linteau creusé et doré : CONSERVATION. Notre porte se ferme (43,99), son loquet tombe (44,15), et dans la vitre une lueur ronde grandit : la lentille de A10.

| Fichier | Rôle |
|---|---|
| `bf_a09.py` | la scène. `TISSUS` et `FACON` : quel tissu et quel nœud dans chaque casier ; `ENTR` : portes entrouvertes ; `porte(t)`, `loquet(t)` : les deux gestes (43,99 et 44,15 s, à donner au son) |
| `bf_a09_textures.py` | une fois, déjà fait : 26 tissus dessinés pour le film (`lib/bf/a09_tissus/`) et la lueur ronde (`a09_lueur.png`). `venv/bin/python plans/bf_a09_textures.py` |
| `bf_a09_noeuds.py` | une fois, déjà fait (1 min) : huit façons de nouer, simulées (`lib/bf/a09_noeuds/`). La façon 0 est la nôtre |
| `bf_a09_fini.py` | halo, coins, balance (`WB`), exposition (`EXPO`) |
| `bf_fanal.py` | le coton bleu et blanc (`coton()`), d'un autre constructeur : si son motif change, le nôtre suit |

## Rendu final
1. `./rendu.sh bf_a09 1-54 1 1600x670 16 3000`
2. `venv/bin/python tools/suivi.py bf_a09 1-54` en même temps.

Toutes les images : la porte tourne et les reflets sautent d'une vitre à l'autre, on ne peut pas les recaler.
