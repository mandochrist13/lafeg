# bf_a16 « La même fenêtre, à l'aube » (72,25 → 79,25 s, 168 images)

Même salle, même caméra, même avancée que A14 : on reconnaît la fenêtre. L'aube est là, les étoiles s'effacent une à une, le navire est à quai sous le portique. À 72,92 s les volets passent à « PHASE 2 : 2026 / AUGMENTATION DE CAPITAL » ; à 76,55 s, à « 100,836 MILLIARDS FCFA MOBILISÉS / TAUX DE SOUSCRIPTION : 125,17 % » (complet à 77,45 s). La grappe de cent une lampes descend et entre dans la cale : c'est le raccord avec A17.

Tout est dans les fichiers de A14 (voir `bf_a14.md`) : couche « aube » de `bf_a14_salle.py`, jeux `navire16` (navire, quai, portique) et `panier16` de `bf_a14_rade.py`, `C.panier(t)` pour la descente, `AMB["a16"]` et `CIELS["a16"]` pour l'ambiance.

## Pour A17
Travée ouverte : `bf_a14_ranger.TRAVEE = 2` (0 = la plus en avant), centre x = 27,0 m dans le repère du navire. Conteneur de la travée voisine : `voisine=(3, 0)`. Donc `navire("pont", ouverte=2, voisine=(3, 0))`. Les cent une lampes : `lib/bf_a14/panier_lampes.npy`.

## Essai
`plans/bf_a14_couches.sh navire16 1,2,3 960x402 10`, `plans/bf_a14_couches.sh panier16 4,5,6 960x402 10`, puis `venv/bin/python plans/bf_a14_fini.py a16 72.8,75,78.6 960x402 out/essai`.

## Rendu final
1. `plans/bf_a14_final.sh salle navire16 panier16`
2. `venv/bin/python plans/bf_a14_film.py a16 1-168 final/bf_a16_v --jobs 2`
