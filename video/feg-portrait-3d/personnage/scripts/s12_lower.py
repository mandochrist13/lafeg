# support de la basque : corps + pantalon simule
import numpy as np, sys
sys.path.insert(0,"personnage/scripts")
import sdf as S
from scipy import ndimage as ndi
W="work_human"; pn=sys.argv[1]
F=dict(np.load(W+"/data/form.npz")); org=F['org'];h=float(F['h']);shape=F['torso'].shape; p=np.load(W+"/data/%s.npz"%pn); v=p['v'];t=p['t']
Z=org[2]+h*np.arange(shape[2])
D=np.sqrt(S.band(v.astype(float),t.astype(np.int64),org,h,shape,0.012)); m=D<0.0045
base=F['torso']<0; low=base|m
for k in range(shape[2]):
    if 0.30<Z[k]<0.875: low[:,:,k]=ndi.binary_fill_holes(low[:,:,k])
up=F['torso']<0.0075; w=Z[None,None,:]>=0.868; low=np.where(w&(Z[None,None,:]<1.08),up,low)
low=ndi.binary_closing(low,iterations=2)
phi=S.mask_sdf(low,h,1.6); F['jform']=phi; np.savez(W+"/data/form.npz",**F); print("support veste ok",low.sum())
