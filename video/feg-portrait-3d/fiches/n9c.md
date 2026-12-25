# n9c « La feuille de route » : 77 images (3,208 s ; dans le film de 63,167 à 66,375 s)

Autre version du plan n9b (le document dont les pages défilent, en construction de son côté). On gardera la plus forte des deux. Ne touchez à aucun fichier `n9b*` ; vous pouvez les lire et en copier des morceaux.

**Idée.** La biographie appelle ces 258 recommandations « une feuille de route ». Ici, on la voit. Une page imprimée flotte devant nous, traversée par le jour : 258, RECOMMANDATIONS, 2026. Elle s'envole et découvre la salle de pierre de p2 : **la porte est grande ouverte, le plein jour entre ; l'homme n'est plus là, il est passé.** Des feuilles descendent en désordre dans la lumière,
et quand elles touchent le sol on comprend qu'elles tracent un chemin, de nos pieds jusqu'au seuil : 6 feuilles de large, 43 rangs, **258 feuilles exactement**. Au plan suivant (n10b), on franchit cette porte et l'on découvre le pays. Ton : clair, lent, évident ; ni magie, ni dominos.
Entrée : coupe franche depuis la grande salle sombre (n9a). Sortie : la lumière de la porte gonfle ; coupe franche sur un temps fort de la musique.

**Voix (secondes du plan, mesurées sur le son).** « deux cent cinquante-huit recommandations (0,27–1,78) en deux mille vingt-six (1,93–2,75). »
- Images 1 à 22 : la page, 55 à 60 % de la largeur du cadre, à 0,3 m de l'objectif, nette des images 2 à 18, texte parfaitement lisible ; elle frémit, un coin se courbe ; le jour passe à travers le papier. Autour d'elle, la salle, floue et sombre, et le point blanc de la porte.
- Images 18 à 32 : aspirée par le courant d'air, la page bascule et part vers la porte ; le point passe à la salle.
- Images 14 à 62 : les 257 autres feuilles descendent et se posent **dans le désordre** (jamais rang par rang), de plus en plus nombreuses, puis de plus en plus rares. Le chemin devient évident vers l'image 50 (2,1 s).
- Image 63 (2,6 s) : la première page se pose la dernière, à la dernière place, près du seuil ou au milieu du chemin, là où l'œil la suit.
- Images 64 à 77 : plus rien ne bouge, sauf une feuille dont le coin se soulève et la poussière dans le jour ; la lumière de la porte gonfle doucement (+1,5 à 2 diaphragmes), sans tout blanchir : les murs de pierre restent lisibles au bord du cadre.

**Matière existante.** La salle, la porte, les vantaux et leurs ferrures : `plans/p2.py`, `plans/p2_commun.py`, `plans/p2_mur.py`, finition `plans/p2f_fini.py` (repère : porte dans le plan y = 0, salle du côté y < 0, axe x = 0). Copiez ce qui sert dans `n9c.py`. Vantaux ouverts à fond (environ 85 à 90°). Pas d'homme. Dehors : la même lumière blanche et chaude qu'à la fin de p2, un peu plus de feuillage deviné.
Page imprimée et papier : `plans/n9b_textures.py`, `plans/n9b_pages.py` (258 / RECOMMANDATIONS / 2026, police de la charte, petit logo FEG permis). Vol de papier : `plans/n9b_vol.c`, `plans/n9b_feuilles.c`.

**À faire.**
1. **Commencez par l'image 66** (le chemin complet), en 960x402 : elle doit être belle et se comprendre seule. Caméra : 22 à 28 mm, face à la porte, dans l'axe ; essayez trois hauteurs (0,45 ; 0,9 ; 1,4 m) et gardez celle où l'on voit **des feuilles séparées qui font un chemin**, pas un tapis blanc. Avance lente et droite de 1 m sur le plan, arrivée amortie.
2. Le chemin : feuilles A4 posées en long, 6 x 43, soit 1,26 x 12,8 m environ, du premier plan au seuil ; pose humaine : décalages de 1 à 3 cm, angles de ± 6°, quelques chevauchements, coins qui rebiquent, une feuille à cheval sur une marche si le seuil en a une. **Comptez : 258, page comprise** (écrivez le calcul dans `n9c.md`).
3. Le papier : 100 g/m², blanc cassé, translucide à contre-jour (il brille quand le jour passe à travers), ombre de contact nette, reflet du jour rasant sur les feuilles posées. Le bord bas de chaque feuille peut porter son numéro, illisible sauf au tout premier plan ; quelques lignes grises. **Aucun texte inventé lisible.**
4. La chute : chaque trajectoire se calcule à rebours depuis la place finale (départ de 0,5 à 2,5 m de haut, 1 à 1,2 m/s, balancement de 10 à 25 cm, rotation douce, dernier mètre freiné par l'air, petite glissade finale). Au plus 90 feuilles en l'air à la fois. Rien ne traverse rien au sol. Vrai flou de mouvement.
5. La lumière : le jour entre par la porte, de face ; il découpe les feuilles en vol, allume le chemin et la poussière, laisse les piliers et les murs dans l'ombre chaude. Médiane de l'image finie entre 0,12 et 0,25 ; jamais funéraire : c'est un matin.
6. Calcul : la salle ne bouge pas (une image sur quatre avec reprojection) ; les feuilles et leurs ombres à chaque image, dans une scène allégée. Visez 16 s par image en 1600x670, mémoire sous 3,5 Go.
7. Pour le son, dans `plans/n9c_commun.py` : `T_ENVOL` (seconde où la page part), `POSES` (liste triée des secondes où les feuilles touchent le sol), `T_DERNIERE`.

**Interdits.** Main, visage, personnage, bougie, fleur, autre chiffre lisible que 258 et 2026, texte de recommandation inventé, feuilles qui se rangent d'elles-mêmes au garde-à-vous.
