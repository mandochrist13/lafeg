import bpy, sys, numpy as np, json
sys.path.insert(0,"personnage/scripts")
from poselib import *
W="work_human"
r=bpy.data.objects["Human.rig"]; body=bpy.data.objects["Human"]; shoes=bpy.data.objects["Human.shoes04"]
for m in body.modifiers:
    if m.type=='MASK' and m.name.startswith('Delete'): m.show_viewport=False
for m in shoes.modifiers:
    if m.type=='SUBSURF': m.show_viewport=False
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
def grab(o):
    e=o.evaluated_get(dg); me=e.to_mesh(); n=len(me.vertices); co=np.empty(n*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)
    M=np.array(o.matrix_world); co=co@M[:3,:3].T+M[:3,3]
    me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get("vertices",t)
    return co,t.reshape(-1,3)
bv,bt=grab(body); sv,st=grab(shoes)
z0=sv[:,2].min(); z1=bv[:,2].max(); s=1.78/(z1-z0); print("sole",z0,"top",z1,"scale",s, "pied nu min", bv[:,2].min())
def T(v): v=np.asarray(v,float); return np.stack([-v[...,0]*s,-v[...,1]*s,(v[...,2]-z0)*s],-1)
np.savez(W+"/data/body.npz",bv=T(bv),bt=bt,sv=T(sv),st=st,scale=s,z0=z0)
J={b.name:T(np.array((r.matrix_world@b.head)[:])).tolist() for b in r.pose.bones}
JT={b.name:T(np.array((r.matrix_world@b.tail)[:])).tolist() for b in r.pose.bones}
json.dump({"head":J,"tail":JT},open(W+"/data/joints.json","w"))
for k in ('head','neck01','spine01','clavicle.L','clavicle.R','upperarm01.L','upperarm01.R','lowerarm01.L','lowerarm01.R','wrist.L','wrist.R','upperleg01.L','upperleg01.R','lowerleg01.L','lowerleg01.R','foot.L','foot.R'): print(k,np.round(J[k],3))
print("body verts",len(bv),"tris",len(bt),"shoes",len(sv),len(st))
