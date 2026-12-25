import numpy as np, json, sys, time
sys.path.insert(0,"personnage/scripts")
import xpbd as X, jacket_pat as JP
W="work_human"
import argparse; ap=argparse.ArgumentParser(); ap.add_argument('--h',type=float,default=1.6); ap.add_argument('--out',default='veste'); ap.add_argument('--t1',type=float,default=1.0); ap.add_argument('--t2',type=float,default=1.5); ap.add_argument('--sub',type=int,default=20); a=ap.parse_args()
h=a.h; F=np.load(W+"/data/form.npz"); org=F['org']; hs=float(F['h']); cx=float(F['cx']); js=json.load(open(W+"/data/joints.json")); J={k:np.array(q) for k,q in js['head'].items()}
# ---------- panneaux
b,s,f,mt,mu=JP.back(),JP.side(),JP.front(),JP.top_sleeve(),JP.under_sleeve(); R=lambda L:max(3,int(round(L/h)))
n=R(b.len('cote')); b.n['cote']=n; s.n['cote']=n
n=R(s.len('devant')); s.n['devant']=n; f.n['cote']=n
n=R(b.len('epaule')); b.n['epaule']=n; f.n['epaule']=n
n=R(mt.len('arriere')); mt.n['arriere']=n; mu.n['arriere']=n; n=R(mt.len('avant')); mt.n['avant']=n; mu.n['avant']=n
N=[R(p.len('emm')) for p in (b,s,f)]; b.n['emm'],s.n['emm'],f.n['emm']=N; N=sum(N); Lt,Lu=mt.len('tete'),mu.len('tete'); Nu=int(round(N*Lu/(Lt+Lu))); mt.n['tete']=N-Nu; mu.n['tete']=Nu
for p in (b,s,f,mt,mu): p.mesh(h)
right=[b,s,f,mt,mu]; left=[p.mirrored(p.name) for p in right]
P=[];T=[];UV=[];pid=[];side=[];off={};k=0
for sd,ps in ((1,right),(-1,left)):
    for i,p in enumerate(ps): off[(sd,i)]=k; P.append(p.P); UV.append(p.P*[sd,1]); T.append(p.T+k); pid+= [i]*len(p.P); side+=[sd]*len(p.P); k+=len(p.P)
P=np.vstack(P);UV=np.vstack(UV);T=np.vstack(T).astype(np.int32);pid=np.array(pid);side=np.array(side); print("sommets",len(P),"triangles",len(T))
ix=lambda sd,i,e:(right if sd==1 else left)[i].idx[e]+off[(sd,i)]
# ---------- coutures
S=[]
def sew(A,B): assert len(A)==len(B),(len(A),len(B)); S.extend(zip(A,B))
for sd in (1,-1):
    sew(ix(sd,0,'cote'),ix(sd,1,'cote')[::-1]); sew(ix(sd,1,'devant'),ix(sd,2,'cote')[::-1]); sew(ix(sd,0,'epaule'),ix(sd,2,'epaule')[::-1])
    sew(ix(sd,3,'arriere'),ix(sd,4,'arriere')[::-1]); sew(ix(sd,3,'avant'),ix(sd,4,'avant')[::-1])
nS_body=len(S)
arm={}
for sd in (1,-1):
    loop=np.r_[ix(sd,0,'emm')[::-1],ix(sd,1,'emm')[::-1],ix(sd,2,'emm')[::-1]]; pos=np.r_[0:b.n['emm']+1,b.n['emm']:b.n['emm']+s.n['emm']+1,b.n['emm']+s.n['emm']:N+1]
    te=ix(sd,3,'tete'); ic=int(np.argmax(UV[te][:,1])); sl=np.r_[te[ic:],ix(sd,4,'tete'),te[:ic+1]]; nt=N-Nu; sp=np.r_[0:nt-ic+1,nt-ic:nt-ic+Nu+1,nt-ic+Nu:N+1]
    first={}
    for v,p in zip(loop,pos): first.setdefault(p,v)
    for v,p in zip(sl,sp): S.append((first[p],v))
    arm[sd]=(loop,sl)
