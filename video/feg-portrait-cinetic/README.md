# Portrait d'Alain-Claude Kouakoua, version 3 « tout part d'un point »

Film de 65,2 s, 1920 × 1080, 60 images par seconde, dessiné image par image en Python et Skia avec les outils
de Cinetic v3 (`.agents/skills/cinetic-studio/scripts`). Le traitement, les mots et le découpage sont dans
[`SPEC.md`](SPEC.md) ; la revue et les mesures dans [`REVIEW.md`](REVIEW.md) ; les sources et licences dans
[`CREDITS.md`](CREDITS.md) et [`audio/CREDITS.md`](audio/CREDITS.md).

## Fichiers

| Fichier | Rôle |
| --- | --- |
| `film.py` | L'image : les plans, les mots, les transitions, le rendu en segments |
| `mix.py` | Le son : la musique montée, la voix, les bruitages calés à l'image, le master |
| `edit.json` | La carte de montage (temps de lecture, rôle de chaque temps) lue par `review.py` |
| `audio/` | Les extraits de la musique et les bruitages (CC0) |
| `renders/`, `work/` | Sorties, non versionnées |

Le film lit aussi des fichiers du dépôt :

- les logos, les points du logo FEG et les cartes de `video/feg-portrait-kit/` ;
- les photos `public/images/président2.png` et `public/images/président.jpg` ;
- les polices Hyundai Sans de `public/Police Feg/` ;
- la voix du film court, dans `video/feg-portrait-court/assets/voice/` et `assets/cues.js`.

## Reconstruire le film

Il faut Python 3.13 et ffmpeg 6. Créer d'abord l'environnement Python :

```bash
python3 -m venv ~/cinetic-venv
```

```bash
~/cinetic-venv/bin/pip install -r video/feg-portrait-cinetic/requirements.txt
```

Puis, depuis `video/feg-portrait-cinetic/`, avec `PY=~/cinetic-venv/bin/python` :

```bash
$PY film.py still 4.3 18.6 55.9 --out work/stills
```

```bash
$PY film.py picture --out work/picture.mp4 --workers 4
```

```bash
$PY mix.py stems --out work/stems
```

```bash
$PY mix.py master --picture work/picture.mp4 --out renders/FEG-portrait-Kouakoua-cinetic.mp4
```

- `still` rend quelques images en PNG.
- `picture` rend l'image seule (environ une minute sur 4 cœurs, 3 912 images).
- `stems` écrit les pistes séparées (voix, musique, bruitages, prémix) et affiche les niveaux et le calage de
  chaque bruitage.
- `master` ajoute le son et normalise à −14,5 LUFS. Il écrit aussi `<sortie>.cues.json`, le relevé des bruitages.

`mix.py sheet` affiche la feuille des bruitages ; `film.py editmap --out edit.json` régénère la carte de montage.

## Revoir le film

```bash
$PY ../../.agents/skills/cinetic-studio/scripts/review.py --plan edit.json --fps 60 --seconds 65.2 --html --out work/plan
```

```bash
$PY ../../.agents/skills/cinetic-studio/scripts/tempo.py renders/FEG-portrait-Kouakoua-cinetic.mp4 --out work/tempo.json --tail 1.5
```
