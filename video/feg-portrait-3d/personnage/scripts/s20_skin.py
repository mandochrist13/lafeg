# fige le corps pose, garde tete+cou+haut du buste et mains, repere final (face +Y, 1,78 m)
import bpy, sys, numpy as np, bmesh
sys.path.insert(0,"personnage/scripts")
from mathutils import Matrix
W="work_human"
d=np.load(W+"/data/body.npz"); s=float(d['scale']); z0=float(d['z0'])
body=bpy.data.objects["Human"]
for m in body.modifiers:
    if m.type=='MASK' and m.name.startswith('Delete'): m.show_viewport=False
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); e=body.evaluated_get(dg)
me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg)
M=Matrix.Translation((0,0,-z0*s))@Matrix.Rotation(np.pi,4,'Z')@Matrix.Scale(s,4); me.transform(M@body.matrix_world); me.update()
print("uv",[u.name for u in me.uv_layers],"groupes",len(body.vertex_groups),"mat",[m.name for m in me.materials])
vg={g.index:g.name for g in body.vertex_groups}; n=len(me.vertices); co=np.empty(n*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)
hand=np.zeros(n)
for v in me.vertices:
    for g in v.groups:
        nm=vg.get(g.group,'')
        if nm.startswith(('wrist','metacarpal','finger','lowerarm02')): hand[v.index]+=g.weight
print("z min/max",co[:,2].min(),co[:,2].max())
def part(name,keep):
    m=me.copy(); m.name=name; bm=bmesh.new(); bm.from_mesh(m); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not keep[v.index]],context='VERTS'); bm.to_mesh(m); bm.free()
    m.polygons.foreach_set("use_smooth",[True]*len(m.polygons)); o=bpy.data.objects.new(name,m); print(name,len(m.vertices),len(m.polygons)); return o
heads=part('Tete',co[:,2]>1.44); hands=part('Mains',hand>0.35)
for o in list(bpy.data.objects):
    if o.name not in ('Tete','Mains'): bpy.data.objects.remove(o,do_unlink=True)
for o in (heads,hands): bpy.context.scene.collection.objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=W+"/blend/s20_skin.blend")
for m in bpy.data.materials: print(m.name,[ (x.type,x.image.name if x.type=='TEX_IMAGE' and x.image else '') for x in m.node_tree.nodes][:12] if m.node_tree else None)
print([ (i.name,i.size[:],i.filepath) for i in bpy.data.images])
