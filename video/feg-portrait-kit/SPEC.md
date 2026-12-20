# SPEC : portrait d'Alain-Claude Kouakoua (film court et version libre)

## GOAL
Raconter le parcours du président de la FEG, tel que le décrit sa biographie officielle, dans la grammaire
d'un documentaire animé (référence « L'empire du plan »). Le spectateur sort avec un nom, un parcours (de
Mika Transports à la Holding ACK, de Libreville à la FEG) et une image : le bâtisseur.

## OUTPUT
- 1920 × 1080, 30 i/s, MP4 H.264, son AAC 48 kHz stéréo.
- Court : `video/feg-portrait-court` (≈ 65 s). Long : `video/feg-portrait-long` (≈ 3 min 45 s).
- Copies sous-titrées (le son ne sera pas toujours écouté), puis copies WhatsApp.

## TIME
- Voix : Gemini TTS, voix « Sadaltager », une prise par passe, coupée phrase par phrase (`audio_meta.json`).
- Silences : 0,6 à 0,9 s entre phrases, 1,6 à 2,0 s entre actes. Ouverture de 1,0 s, fin tenue 2,6 à 4 s.
- Plans longs (8 à 25 s) avec une dérive lente. Seul le triptyque (L11) coupe vite, comme le « Pas une
  usine… Rien. » de la référence.

## LOOK (mesuré sur la référence, ×1,5 pour le 1080p)
- Fonds de nuit : #0b1622, #132438, #182a38. Ciel sarcelle : #2b4449 → #547175.
- Cartes : terre crème #efdec4, océan #506c6f → #5d7b7d (carte claire), ou océan #152b36 (carte de nuit).
- Or des titres : #d9c48a. Crème des surtitres : #efe6d2. Encre claire : #f4efe6. Gris d'en-tête : #8f9aa3.
- Rouge-orangé des épingles : #d5532a. FEG : #0a7537, profond #063d21, lueur #4fc27a, bronze #b0b08b / #dcdaa4.
- Drapeau gabonais : vert #009e60, jaune #fcd116, bleu #3a75c4. Latérite : #b5532c, #9c4424, poussière #d9875a.
- Polices :
  - titres : Oswald 700, capitales, 96 à 120 px, interlettrage 0,01 em, or ;
  - surtitres : Playfair Display italique 400, 34 px, crème ;
  - sous-lignes : Hyundai Sans Head Bold, 20 px, capitales, interlettrage 0,24 em ;
  - détails et pastilles : IBM Plex Mono 500, 17 à 19 px, interlettrage 0,1 em.
- En-tête d'acte : en haut à gauche (64, 54), Hyundai Sans Head Medium 19 px, interlettrage 0,32 em, #8f9aa3.
  Tampon lieu · date en haut à droite, même style, or #c9b47c.
- Carte d'info :
  - fond rgba(28, 35, 41, 0,92), coins de 10 px, liseré gauche de 5 px (or, ou vert FEG) ;
  - marges intérieures de 26 / 34 / 24 / 30 px, ombre de 0 18 px 40 px à 35 % ;
  - ordre du texte : surtitre, titre, sous-ligne, détail.
- Pastille : fond #1c252e, texte Plex Mono 17 px en capitales crème #e8e2d4, reliée par un tireté de 1,5 px
  (5/4) à une épingle de 16 px rouge-orangé, cerclée de blanc sur 3 px, avec un halo de 36 px.