sew(ix(1,0,'milieu'),ix(-1,0,'milieu')); sew(ix(1,2,'bouton'),ix(-1,2,'bouton'))
S=np.array(S,np.int32)
# ---------- placement initial autour du mannequin
x=np.zeros((len(P),3)); c0=np.array([0.028,0.030]); A0,B0=0.232,0.180
th=np.linspace(0,np.pi,2000); ex=2/2.5; el=np.stack([A0*np.abs(np.sin(th))**ex,-B0*np.sign(np.cos(th))*np.abs(np.cos(th))**ex],1); el_s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(el,axis=0),axis=1))]; per=el_s[-1]
for sd in (1,-1):
    for i in range(3):
        m=(pid==i)&(side==sd); u=UV[m]; uc=(11.0,28.0,45.5)[i]; sarc=uc/57.5*per+(u[:,0]-uc)*0.01; sarc=np.clip(sarc,0,per)
        e=np.stack([np.interp(sarc,el_s,el[:,0]),np.interp(sarc,el_s,el[:,1])],1); z=1.30+0.0099*u[:,1]
        ell=np.stack([c0[0]+sd*e[:,0],c0[1]+e[:,1],z],1)
        if i==0: wall=np.stack([cx+sd*(0.012+0.0098*u[:,0]),-0.138+0.0*z,z],1)
        elif i==2: wall=np.stack([cx+sd*(0.012+0.0098*(57.5-u[:,0])),0.200+0.0*z,z],1)
        else: wall=ell
        w=np.clip((u[:,1]+3)/8.0,0,1)[:,None]; w=w*w*(3-2*w); x[m]=ell*(1-w)+wall*w
    sn='R' if sd==1 else 'L'; S0,E,Wr=J['upperarm01.'+sn],J['lowerarm01.'+sn],J['wrist.'+sn]; du=(S0-E)/np.linalg.norm(S0-E); dl=(Wr-E)/np.linalg.norm(Wr-E)
    for i in (3,4):
        m=(pid==i)&(side==sd); u=UV[m]; bend=JP.axis(u[:,1],8.0)*(1 if i==3 else -1); uu=u[:,0]-bend; rr=np.interp(u[:,1],[-43.5,-15,0,18],[0.058,0.072,0.078,0.080]); ph=uu*0.01/rr+(0 if i==3 else np.pi)
        up=(u[:,1]-JP.ELB)*0.01; ax=np.where(up[:,None]>0,E+du*np.maximum(up,0)[:,None],E+dl*np.maximum(-up,0)[:,None]); o=np.array([sd,0,0.0]); fr=np.array([0,1.0,0]); d=du
        o=o-d*(o@d); o/=np.linalg.norm(o); fr=fr-d*(fr@d); fr=fr-o*(fr@o); fr/=np.linalg.norm(fr)
        x[m]=ax+rr[:,None]*(np.cos(ph)[:,None]*o+np.sin(ph)[:,None]*fr)
# ---------- matiere
PM=P*0.01
def tri_setup(T,PM):
    p0,p1,p2=PM[T[:,0]],PM[T[:,1]],PM[T[:,2]]; D=np.stack([p1-p0,p2-p0],2); det=D[:,0,0]*D[:,1,1]-D[:,0,1]*D[:,1,0]; Bi=np.empty((len(T),4)); Bi[:,0]=D[:,1,1]/det;Bi[:,1]=-D[:,0,1]/det;Bi[:,2]=-D[:,1,0]/det;Bi[:,3]=D[:,0,0]/det
    return Bi,np.abs(det)/2
