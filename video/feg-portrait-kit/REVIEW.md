# Relecture : portraits d'Alain-Claude Kouakoua (film court et version libre)

Deux films, une seule boîte à outils (`video/feg-portrait-kit`) :

| Film | Projet | Durée | Rendu |
| --- | --- | --- | --- |
| Court | `video/feg-portrait-court` | 65,1 s | `renders/FEG-portrait-Kouakoua-court.mp4` (+ `-sous-titres`, `-sous-titres-whatsapp`) |
| Version libre | `video/feg-portrait-long` | 3 min 47 s | `renders/FEG-portrait-Kouakoua-long.mp4` (+ `-sous-titres`, `-sous-titres-whatsapp`) |

Scénario retenu : « Le bâtisseur » (`STORYLINES.md`), forme décrite dans `SPEC.md`. Les deux autres pistes
(« Les huit pierres », « La route rouge ») sont décrites mais pas construites.

## Ce qui a été vérifié

- **`hyperframes check`** : aucune erreur sur les deux films (structure, exécution, mise en page, mouvement,
  contraste, son).
  - Restent des avertissements `line_unread` sur les cartes du mur final (3 dans le court, 5 dans le long) :
    chaque carte y reste 1,0 à 1,6 s. Ce récapitulatif reprend des cartes déjà vues, et c'est voulu : on les
    reconnaît plus qu'on ne les lit.
  - Corrigés pendant la relecture :
    - chevauchements de texte ;
    - textes trop brefs : « le terrain », le thème du GEF, « une scène à la mesure de ses ambitions », la
      sous-ligne du « patron des patrons », la légende « GEF 2026 · 40 », le surtitre du final ;
    - deux plans figés de plus de 3 s (la succession à la FEG, le miroir) ;
    - le surtitre et le nom du final, qui arrivaient sous les cartes encore en vol ;
    - les légendes du total, qui s'effaçaient encore pendant que la page « Feuille de route » montait ;
    - le tampon « Libreville · Vᵉ République » : le « e » passait en capitale (« VE ») ; il est maintenant en
      exposant minuscule, comme sur la carte de la scène république.
  - Avertissements intermittents dans le long (thème du GEF, surtitre « un nom qui suffit désormais à
    lui-même ») : l'outil perd parfois un échantillon entre deux images où le texte est bien là, et coupe
    alors sa durée en deux. L'instant change d'un passage à l'autre (201,6 s, 201,9 s, 203,1 s, 220,1 s).
    Mesurés image par image sur le rendu final, la citation reste visible 3,1 s sans interruption
    (201,1 → 204,2 s) et le surtitre 2,35 s (218,45 → 220,8 s), au-dessus des seuils de l'outil (2,85 s et
    2,17 s).
  - Faux positif levé : la carte « Lambaréné » était mesurée contre le bleu de la mer à travers son fond
    légèrement transparent. Le titre restait net et contrasté à l'image ; le fond est désormais opaque.
- **Images** : chaque scène relue en planche-contact, puis les moments corrigés image par image.
- **Faits** : chaque date, chiffre et nom affichés ou dits viennent de la biographie fournie.
  - 1959 ; Colas Gabon, filiale de Bouygues ; Mika Transports ; Mika Services ; Lambaréné 2009 ; « trois
    années plus tard », la Holding ACK ; près de mille salariés ; Henri-Claude Oyima et Jean-Baptiste Bikalou ;
    la Vᵉ République ; Acaé, échangeur du Camp de Gaulle, front de mer, un complexe sportif (« près du CESEC » : non affiché) ;
    CNSS et CNAMGS ; HCI de juin 2026 ; GEF du 27 juin 2026, au palais des congrès, et son thème ;
    258 recommandations, dont 218 du HCI et 40 du GEF.
  - Aucune année n'est affichée pour la Holding (la biographie dit seulement « trois années plus tard »).
- **Son** : mesuré, pas écouté.
  - Le premier rendu du court sortait à −13,3 LUFS. Le moteur joue les fichiers mono (la voix, quatre bruitages
    du long) à plein niveau sur chaque canal ; ma simulation les abaissait de 3 dB au passage en stéréo.
  - Correction : voix à 0,71 (`voiceVolume`), bruitages mono multipliés par 0,71, simulation corrigée. Elle
    retombe à 0,1 dB près sur le rendu.
  - La musique reste 16 à 20 dB sous la voix dans le court, 12 à 23 dB dans le long (médiane 17 dB). Les
    bruitages culminent entre −12 et −31 dBFS, sous les crêtes de la voix (−4,5 dBFS).
  - Mesures sur les fichiers rendus : voir « Rendus » plus bas.

## Voix

- Voix de synthèse Gemini TTS (voix « Sadaltager »). Les prises brutes sont dans `assets/voice/raw` ; chaque
  phrase en est découpée, puis calée mot à mot par whisper (`tools/voice_align.py`, `audio_meta.json`).
- Corrigés à la main, d'après l'enveloppe du son : les temps des mots de C10 (court) et de L29 (long).
  Whisper y avait mal placé le silence de tête. Un nouveau calage automatique écraserait ces corrections
  (elles sont notées dans `audio_meta.json`, clé `manual_fixes`).

## Musique

- **« Crossing the Divide »**, Kevin MacLeod (incompetech.com), licence CC BY 3.0.
  - Licence vérifiée sur Free Music Archive (page dans `assets/music/CREDITS.md`). incompetech.com était
    injoignable le jour du choix.
  - Le crédit est affiché sur le carton final et doit être repris dans la description de chaque publication.
