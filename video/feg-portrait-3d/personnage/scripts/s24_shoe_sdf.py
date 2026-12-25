import numpy as np, sys
sys.path.insert(0,"personnage/scripts")
import sdf as S
from scipy import ndimage as ndi
W="work_human"; O=np.load(W+"/data/objets.npz"); org=np.array([-0.26,-0.16,-0.01]);h=0.0025;shape=(212,200,60); m=np.zeros(shape,bool)
for s in 'RL':
    g=O['tige_%s__v'%s].reshape(46,21,3); g=ndi.zoom(g,(10,8,1),order=1)
    for z in np.linspace(0,1,60): q=g.copy(); q[...,2]=g[...,2]*z; i=np.round((q.reshape(-1,3)-org)/h).astype(int); m[i[:,0],i[:,1],i[:,2]]=True
    v=O['semelle_%s__v'%s]; 
m=ndi.binary_closing(m,iterations=2); np.savez(W+"/data/shoes_sdf.npz",phi=S.mask_sdf(m,h,1.0),org=org,h=h); print("souliers",m.sum()*h**3*1e6,"cm3")
