"""essai : forteresse sur sa butte de latérite, canopée équatoriale, brume (étude du plan d'ouverture)."""
import sys, os; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/b3d/tools")
from b3d import *
import numpy as np
S = reset(); rng = np.random.default_rng(4)
def leaf_mat(name, c1, c2):
    m = material(name, c1, .5, Specular_IOR_Level=.3); nt = m.node_tree; N, L = nt.nodes, nt.links; p = principled(m)
    oi, geo, mx, a, b = N.new("ShaderNodeObjectInfo"), N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeMix"), N.new("ShaderNodeMath"), N.new("ShaderNodeMath")
    mx.data_type = "RGBA"; a.operation = "MULTIPLY"; a.inputs[1].default_value = .6; b.operation = "MULTIPLY_ADD"; b.inputs[1].default_value = .4
    L.new(oi.outputs["Random"], a.inputs[0]); L.new(geo.outputs["Random Per Island"], b.inputs[0]); L.new(a.outputs[0], b.inputs[2]); L.new(b.outputs[0], mx.inputs[0])
    mx.inputs[6].default_value = (*c1, 1); mx.inputs[7].default_value = (*c2, 1); L.new(mx.outputs[2], p.inputs["Base Color"]); return m
def quads(name, V, mat):
    n = len(V); me = bpy.data.meshes.new(name); me.vertices.add(4*n); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(4*n); me.loops.foreach_set("vertex_index", np.arange(4*n)); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, 4*n, 4)); me.update(calc_edges=True); me.materials.append(mat); return bpy.data.objects.new(name, me)
def crown(name, R, H, n, leaf, mat, flat=.62, lobes=(9, 15), gap=.33):
    k = rng.integers(*lobes); r0 = R*np.sqrt(rng.random(k))*.78; a = rng.random(k)*6.283; cen = np.c_[r0*np.cos(a), r0*np.sin(a), H*(.70+.24*rng.random(k)) - (r0/R)**2*H*.12]; rad = R*(.26+.26*rng.random(k))
    i = rng.integers(0, k, n); d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d[:, 2] = np.abs(d[:, 2])*.95-.22
    P = cen[i]+d*rad[i][:, None]*(1-gap+gap*rng.random(n))[:, None]*np.array([1, 1, flat])
    nr = d+rng.normal(0, .6, (n, 3)); nr /= np.linalg.norm(nr, axis=1)[:, None]; t = np.cross(nr, rng.normal(size=(n, 3))); t /= np.linalg.norm(t, axis=1)[:, None]; b = np.cross(nr, t); s = leaf*(.5+.9*rng.random(n))[:, None]
    return quads(name, np.stack([P-t*s, P+b*s*.45+nr*s*.15, P+t*s, P-b*s*.45+nr*s*.15], 1), mat)
G = [leaf_mat("f%d" % i, a, b) for i, (a, b) in enumerate([((.010, .030, .007), (.050, .105, .018)), ((.016, .045, .010), (.095, .140, .022)), ((.008, .026, .011), (.030, .070, .020)), ((.030, .050, .010), (.150, .150, .030))])]
cols = [collection("arbre%d" % i, [crown("c%d" % i, rng.uniform(5.5, 9.5), rng.uniform(17, 24), 30000, .30, G[[0, 1, 2, 0, 1, 2, 3][i]], flat=rng.uniform(.5, .85))]) for i in range(7)]
geant = collection("geant", [crown("g", 13, 37, 60000, .34, G[1], flat=.5, lobes=(16, 24))])
# relief : butte de latérite au centre, collines molles autour
def hill(x, y):
    r = math.hypot(x, y)
    return 15*math.exp(-(r/44)**4) + 11*math.sin(x*.011+1.3)*math.cos(y*.009) + 7*math.sin(x*.027+y*.019)
n = 0
for gx in np.arange(-560, 560, 10.8):
    for gy in np.arange(-260, 1500, 10.8 if True else 0):
        x, y = gx+rng.normal(0, 2.8), gy+rng.normal(0, 2.8); r = math.hypot(x, y)
        if r < 47 + 5*math.sin(3*math.atan2(y, x)): continue
        if gy > 700 and rng.random() < .35: continue
        big = rng.random() < .035
        instance(geant if big else cols[rng.integers(7)], (x, y, hill(x, y)-7+rng.normal(0, 1.6)), rng.uniform(0, 6.28), float(rng.uniform(.72, 1.3))); n += 1
print("arbres", n)
# sol de latérite
bpy.ops.mesh.primitive_grid_add(x_subdivisions=260, y_subdivisions=260, size=260); g = bpy.context.object
for v in g.data.vertices: v.co.z = hill(v.co.x, v.co.y) + .35*math.sin(v.co.x*.5)*math.sin(v.co.y*.43)
g.data.polygons.foreach_set("use_smooth", [True]*len(g.data.polygons)); g.data.materials.append(pbr("laterite", "red_laterite_soil_stones", 7.0, bump=.10))
far = box("fond", (6000, 6000, .1), (0, 0, -8), material("fond", (.02, .035, .012), 1))
# forteresse : quatre tours, courtines, porte vers -Y
F = ph_model("modular_fort_01"); Z0 = hill(0, 0) - .3
def put(key, x, y, rz, dz=0.0, s=1.0):
    src = next(o for k, o in F.items() if key in k); o = link(bpy.data.objects.new(key, src.data)); o.location = (x, y, Z0+dz); o.rotation_euler[2] = math.radians(rz); o.scale = (s,)*3; return o
W = 21.5
for sx in (-1, 1):
    for sy in (-1, 1): put("tower_round", sx*W, sy*W, 45*(1+sx)+30*sy)
for sx in (-1, 1):
    for y in (-7.2, 7.2): put("wall_thick_straight_01", sx*W, y, 0 if sx < 0 else 180)
for y, rz in ((W, -90),):
    for x in (-7.2, 7.2): put("wall_thick_straight_02", x, y, rz)
for x in (-10.8, 10.8): put("wall_thick_straight_01", x, -W, 90)
put("wall_thin_gate_01", 0, -W, 90)
donjon = put("tower_round", 0, 6, 10, 0, 1.0); donjon.scale = (.8, .8, 1.75)
SUN = Vector((-.62, .74, .20)).normalized()
hdri("kiara_1_dawn", rot=120, strength=.55); sun(SUN, 5.0, (1, .56, .28), .6)
C = camera(lens=34)
def animate(f):
    t = f/96
    aim(C, Vector((62, -190, 58)).lerp(Vector((38, -128, 41)), smooth(t*.9+.05)), (0, 6, 17))
run("essai_foret", 96, animate, [C], bounces=(4, 2, 1, 2, 4), before=lambda out: sun_map(SUN, (0, 0, 10), 150, out+"/soleil", 1400) if not os.path.exists(out+"/soleil.exr") else None)
