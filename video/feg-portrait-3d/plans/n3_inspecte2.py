import sys;sys.path.insert(0,'tools')
from finish import *
p,cj,f,x0,x1,y0,y1=sys.argv[1],sys.argv[2],int(sys.argv[3]),*map(int,sys.argv[4:8])
E=read_exr(p);cam=load_cam(cj,f);o=np.asarray(cam["matrix"],np.float32)[:3,3]
P=np.where(np.abs(E["pos"]).sum(-1)>1e-3,np.linalg.norm(E["pos"]-o,axis=-1),900)
M=E["mist"]*900
s=max(1,(x1-x0)//22)
np.set_printoptions(linewidth=250,suppress=True,precision=1)
print("mist");print(M[y0:y1:s,x0:x1:s]);print("pos");print(P[y0:y1:s,x0:x1:s]);print("alpha");print(E["alpha"][y0:y1:s,x0:x1:s])
v=lambda D:(np.clip(np.log(np.maximum(D,.3)/.3)/np.log(3000),0,1)*255).astype(np.uint8)
cv2.imwrite("epreuves/n3/prof.jpg",np.vstack([v(M),v(P)]))
