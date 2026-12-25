"""mesure du coût de chaque élément du plan n4 (temps processeur, indépendant de la charge de la machine)"""
import sys, os, time; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H_, "..", "tools"), H_]
import bpy, b3d
def mesure(name, last, animate, animated, blur=0., before=None, **kw):
    A = b3d.parse(); s = bpy.context.scene; b3d.bake(animated, animate, 1, last); b3d.cycles(spp=A.spp, blur=blur, **kw); w, h = (int(x) for x in A.res.split("x")); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; c = s.cycles
    def calc(nom, f):
        s.frame_set(f); s.render.filepath = os.path.join(b3d.ROOT, "out", "n4_vues", "test"); t = time.process_time()
        with b3d.turn(): bpy.ops.render.render(write_still=True)
        print("INFO %-26s image %d : %.1f s processeur" % (nom, f, time.process_time()-t), flush=True)
    O = {o.name: o for o in bpy.data.objects}; g = [o for n, o in O.items() if n.startswith("grain_")]; v = [o for n, o in O.items() if n.split(".")[0] in ("arbres_g", "arbres_d", "palmiers", "brousse", "arbres_av", "lisiere", "herbe_d", "herbe_g")]; print("INFO", len(g), len(v), [o.name for o in g+v])
    def vis(L, k):
        for o in L: o.hide_render = not k
    F = [int(x) for x in A.still.split(",")]; M = bpy.data.materials; ac = M["acier"].node_tree; pr = b3d.principled(M["acier"])
    for f in F:
        calc("amorce", f); calc("base", f)
        for m in ("diode", "gyro"): M[m].cycles.emission_sampling = "NONE"
        calc("diodes non echantillonnees", f)
        for n in ac.nodes:
            if n.type == "TEX_IMAGE": n.interpolation = "Linear"
        calc("tambour lineaire", f); no = [n for n in ac.nodes if n.type == "BUMP"]; h = [n for n in no if any(l.to_node == pr for l in ac.links if l.from_node == n)][0]; h2 = [n for n in no if n != h][0]
        for k in ("Normal", "Coat Normal"): ac.links.new(h2.outputs[0], pr.inputs[k])
        calc("sans onde", f); [ac.links.remove(l) for l in list(pr.inputs["Coat Weight"].links)]; pr.inputs["Coat Weight"].default_value = 0; calc("sans vernis d'eau", f); pr.inputs["Anisotropic"].default_value = 0; calc("isotrope", f)
        c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 3, 1, 2, 1; calc("rebonds 3 1 2 1", f)
        for o in O.values():
            if o.type == "LIGHT" and o.data.type in ("SPOT", "AREA"): o.hide_render = True
        calc("soleil et ciel seuls (rejeu)", f); calc("soleil et ciel seuls", f)
b3d.run = mesure
exec(compile(open(os.path.join(H_, "n4.py")).read().replace("__file__", repr(os.path.join(H_, "n4.py"))), "n4.py", "exec"), {"__name__": "__main__"})
