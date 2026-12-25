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
    F = [int(x) for x in A.still.split(",")]
    for f in F:
        calc("amorce", f); calc("base", f); b = (c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces); c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 4, 1, 3, 1; calc("rebonds 4 1 3 1", f); c.max_bounces, c.glossy_bounces = 3, 2; calc("rebonds 3 1 2 1", f); c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = b
        vis(g, 0); calc("sans grains (rejeu)", f); calc("sans grains", f); vis(g, 1); vis(v, 0); calc("sans vegetation (rejeu)", f); calc("sans vegetation", f); vis(v, 1); c.use_denoising = False; calc("retour (rejeu)", f); calc("sans debruitage", f); c.use_denoising = True; s.render.use_motion_blur = False; calc("sans flou (rejeu)", f); calc("sans flou", f); s.render.use_motion_blur = True
b3d.run = mesure
exec(compile(open(os.path.join(H_, "n4.py")).read().replace("__file__", repr(os.path.join(H_, "n4.py"))), "n4.py", "exec"), {"__name__": "__main__"})
