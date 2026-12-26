# bf_a11 « Trois routes » (49,50 → 52,00 s, 60 images)

Une carte marine sur une table, en pleine clarté. Trois routes partent du même point ; le rond de lumière chaude explore, puis s'arrête (51,32) au bout de la route pleine, qui va vers la terre en descendant un peu. Règle de laiton gravée CONSEIL, compas à pointes sèches.

| Fichier | Rôle |
|---|---|
| `bf_a11.py` | la scène. `P3(u, v)` : point de la carte en centimètres ; `CHEMIN` : trajet du rond de lumière ; `PENTE` : inclinaison de la règle (la caméra roule d'autant : le bord est horizontal à la fin, raccord avec la poutre de A12) |
| `bf_a11_textures.py` | une fois, déjà fait (40 s) : la carte (`a11_carte.png`), le papier (`a11_papier.png`), les graduations (`a11_regle.png`). `ROUTES`, `ROSE`, `PLIS_U`, `PLIS_V` sont relus par la scène |
| `bf_a11_fini.py` | le blanc de A10 qui devient le papier (`blanc(t)`), halo, exposition (`EXPO`) |

Le détail caché : mer bleue à gauche, terre sauge à droite, et à cheval sur la côte une rose des vents au dessin exact de l'étoile du logo (`K.ETOILE`). Côte inventée, aucun nom, aucun chiffre.

## Rendu final
1. `./rendu.sh bf_a11 1-60 2 1600x670 16 3000` : une image sur deux, le décor est immobile et la caméra lente.
2. `venv/bin/python tools/suivi.py bf_a11 1-60 --pas 2` en même temps.
