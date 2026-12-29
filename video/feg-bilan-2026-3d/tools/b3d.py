"""b3d.py : boîte à outils commune des plans 3D (Blender 5.3, Cycles sur processeur).

Un plan est un script qui :
  1. importe ce module, appelle reset(), construit son décor avec les fonctions ci-dessous ;
  2. définit animate(f) (f : numéro d'image, 1 = première image du plan), qui place caméra et objets animés ;
  3. finit par run(NOM, F1, animate, [objets animés], ...).

Lancement (toujours par la file partagée, une image calculée à la fois sur toute la machine) :
  blender -b --factory-startup --disable-autoexec --python plan.py -- --still 40 --res 800x336 --spp 16
  blender -b ... -- --frames 1-96 --step 1 --res 1600x670 --spp 24 --out DOSSIER
Une image déjà calculée n'est pas refaite (sauf --force). Chaque image : EXR multicouche + caméra dans cams.json.
"""
import bpy, os, sys, math, json, time, fcntl, argparse
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("B3D_ROOT", os.path.dirname(HERE))
LIB = os.path.join(ROOT, "lib")
LOCK = os.path.join(ROOT, "render.lock")
FPS = 24


# ------------------------------------------------------------------ scène et bibliothèque
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = FPS
    s.unit_settings.system = "METRIC"
    return s


def link(o, col=None):
    (col or bpy.context.scene.collection).objects.link(o)
    return o


def append(path, names=None):
    """ajoute des objets d'un .blend (sans les lier à la scène) ; names : liste exacte ou None pour tout prendre."""
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if names is None or n in names]
    return {o.name: o for o in dst.objects if o}


def ph_model(aid, res="2k", names=None):
    """objets d'un modèle Poly Haven déjà téléchargé dans lib/model/<aid>/ (tools/ph.py model <aid> <res>)."""
    d = os.path.join(LIB, "model", aid)
    f = [x for x in os.listdir(d) if x.endswith(".blend") and res in x] or [x for x in os.listdir(d) if x.endswith(".blend")]
    return append(os.path.join(d, sorted(f)[0]), names)


def collection(name, objs=()):
    c = bpy.data.collections.new(name)
    for o in objs:
        c.objects.link(o)
    return c


def instance(col, loc=(0, 0, 0), rz=0.0, scale=1.0, name="i", to=None):
    e = bpy.data.objects.new(name, None)
    e.instance_type = "COLLECTION"
    e.instance_collection = col
    e.location = loc
    e.rotation_euler[2] = rz
    e.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return link(e, to)


def mesh(name, verts, faces, mat=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me)
    if mat:
        me.materials.append(mat)
    return link(o)


def box(name, size, loc=(0, 0, 0), mat=None, bevel=0.0, seg=3):
    x, y, z = (s / 2 for s in size)
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = mesh(name, v, f, mat)
    o.location = loc
    if bevel:
        m = o.modifiers.new("biseau", "BEVEL")
        m.width, m.segments, m.limit_method = bevel, seg, "ANGLE"
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
        m.harden_normals = True
    return o


