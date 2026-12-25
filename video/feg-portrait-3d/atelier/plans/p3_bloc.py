"""blocage du plan 3 : cadre, trajectoire, alignement verre / visage (non utilisé par le plan final)."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from b3d import *
S = reset(); LAST = 120
hdri("photo_studio_loft_hall", rot=-20, strength=1.0)
for n in S.world.node_tree.nodes:
    if n.type == "MAPPING": n.inputs["Scale"].default_value = (-1, 1, 1)
sun((-.82, -.45, .36), 6, (1, .62, .34), 1.0)
desk = box("bureau", (1.5, 1.05, .03), (.0, .27, -.015), pbr("okoume", "okoume_veneer", 1.0), .002)
nb = link(ph_model("binder_notebook", names=["binder_notebook_closed"])["binder_notebook_closed"]); TH = math.radians(13)
G = Vector((.0326, .0075, .0253)); nb.rotation_euler[2] = math.radians(9); nb.location = (G.x-.072, G.y+.075, .0021)
g = link(ph_model("round_spectacles")["round_spectacles"]); g.rotation_euler[2] = TH; g.location = G+Vector((0, 0, .0235))
L = Vector((0, 0, .0253+.0235)); d1, d2 = .38, .79; r = d2/d1; C60 = L+Vector((0, -d1, -.0345))
F = C60+(L-C60)*r; print("INFO visage", F, "camera60", C60)
s = .17e-3; W_, H_ = 640*s, 800*s; lean = math.radians(8)
im = bpy.data.images.load("/home/user/lafeg/public/images/président2.png"); pm = material("tirage", rough=.4); nt = pm.node_tree; ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = im; ti.extension = "EXTEND"; nt.links.new(ti.outputs[0], principled(pm).inputs["Base Color"])
def rect(name, w, h, mat, y=0):
    o = mesh(name, [(-w/2, y, 0), (w/2, y, 0), (w/2, y, h), (-w/2, y, h)], [(0, 1, 2, 3)], mat); return o
ph = rect("photo", W_, H_, pm); uv = ph.data.uv_layers.new(name="UVMap"); x0, x1, y0, y1 = 588-320, 588+320, -60, 740
for l, (a, b) in zip(uv.data, ((x0, y1), (x1, y1), (x1, y0), (x0, y0))): l.uv = (a/1120, 1-b/881)
fr = box("cadre", (W_+.028, .014, H_+.028), (0, .009, H_/2), material("cadre", (.03, .02, .015), .35), .002)
root = bpy.data.objects.new("racine", None); link(root); ph.parent = fr.parent = root
hf = (y1-255)*s; root.rotation_euler = (-lean, 0, math.radians(4)); root.location = F-root.rotation_euler.to_matrix() @ Vector((0, 0, hf)); print("INFO pied du tirage z", root.location.z, "bord bas du cadre", root.location.z-.014)
C = camera(lens=75, fstop=2.8)
AX = (F-L).normalized()
P = [(1, Vector((-.125, -.475, .0095))), (60, C60), (LAST, C60+AX*.095)]
def animate(f):
    a = ease(f, -14, 66, "smooth"); a0 = ease(1, -14, 66, "smooth"); a = (a-a0)/(1-a0)
    loc = P[0][1].lerp(P[1][1], a)+AX*.095*ease(f, 52, 140, "smooth")/ease(LAST, 52, 140, "smooth")
    t0, t1 = Vector((.004, .02, .036)), F.lerp(L, .0)+Vector((.045, 0, 0)); d = lerp(.48, .79, a)
    dir0, dir1 = (t0-P[0][1]).normalized(), (t1-C60).normalized(); u = dir0.lerp(dir1, a).normalized()
    k = ease(f, 58, 80); dg, dp = (L-loc).dot(u), (F-loc).dot(u); fd = 1/lerp(1/dg, 1/dp, k)
    aim(C, loc, loc+u, focus=fd, shake=.0, f=f)
run("p3_bloc", LAST, animate, [C], bounces=(4, 2, 2, 3, 8))
