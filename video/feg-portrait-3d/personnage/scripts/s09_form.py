import numpy as np, json, sys, time
sys.path.insert(0,"personnage/scripts")
import sdf as S
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from skimage import measure
W="work_human"
d=np.load(W+"/data/body.npz"); v=d['bv'];t=d['bt']; js=json.load(open(W+"/data/joints.json")); J={k:np.array(q) for k,q in js['head'].items()}; JT={k:np.array(q) for k,q in js['tail'].items()}
h=0.005; org=np.array([-0.40,-0.22,-0.01]); shape=(172,96,362); t0=time.time()
phi,ins=S.mesh_sdf(v,t,org,h,shape); print("sdf corps",round(time.time()-t0,1),"s volume L",ins.sum()*h**3*1000)
X=org[0]+h*np.arange(shape[0]);Y=org[1]+h*np.arange(shape[1]);Z=org[2]+h*np.arange(shape[2])
def seg(P,a,b):
    ab=b-a; s=np.clip(((P-a)@ab)/(ab@ab),0,1); return np.linalg.norm(P-(a+s[:,None]*ab),axis=1)
idx=np.argwhere(ins); P=org+idx*h
# etiquette bras/tronc : plan d'emmanchure au-dessus de l'aisselle, sinon composante la plus proche des os du bras
lab=np.zeros(len(P),np.int8)
cx=0.5*(J['upperarm01.L'][0]+J['upperarm01.R'][0]); print("axe epaules x",cx)
for s,sg,l in (('R',1,1),('L',-1,2)):
    A=J['upperarm01.'+s];E=J['lowerarm01.'+s];Wr=J['wrist.'+s];Hd=JT['metacarpal2.'+s]
    da=np.minimum(np.minimum(seg(P,A,E),seg(P,E,Wr)),seg(P,Wr,Wr+(Hd-Wr)*2.5))
    # distance au tronc : segments thorax lateraux
    T1=np.array([cx+sg*0.09,0.01,1.40]);T2=np.array([cx+sg*0.09,0.02,1.10]);T3=np.array([cx+sg*0.10,0.02,0.90]);T4=J['lowerleg01.'+s]
    dt=np.minimum(np.minimum(seg(P,T1,T2),seg(P,T2,T3)),seg(P,T3,T4))
    n=np.array([sg*1.0,0.0,-0.10]); n/=np.linalg.norm(n); pl=(P-(A+np.array([-sg*0.012,0,0])))@n
    low=P[:,2]<A[2]-0.10
    arm=np.where(low,(da-0.052)<(dt-0.095),pl>0)&((P[:,0]-cx)*sg>0.08)&(P[:,2]<1.56)
    lab[arm]=l
arms={1:np.zeros(shape,bool),2:np.zeros(shape,bool)}; tor=np.zeros(shape,bool)
for l in (1,2): q=idx[lab==l]; arms[l][q[:,0],q[:,1],q[:,2]]=True
q=idx[lab==0]; tor[q[:,0],q[:,1],q[:,2]]=True
def biggest(m):
    L,n=ndi.label(m); c=np.bincount(L.ravel()); c[0]=0; return L==c.argmax()
tor=biggest(tor); arms={l:biggest(a) for l,a in arms.items()}
# --- epaulettes : surface cible de l'epaule construite
XX,YY,ZZ=np.meshgrid(X,Y,Z,indexing='ij')
pads=np.zeros(shape,bool); info={}
for s,sg,l in (('R',1,1),('L',-1,2)):
    zsh=J['upperarm01.'+s][2]
    zn=1.553 ; ze=zsh+0.082           # hauteur au point d'encolure et en bout d'epaule (epaulette)
    o=(XX-cx)*sg; o0=0.080;o1=0.228
    zl=zn+(ze-zn)*np.clip((o-o0)/(o1-o0),0,1.2)-0.006*np.sin(np.pi*np.clip((o-o0)/(o1-o0),0,1))   # legere courbe concave
    hw=0.088; dy=np.clip(np.abs(YY-0.002)/hw,0,1); zs=zl-0.105*(1-np.sqrt(np.maximum(0,1-dy**2.0)))
    olim=np.interp(ZZ,[1.30,1.36,1.42,1.47,1.52],[0.178,0.205,0.222,0.2285,0.2285])
    zs=zs-0.014*np.exp(-((o-o0)/0.022)**2)
    p=(o>0.07)&(o<olim)&(np.abs(YY-0.002)<hw)&(ZZ<zs)&(ZZ>1.30); pads|=p; info[s]=(zn,ze)
form=tor|pads
# comble les creux du buste (entoilage) : fermeture morphologique au-dessus des hanches
def closing(m,r):
    dil=ndi.distance_transform_edt(~m)*h<=r
    return (ndi.distance_transform_edt(dil)*h>r)|m
cl=closing(form,0.05)
zz=ZZ; form=np.where((zz>0.90)&(zz<1.56),cl,form)
phiT=S.mask_sdf(form,h,1.0); sm=ndi.gaussian_filter(phiT,2.6); w=np.clip((ZZ-0.95)/0.10,0,1)*np.clip((1.57-ZZ)/0.03,0,1); phiT=(phiT*(1-w)+sm*w).astype(np.float32)
phiA={l:S.mask_sdf(a,h,1.5) for l,a in arms.items()}
phiB=ndi.gaussian_filter(phi,0.8)
np.savez(W+"/data/form.npz",org=org,h=h,torso=phiT,armR=phiA[1],armL=phiA[2],body=phiB.astype(np.float32),cx=cx)
def iso(f,name):
    a,b,_,_=measure.marching_cubes(f,0.0,step_size=1); a=org+a*h; np.savez(W+"/data/iso_%s.npz"%name,v=a,t=b[:,::-1]); print(name,len(a),a.min(0).round(3),a.max(0).round(3))
iso(phiT,"torso"); iso(phiA[1],"armR"); iso(phiA[2],"armL"); print("total",round(time.time()-t0,1),"s",info)