def scatter(name, objs, pts, rot=None, scale=None, pick=None):
    """sème des copies légères (instances) des objets `objs` aux points `pts` (N, 3).
    rot : (N, 3) radians ou (N,) angles autour de Z ; scale : (N,) ou (N, 3) ; pick : (N,) numéro d'objet. Bien plus rapide que N objets."""
    import numpy as np
    n = len(pts)
    rng = np.random.default_rng(n)
    rot = rng.random(n) * math.tau if rot is None else np.asarray(rot)
    if rot.ndim == 1:
        rot = np.c_[np.zeros((n, 2)), rot]
    scale = np.ones(n) if scale is None else np.asarray(scale)
    if scale.ndim == 1:
        scale = np.repeat(scale[:, None], 3, 1)
    pick = rng.integers(0, len(objs), n) if pick is None else np.asarray(pick)
    src = bpy.data.collections.new(name + "_src")
    order = []
    for i, o in enumerate(objs):
        o.name = "%s_%03d" % (name, i)  # la collection est lue par ordre alphabétique
        src.objects.link(o)
    me = bpy.data.meshes.new(name)
    me.vertices.add(n)
    me.vertices.foreach_set("co", np.asarray(pts, np.float32).ravel())
    for key, typ, val, f in (("rot", "FLOAT_VECTOR", rot, "vector"), ("ech", "FLOAT_VECTOR", scale, "vector")):
        me.attributes.new(key, typ, "POINT").data.foreach_set(f, val.astype(np.float32).ravel())
    me.attributes.new("num", "INT", "POINT").data.foreach_set("value", pick.astype(np.int32))
    o = link(bpy.data.objects.new(name, me))
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    for d in ("INPUT", "OUTPUT"):
        g.interface.new_socket("Geometry", in_out=d, socket_type="NodeSocketGeometry")
    N, L = g.nodes, g.links
    i, out = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    col = N.new("GeometryNodeCollectionInfo")
    col.inputs["Collection"].default_value = src
    col.inputs["Separate Children"].default_value = True
    col.inputs["Reset Children"].default_value = True
    ins = N.new("GeometryNodeInstanceOnPoints")
    ins.inputs["Pick Instance"].default_value = True
    e2r = N.new("FunctionNodeEulerToRotation")

    def attr(key, typ):
        a = N.new("GeometryNodeInputNamedAttribute")
        a.data_type = typ
        a.inputs["Name"].default_value = key
        return a.outputs["Attribute"]
    L.new(i.outputs[0], ins.inputs["Points"])
    L.new(col.outputs[0], ins.inputs["Instance"])
    L.new(attr("num", "INT"), ins.inputs["Instance Index"])
    L.new(attr("rot", "FLOAT_VECTOR"), e2r.inputs[0])
    L.new(e2r.outputs[0], ins.inputs["Rotation"])
    L.new(attr("ech", "FLOAT_VECTOR"), ins.inputs["Scale"])
    L.new(ins.outputs[0], out.inputs[0])
    o.modifiers.new("semis", "NODES").node_group = g
    return o


def quads(name, V, mat=None, smooth=False):
    """maillage de N quadrilatères indépendants, V : (N, 4, 3) (feuilles, pierres, tuiles…)."""
    import numpy as np
    n = len(V)
    me = bpy.data.meshes.new(name)
    me.vertices.add(4 * n)
    me.vertices.foreach_set("co", np.asarray(V, np.float32).ravel())
    me.loops.add(4 * n)
    me.loops.foreach_set("vertex_index", np.arange(4 * n))
    me.polygons.add(n)
    me.polygons.foreach_set("loop_start", np.arange(0, 4 * n, 4))
    me.update(calc_edges=True)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * n)
    if mat:
        me.materials.append(mat)
    return bpy.data.objects.new(name, me)


# ------------------------------------------------------------------ matières
def principled(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def material(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, **sockets):
    """Principled simple. sockets : noms exacts des entrées, espaces remplacés par « _ » (Coat_Weight=0.3)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = principled(m)
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    for k, v in sockets.items():
        p.inputs[k.replace("_", " ")].default_value = v
    return m


def tex_files(aid):
    d = os.path.join(LIB, "texture", aid)
    out = {}
    for f in sorted(os.listdir(d)):
        for key, tags in (("diff", ("_diff_", "_col_", "_coll1_")), ("nor", ("_nor_gl_",)), ("rough", ("_rough_",)), ("disp", ("_disp_",)), ("ao", ("_ao_",)), ("metal", ("_metal_",))):
            if any(t in f for t in tags) and key not in out:
                out[key] = os.path.join(d, f)
    return out


def pbr(name, aid, size=1.0, coords="Object", normal=1.0, rough=(0.0, 1.0), tint=None, bump=0.0, displace=0.0, blend=0.0, rot=0.0):
    """matière photoscannée ; size : largeur réelle d'une répétition en mètres ; coords : Object | UV | Generated ;
    blend > 0 : projection boîte ; rough : (ajout, facteur) ; tint : multiplicateur RVB ; displace : relief réel en mètres."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    p = principled(m)
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    tc, mp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / size,) * 3
    mp.inputs["Rotation"].default_value[2] = rot
    L.new(tc.outputs[coords], mp.inputs["Vector"])
    F = tex_files(aid)

    def img(key, data):
        t = N.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(F[key], check_existing=True)
        if data:
            t.image.colorspace_settings.name = "Non-Color"
        if blend > 0:
            t.projection, t.projection_blend = "BOX", blend
        L.new(mp.outputs[0], t.inputs[0])
        return t
    col = img("diff", False).outputs[0]
    if tint:
        mx = N.new("ShaderNodeMix")
        mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
        mx.inputs[0].default_value = 1
        L.new(col, mx.inputs[6])
        mx.inputs[7].default_value = (*tint, 1)
        col = mx.outputs[2]
    L.new(col, p.inputs["Base Color"])
    if "rough" in F:
        ma = N.new("ShaderNodeMath")
        ma.operation = "MULTIPLY_ADD"
        ma.use_clamp = True
        L.new(img("rough", True).outputs[0], ma.inputs[0])
        ma.inputs[1].default_value, ma.inputs[2].default_value = rough[1], rough[0]
        L.new(ma.outputs[0], p.inputs["Roughness"])
    nor = None
    if "nor" in F and normal:
        nm = N.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = normal
        L.new(img("nor", True).outputs[0], nm.inputs["Color"])
        nor = nm.outputs[0]
    if bump and "disp" in F:
        b = N.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = 1
        b.inputs["Distance"].default_value = bump
        L.new(img("disp", True).outputs[0], b.inputs["Height"])
        if nor:
            L.new(nor, b.inputs["Normal"])
        nor = b.outputs[0]
    if nor:
        L.new(nor, p.inputs["Normal"])
    if displace and "disp" in F:
        d = N.new("ShaderNodeDisplacement")
        d.inputs["Scale"].default_value = displace
        d.inputs["Midlevel"].default_value = 0.5
        L.new(img("disp", True).outputs[0], d.inputs["Height"])
        L.new(d.outputs[0], out.inputs["Displacement"])
        m.displacement_method = "BOTH"
    return m


