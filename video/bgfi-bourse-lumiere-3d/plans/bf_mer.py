"""La mer de nuit, calculée par Cycles : plan d'eau dont la pente vient d'une houle calculée à chaque image (bf_vagues.py). Les façades, le ciel, les bateaux s'y reflètent tout seuls.
Les petites lampes et l'étoile, elles, se reflètent en finition (bf_reflets.py) : sans bruit, et chacune à son heure. Donc : leurs lumières Blender en visible_glossy = False.
mer(temps, …) dans Blender ; temps : fonction image → secondes, par exemple lambda f: K.temps("a06", f)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import bpy
from b3d import mesh, principled, material
from bf_vagues import *
def mer(temps, x=(-3000, 3000), y=(-3000, 3000), z=0.0, vent=.6, force=1.0, rug=.06, teinte=(.0022, .0070, .0105), calme=True, nom="mer"):
    """force : 1 = estuaire par petite brise ; .3 = presque un miroir ; 2 = clapot. Rend l'objet."""
    m = material("eau " + nom, teinte, rug, 0, IOR=1.333, Specular_IOR_Level=.5); nt = m.node_tree; nd, L = nt.nodes, nt.links; p = principled(m); geo = nd.new("ShaderNodeNewGeometry"); som = None; ims = []
    for i, (T, *_r) in enumerate(NAPPES):
        im = bpy.data.images.new("%s_%d" % (nom, i), N, N, alpha=False, float_buffer=True, is_data=True); ims.append(im); mp = nd.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / T,) * 3; mp.inputs["Rotation"].default_value = (0, 0, ROT[i]); L.new(geo.outputs["Position"], mp.inputs[0]); t = nd.new("ShaderNodeTexImage"); t.image = im; t.interpolation = "Cubic" if i == 2 else "Linear"; L.new(mp.outputs[0], t.inputs[0])
        s = nd.new("ShaderNodeVectorMath"); s.operation = "SUBTRACT"; s.inputs[1].default_value = (.5, .5, 0); L.new(t.outputs[0], s.inputs[0]); r = nd.new("ShaderNodeVectorRotate"); r.rotation_type = "Z_AXIS"; r.inputs["Angle"].default_value = -ROT[i]; L.new(s.outputs[0], r.inputs["Vector"])
        if som is None: som = r.outputs[0]
        else: a = nd.new("ShaderNodeVectorMath"); a.operation = "ADD"; L.new(som, a.inputs[0]); L.new(r.outputs[0], a.inputs[1]); som = a.outputs[0]
    if calme:
        R = risees(vent); im = bpy.data.images.new(nom + "_risees", 256, 256, alpha=False, float_buffer=True, is_data=True); im.pixels.foreach_set(np.repeat(R[..., None], 4, 2).ravel()); im.update(); mp = nd.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / RISEES,) * 3; L.new(geo.outputs["Position"], mp.inputs[0]); t = nd.new("ShaderNodeTexImage"); t.image = im; L.new(mp.outputs[0], t.inputs[0]); g = nd.new("ShaderNodeVectorMath"); g.operation = "MULTIPLY"; L.new(som, g.inputs[0]); L.new(t.outputs[0], g.inputs[1]); som = g.outputs[0]
    n = nd.new("ShaderNodeVectorMath"); n.operation = "MULTIPLY_ADD"; n.inputs[1].default_value = (-1, -1, 0); n.inputs[2].default_value = (0, 0, 1); L.new(som, n.inputs[0]); u = nd.new("ShaderNodeVectorMath"); u.operation = "NORMALIZE"; L.new(n.outputs[0], u.inputs[0]); L.new(u.outputs[0], p.inputs["Normal"])
    o = mesh(nom, [(x[0], y[0], z), (x[1], y[0], z), (x[1], y[1], z), (x[0], y[1], z)], [(0, 1, 2, 3)], m); buf = np.zeros((N, N, 4), np.float32); buf[..., 2:] = (0, 1)
    def maj(scene, *a_):
        for im, P in zip(ims, pentes(temps(scene.frame_current + scene.frame_subframe), vent, force)): buf[..., :2] = P + .5; im.pixels.foreach_set(buf.ravel()); im.update()
    bpy.app.handlers.frame_change_pre.append(maj); maj(bpy.context.scene); return o
