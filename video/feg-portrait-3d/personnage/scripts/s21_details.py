# col du veston, col et poignets de chemise, boutons, lunettes, souliers -> npz (v, quads f, uv cm)
import numpy as np, json, sys
from scipy.ndimage import map_coordinates, gaussian_filter1d
from scipy.spatial import cKDTree
W="work_human"
vn=sys.argv[1] if len(sys.argv)>1 else 'veste_g'
F=np.load(W+"/data/form.npz"); org=F['org']; hs=float(F['h']); phiB=F['body'].astype(float); D=np.load(W+"/data/%s.npz"%vn); V=D['v']; Tw=D['tw']
js=json.load(open(W+"/data/joints.json")); J={k:np.array(q) for k,q in js['head'].items()}
def phi(X,f=phiB): return map_coordinates(f,((X-org)/hs).T,order=1,mode='nearest')
def grad(X,f=phiB):
    e=0.004; g=np.stack([(phi(X+e*np.eye(3)[i],f)-phi(X-e*np.eye(3)[i],f))/(2*e) for i in range(3)],1); return g/np.maximum(np.linalg.norm(g,axis=1),1e-9)[:,None]
def proj(X,off,f=phiB,it=12):
    X=X.copy(); off=np.broadcast_to(off,len(X))
    for _ in range(it): X-=(phi(X,f)-off)[:,None]*grad(X,f)*0.9
    return X
nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
sst=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# --- surface du veston : points denses + normales
fn=np.cross(V[Tw[:,1]]-V[Tw[:,0]],V[Tw[:,2]]-V[Tw[:,0]]); N=np.zeros_like(V); [np.add.at(N,Tw[:,i],fn) for i in range(3)]; N=nrm(N); used=np.unique(Tw)
# orientation : vers l'exterieur du buste
s_=np.mean(np.sum(N[used]*grad(V[used],F['torso'].astype(float)),1)[(V[used][:,2]>1.1)&(V[used][:,2]<1.4)&(D['pid'][used]==0)]); print("orientation normales veste",round(s_,2)); 
if s_<0: N=-N
b=np.array([[1/3,1/3,1/3],[2/3,1/6,1/6],[1/6,2/3,1/6],[1/6,1/6,2/3]]); m=(V[Tw][:,:,2].mean(1)>1.36)&(D['pid'][Tw[:,0]]<=3); Tn=Tw[m]
Pd=np.vstack([np.einsum('j,ijk->ik',w,V[Tn]) for w in b]+[V[used]]); Nd=nrm(np.vstack([np.einsum('j,ijk->ik',w,N[Tn]) for w in b]+[N[used]])); kd=cKDTree(Pd)
def dj(X):
    d,i=kd.query(X,k=4); w=1/np.maximum(d,1e-5)**2; w/=w.sum(1,keepdims=True); s=np.einsum('ijk,ijk->ij',X[:,None]-Pd[i],Nd[i]); return (w*s).sum(1),nrm((w[:,:,None]*Nd[i]).sum(1)),d[:,0]
def outline(M,th,Nrm,capn=5,taper=None):
    """M (s,k,3) ligne moyenne, epaisseur th -> contour ferme (s,m,3) ; extremite k=-1 arrondie"""
    if taper is not None:
        e=np.linspace(0,1,M.shape[1])[None,:,None]; tt=th*(1-(1-taper)*np.clip((e-0.55)/0.45,0,1)); A=M+Nrm*tt/2; B=M-Nrm*tt/2; tan=nrm(M[:,-1]-M[:,-2]); h_=tt[:,-1]/2
        # arete vive : deux boucles serrees puis bout plat legerement bombe
        cap=[M[:,-1]+Nrm[:,-1]*h_*0.98+tan*0.0004,M[:,-1]+tan*0.0007,M[:,-1]-Nrm[:,-1]*h_*0.98+tan*0.0004]; A2=np.concatenate([A[:,:-1],(M[:,-1]+Nrm[:,-1]*h_-tan*0.0006)[:,None],A[:,-1:]],1); B2=np.concatenate([B[:,:-1],(M[:,-1]-Nrm[:,-1]*h_-tan*0.0006)[:,None],B[:,-1:]],1)
        return np.concatenate([A2,np.stack(cap,1),B2[:,::-1]],1)
    A=M+Nrm*th/2; B=M-Nrm*th/2; tan=nrm(M[:,-1]-M[:,-2]); cap=[]
    for j in range(1,capn+1): a=np.pi*j/(capn+1); cap.append(M[:,-1]+th/2*(np.cos(a)*Nrm[:,-1]+np.sin(a)*tan))
    return np.concatenate([A,np.stack(cap,1),B[:,::-1]],1)