# ------------------------------------------------------------------ lumière
def hdri(aid, rot=0.0, strength=1.0, res=None, tint=None, visible=True):
    """ciel photographié ; rot en degrés ; visible=False : éclaire mais n'apparaît pas derrière le décor."""
    d = os.path.join(LIB, "hdri", aid)
    f = [x for x in sorted(os.listdir(d)) if x.endswith((".hdr", ".exr")) and (res is None or res in x)]
    w = bpy.data.worlds.new("ciel")
    bpy.context.scene.world = w
    w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    N.clear()
    tc, mp, e, bg, out = (N.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexEnvironment", "ShaderNodeBackground", "ShaderNodeOutputWorld"))
    e.image = bpy.data.images.load(os.path.join(d, f[0]))
    mp.inputs["Rotation"].default_value[2] = math.radians(rot)
    bg.inputs["Strength"].default_value = strength
    L.new(tc.outputs["Generated"], mp.inputs["Vector"])
    L.new(mp.outputs[0], e.inputs[0])
    col = e.outputs[0]
    if tint:
        mx = N.new("ShaderNodeMix")
        mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
        mx.inputs[0].default_value = 1
        L.new(col, mx.inputs[6])
        mx.inputs[7].default_value = (*tint, 1)
        col = mx.outputs[2]
    L.new(col, bg.inputs["Color"])
    L.new(bg.outputs[0], out.inputs[0])
    if not visible:
        w.cycles_visibility.camera = False
    return w


def sun(direction, energy=3.0, color=(1, 0.8, 0.6), angle=0.5, name="soleil"):
    """direction : vecteur VERS le soleil. angle : diamètre apparent en degrés (0,53 pour le vrai soleil)."""
    l = bpy.data.lights.new(name, "SUN")
    l.energy, l.color, l.angle = energy, color, math.radians(angle)
    o = bpy.data.objects.new(name, l)
    o.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()
    return link(o)


def area(loc, target, size, energy, color=(1, 1, 1), name="panneau", spread=180, size_y=None):
    l = bpy.data.lights.new(name, "AREA")
    l.energy, l.color, l.size, l.spread = energy, color, size, math.radians(spread)
    if size_y:
        l.shape, l.size_y = "RECTANGLE", size_y
    o = bpy.data.objects.new(name, l)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return link(o)


# ------------------------------------------------------------------ mouvement
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lerp(a, b, t):
    if isinstance(a, (int, float)):
        return a + (b - a) * t
    return Vector(a).lerp(Vector(b), t)


def smooth(t):
    t = clamp(t)
    return t * t * t * (t * (6 * t - 15) + 10)


def ease(f, f0, f1, kind="smooth"):
    """0 → 1 entre les images f0 et f1. kind : smooth | in | out | linear | heavy (démarre lourdement, finit en douceur)."""
    t = clamp((f - f0) / max(1e-6, f1 - f0))
    return {"smooth": smooth(t), "in": t ** 2.6, "out": 1 - (1 - t) ** 2.6, "linear": t, "heavy": (t ** 1.9) * (1.9 - 0.9 * t) if t < 1 else 1.0}[kind]


def spline(keys, f):
    """valeur lissée (Catmull-Rom à pas non uniforme) entre des repères [(image, valeur | vecteur), …]."""
    if f <= keys[0][0]:
        return keys[0][1]
    if f >= keys[-1][0]:
        return keys[-1][1]
    i = next(k for k in range(len(keys) - 1) if keys[k][0] <= f <= keys[k + 1][0])
    vec = not isinstance(keys[0][1], (int, float))
    P = [Vector(k[1]) if vec else k[1] for k in keys]
    T = [k[0] for k in keys]
    h = T[i + 1] - T[i]
    t = (f - T[i]) / h
    zero = Vector((0,) * len(P[0])) if vec else 0.0

    def tan(j):
        if j == 0 or j == len(P) - 1:
            return zero
        return (P[j + 1] - P[j - 1]) / (T[j + 1] - T[j - 1])
    m0, m1 = tan(i) * h, tan(i + 1) * h
    return P[i] * (2 * t ** 3 - 3 * t ** 2 + 1) + m0 * (t ** 3 - 2 * t ** 2 + t) + P[i + 1] * (-2 * t ** 3 + 3 * t ** 2) + m1 * (t ** 3 - t ** 2)


def camera(lens=35, fstop=None, sensor=36.0, clip=(0.01, 20000), name="cam"):
    c = bpy.data.cameras.new(name)
    c.lens, c.sensor_width, c.clip_start, c.clip_end = lens, sensor, *clip
    o = link(bpy.data.objects.new(name, c))
    o.rotation_mode = "QUATERNION"
    if fstop:
        c.dof.use_dof = True
        c.dof.aperture_fstop = fstop
        c.dof.aperture_blades = 9
    bpy.context.scene.camera = o
    return o


def aim(cam, loc, target, lens=None, focus=None, roll=0.0, shake=0.0, f=0):
    """place la caméra. focus : point (vecteur) ou distance. shake : bougé d'épaule (0 à 1), déterministe."""
    loc, target = Vector(loc), Vector(target)
    d = (target - loc).length
    if shake:
        n = lambda k, w: math.sin(f * w + k) + 0.5 * math.sin(f * w * 2.17 + 2.3 * k) + 0.25 * math.sin(f * w * 4.31 + 5.1 * k)
        a = shake * 0.0016
        target = target + Vector((n(1.0, 0.13), n(2.7, 0.11), n(4.1, 0.15))) * a * d
        roll += shake * 0.0012 * n(6.3, 0.09)
    q = (target - loc).to_track_quat("-Z", "Y")
    cam.location = loc
    cam.rotation_quaternion = q @ Quaternion((0, 0, 1), roll)
    if lens:
        cam.data.lens = lens
    if focus is not None and cam.data.dof.use_dof:
        # distance de mise au point mesurée le long de l'axe optique, comme sur une vraie caméra
        cam.data.dof.focus_distance = focus if isinstance(focus, (int, float)) else max(0.01, (Vector(focus) - loc).dot((target - loc).normalized()))


def bake(objs, animate, f0, f1):
    """pose une clé par image (interpolation linéaire) : nécessaire au flou de mouvement."""
    prev = {}
    for f in range(f0 - 1, f1 + 2):
        animate(f)
        for o in objs:
            if o.rotation_mode == "QUATERNION":
                if o.name in prev and prev[o.name].dot(o.rotation_quaternion) < 0:
                    o.rotation_quaternion.negate()
                prev[o.name] = o.rotation_quaternion.copy()
                o.keyframe_insert("rotation_quaternion", frame=f)
            else:
                o.keyframe_insert("rotation_euler", frame=f)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("scale", frame=f)
            if o.type == "CAMERA":
                o.data.keyframe_insert("lens", frame=f)
                o.data.dof.keyframe_insert("focus_distance", frame=f)
            if o.type == "LIGHT":
                o.data.keyframe_insert("energy", frame=f)


# ------------------------------------------------------------------ rendu
def cycles(spp=16, bounces=(6, 3, 3, 4, 8), clamp_indirect=8.0, blur=0.0, denoise=True, passes=("position",)):
    """bounces : (total, diffus, brillant, transmission, transparence). blur : durée d'obturation en images (0,5 = 180°)."""
    s = bpy.context.scene
    r, c = s.render, s.cycles
    r.engine = "CYCLES"
    c.device = "CPU"
    c.samples = spp
    c.use_adaptive_sampling = False
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = bounces
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = clamp_indirect
    c.use_denoising = denoise
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.denoising_prefilter = "ACCURATE"
    c.seed = 0
    c.use_animated_seed = True
    r.use_persistent_data = True
    if os.environ.get("BVH_FIN"):  # arbre de recherche soigné : plus long à construire, plus rapide à parcourir (image identique)
        c.debug_use_spatial_splits = True
    if os.environ.get("SANS_ARBRE_LUMIERES"):  # scènes à une ou deux sources : tirage direct
        c.use_light_tree = False
    r.threads_mode, r.threads = "FIXED", 4
    r.use_motion_blur = blur > 0
    r.motion_blur_shutter = blur or 0.5
    vl = s.view_layers[0]
    vl.use_pass_position = "position" in passes
    vl.use_pass_mist = "mist" in passes
    vl.use_pass_z = "z" in passes
    vl.use_pass_normal = "normal" in passes
    vl.use_pass_emit = "emit" in passes
    s.view_settings.view_transform = "AgX"
    im = r.image_settings
    if hasattr(im, "media_type"):
        im.media_type = "MULTI_LAYER_IMAGE"
    im.file_format = "OPEN_EXR_MULTILAYER"
    im.color_depth = "32"
    im.exr_codec = "ZIP"
    r.use_file_extension = True
    r.use_overwrite = True


def cam_info(cam, w, h):
    d = cam.data
    return {"matrix": [list(x) for x in cam.matrix_world], "fx": d.lens / d.sensor_width, "shift": [d.shift_x, d.shift_y], "res": [w, h]}


class turn:
    """file d'attente commune : une seule image calculée à la fois sur la machine."""

    def __enter__(self):  # SANS_FILE=1 : rendu de fond lancé avec nice 19, qui ne prend que le temps libre
        self.f = None if os.environ.get("SANS_FILE") else open(LOCK, "a")
        if self.f:
            fcntl.flock(self.f, fcntl.LOCK_EX)

    def __exit__(self, *a):
        if self.f:
            fcntl.flock(self.f, fcntl.LOCK_UN)
            self.f.close()


def sun_map(direction, center, radius, path, n=1024):
    """carte de profondeur vue du soleil (projection parallèle) : sert aux rayons de lumière dans la brume (finish.fog)."""
    s = bpy.context.scene
    cam0, res0 = s.camera, (s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage)
    c = bpy.data.cameras.new("vue_soleil")
    c.type, c.ortho_scale, c.clip_start, c.clip_end = "ORTHO", 2 * radius, 0.0, 8 * radius
    o = link(bpy.data.objects.new("vue_soleil", c))
    d = Vector(direction).normalized()
    o.location = Vector(center) + d * 4 * radius
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    bpy.context.view_layer.update()
    s.camera = o
    r, y = s.render, s.cycles
    keep = (y.samples, y.use_denoising, y.max_bounces, r.use_motion_blur, r.filepath)
    vl = s.view_layers[0]
    zz = vl.use_pass_z
    y.samples, y.use_denoising, y.max_bounces, r.use_motion_blur, vl.use_pass_z = 1, False, 0, False, True
    r.resolution_x = r.resolution_y = n
    r.resolution_percentage = 100
    r.filepath = path
    with turn():
        bpy.ops.render.render(write_still=True)
    M = o.matrix_world.inverted()
    # monde → (u, v, distance depuis le plan du soleil)
    S = Matrix(((0.5 / radius, 0, 0, 0.5), (0, -0.5 / radius, 0, 0.5), (0, 0, -1, 0), (0, 0, 0, 1))) @ M
    json.dump({"matrix": [list(x) for x in S], "n": n}, open(path + ".json", "w"))
    y.samples, y.use_denoising, y.max_bounces, r.use_motion_blur, r.filepath = keep
    vl.use_pass_z = zz
    r.resolution_x, r.resolution_y, r.resolution_percentage = res0
    s.camera = cam0
    bpy.data.objects.remove(o)


def parse():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--still", type=str, help="une ou plusieurs images : 12 ou 1,40,96")
    p.add_argument("--frames", type=str, help="a-b")
    p.add_argument("--step", type=int, default=1)
    p.add_argument("--res", default="800x336")
    p.add_argument("--spp", type=int, default=12)
    p.add_argument("--out", default=None)
    p.add_argument("--force", action="store_true")
    p.add_argument("--save", default=None, help="enregistre aussi le .blend")
    return p.parse_known_args(a)[0]


def lignee(o, motif):
    """l'objet, ou l'un de ses parents, répond au motif"""
    import re
    while o is not None:
        if re.fullmatch(motif, o.name): return True
        o = o.parent
    return False


def zone_mobile(motif, marges):
    """rectangle (x0, y0, x1, y1), de 0 à 1 et y vers le bas, qui contient à l'écran les objets dont le nom répond au motif ; None s'ils sont hors champ ou réduits à rien"""
    if motif == "fenetre": return list(marges[-4:])          # fenêtre fixe donnée à la main : x0,y0,x1,y1 (là où un premier plan flou découvre le décor)
    import re, numpy as np
    s = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); cam = s.camera; M = np.array(cam.matrix_world.inverted(), np.float64); w, h = s.render.resolution_x, s.render.resolution_y; fx = cam.data.lens / cam.data.sensor_width; X = []
    for o in s.objects:
        if o.type not in ("MESH", "CURVE") or o.hide_render or not lignee(o, motif): continue
        if max(abs(q) for q in o.matrix_world.to_scale()) < .01: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); n = len(me.vertices)
        if n: v = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3)[::max(1, n // 4000)]; W = np.array(e.matrix_world, np.float64); X.append(np.c_[v, np.ones(len(v))] @ W.T)
        e.to_mesh_clear()
    if not X: return None
    q = np.concatenate(X) @ M.T; q = q[q[:, 2] < -.01]
    if not len(q): return None
    x = q[:, 0] / -q[:, 2] * fx - cam.data.shift_x + .5; y = .5 - (q[:, 1] / -q[:, 2] * fx - cam.data.shift_y) * w / h; vu = (x > -.02) & (x < 1.02) & (y > -.02) & (y < 1.02)
    if not vu.any(): return None
    z = [max(0., float(x.min()) - marges[0]), max(0., float(y.min()) - marges[1]), min(1., float(x.max()) + marges[2]), min(1., float(y.max()) + marges[3])]
    if len(marges) == 8: z = [max(z[0], marges[4]), max(z[1], marges[5]), min(z[2], marges[6]), min(z[3], marges[7])]          # limites données à la main : là où l'on a mesuré que rien d'autre ne bouge
    return z if z[2] > z[0] + .01 and z[3] > z[1] + .01 else None


def run(name, last, animate, animated, blur=0.0, before=None, **kw):
    """pose les clés, puis calcule les images demandées en ligne de commande."""
    A = parse()
    s = bpy.context.scene
    s.frame_start, s.frame_end = 1, last
    bake(animated, animate, 1, last)
    cycles(spp=A.spp, blur=blur, **kw)
    w, h = (int(x) for x in A.res.split("x"))
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    if os.environ.get("BORD"):  # essai rapide : ne calcule qu'une fenêtre x0,y0,x1,y1 (de 0 à 1, y vers le bas), le reste de l'image est vide
        x0, y0, x1, y1 = (float(v) for v in os.environ["BORD"].split(","))
        s.render.use_border, s.render.use_crop_to_border = True, False
        s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = x0, x1, 1 - y1, 1 - y0
    out = A.out or os.path.join(ROOT, "epreuves", name)
    os.makedirs(out, exist_ok=True)
    if A.save:
        bpy.ops.wm.save_as_mainfile(filepath=A.save)
    if os.environ.get("VUE_MATIERE"):  # coulisses : « fil » (maillage) ou « argile » (volumes gris sous la vraie lumière)
        m = bpy.data.materials.new("coulisses"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o_ = nt.nodes.new("ShaderNodeOutputMaterial")
        if os.environ["VUE_MATIERE"] == "fil":
            wf, mx, em = nt.nodes.new("ShaderNodeWireframe"), nt.nodes.new("ShaderNodeMix"), nt.nodes.new("ShaderNodeEmission"); wf.use_pixel_size = True; wf.inputs[0].default_value = float(os.environ.get("FIL_PX", ".55"))
            mx.data_type = "RGBA"; mx.inputs[6].default_value = (.006, .012, .024, 1); mx.inputs[7].default_value = (.30, .52, .80, 1)
            nt.links.new(wf.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], em.inputs[0]); nt.links.new(em.outputs[0], o_.inputs[0])
        else:
            bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Base Color"].default_value = (.42, .41, .40, 1); bs.inputs["Roughness"].default_value = .75; nt.links.new(bs.outputs[0], o_.inputs[0])
        s.view_layers[0].material_override = m
    if A.still:
        fr = [int(x) for x in A.still.split(",")]
    elif A.frames:
        a, b = (int(x) for x in A.frames.split("-"))
        fr = list(range(a, b + 1, A.step))
    else:
        fr = [1]
    cj = os.path.join(out, "cams.json")
    cams = json.load(open(cj)) if os.path.exists(cj) else {}
    if A.frames and len(fr) > 8 and not os.environ.get("SANS_CAMS"):  # caméra de chaque image du film : la finition recalcule les images sautées
        for f in range(1, last + 1):
            s.frame_set(f)
            cams[str(f)] = cam_info(s.camera, w, h)
    if before:
        before(out)
    mob = os.environ.get("MOBILES")  # ne calcule que la zone des objets nommés (expression régulière), marges g,h,d,b en part de l'image ; le reste vient des images voisines (tools/bords.py)
    if mob and mob.startswith("@"):  # @1 ou @1,3 : les objets de ce rang dans la liste des objets animés du plan
        import re
        mob = "|".join(re.escape(animated[int(q)].name) for q in mob[1:].split(",")); print("MOBILES", mob, flush=True)
    bords, zones = {}, {}
    for f in fr:
        p = os.path.join(out, "%04d.exr" % f)
        s.frame_set(f)
        if mob:
            if os.path.exists(p.replace("_b/", "_c/")[:-4] + ".npz"):
                continue
            mg = [float(q) for q in os.environ.get("MARGES", ".03,.05,.03,.05").split(",")]; pe = int(os.environ.get("PAS_ENTIER", "4")); u_ = 1 + pe * ((f - 1) // pe); L_ = []
            for q in sorted({u_, f, min(last, u_ + pe)}, key=lambda q: q == f):  # les images voisines aussi : leur objet mobile ne doit pas déteindre sur le décor
                if q not in zones:
                    s.frame_set(q); zones[q] = zone_mobile(mob, mg)
                L_.append(zones[q])
            s.frame_set(f); L_ = [q for q in L_ if q]; z = [min(q[0] for q in L_), min(q[1] for q in L_), max(q[2] for q in L_), max(q[3] for q in L_)] if L_ else None; bords[str(f)] = z
            with open(os.path.join(out, "bords_%d.json" % os.getpid()), "w") as g:
                json.dump(bords, g)
            print("ZONE %s %d : %s" % (name, f, "hors champ" if z is None else "%.2f,%.2f,%.2f,%.2f = %.0f %%" % (*z, 100 * (z[2] - z[0]) * (z[3] - z[1]))), flush=True)
            if z is None or os.environ.get("ZONES_SEULES"):
                continue
            s.render.use_border, s.render.use_crop_to_border = True, False
            s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = z[0], z[2], 1 - z[3], 1 - z[1]
        cams[str(f)] = cam_info(s.camera, w, h)
        with open(cj + ".tmp", "w") as g:
            json.dump(cams, g)
        os.replace(cj + ".tmp", cj)
        if os.path.exists(p) and not A.force and not A.still:
            continue
        s.render.filepath = p[:-4] + "_part"
        t = time.time()
        with turn():
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            t2 = time.time()
        os.replace(p[:-4] + "_part.exr", p)
        print("IMAGE %s %d : %.1f s de calcul, %.1f s d'attente" % (name, f, t2 - t1, t1 - t), flush=True)
