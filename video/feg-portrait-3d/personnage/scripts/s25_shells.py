# maillages de rendu : dedoublement des fentes, repli interieur, distance aux coutures
import numpy as np, sys
from scipy.spatial import cKDTree
from skimage import measure
W="work_human"; vn,pn=sys.argv[1:3]
nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
def vnorm(v,t):
    fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); N=np.zeros_like(v); [np.add.at(N,t[:,i],fn) for i in range(3)]; return nrm(N)
def dense(p,k=6): return np.vstack([p[:-1]+(p[1:]-p[:-1])*i/k for i in range(k)]+[p[-1:]])
def dist(v,lines): return cKDTree(np.vstack([dense(l) for l in lines])).query(v)[0]
def bound(t):
    e=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); s=np.sort(e,1); u,i,c=np.unique(s,axis=0,return_index=True,return_counts=True); return e[i[c==1]]
def shell(v,t,uvc,seam,th,reach,mi_in=1,flip=False):
    """coque externe + repli interieur a moins de reach du bord"""
    N=vnorm(v,t); 
    if flip: N=-N; 
    be=bound(t); bv=np.unique(be); d=cKDTree(v[bv]).query(v)[0]; keep=(d[t]<reach).all(1); ti=t[keep]; n=len(v); iv=np.unique(np.r_[ti.ravel(),bv]); mp=-np.ones(n,int); mp[iv]=np.arange(len(iv))+n; vi=v[iv]-N[iv]*th
    F=[tuple(x) for x in t]+[tuple(x) for x in mp[ti][:,::-1]]+[(b,a,mp[a],mp[b]) for a,b in be]; uv=[uvc.reshape(-1,2),uvc[keep][:,::-1].reshape(-1,2)]
    pu={}; 
    for tr,uu in zip(t,uvc):
        for q,w in zip(tr,uu): pu[q]=w
    uv.append(np.array([[pu[b],pu[a],pu[a],pu[b]] for a,b in be]).reshape(-1,2)); mi=np.r_[np.zeros(len(t),int),np.full(len(ti),mi_in),np.zeros(len(be),int)]
    return np.vstack([v,vi]),F,np.vstack(uv),np.r_[seam,np.full(len(vi),0.03)],mi
# ---------------- veste
D=np.load(W+"/data/%s.npz"%vn); V=D['v'].copy(); T=D['tw'].copy().astype(int); T0=D['t']; UV=D['uv']; pid=D['pid']; side=D['side']; rep=D['rep']; uvc=UV[T0]; tp=pid[T0[:,0]]; ts=side[T0[:,0]]; N=vnorm(V,T)
extra=[];ex_uv=[]
for sn,sg,amp in (('R',1,0.0078),('L',-1,0.0052)):
    fl=rep[D['L_fente_'+sn]]; z=V[fl][:,2]; ztop=z.max(); q=V[fl]; kd=cKDTree(dense(q)); m=(tp==0)&(ts==sg); vb=np.unique(T[m]); dd=kd.query(V[vb])[0]; zz=V[vb][:,2]; w=np.clip((ztop+0.005-zz)/0.14,0,1)**0.8*np.exp(-(dd/0.020)**2); w=np.where(zz>ztop+0.004,0,w)
    # sous-patte : copie du dos sous 3,2 cm
    near=(cKDTree(q[z<ztop-0.002]).query(V[vb])[0]<0.034)&(zz<ztop+0.006); setn=set(vb[near]); tm=np.where(m)[0]; sel=[i for i in tm if all(k in setn for k in T[i])]
    new={}; base=len(V); 
    inner=set(fl.tolist())
    add=[]; 
    for k in setn:
        if k in inner: continue
        new[k]=base+len(add); add.append(V[k]-N[k]*(0.0022+0.0012*np.clip((ztop-V[k][2])/0.1,0,1)))
    ext=np.array([[new.get(k,k) for k in T[i]] for i in sel]); euv=uvc[sel]
    # deplace le pan dos vers l'exterieur, sommets de fente dedoubles
    dup={}; b2=base+len(add); 
    for k in fl:
        if V[k][2]<ztop-0.002 and k not in dup: dup[k]=b2+len(dup)
    Vdup=np.array([V[k]+N[k]*(0.0009+amp*w[np.where(vb==k)[0][0]]) for k in dup]); off=dict(zip(vb,w))
    for k in vb:
        if k not in dup: V[k]=V[k]+N[k]*amp*off[k]
    V=np.vstack([V,np.array(add),Vdup]); N=np.vstack([N,N[[k for k in setn if k not in inner]],N[list(dup)]])
    for i in tm: T[i]=[dup.get(k,k) for k in T[i]]
    extra.append(ext);ex_uv.append(euv); print("fente",sn,"sommets",len(dup),"sous-patte",len(ext))
