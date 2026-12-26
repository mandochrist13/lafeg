"""La salle de veille en couches de lumière (A14 et A16 partagent la même caméra, donc les mêmes images) : image n° 1 + clé x 4 + couche (0 ciel de A14, 1 rampe, 2 étoile, 3 aube de A16).
Neuf clés réparties sur les 40 cm d'avancée ; bf_a14_ranger.py salle range ensuite dans lib/bf_a14/salle/ ; la finition recale entre deux clés."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bf_veille import *; import bf_a14_ranger as G
s = reset(); vl = s.view_layers[0]; S = salle(not os.environ.get("SANS_GENS")); CO = G.COUCHES_SALLE; NC = len(CO); CLES = G.CLES["salle"]; s.render.film_transparent = True; W = {}
for p in ("a14", "a16"):
    c = C.CIELS[p]; w = hdri(c["nom"], rot=C.rot_ciel(p), strength=c["force"], tint=c["teinte"]); next(n for n in w.node_tree.nodes if n.type == "MAPPING").inputs["Scale"].default_value = (-1, 1, 1); W[p] = w; w.cycles.sampling_method = "MANUAL"; w.cycles.sample_map_resolution = 512
W["noir"] = bpy.data.worlds.new("noir"); W["noir"].use_nodes = True; next(n for n in W["noir"].node_tree.nodes if n.type == "BACKGROUND").inputs[1].default_value = 0
so = sun((-.74, .64, .20), 1.0, tuple(K.BLANC), 1.0, "etoile"); EMI = [(n, n.inputs[1].default_value) for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type == "EMISSION"]
po = area((0, 5.35, C.ZS + 1.62), (0, 0, C.ZS + 1.2), 6.6, 1, (1, 1, 1), "portail", 180, 1.75); po.data.cycles.is_portal = True      # guide les rayons vers la baie : beaucoup moins de bruit
cam = camera(C.FOC); cam.data.shift_y = C.DEC
def animate(f): k = max(0, min(f, len(CLES) * NC) - 1) // NC; cam.location = tuple(C.oeil(CLES[k])); cam.rotation_quaternion = Quaternion((1, 0, 0), math.radians(90))
def couche(sc, *_):
    c = CO[(sc.frame_current - 1) % NC]; sc.world = W[{"ciel": "a14", "aube": "a16"}.get(c, "noir")]; so.hide_render = c != "etoile"; S["rampe"].hide_render = c != "lampes"; po.hide_render = c not in ("ciel", "aube"); S["fond"].hide_render = c not in ("ciel", "aube"); S["fond"].data.energy = float(os.environ.get("FOND", "1.6"))
    for n, v in EMI: n.inputs[1].default_value = v if c == "lampes" else 0.0
bpy.app.handlers.frame_change_post.append(couche); vl.use_pass_diffuse_color = True
run("bf_a14_salle", len(CLES) * NC, animate, [cam], bounces=(5, 3, 3, 3, 8), passes=("position", "normal"))
