"""greffe_fenetres.py (Blender) : lance un plan (p2 ou n1) tel quel, mais ne calcule à chaque image que de petites fenêtres.
usage : GREFFE=<plan>:<fenetres.json> blender … --python plans/greffe_fenetres.py -- --res 1600x670 --spp 12 --out <dossier>
fenetres.json : {"nom": {"image": [x0, y0, x1, y1]}} en pixels (y vers le bas) ; sortie : <dossier>/<nom>/%04d.exr (n1 : aussi <dossier>/<nom>/soleil/)."""
import sys, os, json
_H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_H, "..", "tools"), _H]
import bpy, b3d
PLAN, J = os.environ["GREFFE"].split(":"); FEN = json.load(open(J)); os.environ["SANS_CAMS"] = "1"; _run = b3d.run; W, H = (int(x) for x in b3d.parse().res.split("x"))
def run(name, last, animate, animated, blur=0.0, before=None, **kw):
    av = list(sys.argv); out = b3d.parse().out; base, sous = (out[:-7], "/soleil") if out.endswith("/soleil") else (out, "")
    for nom, F in FEN.items():
        def poser(scene, *_):
            q = F.get(str(scene.frame_current)); r = scene.render
            if q: r.use_border, r.use_crop_to_border = True, False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = q[0] / W, q[2] / W, 1 - q[3] / H, 1 - q[1] / H
        bpy.app.handlers.frame_change_post.append(poser)
        d = "%s/%s%s" % (base, nom, sous); reste = [k for k in sorted(F, key=int) if not os.path.exists("%s/%04d.exr" % (d, int(k)))]      # les images déjà faites sont gardées
        if reste: sys.argv[:] = av + ["--out", d, "--still", ",".join(reste)]; _run(name, last, animate, animated, blur, None, **kw)
        bpy.app.handlers.frame_change_post.remove(poser)
    sys.argv[:] = av
b3d.run = run
src = os.path.join(_H, PLAN + ".py"); exec(compile(open(src).read(), src, "exec"), {"__name__": "__main__", "__file__": src})
