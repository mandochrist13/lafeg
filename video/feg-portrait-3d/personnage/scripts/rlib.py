# outils de rendu d'essai : 480x270 max, 32 echantillons max, 2 fils, un seul rendu a la fois (verrou)
import bpy, math, os, fcntl, time
from mathutils import Vector
W="work_human"
def cyc(samples=16, rx=480, ry=270, denoise=True):
    s=bpy.context.scene
    assert rx*ry<=480*270 and samples<=32
    s.render.engine='CYCLES'; c=s.cycles
    c.device='CPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=0.03
    c.use_denoising=denoise
    try: c.denoiser='OPENIMAGEDENOISE'
    except Exception as e: print(e)
    c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=8
    c.caustics_reflective=False; c.caustics_refractive=False
    s.render.threads_mode='FIXED'; s.render.threads=2
    s.render.resolution_x=rx; s.render.resolution_y=ry; s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'; s.render.film_transparent=False
def look(cam, target):
    d=(Vector(target)-cam.location); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
def camera(name, loc, target, lens=85, ortho=None):
    c=bpy.data.cameras.get(name) or bpy.data.cameras.new(name)
    o=bpy.data.objects.get(name) or bpy.data.objects.new(name,c)
    if o.name not in bpy.context.scene.collection.objects and not o.users_collection: bpy.context.scene.collection.objects.link(o)
    o.location=loc; c.lens=lens
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    else: c.type='PERSP'
    look(o,target); return o
def shoot(cam, path):
    s=bpy.context.scene; s.camera=cam; s.render.filepath=path
    with open(W+"/render.lock","w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); t=time.time(); bpy.ops.render.render(write_still=True); print("RENDER",path,round(time.time()-t,1),"s")
def area(name, loc, target, size, energy, color=(1,1,1), sy=None):
    l=bpy.data.lights.new(name,'AREA'); l.energy=energy; l.color=color; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new(name,l); bpy.context.scene.collection.objects.link(o); o.location=loc; look(o,target); return o
def world(col, strength):
    w=bpy.data.worlds.get("W") or bpy.data.worlds.new("W"); bpy.context.scene.world=w
    nt=w.node_tree; bg=[n for n in nt.nodes if n.type=='BACKGROUND']
    bg=bg[0] if bg else nt.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value=(*col,1); bg.inputs[1].default_value=strength
    out=[n for n in nt.nodes if n.type=='OUTPUT_WORLD']
    out=out[0] if out else nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(bg.outputs[0],out.inputs[0]); return w
def clay(objs, col=(0.45,0.45,0.47)):
    m=bpy.data.materials.new("clay"); m.use_nodes=True
    b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=0.6
    for o in objs:
        o.data.materials.clear(); o.data.materials.append(m)
        for p in o.data.polygons: p.material_index=0
