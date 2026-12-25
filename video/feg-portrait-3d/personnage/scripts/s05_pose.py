import bpy, sys, math, numpy as np
sys.path.insert(0,"personnage/scripts")
import rlib as R
from poselib import *
W=R.W
r=bpy.data.objects["Human.rig"]; body=bpy.data.objects["Human"]
for pb in r.pose.bones: pb.rotation_mode='QUATERNION'
# --- bassin et colonne : poids sur la jambe droite (x<0 en repere MPFB), bassin qui bascule a gauche
rot(r,'root',(0,1,0),1.8)            # cote gauche (+x) plus bas
root=r.pose.bones['root']; root.matrix=Matrix.Translation((-0.022,0.0,-0.006))@root.matrix; upd()
rot(r,'spine05',(0,1,0),-1.6); rot(r,'spine03',(0,1,0),-1.6); rot(r,'spine02',(0,1,0),-0.6)
rot(r,'spine02',(1,0,0),1.5); rot(r,'spine01',(1,0,0),2.5)      # dos legerement voute (age)
rot(r,'spine02',(0,0,1),-1.5)
# --- jambes : chevilles moins ecartees, pied gauche un peu en avant et ouvert
ik2(r,'upperleg01.R','lowerleg01.R','foot.R',(-0.128,0.004,0.0765),(-0.10,-1,0))
ik2(r,'upperleg01.L','lowerleg01.L','foot.L',(0.150,-0.045,0.0765),(0.22,-1,0))
def flat(side,toe,out):
    h=head(r,'foot.'+side); t=head(r,'toe1-1.'+side); d=t-h
    # remet le pied a son inclinaison de repos puis l'oriente
    rb=r.data.bones['foot.'+side].matrix_local.to_quaternion(); cur=r.pose.bones['foot.'+side].matrix.to_quaternion()
    rotw(r,'foot.'+side, rb@cur.inverted())
    d=head(r,'toe3-1.'+side)-head(r,'foot.'+side); ang=math.degrees(math.atan2(d.x,-d.y))
    rot(r,'foot.'+side,(0,0,1),(out-ang))
flat('R','',-11); flat('L','',17)
# --- bras
for s,sg in (('L',1),('R',-1)):
    rot(r,'clavicle.'+s,(0,1,0),sg*4.5); 
hL=head(r,'upperarm01.L'); hR=head(r,'upperarm01.R')
ik2(r,'upperarm01.L','lowerarm01.L','wrist.L',(hL.x+0.108,hL.y-0.105,hL.z-0.512),(0.55,1,0.0))
ik2(r,'upperarm01.R','lowerarm01.R','wrist.R',(hR.x-0.098,hR.y-0.050,hR.z-0.525),(-0.45,1,0.0))
# --- mains relachees : paume vers la cuisse et un peu vers l'arriere, doigts mi-flechis, inegaux
# repere MPFB : face -Y, arriere +Y, gauche +X
palm_to(r,'L',(-0.86,0.50,0)); palm_to(r,'R',(0.80,0.60,0))
hand_dir(r,'L',(-0.02,-0.10,-1),0.85); hand_dir(r,'R',(0.05,-0.04,-1),0.85)
palm_to(r,'L',(-0.86,0.50,0),(0,0,1)); palm_to(r,'R',(0.80,0.60,0),(0,0,1))
fingers(r,'L',{2:(14,20,12),3:(20,26,14),4:(24,28,16),5:(27,26,16)},{2:3.0,3:0.8,4:-1.5,5:-5.0},((0.80,0.50,0.30),(0.93,0.18,0.28),(0.98,0.02,0.18)))
fingers(r,'R',{2:(18,26,14),3:(25,30,16),4:(29,32,18),5:(33,30,18)},{2:2.5,3:0.6,4:-1.2,5:-4.0},((0.78,0.48,0.38),(0.92,0.15,0.34),(0.97,0.00,0.22)))
# --- tete : regard vers sa gauche, leger port vers l'avant
rot(r,'neck01',(1,0,0),2); rot(r,'neck01',(0,0,1),5); rot(r,'neck03',(0,0,1),5); rot(r,'head',(0,0,1),6); rot(r,'head',(0,1,0),-1.5); rot(r,'head',(1,0,0),-2)
for n in ('wrist.L','wrist.R','foot.L','foot.R','lowerarm01.L','lowerarm01.R','upperarm01.L','upperarm01.R','head'): print(n,[round(v,3) for v in head(r,n)])
bpy.ops.wm.save_as_mainfile(filepath=W+"/blend/s05_pose.blend")
# rendu argile du corps seul
bpy.data.objects["Human.toigo_male_suit_3"].hide_render=True; bpy.data.objects["Human.shoes04"].hide_render=True
for m in body.modifiers:
    if m.type=='MASK' and m.name.startswith('Delete'): m.show_render=False
R.cyc(12); R.world((0.8,0.85,1.0),0.25); R.clay([body],(0.5,0.42,0.38))
R.area("key",(2.6,2.4,2.6),(0,0,1.2),0.8,200); R.area("fill",(-3,2.0,1.6),(0,0,1.0),2.0,40)
R.shoot(R.camera("back",(0,6,1.0),(0,0,0.93),ortho=3.45),W+"/out/t05_back.png")
R.shoot(R.camera("side",(6,0,1.0),(0,0,0.93),ortho=3.45),W+"/out/t05_side.png")
R.shoot(R.camera("tq",(3.6,4.4,1.4),(0,0,1.0),ortho=2.2),W+"/out/t05_tq.png")
for m in body.modifiers:
    if m.type=='MASK' and m.name=='Hide helpers': pass
sub=body.modifiers.new('S','SUBSURF'); sub.render_levels=1; sub.levels=1
R.shoot(R.camera("hL",(0.9,1.3,0.95),(0.27,-0.14,0.88),ortho=0.55),W+"/out/t05_hL.png")
R.shoot(R.camera("hR",(-0.3,1.8,0.95),(-0.32,-0.07,0.86),ortho=0.55),W+"/out/t05_hR.png")
