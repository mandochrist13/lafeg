# bf_a11 « Trois routes » (49,50 → 52,00 s, 60 images)

Une carte marine sur une table, la nuit : clarté moyenne 75 à 80 sur 255 (121 dans le brouillon), et c'est la lampe qui mène l'œil. Trois routes partent du même point et leurs trois arrivées se voient. Le rond de lumière chaude éclaire celle du haut (jusqu'à 50,2), passe sur celle du bas (50,9), puis remonte et s'arrête (51,32) sur celle de la route pleine, qui va vers la terre en descendant un peu : c'est le conseil qui choisit. Règle de laiton gravée CONSEIL, compas à pointes sèches.

| Fichier | Rôle |
|---|---|
| `bf_a11.py` | la scène. `P3(u, v)` : point de la carte en centimètres ; `CHEMIN` : trajet du rond de lumière, large de 3,5 degrés pour n'éclairer qu'une arrivée à la fois ; `PENTE` : inclinaison de la règle (la caméra roule d'autant : le bord est horizontal à la fin, raccord avec la poutre de A12) |
| `bf_a11_textures.py` | une fois, déjà fait (40 s) : la carte (`a11_carte.png`), le papier (`a11_papier.png`), les graduations (`a11_regle.png`). Ni ancre, ni balise, ni bateau : ne pas en remettre. `ROUTES`, `ROSE`, `PLIS_U`, `PLIS_V` sont relus par la scène |
| `bf_a11_fini.py` | le blanc de A10 qui devient le papier : la page est éblouie (`blanc(t)`, force `EBLOUI`, 16), puis la nuit revient en une demi-seconde ; halo, coins sombres, exposition (`EXPO`, .24). Pour changer l'équilibre jour et lampe, agir d'abord sur `FENETRE` (4,5), `CIEL` (.08), `HALO` (10) et `LAMPE` (66) dans la scène |

Le détail caché : mer bleue à gauche, terre sauge à droite, et à cheval sur la côte une rose des vents au dessin exact de l'étoile du logo (`K.ETOILE`). Côte inventée, aucun nom, aucun chiffre.

Raccord avec A12 : à la fin, l'arrivée de la route pleine est en (.563, .656) de l'image utile, à une dizaine de pixels de la flamme de notre fanal au début de A12. Si le cadrage de A12 change, corriger la fin de `w` et de `ci` dans `animate`.

## Rendu final
1. `./rendu.sh bf_a11 1-60 1 1600x670 14 3000` : toutes les images, elles coûtent peu (environ 40 s de processeur chacune) et le rond de lumière bouge trop entre deux images pour être recalé.
2. `venv/bin/python tools/suivi.py bf_a11 1-60` en même temps.