Ta=np.vstack([T]+extra); uva=np.concatenate([uvc]+ex_uv); used=np.unique(Ta); mp=-np.ones(len(V),int); mp[used]=np.arange(len(used)); v=V[used]; t=mp[Ta]
L=lambda k:D['v'][D['L_'+k]]
sl=np.zeros(len(v),bool); sl[mp[np.unique(D['tw'][tp>=3])]]=True
tor=[L(k+s) for k in ('cote_','devant_','epaule_','emm_') for s in 'RL']+[L('milieu')]; slv=[L(k+s) for k in ('mar_','mav_','emm_') for s in 'RL']
sm=np.where(sl,dist(v,slv),dist(v,tor)); em=dist(v,[L('emm_R'),L('emm_L')]); sm=np.minimum(sm,np.where(em<0.002,0,1)); sm=np.minimum(sm,0.03)
# tete de manche : leger bourrelet du tailleur au-dessus de la couture d'emmanchure
NN=vnorm(v,t); st=lambda x,a_,b_:(lambda q:q*q*(3-2*q))(np.clip((x-a_)/(b_-a_),0,1)); ztop=st(v[:,2],1.385,1.46); f_=(em/0.010)*np.exp(1-em/0.010); f_=np.where(em>0.05,0,f_); v=v+NN*(np.where(sl,0.0036*f_,-0.0010*np.exp(-(em/0.012)**2)*(em<0.05))*ztop)[:,None]
r=shell(v,t,uva,sm,0.0023,0.05); np.savez(W+"/data/%s_r.npz"%vn,v=r[0],f=np.array([tuple(x)+(x[-1],)*(4-len(x)) for x in r[1]]),uv=np.vstack([u for u in [r[2]]]),seam=r[3],mi=r[4],bras=np.r_[sl,np.zeros(len(r[0])-len(sl),bool)],nx=len(sl)); print("veste",len(r[0]),len(r[1]))
# ---------------- pantalon
P=np.load(W+"/data/%s.npz"%pn); v=P['v'];t=P['tw'].astype(int);uvc=P['uv'][P['t']]; used=np.unique(t); mp=-np.ones(len(v),int); mp[used]=np.arange(len(used)); 
pd=P['pid'];sd=P['side']; tt=P['t']; tpv=pd[tt[:,0]]; sv=[]
for s in (1,-1):
    a=set(P['tw'][(tpv==0)&(sd[tt[:,0]]==s)].ravel()); b=set(P['tw'][(tpv==1)&(sd[tt[:,0]]==s)].ravel()); sv+=list(a&b)
sm=np.minimum(cKDTree(v[sv]).query(v[used])[0],0.03); v2=v[used];t2=mp[t]
# orientation vers l'exterieur
c=np.where(v2[:,:1]>0.018,0.127,-0.11); N=vnorm(v2,t2); s_=np.mean(N[:,0]*(v2[:,0]-c[:,0])+N[:,1]*(v2[:,1]-0.03)); fl=s_<0
if fl: t2=t2[:,::-1]; uvc=uvc[:,::-1]
lowz=v2[:,2]<0.35
r=shell(v2,t2,uvc,sm,0.0016,0.05); np.savez(W+"/data/%s_r.npz"%pn,v=r[0],f=np.array([tuple(x)+(x[-1],)*(4-len(x)) for x in r[1]]),uv=r[2],seam=r[3],mi=r[4]); print("pantalon",len(r[0]),len(r[1]),"retourne",fl)
# ---------------- assise et chemise : isosurfaces du buste
F=np.load(W+"/data/form.npz"); org=F['org'];h=float(F['h']); ph=F['torso']
for nm,lev,z0,z1 in (('assise',0.0045,0.825,1.10),('chemise',-0.004,0.95,1.528)):
    a,b,_,_=measure.marching_cubes(ph,lev,step_size=2); a=org+a*h; b=b[:,::-1]; zc=a[b][:,:,2]; k=(zc.min(1)>z0)&(zc.max(1)<z1); b=b[k]; u=np.unique(b); m=-np.ones(len(a),int); m[u]=np.arange(len(u)); a=a[u];b=m[b]; NN=vnorm(a,b); 
    q=a+NN*0.01; from_=((q-org)/h).round().astype(int); s_=np.mean(ph[tuple(np.clip(from_,0,np.array(ph.shape)-1).T)]>lev); 
    if s_<0.5: b=b[:,::-1]
    np.savez(W+"/data/%s_r.npz"%nm,v=a,f=np.c_[b,b[:,2]]); print(nm,len(a),len(b))
