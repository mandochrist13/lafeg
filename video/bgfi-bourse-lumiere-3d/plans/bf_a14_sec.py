"""Essai à sec : construit la scène d'un script sans rien calculer. blender -b --factory-startup --disable-autoexec --python plans/bf_a14_sec.py -- <script.py>  (JEU=… si besoin)"""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "tools")]; import b3d
def sec(nom, n, animate, animes, *a, **k):
    import bpy
    for f in (1, n): animate(f); bpy.context.scene.frame_set(f)
    print("SCENE OK", nom, n, "images,", len(bpy.context.scene.objects), "objets,", sum(len(m.polygons) for m in bpy.data.meshes), "facettes")
b3d.run = sec; p = sys.argv[-1]; sys.argv = [p]; exec(compile(open(p).read(), os.path.abspath(p), "exec"), {"__file__": os.path.abspath(p), "__name__": "__main__"})
