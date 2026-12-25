import numpy as np, json, sys, time, argparse
sys.path.insert(0,"personnage/scripts")
import xpbd as X, sdf as SD
from pattern import curve, length, Panel, resample, inside
from scipy.spatial import Delaunay, cKDTree
W="work_human"
ap=argparse.ArgumentParser(); ap.add_argument('--h',type=float,default=1.6); ap.add_argument('--out',default='pant'); ap.add_argument('--sub',type=int,default=25); ap.add_argument('--fr',type=int,default=150); ap.add_argument('--B',type=float,default=14e-6); ap.add_argument('--knee',type=float,default=55); ap.add_argument('--yld',type=float,default=0.16); ap.add_argument('--rate',type=float,default=0.06); a=ap.parse_args(); h=a.h
F=np.load(W+"/data/form.npz"); org=F['org'];hs=float(F['h']); sh=np.load(W+"/data/shoes_sdf.npz"); phiS,orgS,hS=sh['phi'].copy(),sh['org'],float(sh['h']); phiS[:,:,int((0.125-orgS[2])/hS):]=0.05
Xg=org[0]+hs*np.arange(F['torso'].shape[0]); ins=F['body']<0
XX=Xg[:,None,None]*np.ones(ins.shape); mid=0.018
legR=SD.mask_sdf(ins&(XX>mid),hs,1.3); legL=SD.mask_sdf(ins&(XX<=mid),hs,1.3)
js=json.load(open(W+"/data/joints.json")); J={k:np.array(q) for k,q in js['head'].items()}
PL={}
for sn,mk in (('R',ins&(XX>mid)),('L',ins&(XX<=mid))):
    Kn=J['lowerleg01.'+sn];d_=J['foot.'+sn]-J['upperleg01.'+sn];d_/=np.linalg.norm(d_);PL[sn]=X.split_limb(mk,hs,org,Kn,d_,0.064,SD)
I3=np.eye(3);Z3=np.zeros(3);sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def knee(sn,deg):
    c,q=np.cos(np.radians(-deg)),np.sin(np.radians(-deg));R=np.array([[1,0,0],[0,c,-q],[0,q,c]]);Kn=J['lowerleg01.'+sn]+np.array([0,-0.012,0]);return R,Kn-R@Kn
ZT=0.870; LB=85.7; LF=84.2            # longueur dos / devant depuis la ceinture simulee
g=lambda v:np.interp(v,[-85,-70,-57,-37,-17,-7,0],[43.5,45.0,47.5,51.5,59.5,64.5,65.5])
class CPanel(Panel):
    def mesh_c(s,h):
        """maillage avec ligne de pli u=0 imposee"""
        B=[];k=0
        for nm,c in s.edges:
            N=s.n.get(nm) or max(2,int(round(length(c)/h))); 
            if nm in('bas','haut') and N%2: N+=1
            s.n[nm]=N; r=resample(c,N); B.append(r[:-1]); s.idx[nm]=np.arange(k,k+N+1); k+=N
        B=np.vstack(B); nb=len(B); s.idx[s.edges[-1][0]][-1]=0
        yb=np.interp(0,resample(dict(s.edges)['bas'],200)[:,0],resample(dict(s.edges)['bas'],200)[:,1]); yt=0.0
        m=int(round((yt-yb)/h)); L=np.stack([np.zeros(m-1),np.linspace(yb,yt,m+1)[1:-1]],1); nl=len(L); s.crease=np.arange(nb,nb+nl)
        lo,hi=B.min(0),B.max(0); dy=h*np.sqrt(3)/2; G=[]
        for j,y in enumerate(np.arange(lo[1],hi[1]+dy,dy)): xs=np.arange(np.floor(lo[0]/h)*h-(j%2)*h/2,hi[0]+h,h); G.append(np.stack([xs,np.full_like(xs,y)],1))
        G=np.vstack(G); G=G[inside(B,G)]; dense=np.vstack([resample(c,int(length(c)/h*4)) for _,c in s.edges]); G=G[cKDTree(dense).query(G)[0]>0.62*h]; G=G[np.abs(G[:,0])>0.76*h]
        P=np.vstack([B,L,G]); nf=nb+nl
        for it in range(26):
            T=Delaunay(P).simplices; c=P[T].mean(1); T=T[inside(B,c)]; p=P[T[:,1]]-P[T[:,0]];q=P[T[:,2]]-P[T[:,0]]; ar=p[:,0]*q[:,1]-p[:,1]*q[:,0]; T[ar<0]=T[ar<0][:,::-1]; T=T[np.abs(ar)>1e-3*h*h]
            if it==25: break
            S=np.zeros_like(P);C=np.zeros(len(P))
            for i,j in((0,1),(1,2),(2,0)): np.add.at(S,T[:,i],P[T[:,j]]);np.add.at(S,T[:,j],P[T[:,i]]);np.add.at(C,T[:,i],1);np.add.at(C,T[:,j],1)
            Q=S/np.maximum(C,1)[:,None]; D=0.6*(Q[nf:]-P[nf:]); P[nf:]+=D; bad=np.abs(P[nf:,0])<0.6*h; P[nf:][bad]-=D[bad]
        s.P=P;s.T=T;s.nb=nb; return s
