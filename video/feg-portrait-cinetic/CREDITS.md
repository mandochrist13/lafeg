# Crédits et sources

## À afficher ou à reprendre en publication

- **Cartes** : « © les contributeurs d’OpenStreetMap » (Libreville) et « © les contributeurs d’OpenStreetMap ·
  Natural Earth » (Gabon). Les deux mentions sont à l'écran pendant chaque plan de carte.
- **Musique** : « Eunoia » par Nihilore (nihilore.com), CC BY 4.0, https://creativecommons.org/licenses/by/4.0/,
  montée et raccourcie pour ce film. La mention est en bas du carton final ; elle doit aussi figurer dans la
  description de chaque publication.

## Image

| Élément | Fichier | Source |
| --- | --- | --- |
| Portrait (plan 3) | `public/images/président2.png` | Site de la FEG (lafeg.ga). Recadré en médaillon rond sur le visage. |
| Carton final | `public/images/président.jpg` | Visuel officiel du site de la FEG. Médaillon rond découpé sur la photo du visuel. |
| Logo FEG et ses 71 points | `video/feg-portrait-kit/assets/img/feg-logo*.png`, `feg-logo-dots.json` | Logo de la FEG ; positions des points relevées sur le logo. |
| Logos Colas, Bouygues, Mika Services, Holding ACK, Soleo, Trans'Form | `video/feg-portrait-kit/assets/img/logos/` | Sources exactes et limites : `video/feg-portrait-kit/LOGOS.md`. |
| Cartes du Gabon et de Libreville | `video/feg-portrait-kit/geo/*.json` | OpenStreetMap (ODbL 1.0) et Natural Earth (domaine public) : `video/feg-portrait-kit/geo/SOURCES.md`. |
| Police | `public/Police Feg/Police Feg/HyundaiSans*.ttf` | Police de la charte FEG (HeadOffice pour la ligne de lecture, TextOffice pour les mentions). |

Les logos sont des marques de leurs propriétaires. Ils identifient les sociétés citées dans une biographie ;
leur affichage reste à valider par la FEG.

## Son

- **Voix** : voix de synthèse Gemini TTS (voix « Sadaltager »), prises C01 à C10 du film court
  (`video/feg-portrait-court/assets/voice/`), sans modification.
- **Musique et bruitages** : voir [`audio/CREDITS.md`](audio/CREDITS.md). La musique est sous CC BY 4.0 ; les
  bruitages sont CC0 (BigSoundBank, Freesound).

## Outils

Cinetic v3 (`.agents/skills/cinetic-studio`) : `stage.py` (rendu, temps, mixage, master), `fx.py`
(`coarse_cut`, `bands`, `Front`, `spill`, `over`), `kinetic.py` (`Phrase`, `alternates`, `PixelPass`),
`lettering.py` (mise en forme du texte avec HarfBuzz), `review.py` et `tempo.py` (revue).
