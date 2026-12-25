import bpy, sys, math
sys.path.insert(0,"personnage/scripts")
import rlib as R, decor
a=sys.argv[sys.argv.index('--')+1:]; pre=a[0]; cams=a[1].split(','); spp=int(a[2]) if len(a)>2 else 24; haze=(a[3]=='1') if len(a)>3 else False; expo=float(a[4]) if len(a)>4 else 0.0; pw=float(a[5]) if len(a)>5 else 1.0; mode=a[6] if len(a)>6 else 'door'
R.cyc(spp)
import os
if os.environ.get('CLES'):
    for o in bpy.data.collections['HOMME'].objects:
        if o.type=='MESH' and o.data.shape_keys:
            for k in o.data.shape_keys.key_blocks[1:]: k.value=float(os.environ['CLES'])

fill=float(a[7]) if len(a)>7 else 30.0; rotz=math.radians(float(a[8])) if len(a)>8 else 0.0
from mathutils import Matrix
if rotz:
    bpy.data.objects['HOMME_controle'].rotation_euler=(0,0,rotz)
AS=float(a[11]) if len(a)>11 else 2.6; AP=float(a[12]) if len(a)>12 else 1.0; FG=float(a[9]) if len(a)>9 else 1.5; FD=float(a[10]) if len(a)>10 else 1.2
if mode=='door':
    decor.door(haze=haze,power=pw); R.area("appoint",(-3.4,-3.4,3.4),(0,0,1.2),AS,fill*AP,(0.80,0.88,1.0)); R.area('fenG',(-4.6,1.0,2.3),(0,0,1.2),1.1,fill*FG,(0.86,0.92,1.0),2.6); R.area('fenD',(4.6,1.3,2.3),(0,0,1.2),1.1,fill*FD,(1.0,0.86,0.70),2.6); R.area("chaud",(4.2,-1.5,2.2),(0,0,1.2),1.2,fill*0.35,(1.0,0.72,0.45))
else: # studio neutre pour controler les formes
    decor.view(0); R.world((0.75,0.82,1.0),0.25); R.area("key",(-2.6,-2.0,3.0),(0,0,1.1),0.7,260); R.area("rim",(2.5,2.6,2.4),(0,0,1.2),0.8,320); R.area("fill",(3,-2.5,1.4),(0,0,1.0),2.0,40)
decor.view(expo)
C={'z_tache':((0.10,-2.75,1.42),(0.262,0.0,1.175),420),'z_tache2':((0.02,-1.6,1.25),(0.255,0.02,1.175),200),'z_coudeD':((0.10,-2.75,1.30),(0.27,0,1.15),200),'z_coudeG':((-0.6,-2.6,1.25),(-0.21,0.02,1.17),190),'z_epD':((0.5,-2.6,1.75),(0.18,0,1.42),170),'z_epG':((-0.4,-2.6,1.75),(-0.12,0,1.42),170),'F1':((0.32,-4.9,0.90),(0.16,0,1.04),43),'F2':((0.05,-3.5,1.38),(0.03,0,1.30),60),'F3':((0.10,-2.75,1.42),(0.07,0,1.405),60),'a_profG':((-4.2,-0.3,1.45),(0,0,1.15),62),'a_face34':((-2.6,3.4,1.5),(0,0,1.2),62),'a_bas':((0.6,-2.4,0.25),(0.03,0,1.05),40),'a_haut':((0.5,-2.6,3.2),(0.03,0,1.25),55),'a_profD':((4.2,-0.5,1.45),(0,0,1.15),62),'a_gros':((-0.5,-1.1,1.55),(-0.08,0,1.44),85),'or1':((-1.1,-0.9,1.68),(-0.02,0.05,1.65),115),'or2':((1.0,-1.1,1.68),(0.09,0.05,1.65),115),'or3':((0.03,-1.5,1.66),(0.035,0,1.64),130),'or4':((-1.5,-0.35,1.62),(-0.02,0.08,1.62),100),'tqB':((0.0,-3.6,1.42),(-0.02,0,1.28),62),'dosA':((0.10,-5.2,0.95),(0.10,0,1.08),46),'tqA':((0.0,-3.6,1.42),(0.08,0,1.28),62),'tailleA':((0.05,-2.9,1.45),(0.06,0,1.40),60),'pied':((-0.35,-1.6,0.30),(0.0,0,0.10),70),'oreille':((-0.9,-1.3,1.70),(-0.01,0.05,1.64),100),'main2':((-1.0,-1.5,1.0),(-0.25,0.12,0.87),110),'fente':((-0.9,-1.7,1.05),(-0.07,-0.05,0.92),90),'crane':((0.10,-1.5,1.70),(0.03,0,1.62),95),'dos':((0.30,-4.6,1.20),(0.05,0,0.93),43),'tq':((-2.7,-3.3,1.50),(0.02,0,1.20),70),'tqd':((2.7,-3.3,1.50),(0.04,0,1.20),70),'taille':((0.22,-2.7,1.52),(0.03,0,1.39),62),'nuque':((-0.35,-1.9,1.62),(0.03,0,1.55),85),'bas':((-1.0,-2.6,0.35),(0.0,0,0.35),60),'main':((-1.6,-2.2,1.05),(-0.2,0.05,0.98),90),'col':((0.6,-1.5,1.72),(0.03,0,1.50),85)}
for c in cams: l,t,f=C[c]; cam=R.camera('cam_'+c,l,t,f); R.shoot(cam,W:=R.W+"/out/%s_%s.png"%(pre,c))