def loft(O,close_s=False,caps=True):
    s,m=O.shape[:2]; v=O.reshape(-1,3); f=[]
    for i in range(s if close_s else s-1):
        for j in range(m): a=i*m+j;b_=i*m+(j+1)%m;i2=(i+1)%s; f.append((a,b_,i2*m+(j+1)%m,i2*m+j))
    return v,np.array(f)
def uvgrid(O):
    s,m=O.shape[:2]; us=np.r_[0,np.cumsum(np.linalg.norm(np.diff(O.mean(1),axis=0),axis=1))]*100; vs=np.r_[0,np.cumsum(np.linalg.norm(np.diff(O[s//2],axis=0),axis=1))]*100
    return np.stack([np.repeat(us,m),np.tile(vs,s)],1)
out={}
# ================= col du veston
encR,encL=V[D['L_enc_R']][::-1],V[D['L_enc_L']][::-1]; revR,revL=V[D['L_rev_R']][::-1],V[D['L_rev_L']][::-1]
if np.linalg.norm(encR[0]-encL[0])>0.004: encR,encL=encR[::-1],encL[::-1]
def path(enc,rev): 
    p=np.vstack([enc,rev[1:]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; return s,p
SMAX=0.185; ds=0.004; n=int(SMAX/ds); sR,pR=path(encR,revR); sL,pL=path(encL,revL); g=np.linspace(0,SMAX,n+1)
R=np.stack([np.interp(g,sR,pR[:,i]) for i in range(3)],1); L=np.stack([np.interp(g,sL,pL[:,i]) for i in range(3)],1)
B=np.vstack([L[::-1],R[1:]]); S=np.r_[-g[::-1],g[1:]]; B=gaussian_filter1d(B,2.0,axis=0,mode='nearest'); ns=len(S); print("raccord epaule s",np.linalg.norm(np.diff(encR,axis=0),axis=1).sum())
aS=np.abs(S); ST=np.interp(aS,[0,.03,.06,.09,.11,.14,.185],[.031,.0305,.028,.022,.0185,.0150,.0110]); FL=np.interp(aS,[0,.06,.10,.13,.16,.185],[.0500,.0495,.0485,.0490,.0520,.0540])
up=np.array([0,0,1.0]); g0=grad(B); T=nrm(up-(g0@up)[:,None]*g0); dB=np.clip(phi(B),0.007,0.03); dT=0.0095+0.0015*sst(aS,.05,.11); dT=np.maximum(dT,dB*0.8*sst(aS,.12,.16))
ks=9; M=[]
for z in np.linspace(-0.15,1,ks):
    X=B+(z*ST)[:,None]*T; off=dB+(dT-dB)*np.clip(z,0,1); M.append(proj(X,off))
top=M[-1]; o=grad(top); t2=nrm(top-M[-3]); o=nrm(o-(o*t2).sum(1,keepdims=True)*t2); r=0.0034; C=top+r*o
for be in np.linspace(0,np.pi,8)[1:]: M.append(C+r*(-np.cos(be)*o+np.sin(be)*t2))
p=M[-1]; d=-t2.copy(); nstep=24; gap=0.0036
for i in range(nstep):
    st=(FL/nstep)[:,None]; d=nrm(d+0.10*(-0.75*up-0.25*t2)); q=p+st*d
    for _ in range(3):
        a,nn,dd=dj(q); pen=np.where(dd<0.03,np.maximum(gap-a,0),0); q=q+pen[:,None]*nn
    q=p+st*nrm(q-p); d=nrm(q-p); p=q; M.append(p)
M=np.stack(M,1); 
for _ in range(3):
    M=gaussian_filter1d(M,1.6,axis=0,mode='nearest'); M[:,ks+7:]=gaussian_filter1d(M[:,ks+7:],1.0,axis=1,mode='nearest')
    X=M[:,ks+7:].reshape(-1,3); a,nn,dd=dj(X); X=X+np.where(dd<0.03,np.maximum(gap*0.9-a,0),0)[:,None]*nn; M[:,ks+7:]=X.reshape(ns,-1,3)
ts=nrm(np.gradient(M,axis=0)); tk=nrm(np.gradient(M,axis=1)); Nm=nrm(np.cross(tk,ts)); mid=ns//2
# normale "exterieure" : au rabat elle doit s'eloigner du cou
if (Nm[mid,-5]*grad(M[mid,-5][None])[0]).sum()<0: Nm=-Nm
O=outline(M,0.0040,Nm,taper=0.68); v,f=loft(O); out['col_veste']=(v,f,uvgrid(O)); roll=M[:,ks+3]; print("col veste : pli CB",roll[mid].round(4),"cotes",roll[mid-24].round(4),roll[mid+24].round(4),"bas de rabat CB",M[mid,-1].round(4),"chute",M[mid,-1,2]-B[mid,2])
np.savez(W+"/data/roll.npz",roll=roll,S=S,base=B,edge=M[:,-1])
# ================= col de chemise : anneau autour du cou
K=96; ph=np.linspace(0,2*np.pi,K,endpoint=False); A0=np.array([0.0362,0.0308,1.5391]); A1=np.array([0.035,0.0444,1.6018]); ax=lambda z:A0+(A1-A0)*((z-A0[2])/(A1[2]-A0[2]))[:,None]
dirs=np.stack([np.sin(ph),-np.cos(ph),0*ph],1)                      # 0 = nuque, +X = droite
ra=np.arctan2(roll[:,0]-A0[0],-(roll[:,1]-A0[1])); back=np.abs(ra)<2.0; pw=np.where(ph>np.pi,ph-2*np.pi,ph); od=np.argsort(ra[back]); zr=np.interp(pw,ra[back][od],roll[back][od][:,2])
ex=0.0150+0.0012*np.sin(pw*1.3+0.6); zt=zr+ex; fr=sst(np.abs(pw),1.5,2.7); zt=zt*(1-fr)+1.530*fr; zt=gaussian_filter1d(zt,3,mode='wrap')
def ray(z,off):
    r=np.full(len(z),0.03); a=ax(z)
    for i in range(400):
        q=phi(a+r[:,None]*dirs); w=q<off; r=r+np.where(w,0.0005,0)
        if not w.any(): break
    return r
rows=[]; loose=0.0008+0.0022*sst(np.abs(pw),0.5,1.5)+0.0006*np.sin(3*pw+1.0)
for dz in np.linspace(-0.036,0,12): z=zt+dz; r=gaussian_filter1d(ray(z,0.0026)+loose,2.5,mode='wrap'); rows.append(ax(z)+r[:,None]*dirs)
top=rows[-1]; rr=0.0017; t2=nrm(rows[-1]-rows[-3]); C=top+rr*dirs
for be in np.linspace(0,np.pi,7)[1:]: rows.append(C+rr*(-np.cos(be)*dirs+np.sin(be)*t2))
for dz in np.linspace(0,-0.030,10)[1:]: z=zt+dz; r=gaussian_filter1d(ray(z,0.0026)+loose,2.5,mode='wrap')+2*rr+0.0006*(-dz/0.03); rows.append(ax(z)+r[:,None]*dirs)
M=np.stack(rows,1); ts=nrm(np.roll(M,-1,0)-np.roll(M,1,0)); tk=nrm(np.gradient(M,axis=1)); Nm=nrm(np.cross(tk,ts)); 
if (Nm[0,-3]*dirs[0]).sum()<0: Nm=-Nm
O=outline(M,0.0014,Nm); v,f=loft(O,close_s=True); out['col_chemise']=(v,f,uvgrid(O)); print("col chemise haut CB",M[0,14].round(4))
# ================= poignets de chemise
for sn,k,sg in (('R','armR',1),('L','armL',-1)):
    fA=F[k].astype(float); hem=V[np.r_[D['L_poi_'+sn],D['L_poib_'+sn]]]; Wr,Ha=J['wrist.'+sn],np.array(js['tail']['metacarpal2.'+sn]); El=J['lowerarm02.'+sn]; a=nrm(Wr-El); c0=hem.mean(0); K2=64; ph=np.linspace(0,2*np.pi,K2,endpoint=False)
    e1=nrm(np.cross(a,[0,1,0])); e2=np.cross(a,e1); dirs=np.cos(ph)[:,None]*e1+np.sin(ph)[:,None]*e2
    # bord du poignet : parallele a l'ourlet, 1,2 cm plus bas
    hs_=(hem-c0)@a; ha=np.arctan2((hem-c0)@e2,(hem-c0)@e1); od=np.argsort(ha); hh=np.interp(ph,np.r_[ha[od]-2*np.pi,ha[od],ha[od]+2*np.pi],np.tile(hs_[od],3)); hr=np.linalg.norm((hem-c0)-hs_[:,None]*a,axis=1); hr=np.interp(ph,np.r_[ha[od]-2*np.pi,ha[od],ha[od]+2*np.pi],np.tile(hr[od],3)); hh=gaussian_filter1d(hh,4,mode='wrap')
    def rad(t,off,c):
        r=np.full(K2,0.012)
        for i in range(160):
            X=c+t[:,None]*a+r[:,None]*dirs; w=phi(X,fA)<off; r+=np.where(w,0.0005,0)
            if not w.any(): break
        return r
    # centre : axe du poignet
    c=c0; ext=0.0125; rows=[]
    r_ref=np.minimum(gaussian_filter1d(rad(hh*0+ext,0.0065,c),5,mode='wrap'),gaussian_filter1d(hr,3,mode='wrap')-0.0045)
    for t in np.linspace(-0.04,ext,9): rows.append(c+(hh+t)[:,None]*a+(r_ref+0.0010*np.sin(2*ph+1))[:,None]*dirs)
    M=np.stack(rows,1); ts=nrm(np.roll(M,-1,0)-np.roll(M,1,0)); tk=nrm(np.gradient(M,axis=1)); Nm=nrm(np.cross(tk,ts)); Nm=np.where((Nm*dirs[:,None]).sum(2,keepdims=True)<0,-Nm,Nm)
    O=outline(M,0.0022,Nm); v,f=loft(O,close_s=True); out['poignet_'+sn]=(v,f,uvgrid(O)); print("poignet",sn,"rayon ourlet",hr.mean().round(4),"poignet",r_ref.mean().round(4), "marge mini",(hr-r_ref).min().round(4))
# ================= boutons de manche
UV=D['uv']; pid=D['pid']; side=D['side']; btn=[]
for sn,sg in (('R',1),('L',-1)):
    q=V[D['L_mar_'+sn]]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[::-1],axis=0),axis=1))]; 
    m=(pid==3)&(side==sg); Vm=V[m]; km=cKDTree(Vm); nm=N[D['rep']][m]
    for h_ in (0.036,0.0525,0.069,0.0855):
        p=np.array([np.interp(h_,s,q[::-1][:,i]) for i in range(3)]); i=km.query(p,k=30)[1]; dr=nrm(Vm[i].mean(0)-p); p2=p+0.012*dr; j=km.query(p2,k=6)[1]; n_=nrm(nm[j].mean(0)); p2=Vm[j].mean(0)+n_*0.0012; ax_=nrm(q[-1]-q[-6]); btn.append(np.r_[p2,n_,ax_])
np.savez(W+"/data/boutons.npz",b=np.array(btn))
np.savez(W+"/data/details.npz",**{k+'__'+a:x for k,(v,f,u) in out.items() for a,x in (('v',v),('f',f),('uv',u))}); print({k:(len(x[0]),len(x[1])) for k,x in out.items()})