- Montage refait par `tools/mkmusic.py` (gain de l'introduction, coupes sur les barres de 3,33 s, fondus de
  0,12 s). Les deux montages se refont ainsi depuis le MP3 d'origine (`SRC`) :

  ```bash
  python3 -I tools/mkmusic.py "$SRC" court.wav 0.12 61.573:108.240 168.240:193.07
  python3 -I tools/mkmusic.py "$SRC" long.wav 0.12 0:68.240 41.573:118.240 108.240:193.07
  ```

- Calage (vérifié sur les temps des mots) :
  - court : la musique s'ouvre sur le nom (13,4 s), culmine sur « la Holding » (40,1 s), et son accord final
    tombe sur « un nom » (60,7 s) ;
  - long : elle s'ouvre sur les secteurs (1 min 42), culmine sur la Vᵉ République (2 min 08), se relâche
    juste avant les forums (3 min 12), et son accord final tombe sur « un nom » (3 min 39).
- Sous la voix, le volume est réglé par section (`music.duckMap` dans `tools/film.json`).

## Bruitages

Peu nombreux, chacun sur une action visible (`sfx` dans `tools/film.json`) :

- la porte de la forteresse (basse) ;
- le retour en 1959 (souffle) ;
- les épingles (pop) ;
- la clé de voûte de la Holding (basse) ;
- l'envol des cartes du final (souffle court).

La version libre ajoute :

- les feux d'artifice de Lambaréné et les marchés tamponnés ;
- la scène de la Vᵉ République ;
- la liste cochée de Libreville ;
- le cercle tracé au stylo sur le 27 juin et le sceau FEG ;
- le miroir et le mur de cartes.

Provenance : Pixabay et bruitages maison (`assets/sfx/CREDITS.md`).

## Sous-titres

- Copies sous-titrées par `sous-titres/sous-titrer.sh` : 22 groupes pour le court, 85 pour le long, une ligne
  de 56 signes au plus. Les groupes sont dans `tools/captions.json` de chaque projet.
- Le cartouche est placé à 64 px du bas, au-dessus des crédits de carte.

## À valider

1. **Photo officielle** : le document fourni ne contient pas de photo (seulement deux fonds de papier à
   en-tête et le logo). Le portrait du carton final vient des images du site de la FEG :
   `public/images/président2.png`. La page « Président » du site affiche une autre image,
   `président.jpg`. Laquelle utiliser ?
2. **Protocole** : « S.E. Brice Clotaire Oligui Nguema, Président de la République, Chef de l'État, Chef du
   Gouvernement » reprend la biographie. Aucune image du Président de la République n'est montrée.
3. **Logos** : aucun logo de Colas, de Bouygues ni des sociétés du groupe, seulement des étiquettes
   typographiques. Seuls les logos de la FEG apparaissent.
4. **Complexe sportif près du CESEC** : la biographie ne situe pas le complexe, et le CESEC n'a pas été trouvé
   sur la carte ouverte. Il est coché dans la liste, sans épingle.
5. **Jean-Baptiste Bikalou** : la plaque dit « Distribution pétrolière », version courte de « figure respectée
   de la distribution des produits pétroliers ».
6. **Calendrier de juin 2026** : il commence un lundi (vérifié). Le 27 tombe un samedi.
7. **Date d'arrivée à la tête de la FEG** : la biographie n'en donne pas, et le film n'en affiche aucune.
8. **Voix de synthèse** : faut-il le signaler en publication ?
9. **Musique sous licence CC BY 3.0** : faut-il garder le crédit à l'écran, ou seulement dans la description ?
   L'auteur demande le crédit. Kevin MacLeod est très utilisé : une plateforme peut signaler une
   correspondance, à contester avec la licence.
10. **Cartes** : les fonds de carte viennent d'OpenStreetMap (ODbL) et de Natural Earth. Le crédit est affiché
    en bas à droite des deux scènes de carte.
11. **Feux d'artifice** (Lambaréné, version libre) : ils illustrent les fêtes de l'indépendance. La SPEC
    écartait les particules décoratives ; celles-ci sont gardées parce qu'elles racontent la fête.
12. **Son** : mesuré, pas écouté. Une écoute au casque est recommandée avant diffusion, surtout pour l'intro
    très douce de la musique et le niveau des bruitages.

## Rendus

Mesures sur les fichiers (ffmpeg `ebur128`). Les rendus ne sont pas versionnés (`renders/` est ignoré).

| Fichier | Image | Taille | Son |
| --- | --- | --- | --- |
| `feg-portrait-court/renders/FEG-portrait-Kouakoua-court.mp4` | 1920 × 1080, 30 i/s, 65,1 s | 17,5 Mo | −16,4 LUFS, plage 4,5 LU, crête vraie −3,4 dBFS |
| `…-court-sous-titres.mp4` | idem, sous-titres incrustés | 12,3 Mo | identique |
| `…-court-sous-titres-whatsapp.mp4` | 1920 × 1080, 1,5 Mb/s | 12,5 Mo | −16,5 LUFS, crête −3,3 dBFS |
| `feg-portrait-long/renders/FEG-portrait-Kouakoua-long.mp4` | 1920 × 1080, 30 i/s, 3 min 47 s | 52,9 Mo | −16,7 LUFS, plage 5,0 LU, crête vraie −3,1 dBFS |
| `…-long-sous-titres.mp4` | idem, sous-titres incrustés | 38,9 Mo | identique |
| `…-long-sous-titres-whatsapp.mp4` | 1280 × 720, 0,53 Mb/s | 15,0 Mo | −16,7 LUFS, crête −2,2 dBFS |

- Les copies WhatsApp partent des versions sous-titrées (le son n'est pas toujours écouté). Celle du long
  est en 720p pour rester sous 16 Mo ; textes, cartes et grille y restent lisibles (vérifié à l'image).
- Les rendus finaux ont été relus en planche-contact (12 images pour le court, 24 pour le long) et aux
  instants corrigés.