- Personnages : silhouettes sans visage (bleu nuit #0f1c26, liseré de lumière or).
- Le président (v2) : dans la scène `nom`, sa vraie silhouette, lunettes comprises, détourée de sa photo
  officielle (lafeg.ga), d'abord en contre-jour puis révélée en photo. Le carton final montre le médaillon du
  visuel officiel de la FEG (`public/images/président.jpg` : photo et anneau vert), cerclé d'or comme le miroir.
  Ailleurs, sa figure dessinée garde des lunettes et l'épinglette.

## OBJECTS
Forteresse (remparts crème, donjon, porte, fanion), silhouette, projecteurs, piste de latérite et forêt,
camion-citerne « MIKA TRANSPORTS », chantier et grue « MIKA SERVICES », carte du Gabon (Ogooué, Lambaréné),
arche de neuf pierres (huit sociétés et la clé « HOLDING A.C.K. »), mille silhouettes et fenêtres de foyers,
trois plaques de métal brossé, carte de Libreville (Acaé, Camp de Gaulle, front de mer, Owendo), points du
logo FEG, grille des 258 recommandations (218 HCI et 40 GEF), feuille de route, miroir, portrait officiel.

## MOTION
- Carte : entrée de 0,35 s, flou de 10 px à 0 et opacité de 0 à 1, sans glissement (power2.out), puis
  surtitre, titre, sous-ligne et détail décalés de 0,08 s. Sortie : fondu de 0,25 s.
- Épingle : pop de 0,3 s (back.out(2)), tireté tracé en 0,3 s, pastille floue puis nette en 0,25 s.
- Dérive de plan : échelle de 1,00 à 1,04 et 0 à 24 px sur la durée du plan (sine.inOut).
- Raccords (v2, Cinetic Studio v3) : chaque passage d'une scène à l'autre transporte une forme, un objet ou
  un mouvement (cache qui avance, couture, bandes, mise au point, vignette qui se pose, points qui migrent,
  passage à travers l'arche, iris, rideaux, filé). Chevauchement de 0,5 à 0,8 s (`xin` dans `film.json`).
  La liste des raccords est dans `REVIEW.md`. Les événements tombent sur le mot de la voix (temps des mots,
  `assets/cues.js`).

## SHOTS
Court (une phrase par scène) :

| Scène | Phrase | Image |
| --- | --- | --- |
| forteresse | C01–C02 | forteresse dans la nuit, carte « COLAS GABON », silhouette, la porte s'ouvre |
| nom | C03 | silhouette sous projecteur, carte du nom, « LE PATRON DES PATRONS » |
| rewind | C04 | lignes neutres, compteur 2026 → 1959 ; les lignes se couchent en horizon, le jour se lève (v2) |
| route | C05 | piste rouge, camion Mika Transports, puis chantier Mika Services |
| lambarene | C06 | carte du Gabon, épingle Lambaréné, carte « 2009 » |
| holding | C07 | arche de huit pierres, clé de voûte « HOLDING A.C.K. » |
| capitale | C08 | carte de nuit de Libreville, trois épingles |
| feg | C09 | points du logo FEG, grille des 258 recommandations |
| fin | C10 | les cartes se décollent, il reste le nom, puis le portrait et le logo FEG |

Long : les mêmes scènes, plus `question` (L07–L08), `triptyque` (L11), `services` (L12), `secteurs` (L17),
`familles` (L18), `cercle` (L19), `republique` (L20), `institutions` (L24) et `forums` (L27–L28).
Le tableau complet est dans `video/feg-portrait-long/tools/film.json`.

## BANNED
- Logos (v2) : seulement les vrais logos, trouvés sur les sites officiels ou Wikimedia, sur plaque blanche,
  jamais redessinés ; une étiquette typographique quand aucun logo officiel n'a été trouvé.
- Aucun visage dessiné à la main (seule la photo officielle du président, détourée) ; aucune photo du
  Président de la République.
- 1959 est l'année de naissance du président, sans lien avec la République gabonaise (née en 1960) :
  ni « comme la jeune République », ni drapeau sur cette date (v2, demande du client).
- Pas de dégradé dans le texte, pas de confettis, pas de rebond sur le texte, pas d'émoji.
- Pas de lueur ou de particules hors de l'usage qu'en fait la référence (halo d'épingle, projecteur).
- Aucun fait absent de la biographie ; les doutes vont dans « À valider » de `REVIEW.md`.
- Pas de `Math.random()` (graine fixe), pas de texte hors de la zone titre (192–1728 × 108–972), sauf
  l'en-tête, le tampon et les crédits.

## QA
`check` sans erreur ; trois images par scène relues ; la voix ne se chevauche jamais ; le mix final à
−16 LUFS ±1 et ≤ −1 dBTP ; la durée du rendu égale celle de la composition.
