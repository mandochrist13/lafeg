# bf_a15 « Vingt-quatre hublots » (69,50 → 72,25 s, 66 images)

La caméra glisse le long de la coque, au premier rose du matin. Vingt-quatre hublots s'allument un à un dans l'ordre de lecture, de 69,86 à 71,07 s : derrière chacun, une lampe et un tissu différent. « 24 pays » est peint au-dessus. L'éclat fort de 70,8 s balaie le flanc. À la fin, les deux rangs de hublots sont là où seront les deux rangs de volets de A16.

| Fichier | Rôle |
|---|---|
| `bf_a15_commun.py` | caméra, `ALLUME` (horaires des hublots), `passage` (éclat), `CIEL` |
| `bf_a15.py` | scène Blender : coque percée, cercles, verres, cabines ; image = 1 + clé × 3 + couche (ciel, lampes, étoile) |
| `bf_tissus.py` | dessine les vingt-quatre tissus inventés dans `lib/bf/tissus.png` |
| `bf_a15_fini.py` | recalage, allumage un à un, éclat, eau au pied de la coque ; réglages `EXPO`, `K_LAMPE5`, `K_ETOILE5`, `W5`, `FORCE5` |

## Essai
`plans/bf_a14_couches.sh a15 4,5,6 960x402 10`, puis `venv/bin/python plans/bf_a15_fini.py 70.4,71.3 960x402 out/essai`.

## Rendu final
1. `plans/bf_a14_final.sh a15` (10 images, 9 % plus larges que le cadre).
2. `venv/bin/python plans/bf_a14_film.py a15 1-66 final/bf_a15_v --jobs 2`