def leg_panel(back):
    k=0.54 if back else 0.46; L=LB if back else LF; vs=np.array([0,-7,-17,-37,-57,-70,-(LB+LF)/2])
    r=curve([(k*g(v)/2,v) for v in vs]); l=curve([(-k*g(v)/2,v) for v in vs]); mid_=(LB+LF)/2; d=(L-mid_)
    w=k*g(-mid_)/2; bas=curve([(-w,-mid_),(-w*0.5,-mid_-d*0.8),(0,-mid_-d),(w*0.5,-mid_-d*0.8),(w,-mid_)]); w0=k*g(0)/2
    return CPanel('dos' if back else 'dev',[('bas',bas),('droite',r[::-1]),('haut',curve([(w0,0),(-w0,0)])),('gauche',l)],'pantalon')
def sgn_ridge():
    x=np.array([[0,0,0],[0,1,0],[-1,.5,-.5],[1,.5,-.5]],float); H=np.array([[0,1,2,3]]) # arete +y, normales +z, crete convexe
    # triangles : (a,b,c) avec c a gauche -> normale +z ; oppose d a droite
    return X.dihedral(x,H.astype(np.int32))[0]
sr=np.sign(sgn_ridge())
def run(sd):
    pb,pf=leg_panel(True),leg_panel(False); n=int(round(length(dict(pb.edges)['droite'])/h))
    for p in(pb,pf): p.n['droite']=n;p.n['gauche']=n;p.mesh_c(h)
    P=np.vstack([pb.P,pf.P]);nbk=len(pb.P);T=np.vstack([pb.T,pf.T+nbk]).astype(np.int32);pid=np.r_[np.zeros(nbk,int),np.ones(len(pf.P),int)]
    # dos vu de dos : u>0 = droite du spectateur (+X) ; devant vu de face : u>0 = -X
    S=np.r_[np.stack([pb.idx['droite'],pf.idx['gauche'][::-1]+nbk],1),np.stack([pb.idx['gauche'],pf.idx['droite'][::-1]+nbk],1)].astype(np.int32)
    sn='R' if sd==1 else 'L'; top=np.array([0.125,0.022,ZT]) if sd==1 else np.array([-0.088,0.024,ZT]); an=J['foot.'+sn]; bot=np.array([an[0],an[1]+0.012,0.0])
    def place(u,v,pid,zfun):
        gg=g(v)*0.01; frac=np.where(pid==0,(u*0.01)/gg,0.5-(-(u*0.01))/gg)   # fraction de tour : 0=arriere, .25=+X ,.5=avant
        ph=2*np.pi*frac; z=zfun(v); t=np.clip((ZT-z)/ZT,0,1)[:,None]; c=top*(1-t)+bot*t; ax=np.interp(t[:,0],[0,.4,1],[0.099,0.088,0.070]);by=np.interp(t[:,0],[0,.4,1],[0.115,0.095,0.074]); by_=by
        e=2/2.2; x=np.stack([c[:,0]+ax*np.sign(np.sin(ph))*np.abs(np.sin(ph))**e, c[:,1]-by_*np.sign(np.cos(ph))*np.abs(np.cos(ph))**e, z],1); return x
    # comprime le bas de jambe au-dessus de la chaussure au depart
    zf=lambda v: np.where(v>-45,ZT+v*0.01, ZT-0.45-(-45-v)*0.01*0.74)
    x=place(P[:,0],P[:,1],pid,zf)
    PM=P*0.01; p0,p1,p2=PM[T[:,0]],PM[T[:,1]],PM[T[:,2]]; D=np.stack([p1-p0,p2-p0],2); det=D[:,0,0]*D[:,1,1]-D[:,0,1]*D[:,1,0]; Bi=np.stack([D[:,1,1],-D[:,0,1],-D[:,1,0],D[:,0,0]],1)/det[:,None]; Ar=np.abs(det)/2
    mass=np.zeros(len(P));np.add.at(mass,T.ravel(),np.repeat(Ar/3*0.30,3));mass[mass<=0]=np.median(mass)
    par=np.arange(len(P))
    def fi(i):
        while par[i]!=i: par[i]=par[par[i]];i=par[i]
        return i
    for p,q in S:
        p,q=fi(p),fi(q)
        if p!=q: par[max(p,q)]=min(p,q)
    rep=np.array([fi(i) for i in range(len(P))]);cnt=np.bincount(rep,minlength=len(P));ma=np.bincount(rep,weights=mass,minlength=len(P)); xa=np.zeros_like(x);np.add.at(xa,rep,x*mass[:,None]);x=(xa/np.maximum(ma,1e-12)[:,None])[rep]
    Tw=rep[T].astype(np.int32);used=cnt>0;inv=np.where(used,1/np.maximum(ma,1e-12),0.0)
    rim=np.unique(rep[np.r_[pb.idx['haut'],pf.idx['haut']+nbk]]); inv[rim]=0
    tc=P[T].mean(1); Bt=np.full(len(T),a.B); Bt[tc[:,1]<-80]=60e-6
    H,TT,bd=X.hinges(Tw,len(P)); pt=pid[T[:,0]]; same=pt[TT[:,0]]==pt[TT[:,1]]
    Lh=np.linalg.norm(x[H[:,0]]-x[H[:,1]],axis=1); Lh=np.maximum(Lh,0.6*h*0.01); K=np.minimum(Bt[TT[:,0]],Bt[TT[:,1]])*3*Lh**2/(Ar[TT[:,0]]+Ar[TT[:,1]]); rest=np.zeros(len(H))
    # pli marque : aretes le long de u=0
    onc=(np.abs(P[H[:,0],0])<1e-6)&(np.abs(P[H[:,1],0])<1e-6)&same; vmid=0.5*(P[H[:,0],1]+P[H[:,1],1]); amp=np.interp(vmid,[-85,-60,-40,-20,0],[1.5,1.4,1.2,1.0,0.6]); rest[onc]=sr*amp[onc]; K[onc]=np.maximum(K[onc]*22,1.3e-3*h/0.8); print("aretes de pli",onc.sum(),"signe",sr)
    K[~same]*=1.3
    ku=np.full(len(T),1800.0);kv=np.full(len(T),2600.0);ks=np.full(len(T),45.0)
    phi=legR if sd==1 else legL; use=used&(inv>0); off=np.full(len(P),0.0045); offS=np.full(len(P),0.0035); dt=1/60/a.sub; v=np.zeros_like(x); t0=time.time(); rv=PM.copy(); comp=pid.copy(); nogo=~used; vals=np.zeros(0)
    dmin=min(0.007,0.72*h*0.01)
    crease=np.ones(len(H),bool); crease[onc]=False; st=(I3,Z3); t1,t2=a.fr*0.4,a.fr*0.4+90
    for fr in range(a.fr+90):
        pr=X.build_pairs(x,rv,np.zeros(len(P),int)+pid,0.0095,0.010,0.020,3000000,nogo); damp=10 if fr<t1 else 4
        for q in range(a.sub):
            f_=fr+(q+1)/a.sub-t1-(0 if sd==1 else 4); kn=a.knee*(1.0 if sd==1 else 0.85)*(sm(f_/32)-sm((f_-40)/42)); new=knee(sn,kn)
            xp=x.copy(); v[:,2]-=9.81*dt*(inv>0); v*=1-damp*dt; sp=np.linalg.norm(v,axis=1);m=sp>3.0;v[m]*=(3.0/sp[m])[:,None]; x=x+v*dt*(inv>0)[:,None]
            X.s_strain(x,inv,Tw,Bi,ku,kv,ks,Ar,dt); X.s_bend(x,inv,H,K,rest,dt); X.s_pairs(x,xp,inv,pr,dmin,0.25)
            X.s_sdf_rigid(x,xp,use,off,PL[sn][0],org,hs,0.30,0.10,I3,Z3,I3,Z3); X.s_sdf_rigid(x,xp,use,off,PL[sn][1],org,hs,0.30,0.05,*new,*st); X.s_sdf_rigid(x,xp,use,offS,phiS,orgS,hS,0.18,-1.0,*new,*st); st=new
            if kn<=0.0: m=use&(x[:,2]<0.004); x[m,2]=0.004
            v=(x-xp)/dt
        if t1<=fr<t2: rest=X.plast(x,H,rest,a.yld,a.rate,0.9,crease)
        if fr%50==49: print(sn,fr+1,round(time.time()-t0,1),"s v",round(float(np.linalg.norm(v[used],axis=1).mean()),4),"paires",len(pr),flush=True)
    return x[rep],T,Tw,rep,P,pid
xs=[];ts=[];uv=[];pd=[];tw=[];rp=[];sd_=[];k=0
for sd in (1,-1):
    x,T,Tw,rep,P,pid=run(sd); xs.append(x);ts.append(T+k);tw.append(Tw+k);rp.append(rep+k);uv.append(P);pd.append(pid);sd_+= [sd]*len(P);k+=len(P)
np.savez(W+"/data/%s.npz"%a.out,v=np.vstack(xs),t=np.vstack(ts),tw=np.vstack(tw),rep=np.hstack(rp),uv=np.vstack(uv),pid=np.hstack(pd),side=np.array(sd_),h=h); print("pantalon",k,"sommets",len(np.vstack(ts)),"triangles")