Bi,Ar=tri_setup(T,PM); rho=0.42; mass=np.zeros(len(P)); np.add.at(mass,T.ravel(),np.repeat(Ar/3*rho,3)); mass[mass<=0]=np.median(mass); inv=1/mass
nt=len(T); ku=np.full(nt,2500.0); kv=np.full(nt,3500.0); ks=np.full(nt,70.0)
tp=pid[T[:,0]]; tc=UV[T].mean(1)
Bt=np.full(nt,40e-6); Bt[tp==2]=220e-6; Bt[(tp==0)&(tc[:,1]>4)]=130e-6; Bt[(tp<=2)&(tc[:,1]<JP.HEM+4.0)]=160e-6; Bt[(tp>=3)&(tc[:,1]<JP.CUFF+4.0)]=160e-6; Bt[(tp==3)&(tc[:,1]>12)]=90e-6
ks[tp==2]=160
def bend_setup(T,xr=None,seams=None):
    H,TT,bd=X.hinges(T,len(P)); return H,TT,bd
def hingeK(H,TT,T,pos2):
    L=np.linalg.norm(pos2[H[:,0]]-pos2[H[:,1]],axis=1); return np.minimum(Bt[TT[:,0]],Bt[TT[:,1]])*3*L*L/(Ar[TT[:,0]]+Ar[TT[:,1]])
H,TT,_=X.hinges(T,len(P)); K=hingeK(H,TT,T,PM); rest=np.zeros(len(H))
phiT,phiR,phiL=F['torso'],F['armR'],F['armL']; body=pid<=2; offT=np.full(len(P),0.007); offT[(pid<=2)&(UV[:,1]<-22)]=0.010; offA=np.full(len(P),0.006)
slR=(pid>=3)&(side==1); slL=(pid>=3)&(side==-1); sl=pid>=3
v=np.zeros_like(x); t0=time.time(); sub=a.sub; dt=1/60/sub
nape=np.r_[ix(1,0,'milieu')[-1 if UV[ix(1,0,'milieu')[-1]][1]>0 else 0],ix(-1,0,'milieu')[-1 if UV[ix(-1,0,'milieu')[-1]][1]>0 else 0]]
napeP=np.array([[cx,-0.052,1.512]]*2)
rest_uv=np.stack([PM[:,0]+0.0*pid,PM[:,1]],1); comp=pid*2+(side>0)
def step(frames,g,damp,seamk,maxd,T,H,K,rest,inv,S,pairs_on,vmax=3.0,tag=''):
    global x,v
    pr=np.zeros((0,2),np.int32)
    for fr in range(frames):
        if pairs_on:
            pr=X.build_pairs(x,rest_uv,comp_w,0.0125 if h>1 else 0.010,0.013,0.022,4000000,nogo)
        for q in range(sub):
            xp=x.copy(); v[:,2]-=g*dt*(inv>0); v*=max(0,1-damp*dt); sp=np.linalg.norm(v,axis=1); m=sp>vmax; v[m]*=(vmax/sp[m])[:,None]; x=x+v*dt*(inv>0)[:,None]
            X.s_strain(x,inv,T,Bi,ku,kv,ks,Ar,dt); X.s_bend(x,inv,H,K,rest,dt)
            if S is not None: X.s_seam(x,inv,S,seamk,dt,maxd)
            X.s_target(x,inv,napeI,napeP[:len(napeI)],np.full(len(napeI),200.0),dt)
            if pairs_on: X.s_pairs(x,xp,inv,pr,dmin,0.2)
            X.s_sdf(x,xp,body,offT,phiT,org,hs,0.18,0.0); X.s_sdf(x,xp,sl,offT*0+0.004,phiT,org,hs,0.18,1.40)
            X.s_sdf(x,xp,slR,offA,phiR,org,hs,0.18,0.0); X.s_sdf(x,xp,slL,offA,phiL,org,hs,0.18,0.0)
            v=(x-xp)/dt
        if fr%15==14 or fr==frames-1:
            g_=np.linalg.norm(x[S[:,0]]-x[S[:,1]],axis=1)*1000 if S is not None else np.zeros(1); print(tag,fr+1,"t",round(time.time()-t0,1),"s vmoy",round(float(np.linalg.norm(v,axis=1).mean()),4),"couture max/moy mm",round(g_.max(),1),round(g_.mean(),2),"paires",len(pr),flush=True)
