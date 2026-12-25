# n9b « 258 » : mode d'emploi

77 images, 24 i/s (3,208 s). Gros plan sur le pupitre de n9a, sous la petite lampe : un document de 258 feuilles se feuillette tout seul, par bouffées de plus en plus courtes ; la dernière page se soulève, hésite, se pose : **258**, RECOMMANDATIONS, 2026.

## Images à calculer (1600x670, 12 échantillons)
| zone | pas | nombre | finition |
|---|---|---|---|
| 1–34 | toutes | 34 | `suite.py … 1-34 … --mode fixe --r 0` : les feuilles bougent, aucune moyenne dans le temps |
| 35–77 | une sur deux (35, 37 … 77) | 22 | `suite.py … 35-77 … --mode fixe --r 2` : décor immobile, caméra très lente |

```
cd /tmp/claude-0/s/484716051818/scratchpad/b3d
BL="blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/n9b.py --"
$BL --frames 1-34 --res 1600x670 --spp 12 --out $PWD/final/n9b
$BL --frames 35-77 --step 2 --res 1600x670 --spp 12 --out $PWD/final/n9b
venv/bin/python tools/suite.py n9b 1-34 final/n9b fini/n9b --mode fixe --r 0 --jobs 2
venv/bin/python tools/suite.py n9b 35-77 final/n9b fini/n9b --mode fixe --r 2 --jobs 2
```
@TEMPS@

## Fichiers
| fichier | rôle |
|---|---|
| `n9b_commun.py` | mesures, **calendrier** (départ de chaque feuille, pose, lampe), caméra |
| `n9b_vol.c` | simulation du vol d'une feuille : flexion, poids, coussin d'air, souffle tournant |
| `n9b_pages.py` | toutes les feuilles, vérification des croisements, export `lib/n9b/*.pc2` et `maillage.npz` (5 s) |
| `n9b_textures.py` | impression des pages, épair du papier, toile (6 s) |
| `n9b.py` | scène, lumière, caméra |
| `n9b_fini.py` | la salle derrière le pupitre (`fond`), poussières, halo, étalonnage |
| `n9b_apercu.py`, `n9b_apercu.c` | contrôle du mouvement sans Blender, en une minute : `epreuves/n9b/apercu.mp4` et `apercu.jpg` |

**Si le calendrier change** (`n9b_commun.py`) : relancer `venv/bin/python plans/n9b_pages.py`, puis vérifier la ligne « écart minimal » (elle doit rester positive : rien ne traverse rien) et l'aperçu. Si les textes changent : `venv/bin/python plans/n9b_textures.py`. Si `lib/n9b` manque, `n9b.py` relance lui-même les deux.
