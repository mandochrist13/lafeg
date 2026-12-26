"""Plan A05 : « La passe est fermée ». L'entrée du port, le cordon rouge, trois feux rouges, le panneau bleu, la capitainerie. Voir bf_a05.md."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bf_passe import *; import bf_a05_commun as C; from bf_mer import mer
s = reset(); ENV = os.environ.get; SANS = ENV("SANS", "").split(","); VEUT = lambda q: q not in SANS
if VEUT("mer"): mer(C.T, force=C.FORCE, vent=.6, rug=C.RUG)
jetees(VEUT("rocs")); FG, FD = tour_feu("g"), tour_feu("d"); S = signaux(); P = panneau(C.W_P, C.N_P); H = capitainerie(C.W_F, C.N_FA); RV = reverberes(); F = Cordon(); colline(VEUT("arbres"))
BT, LB = bateaux() if VEUT("bateaux") else ([], [])
# ---------------------------------------------------------------- lumière : la voûte et la lune de A06, l'étoile (un vrai cône de lumière qui tourne), sa clarté dans la brume
w = bpy.data.worlds.new("nuit"); s.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); nt = w.node_tree; z = noeud(nt, "ShaderNodeSeparateXYZ", {0: noeud(nt, "ShaderNodeTexCoord").outputs["Generated"]}).outputs[2]; k = M_(nt, "EXPONENT", M_(nt, "DIVIDE", M_(nt, "MAXIMUM", z, 0.0), -C.H_CIEL)); h = noeud(nt, "ShaderNodeVectorMath", {0: tuple(C.HORIZON), 3: k}, operation="SCALE").outputs[0]; nt.links.new(noeud(nt, "ShaderNodeVectorMath", {0: h, 1: tuple(C.ZENITH)}, operation="ADD").outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0; s.render.film_transparent = True
lune = sun((-.88, .14, .42), float(ENV("LUNE", "2.0")), (.58, .75, 1.0), 5.0, "lune"); lune.visible_glossy = False; clair = sun((-.62, -.60, .50), float(ENV("CLAIR", ".62")), (.58, .75, 1.0), 12.0, "clair"); clair.visible_glossy = False
ET = [lampe("SPOT", tuple(C.ETOILE), C.W_ETOILE, K.BLANC, "etoile_" + n_, .6, None, C.CONE, .85) for n_ in ("fort", "faible")]; ec = area((34, -30, 26), (4, 40, 3), 24, C.W_ECLAT, tuple(K.BLANC), "eclat", 180, 14); ec.visible_glossy = False
cam = camera(C.FOC); cam.data.shift_y = C.DECENTRE
for o in ET: o.rotation_mode = "QUATERNION"
def pose_etoile(t):
    """les deux faisceaux qui balaient la passe, et la clarté qu'ils laissent dans la brume"""
    for o, (a, e, v) in zip(ET, C.pinceaux(t)): o.rotation_quaternion = Vector(C.vers(a, e)).to_track_quat("-Z", "Y"); o.data.energy = C.W_ETOILE * v
    ec.data.energy = C.W_ECLAT * (C.clarte(t) + float(ENV("REPOS", ".34")))        # entre deux éclats, la brume garde une clarté : les rochers restent lisibles
def animate(f):
    t = C.T(f); q = C.camera(t); m = Matrix(q["matrix"]); cam.location = m.to_translation(); cam.rotation_quaternion = m.to_quaternion(); a, b = C.lampes(t); pose_etoile(t); F.place(t, 0.0); balance(BT, t)
    for l, x in zip(P["lampes"], a): l.data.energy = C.W_P * float(x)
    for l, x in zip(H["facade"], b): l.data.energy = C.W_F * float(x)
for o in s.objects:
    if o.name.startswith("mer"): o.visible_shadow = False
if __name__ == "__main__": run("bf_a05", C.N, animate, [cam, *ET, ec, *P["lampes"], *H["facade"], *F.objets, *BT], bounces=(5, 2, 3, 3, 8))