napeI=nape.astype(np.int64); nogo=np.zeros(len(P),bool); comp_w=comp; dmin=0.0
x0=x.copy(); np.savez(W+"/data/%s_init.npz"%a.out,v=x,t=T)
# phase 1 : montage sans pesanteur, coutures tirees progressivement
step(20,0.0,25,60.0,0.0004,T,H,K,rest,inv,S,False,tag='montage1'); step(int(a.t1*60),0.0,18,2000.0,0.0012,T,H,K,rest,inv,S,False,tag='montage2')
# soudure
par=np.arange(len(P))
def fi(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
for p,q in S:
    p,q=fi(p),fi(q)
    if p!=q: par[max(p,q)]=min(p,q)
rep=np.array([fi(i) for i in range(len(P))]); cnt=np.bincount(rep,minlength=len(P)); xa=np.zeros_like(x); np.add.at(xa,rep,x*mass[:,None]); ma=np.bincount(rep,weights=mass,minlength=len(P)); x=np.where((cnt>0)[:,None],xa/np.maximum(ma,1e-12)[:,None],0)[rep]
Tw=rep[T].astype(np.int32); used=cnt>0; invw=np.where(used,1/np.maximum(ma,1e-12),0.0); v[:]=0
Hw,TTw,bd=X.hinges(Tw,len(P)); print("bord libre",len(bd))
Lw=np.linalg.norm(x[Hw[:,0]]-x[Hw[:,1]],axis=1); Kw=np.minimum(Bt[TTw[:,0]],Bt[TTw[:,1]])*3*np.maximum(Lw,0.6*h*0.01)**2/(Ar[TTw[:,0]]+Ar[TTw[:,1]])
xs=((tp[TTw[:,0]]>=3)!=(tp[TTw[:,1]]>=3)); Kw[xs]*=0.25   # couture d'emmanchure souple
restw=np.zeros(len(Hw)); napeI=np.unique(rep[nape]).astype(np.int64)
isl=np.isin(np.arange(len(P)),np.unique(rep[np.r_[arm[1][0],arm[-1][0]]])); 
from scipy.spatial import cKDTree
dA=cKDTree(P[np.r_[arm[1][0],arm[-1][0],arm[1][1],arm[-1][1]]]); nogo=(~used)
# zone exclue : a moins de 5 cm de la couture d'emmanchure (mesure sur le patron)
for sd in (1,-1):
    for i in range(5):
        m=(pid==i)&(side==sd); e=ix(sd,i,'emm' if i<3 else 'tete'); dd=cKDTree(UV[e]).query(UV[m])[0]; nogo[np.where(m)[0][dd<5.0]]=True
comp_w=np.where(pid<=2,0,1+pid*0+(side>0)); 
rest_uv=np.stack([PM[:,0]+0.0,PM[:,1]],1)
dmin=min(0.0095,0.75*h*0.01)
body=(pid<=2)&used; slR&=used; slL&=used; sl=sl&used
sleeve_pairs_ok=True
step(int(a.t2*60),9.81,8,1.0,0.0,Tw,Hw,Kw,restw,invw,None,True,tag='drape1'); step(int(a.t2*60),9.81,3,1.0,0.0,Tw,Hw,Kw,restw,invw,None,True,tag='drape2')
x=x[rep]; np.savez(W+"/data/%s.npz"%a.out,v=x,t=T,tw=Tw,rep=rep,uv=UV,pid=pid,side=side,arm=np.array([arm[1][0],arm[-1][0]]),h=h)
e=np.linalg.norm(x[Tw[:,0]]-x[Tw[:,1]],axis=1)/np.linalg.norm(PM[T[:,0]]-PM[T[:,1]],axis=1); print("etirement arete p1/p50/p99",np.percentile(e,[1,50,99]).round(3),"duree",round(time.time()-t0,1))
