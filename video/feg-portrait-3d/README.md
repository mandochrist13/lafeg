# Portrait d'Alain-Claude Kouakoua : extrait en 3D réaliste

24,5 s, 1920 × 1080, 24 images/s. Cinq plans calculés dans Blender 5.3 (moteur Cycles, sur processeur, sans carte
graphique), finis et étalonnés en Python, avec la voix off des portraits déjà validés.

- [`SPEC.md`](SPEC.md) : le traitement, le découpage, les règles de réalisme.
- [`REVIEW.md`](REVIEW.md) : la revue et les mesures du fichier livré.
- [`CREDITS.md`](CREDITS.md) : les sources et les licences.
- [`fiche/fiche-brief-video-3d.docx`](fiche/fiche-brief-video-3d.docx) : la fiche à remplir pour la prochaine demande.

## Fichiers

| Fichier | Rôle |
|---|---|
| `plans/pN.py` | La scène du plan N : décor, matières, lumière, caméra, animation |
| `plans/pN_commun.py` | Ce que la scène, la finition et le son partagent : caméra, rythme des événements |
| `plans/pN_fini.py` | La finition du plan N : ciel, brume, halo, étalonnage |
| `plans/pN.md` | Mode d'emploi du plan, réglages, points faibles connus |
| `tools/b3d.py` | Boîte à outils Blender (matières, dispersion, caméra, rendu, reprise) |
| `tools/finish.py` | Finition « cinéma » : brume volumétrique, halo, vignette, AgX, grain, cadre |
| `tools/reproj.py`, `tools/suite.py` | Débruitage dans le temps et images intermédiaires exactes |
| `tools/ph.py`, `elements.json` | Téléchargement des éléments libres de Poly Haven |
| `son/` | Voix, bruitages, musique, mixage, sous-titres |
| `personnage/` | L'homme en costume vu de dos (création originale) |
| `fiche/` | La fiche de brief et la planche comparative dessin / 3D |

## Reconstruire le film

Il faut Linux, Python 3.13, ffmpeg, 16 Go de mémoire et environ 10 Go de disque. Depuis ce dossier :

```bash
./installer.sh
```

Une épreuve rapide (images 1 et 120 du plan 1, petite taille) :

```bash
./ep.sh p1 1,120 960x402 8
```

Le calcul final d'un plan, puis sa finition :

```bash
./rendu.sh p1 1-120 4 1600x670 12
```

```bash
venv/bin/python tools/suite.py p1 1-120 final/p1 fini/p1 --mode fixe --jobs 3
```

Le son, puis l'assemblage :

```bash
venv/bin/python son/mix.py --musique son/musique.wav --sortie out/son.wav
```

```bash
./montage.sh fini out/son.wav renders/FEG-portrait-Kouakoua-3D.mp4
```

Le calcul est protégé : il attend qu'il y ait assez de mémoire, garde les images déjà faites et reprend tout seul.
Un plan se corrige sans refaire les autres.
