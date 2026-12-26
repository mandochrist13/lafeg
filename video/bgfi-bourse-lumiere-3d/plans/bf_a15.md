# bf_a15 « Vingt-quatre hublots » (69,50 → 72,25 s, 66 images)

La caméra glisse le long de la coque, au premier rose du matin. Vingt-quatre hublots s'allument un à un dans l'ordre de lecture, de 69,86 à 71,07 s : derrière chacun, une lampe et un tissu différent. « Souscripteurs de 24 pays » est peint au-dessus. L'éclat fort de 70,8 s balaie le flanc. À la fin, les deux rangs de hublots sont là où seront les deux rangs de volets de A16.

| Fichier | Rôle |
|---|---|
| `bf_a15_commun.py` | caméra, `ALLUME` (horaires des hublots), `passage` (éclat), `CIEL` |
| `bf_a15.py` | scène Blender : coque percée, cercles, verres, cabines ; image = 1 + clé × 3 + couche (ciel, lampes, étoile) |
| `bf_tissus.py` | dessine les vingt-quatre tissus inventés dans `lib/bf/tissus.png` |
| `bf_a15_fini.py` | recalage, allumage un à un, éclat, lueur autour des hublots, rose du matin qui gagne la tôle (`_rose` ; à peine : la coque doit rester bleue, comme dans A14 et A16. Plus fort, elle devenait prune), bande sauge gardée verte (`bandeau`), soudures affinées (`soudures`), ligne d'eau qui clapote ; réglages `EXPO`, `K_LAMPE5`, `K_LUEUR5`, `K_ETOILE5` (éclat), `K_SOUDURE`, `W5` (reflets), `NUIT5` (cabines éteintes), `FORCE5`, `CLAPOT5`, `ECUME5` (eau). `_hum(t)` = force du ciel : un peu plus au début, pour ne pas tomber dans le noir après A14 |

## Essai
`plans/bf_a14_couches.sh a15 4,5,6 960x402 10`, puis `venv/bin/python plans/bf_a15_fini.py 70.4,71.3 960x402 out/essai`.

## Rendu final
1. `plans/bf_a14_final.sh a15` (10 images, 12 % plus larges que le cadre).
2. `venv/bin/python plans/bf_a14_film.py a15 1-66 final/bf_a15_v --jobs 2`
