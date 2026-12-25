"""banc d'essai de n9b : plusieurs réglages de calcul dans un seul passage (temps et lumière), petites images"""
import os, sys, time; os.environ["SANS_CALCUL"] = "1"; H0 = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(H0, "n9b.py")).read()); import b3d
A = b3d.parse(); S.frame_start, S.frame_end = 1, LAST; b3d.bake([CAM, LAMPE], animate, 1, LAST); w, h = (int(x) for x in A.res.split("x")); S.render.resolution_x, S.render.resolution_y = w, h; out = os.path.join(ROOT, "epreuves", "n9b_t"); os.makedirs(out, exist_ok=True); fr = [int(x) for x in A.still.split(",")]
def base(): b3d.cycles(spp=A.spp, blur=.64, bounces=(5, 3, 3, 4, 8), clamp_indirect=6.0)
def pas(n):
    for o in (FEUILLES, DERNIERE): o.cycles.motion_steps = n
def essai(nom, f, prep=None, apres=None):
    base()
    if prep: prep()
    S.frame_set(f); S.render.filepath = os.path.join(out, "%s_%04d" % (nom, f)); t = time.time()
    with b3d.turn(): t1 = time.time(); c0 = sum(os.times()[:2]); bpy.ops.render.render(write_still=True); print("IMAGE %s %d : %.1f s, processeur %.1f s" % (nom, f, time.time() - t1, sum(os.times()[:2]) - c0), flush=True)
    if apres: apres()
exec(open(os.path.join(ROOT, "out", "n9b_essais.py")).read())
import json; json.dump({str(f): (S.frame_set(f), b3d.cam_info(CAM, w, h))[1] for f in fr}, open(os.path.join(out, "cams.json"), "w"))
