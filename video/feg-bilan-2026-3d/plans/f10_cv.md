# f10_cv (4,7 s = 113 images, + 8 → 121)
« Une CVthèque, réservée aux membres : du stagiaire à l'ingénieur. »
La tablette, appuyée contre l'étau, montre « Aperçu des CV déposés » ; à côté, l'ardoise « CVthèque » parmi les copeaux blonds. Au fond, flou, le menuisier rabote devant le mur d'outils ; sur « du stagiaire » (image 60) un jeune au sac à dos entre par la gauche et se met au travail à côté de lui ; sur « à l'ingénieur » (image 82) la ligne « Ingénierie & Maintenance industrielle · Bac +3 • Ingénieur maintenance » s'éclaire doucement.
- Repères : le jeune part à l'image 43, passe le bord gauche vers l'image 58, est en place à l'image 80 ; la ligne s'éclaire de 80 à 87 (f10_cv_fini.py).
- Capture : feg26/ecrans/film_cv.png (textes exacts du site, sans nom de personne ni visage).
- Réglages utiles : `P0, P1, T0, T1` (caméra 40 mm, f/2,8), `JX, J0, J1` (trajet du jeune), `decale_mur()` (mur d'outils glissé derrière le menuisier), `ampoule_en()` (ampoule hors de sa place : tricherie de cadre), « rebond » (la craie).
- Relecture du 29/12 : trois rubans fins (ruban_pose) à la place des petits copeaux ronds ; texte de l'écran un souffle plus gras. Rien d'autre n'a bougé.

- Visage du jeune : à 40 cm de l'ampoule, sa peau brûlait et paraissait blanche ; elle ne reçoit plus que 30 % de l'ampoule (`PV`, collections « peau_sans_ampoule » et « peau_lampe_douce »).

**Calcul final (29/12, prêt).** Images 1-114, une sur 4, 12 échantillons, aucune zone dense (vérifié sur 54, 66 pendant la marche du jeune, et 100) : 44,9 s par image (1600x670, machine chargée), 3,3 Go. Au pas de 8, le jeune se dédouble.

- Corrections du 29/12, après le visionnage du film entier : l'ampoule floue du fond est redessinée en finition (`ampoule_ronde`), en disque rond et stable, à la place d'une tache qui changeait de forme toutes les quatre images. La scène ne change pas.
- Fenêtres vérifiées pour le calcul image par image (parts de l'image utile) : le jeune, images 46 à 82, 0,0,.215,.66 ; le menuisier, images 2 à 114, .16,0,.40,.495 (facultatif) ; les deux ensemble, 0,0,.40,.66. L'ombre et le reflet du jeune, au-delà de la fenêtre, sont doux et faibles (11 sur 255 au plus).
