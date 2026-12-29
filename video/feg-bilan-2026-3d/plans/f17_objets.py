"""f17_objets : contrôle des petits objets de f17, vus d'en haut (pas un plan du film)."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from f17_commun import *; import ch_atelier as _A
link(quads("sol", [[(-2, -2, 0), (2, -2, 0), (2, 2, 0), (-2, 2, 0)]], material("fond", (.34, .13, .05), .5))); w = bpy.context.scene.world or bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.9, .75, .6, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .35
sun((0, 1, .25), 12., (1., .69, .42), 1.2)
panier_mangues((-.52, .02, 0), .3); ananas((-.10, .10, 0), .5); baguette((.25, .13, 0), .1, graine=1); baguette((.27, .05, 0), .22, graine=2); tasse((.62, .10, 0), .8); tasse((.80, .02, 0), 2.4, True); _A._ajoute("bananas", (-.12, -.17, .03), .5, noms=["bananas_bunch"], ech=1.); _A._ajoute("bananas", (.24, -.17, .03), .5, H_, 0, 1., ["bananas_bunch"]); _A._ajoute("wooden_cutting_board", (.62, -.17, 0), 0., noms=None)
cam = camera(30, 22.)
def animate(f): d = {2: (0, -.5, 5.2)}.get(f, (0, -.02, 1.35)); aim(cam, Vector((d[0] + .001, d[1] - .42 * d[2], d[2])), Vector((0, -.03, 0)), lens=30, focus=2., f=f)
run("f17_objets", 2, animate, [cam], bounces=(4, 3, 2, 3, 8))
