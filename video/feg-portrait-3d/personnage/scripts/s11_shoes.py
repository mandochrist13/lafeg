import numpy as np, sys
sys.path.insert(0,"personnage/scripts")
import sdf as S
from scipy import ndimage as ndi
from skimage import measure
W="work_human"
d=np.load(W+"/data/body.npz"); v=d['sv'];t=d['st']; F=dict(np.load(W+"/data/form.npz")); org=F['org'];h=float(F['h']);shape=F['torso'].shape
print("chaussures",v.min(0).round(3),v.max(0).round(3))
# composantes : tige/semelle et chaussette
par=np.arange(len(v))
def f(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
for tri in t:
    a,b,c=map(f,tri); m=min(a,b,c); par[a]=par[b]=par[c]=m
r=np.array([f(i) for i in range(len(v))])
for k in np.unique(r): q=v[r==k]; print(len(q),q.min(0).round(3),q.max(0).round(3))
hh=0.0025; o2=np.array([-0.24,-0.16,-0.01]); sh=(208,176,76)
D=np.sqrt(S.band(v.astype(float),t.astype(np.int64),o2,hh,sh,0.012)); m=D<0.0035
m=ndi.binary_closing(m,iterations=3); m=ndi.binary_fill_holes(m)
for k in range(m.shape[2]): m[:,:,k]=ndi.binary_fill_holes(m[:,:,k])
m=ndi.binary_erosion(m,iterations=1); phi=S.mask_sdf(m,hh,1.2); np.savez(W+"/data/shoes_sdf.npz",phi=phi,org=o2,h=hh)
a,b,_,_=measure.marching_cubes(phi,0.0); np.savez(W+"/data/iso_shoes.npz",v=o2+a*hh,t=b[:,::-1]); np.savez(W+"/data/mesh_shoes.npz",v=v,t=t); print("iso",len(a))
