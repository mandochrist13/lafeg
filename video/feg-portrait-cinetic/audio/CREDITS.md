# Son : sources, licences et montage

Fichiers vérifiés le 20 décembre 2026. Les pages de licence ont été lues au téléchargement.

## Musique

**« Eunoia » de Nihilore** (album *Barriers*, piste 8), sous licence Creative Commons Attribution 4.0.

- Page : http://www.nihilore.com/dreamy-0 (lien « Eunoia »)
- Licence de l'artiste : http://www.nihilore.com/license
- Texte de la licence : https://creativecommons.org/licenses/by/4.0/deed.fr

Crédit à reprendre dans la description de chaque publication :

> Musique : « Eunoia » par Nihilore (nihilore.com), CC BY 4.0, https://creativecommons.org/licenses/by/4.0/
> — montée et raccourcie pour ce film.

Le titre ne doit pas être changé ni masqué : l'artiste le demande sur sa page de licence.

### Modifications apportées (exigées par la licence)

`eunoia-extraits.mp3` réunit deux passages du fichier original, sans réencodage (`ffmpeg -c copy`, concaténation) :

| Passage | Original | Dans `eunoia-extraits.mp3` |
| --- | --- | --- |
| A, ouverture et thème | 0,0 – 58,6 s | 0,0 – 58,6 s |
| B, fin | 327,8 – 342,6 s | 58,9 – 73,7 s (original − 268,878 s) |

Le film monte la musique en trois points (`MUSIC_EDITS` dans `mix.py`, fondu de 28 ms) :

| Image du film (60 i/s) | Temps du film | Temps de l'original | Rôle |
| --- | --- | --- | --- |
| 0 | 0,00 s | 0,789 s | le premier coup grave tombe à 0,010 s |
| 24 | 0,40 s | 1,240 s | grille du film = original − 0,840 s |
| 3435 | 57,25 s | 328,413 s | sortie (même accord, do + la♭), dernier coup à 62,32 s |

La musique est aussi atténuée sous la voix (−8 dB), limitée puis normalisée au mixage.

## Bruitages

Tous les bruitages sont dans le domaine public (CC0). Aucune mention n'est exigée ; elle est donnée par courtoisie.

| Fichier | Son d'origine | Source | Licence |
| --- | --- | --- | --- |
| `sfx/papier-bulle.flac` | Bubble wrap: Breakouts | https://bigsoundbank.com/bubble-wrap-breakouts-s0462.html | CC0 |
| `sfx/clap.flac` | Clapperboard | https://bigsoundbank.com/clapperboard-s1011.html | CC0 |
| `sfx/ciseaux.flac` | Scissors | https://bigsoundbank.com/scissors-s0008.html | CC0 |
| `sfx/crayon.flac` | Pencil #2 | https://bigsoundbank.com/pencil-2-s3233.html | CC0 |
| `sfx/souffle.flac` | Whoosh #8 | https://bigsoundbank.com/whoosh-8-s1801.html | CC0 |
| `sfx/souffle-court.flac` | Whoosh #7 | https://bigsoundbank.com/whoosh-7-s1800.html | CC0 |
| `sfx/sable.mp3` | sand pour on metal FF666.aif, par martinimeniscus | https://freesound.org/s/199362/ | CC0 1.0 |
| `sfx/obturateur.mp3` | Analog Camera Shutter, par Kinoton | https://freesound.org/s/515652/ | CC0 1.0 |

Licence BigSoundBank : https://bigsoundbank.com/licenses.html. Les fichiers sont copiés tels quels ; `mix.py` en
prend des extraits, en change parfois la vitesse ou le sens, et les place au son près sur l'image.

## Voix

La voix est celle du film court des portraits (`video/feg-portrait-court/assets/voice/C01.wav` à `C10.wav`),
lue sans modification. Elle est normalisée à −16 LUFS au mixage.
