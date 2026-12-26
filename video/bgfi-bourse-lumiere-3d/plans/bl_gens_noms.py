"""Réglages des personnages (morphologie, pose, lampe). Lu par la fabrique (bl_gens_fab.py) et par la pose dans un décor (bl_gens.py)."""
F, H = 0., 1.
# corps : genre, age (.5 = 25 ans, 1 = 90 ans), muscle, poids, taille ; pose : dx (bassin vers la jambe d'appui, + = gauche), pieds droit et gauche (x, y, angle), buste (avant, côté, torsion), tete (lacet, tangage, roulis), bras gauche et droit, ouvre (bras plus écartés au départ)
GENS = {
    "homme_chemise": dict(corps=dict(genre=H, age=.64, muscle=.60, poids=.60, H=1.76, cib={"stomach-pregnant-incr": .10}), souliers="shoes03", lampe="L", pose=dict(dx=-.016, pd=(.105, .010, 9), pg=(.128, -.045, 16), buste=(0, 1, -2), tete=(5, -5, 0), bg="lampe", bd="long2", ouvre=6)),
    "jeune": dict(corps=dict(genre=H, age=.47, muscle=.58, poids=.42, H=1.80, prop=.62), souliers="shoes06", lampe="R", pose=dict(dx=.016, pd=(.150, -.050, 15), pg=(.115, .012, 8), buste=(1, -1, 2), tete=(-6, -6, 0), bg="long", bd="lampe2", ouvre=6)),
    "ancien": dict(corps=dict(genre=H, age=.80, muscle=.46, poids=.52, H=1.72), souliers=None, lampe="R", pose=dict(dx=.008, pd=(.125, -.020, 14), pg=(.120, .010, 12), buste=(1, 0, 0), tete=(3, -4, 0), bg="long", bd="lampe2", ouvre=26)),
    "maman": dict(corps=dict(genre=F, age=.68, muscle=.52, poids=.86, H=1.63, buste=.62, cib={"measure-hips-circ-incr": .35}), souliers=None, lampe="L", pose=dict(dx=-.016, pd=(.105, .010, 10), pg=(.120, -.040, 14), buste=(0, 1, 0), tete=(-5, -4, 0), bg="lampe2", bd="long2", ouvre=8)),
    "conseillere": dict(corps=dict(genre=F, age=.58, muscle=.52, poids=.52, H=1.70, prop=.60), souliers=None, lampe=None, pose=dict(dx=.018, pd=(.095, -.035, 11), pg=(.085, .012, 7), buste=(0, -1, -2), tete=(-8, -2, 0), bg="dossier", bd="long", ouvre=4)),
    "etudiante": dict(corps=dict(genre=F, age=.46, muscle=.50, poids=.46, H=1.66, prop=.62), souliers=None, lampe="L", pose=dict(dx=.018, pd=(.110, -.045, 14), pg=(.088, .012, 7), buste=(0, -1, 1), tete=(4, -7, 0), bg="lampe", bd="long", ouvre=5)),
    "marchande": dict(corps=dict(genre=F, age=.53, muscle=.52, poids=.56, H=1.715), souliers=None, lampe="R", pose=dict(dx=-.018, pd=(.090, .012, 9), pg=(.110, -.040, 13), buste=(0, 1, 1), tete=(6, -5, 0), bg="panier", bd="lampe", ouvre=5)),
}
