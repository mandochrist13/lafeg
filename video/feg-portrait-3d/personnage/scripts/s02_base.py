import bpy, sys, os, math, time
from mathutils import Vector
B3D="."; W=B3D+"/work_human"; DL=B3D+"/dl"
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
t0=time.time()
macro={"gender":1.0,"age":0.76,"muscle":0.66,"weight":0.82,"proportions":0.6,"height":0.55,"cupsize":0.5,"firmness":0.5,
       "race":{"asian":0.0,"caucasian":0.0,"african":1.0}}
bm=HumanService.create_human(mask_helpers=True,detailed_helpers=True,extra_vertex_groups=True,feet_on_ground=True,scale=0.1,macro_detail_dict=macro)
print("basemesh",bm.name,len(bm.data.vertices),"dims",bm.dimensions[:])
for n,w in [("measure-neck-circ-incr",0.35),("measure-shoulder-dist-incr",0.25),("stomach-pregnant-incr",0.22),("neck-back-scale-depth-incr",0.25),("measure-waist-circ-incr",0.35),("head-scale-horiz-incr",0.12),("neck-scale-horiz-incr",0.3)]:
    p=TargetService.target_full_path(n); print(n,p)
    TargetService.load_target(bm,p,weight=w,name=n)
rig=HumanService.add_builtin_rig(bm,"default")
print("rig",rig.name,len(rig.data.bones))
suit=HumanService.add_mhclo_asset(DL+"/suits01/clothes/toigo_male_suit_3/toigo_male_suit_3.mhclo",bm,asset_type="Clothes",subdiv_levels=1,material_type="MAKESKIN")
shoes=HumanService.add_mhclo_asset(DL+"/sysassets/clothes/shoes04/shoes04.mhclo",bm,asset_type="Clothes",subdiv_levels=1,material_type="MAKESKIN")
HumanService.set_character_skin(DL+"/sysassets/skins/old_african_male/old_african_male.mhmat",bm,skin_type="ENHANCED_SSS")
print("suit",len(suit.data.vertices),"shoes",len(shoes.data.vertices))
for o in bpy.data.objects: print(o.name,o.type,o.parent.name if o.parent else None,[ (m.name,m.type) for m in o.modifiers],[round(x,3) for x in o.dimensions])
bpy.ops.wm.save_as_mainfile(filepath=W+"/blend/s02_base.blend")
print("bones:", [b.name for b in rig.data.bones])
print("t",time.time()-t0)
