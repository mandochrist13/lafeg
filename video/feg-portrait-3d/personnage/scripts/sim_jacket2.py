import numpy as np, json, sys, time, argparse
sys.path.insert(0,"personnage/scripts")
import xpbd as X, jacket_pat as JP, sdf as SD
from scipy.spatial import cKDTree
W="work_human"
ap=argparse.ArgumentParser(); A_=ap.add_argument
A_('--h',type=float,default=1.6);A_('--out',default='veste');A_('--sub',type=int,default=24);A_('--B',type=float,default=18e-6);A_('--Bup',type=float,default=45e-6);A_('--lift',type=float,default=26);A_('--fwd',type=float,default=10);A_('--mu',type=float,default=0.22);A_('--set',type=int,default=70);A_('--sleevelong',type=float,default=0.0);A_('--elb',type=float,default=70);A_('--yld',type=float,default=0.16);A_('--rate',type=float,default=0.05);A_('--lim',type=float,default=0.9);A_('--cyc',type=int,default=2)
a=ap.parse_args(); h=a.h; sub=a.sub; dt=1/60/sub; t0=time.time()
F=np.load(W+"/data/form.npz"); org=F['org']; hs=float(F['h']); cx=float(F['cx']); js=json.load(open(W+"/data/joints.json")); J={k:np.array(q) for k,q in js['head'].items()}
cuff=JP.CUFF-a.sleevelong
b,s,f,mt,mu_=JP.back(),JP.side(),JP.front(),JP.top_sleeve(cuff=cuff),JP.under_sleeve(cuff=cuff); R=lambda L:max(3,int(round(L/h)))
def same(p,e,q,g): n=R(max(p.len(e),q.len(g))); p.n[e]=n; q.n[g]=n
same(b,'cote',s,'cote');same(b,'fente',s,'fente');same(s,'devant',f,'cote');same(b,'epaule',f,'epaule');same(mt,'arriere',mu_,'arriere');same(mt,'avant',mu_,'avant')
N3=[R(p.len('emm')) for p in (b,s,f)]; b.n['emm'],s.n['emm'],f.n['emm']=N3; N=sum(N3); Lt,Lu=mt.len('tete'),mu_.len('tete'); Nu=int(round(N*Lu/(Lt+Lu))); mt.n['tete']=N-Nu; mu_.n['tete']=Nu
for p in (b,s,f,mt,mu_): p.mesh(h)
right=[b,s,f,mt,mu_]; left=[p.mirrored(p.name) for p in right]
P=[];T=[];UV=[];pid=[];side=[];off={};k=0
for sd,ps in ((1,right),(-1,left)):
    for i,p in enumerate(ps): off[(sd,i)]=k; P.append(p.P); UV.append(p.P*[sd,1]); T.append(p.T+k); pid+=[i]*len(p.P); side+=[sd]*len(p.P); k+=len(p.P)
P=np.vstack(P);UV=np.vstack(UV);T=np.vstack(T).astype(np.int32);pid=np.array(pid);side=np.array(side);n=len(P); print("sommets",n,"triangles",len(T))
ix=lambda sd,i,e:(right if sd==1 else left)[i].idx[e]+off[(sd,i)]
S=[];lines={}
def sew(A,B): assert len(A)==len(B),(len(A),len(B)); S.extend(zip(A,B))
for sd in (1,-1):
    c='R' if sd==1 else 'L'
    sew(ix(sd,0,'cote'),ix(sd,1,'cote')[::-1]);sew(ix(sd,0,'fente'),ix(sd,1,'fente')[::-1]);sew(ix(sd,1,'devant'),ix(sd,2,'cote')[::-1]);sew(ix(sd,0,'epaule'),ix(sd,2,'epaule')[::-1]);sew(ix(sd,3,'arriere'),ix(sd,4,'arriere')[::-1]);sew(ix(sd,3,'avant'),ix(sd,4,'avant')[::-1])
    lines['cote_'+c]=ix(sd,0,'cote');lines['devant_'+c]=ix(sd,1,'devant');lines['epaule_'+c]=ix(sd,0,'epaule');lines['mar_'+c]=ix(sd,3,'arriere');lines['mav_'+c]=ix(sd,3,'avant');lines['fente_'+c]=ix(sd,0,'fente')
    lines['bas_'+c]=ix(sd,0,'hem');lines['basc_'+c]=ix(sd,1,'hem');lines['basd_'+c]=ix(sd,2,'hem');lines['poi_'+c]=ix(sd,3,'hem');lines['poib_'+c]=ix(sd,4,'hem');lines['enc_'+c]=ix(sd,0,'enc');lines['rev_'+c]=ix(sd,2,'revers')
arm={}
for sd in (1,-1):
    loop=np.r_[ix(sd,0,'emm')[::-1],ix(sd,1,'emm')[::-1],ix(sd,2,'emm')[::-1]];n1,n2,n3=N3;pos=np.r_[0:n1+1,n1:n1+n2+1,n1+n2:N+1]
    te=ix(sd,3,'tete');ic=int(np.argmax(UV[te][:,1]));sl=np.r_[te[ic:],ix(sd,4,'tete'),te[:ic+1]];nt_=N-Nu;sp=np.r_[0:nt_-ic+1,nt_-ic:nt_-ic+Nu+1,nt_-ic+Nu:N+1]
    first={}
    for v_,p in zip(loop,pos): first.setdefault(p,v_)
    for v_,p in zip(sl,sp): S.append((first[p],v_))
    arm[sd]=(loop,sl);lines['emm_'+('R' if sd==1 else 'L')]=np.array([first[i] for i in range(N+1)])
sew(ix(1,0,'milieu'),ix(-1,0,'milieu'));sew(ix(1,2,'bouton'),ix(-1,2,'bouton'));lines['milieu']=ix(1,0,'milieu');S=np.array(S,np.int32)
# ---- placement
x=np.zeros((n,3));c0=np.array([0.028,0.030]);A0,B0=0.232,0.180;th=np.linspace(0,np.pi,2000);ex=2/2.5
el=np.stack([A0*np.abs(np.sin(th))**ex,-B0*np.sign(np.cos(th))*np.abs(np.cos(th))**ex],1);el_s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(el,axis=0),axis=1))];per=el_s[-1]
under=np.zeros(n,bool)
for sd in (1,-1):
    for i in range(3):
        m=(pid==i)&(side==sd);u=UV[m];uc=(11.0,28.0,45.5)[i];sarc=np.clip(uc/57.5*per+(u[:,0]-uc)*0.01,0,per);e=np.stack([np.interp(sarc,el_s,el[:,0]),np.interp(sarc,el_s,el[:,1])],1);z=1.30+0.0099*u[:,1]
        fac=np.ones(len(u))
        ell=np.stack([c0[0]+sd*e[:,0]*fac,c0[1]+e[:,1]*fac,z],1)
        wall=np.stack([cx+sd*(0.012+0.0098*u[:,0]),-0.138+0*z,z],1) if i==0 else (np.stack([cx+sd*(0.012+0.0098*(57.5-u[:,0])),0.200+0*z,z],1) if i==2 else ell)
        w=np.clip((u[:,1]+3)/8,0,1)[:,None];w=w*w*(3-2*w);x[m]=ell*(1-w)+wall*w
    sn='R' if sd==1 else 'L';S0,E,Wr=J['upperarm01.'+sn],J['lowerarm01.'+sn],J['wrist.'+sn];du=(S0-E)/np.linalg.norm(S0-E);dl=(Wr-E)/np.linalg.norm(Wr-E)
    for i in (3,4):
        m=(pid==i)&(side==sd);u=UV[m];bend=JP.axis(u[:,1],8.0)*(1 if i==3 else -1);uu=u[:,0]-bend;rr=np.interp(u[:,1],[-43.5,-15,0,18],[0.058,0.072,0.078,0.080]);ph=uu*0.01/rr+(0 if i==3 else np.pi);up=(u[:,1]-JP.ELB)*0.01
        ax=np.where(up[:,None]>0,E+du*np.maximum(up,0)[:,None],E+dl*np.maximum(-up,0)[:,None]);o=np.array([sd,0,0.0]);fr=np.array([0,1.0,0]);o=o-du*(o@du);o/=np.linalg.norm(o);fr=fr-du*(fr@du);fr=fr-o*(fr@o);fr/=np.linalg.norm(fr);x[m]=ax+rr[:,None]*(np.cos(ph)[:,None]*o+np.sin(ph)[:,None]*fr)
# ---- matiere
PM=P*0.01;p0,p1,p2=PM[T[:,0]],PM[T[:,1]],PM[T[:,2]];D=np.stack([p1-p0,p2-p0],2);det=D[:,0,0]*D[:,1,1]-D[:,0,1]*D[:,1,0];Bi=np.stack([D[:,1,1],-D[:,0,1],-D[:,1,0],D[:,0,0]],1)/det[:,None];Ar=np.abs(det)/2
rho=0.40;mass=np.zeros(n);np.add.at(mass,T.ravel(),np.repeat(Ar/3*rho,3));mass[mass<=0]=np.median(mass);nt=len(T);ku=np.full(nt,2200.0);kv=np.full(nt,3200.0);ks=np.full(nt,55.0)
tp=pid[T[:,0]];tc=UV[T].mean(1);Bt=np.full(nt,a.B);Bt[tp==2]=200e-6;ks[tp==2]=140
m=tp==0;Bt[m]=np.interp(tc[m,1],[-6,4,14],[a.B*1.3,a.Bup,a.Bup*2.0]);hemz=lambda v,H0,w:np.clip((H0+w-v)/w,0,1)
m=tp<=1;Bt[m]=np.maximum(Bt[m],np.where(tc[m,1]<JP.HEM+4,90e-6,0));m=tp>=3;Bt[m]=np.maximum(Bt[m],np.where(tc[m,1]<cuff+4,90e-6,0));m=(tp==3);Bt[m]=np.maximum(Bt[m],np.interp(tc[m,1],[8,13,18],[a.B,55e-6,110e-6]))
def hK(H,TT,L): return np.minimum(Bt[TT[:,0]],Bt[TT[:,1]])*3*L*L/(Ar[TT[:,0]]+Ar[TT[:,1]])
phiJ,phiT=F['jform'],F['torso'];PH={}
for sn,k_ in (('R','armR'),('L','armL')):
    dl_=J['wrist.'+sn]-J['lowerarm01.'+sn];dl_/=np.linalg.norm(dl_);du_=J['lowerarm01.'+sn]-J['upperarm01.'+sn];du_/=np.linalg.norm(du_);dm=dl_+du_;dm/=np.linalg.norm(dm);PH[sn]=X.split_limb(F[k_]<0,hs,org,J['lowerarm01.'+sn],dm,0.047,SD)
offT=np.full(n,0.0065);offA=np.interp(UV[:,1],[4,14],[0.006,0.0095]);body=pid<=2;slR=(pid>=3)&(side==1);slL=(pid>=3)&(side==-1);sl=pid>=3;upb=body&(UV[:,1]>8)
v=np.zeros_like(x);I3=np.eye(3)
def Rax(ax,deg):
    ax=np.asarray(ax,float);ax=ax/np.linalg.norm(ax);c,s_=np.cos(np.radians(deg)),np.sin(np.radians(deg));K_=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return I3*c+s_*K_+(1-c)*np.outer(ax,ax)
piv={s_:J['upperarm01.'+s_]+np.array([(-1 if s_=='R' else 1)*0.012,0,0.0]) for s_ in 'RL'}
def xf(sn,lift,fwd,elb):
    """transformations rigides (haut du bras, avant-bras) : lift = ecartement, fwd = vers l'avant, elb = flexion du coude"""
    sg=1 if sn=='R' else -1;Ru=Rax((0,1,0),-lift*sg)@Rax((1,0,0),fwd);pv=piv[sn];tu=pv-Ru@pv;E_=J['lowerarm01.'+sn];Re=Rax((1,-0.25*sg,0.10*sg),elb);Rf=Ru@Re;tf=pv+Ru@(E_-pv)-Rf@E_;return (Ru,tu),(Rf,tf)
Z3=np.zeros(3);state={'R':((I3,Z3),(I3,Z3)),'L':((I3,Z3),(I3,Z3))}
def step(frames,g,damp,seamk,maxd,T,H,K,rest_,inv,S,pair,ang=None,tag='',vmax=3.0,pl=None):
    global x,v,rest
    pr=np.zeros((0,2),np.int32)
    for fr in range(frames):
        if pair: pr=X.pairs_geo(x,nbg,cng,dmin*1.6,dmin*1.65,6000000,nogo,zone)
        for q in range(sub):
            xp=x.copy();v[:,2]-=g*dt*(inv>0);v*=max(0,1-damp*dt);sp=np.linalg.norm(v,axis=1);m=sp>vmax;v[m]*=(vmax/sp[m])[:,None];x=x+v*dt*(inv>0)[:,None]
            X.s_strain(x,inv,T,Bi,ku,kv,ks,Ar,dt);X.s_bend(x,inv,H,K,rest,dt)
            if S is not None: X.s_seam(x,inv,S,seamk,dt,maxd)
            X.s_target(x,inv,napeI,napeP,napeK,dt)
            if att is not None: X.s_attach(x,inv,att,attL,3000.0,dt)
            if pair: X.s_pairs(x,xp,inv,pr,dmin,0.2)
            X.s_sdf(x,xp,body,offT,phiJ,org,hs,a.mu,0.0);X.s_sdf(x,xp,sl,offT*0+0.004,phiT,org,hs,a.mu,1.40)
            for sn,us in (('R',slR),('L',slL)):
                new=state[sn] if ang is None else xf(sn,*ang(fr+(q+1)/sub,sn));ubk=upb&(side==(1 if sn=='R' else -1))
                for (R_,t_),(Rq,tq),ph,zm in ((new[0],state[sn][0],PH[sn][0],1.42),(new[1],state[sn][1],PH[sn][1],0.0)):
                    X.s_sdf_rigid(x,xp,us,offA,ph,org,hs,a.mu,0.0,R_,t_,Rq,tq)
                X.s_sdf_rigid(x,xp,ubk,offA,PH[sn][0],org,hs,a.mu,1.42,*new[0],*state[sn][0]);state[sn]=new
            v=(x-xp)/dt
        if pl is not None: rest=X.plast(x,H,rest,pl[0],pl[1],pl[2],pl[3])
        if fr%30==29 or fr==frames-1:
            gg=np.linalg.norm(x[S[:,0]]-x[S[:,1]],axis=1)*1000 if S is not None else np.zeros(1);print(tag,fr+1,"t",round(time.time()-t0,1),"s v",round(float(np.linalg.norm(v[inv>0],axis=1).mean()),4),"couture max",round(gg.max(),1),"paires",len(pr),flush=True)
        if np.isnan(x).any(): raise SystemExit("NaN")
nape=np.array([ix(1,0,'milieu')[0],ix(-1,0,'milieu')[0]]); assert UV[nape][:,1].min()>20,UV[nape]
napeI=nape.astype(np.int64);napeP=np.array([[cx,-0.0475,1.520]]*2);napeK=np.full(2,200.0)
H,TT,_=X.hinges(T,n);K=hK(H,TT,np.linalg.norm(PM[H[:,0]]-PM[H[:,1]],axis=1));inv=1/mass;rest=np.zeros(len(H));nogo=np.zeros(n,bool);att=None;attL=None
step(20,0.0,25,60.0,0.0004,T,H,K,rest,inv,S,False,tag='montage1');step(60,0.0,18,2000.0,0.0012,T,H,K,rest,inv,S,False,tag='montage2')
# ---- soudure
par=np.arange(n)
def fi(i):
    while par[i]!=i: par[i]=par[par[i]];i=par[i]
    return i
for p,q in S:
    p,q=fi(p),fi(q)
    if p!=q: par[max(p,q)]=min(p,q)
rep=np.array([fi(i) for i in range(n)]);cnt=np.bincount(rep,minlength=n);ma=np.bincount(rep,weights=mass,minlength=n);xa=np.zeros_like(x);np.add.at(xa,rep,x*mass[:,None]);x=(xa/np.maximum(ma,1e-12)[:,None])[rep]
Tw=rep[T].astype(np.int32);used=cnt>0;inv=np.where(used,1/np.maximum(ma,1e-12),0.0);v[:]=0
Hw,TTw,bd=X.hinges(Tw,n);Lw=np.maximum(np.linalg.norm(x[Hw[:,0]]-x[Hw[:,1]],axis=1),0.6*h*0.01);Kw=hK(Hw,TTw,Lw);xs=((tp[TTw[:,0]]>=3)!=(tp[TTw[:,1]]>=3));Kw[xs]*=0.35;oth=(~xs)&(tp[TTw[:,0]]!=tp[TTw[:,1]]);Kw[oth]*=2.0
rest=np.zeros(len(Hw));napeI=np.unique(rep[nape]).astype(np.int64);napeP=napeP[:len(napeI)];napeK=napeK[:len(napeI)]
# geodesique : longueurs au repos
ptr,Jx,LL=X.graph(Tw,n,x);nbg,cng=X.geo_near(ptr,Jx,LL,n,0.024,160 if h<1 else 90);nogo=~used;zone=np.zeros(n,np.int64)
for bit,sd in ((1,1),(2,-1)):
    for i in range(5):
        m=np.where((pid==i)&(side==sd))[0];e=ix(sd,i,'emm' if i<3 else 'tete');zone[m[cKDTree(UV[e]).query(UV[m])[0]<4.5]]|=bit
zr=np.zeros(n,np.int64);np.bitwise_or.at(zr,rep,zone);zone=zr
dmin=min(0.0065,0.80*h*0.01);offT=np.where(under,0.0045,offT)
body&=used;slR&=used;slL&=used;sl&=used;upb&=used
sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def ang(fr,sn):
    k=1.0 if sn=='L' else 0.85;o_=0 if sn=='L' else 5;cyc=int(fr//80);t_=fr-80*cyc-o_;u=sm(t_/26)-sm((t_-32)/36);w=(1.0,0.72,0.5)[min(cyc,2)];fw=(1.0,-0.35,0.6)[min(cyc,2)]
    return a.lift*k*u*w,a.fwd*k*u*fw,a.elb*k*u*(1.0,0.8,0.9)[min(cyc,2)]
thp=pid[Tw[:,0]*0+T[:,0]];crease=(~xs)&(thp[TTw[:,0]]!=2)&(thp[TTw[:,1]]!=2)
step(12,9.81,8,1,0,Tw,Hw,Kw,rest,inv,None,True,tag='pose')
if a.cyc>0: step(80*a.cyc,9.81,4,1,0,Tw,Hw,Kw,rest,inv,None,True,ang,tag='mouvement',pl=(a.yld,a.rate,a.lim,crease))
step(a.set,9.81,3.5,1,0,Tw,Hw,Kw,rest,inv,None,True,tag='repos')
print("angles de repos p50/p90/p99",np.percentile(np.abs(rest),[50,90,99]).round(3))
x=x[rep];np.savez(W+"/data/%s.npz"%a.out,v=x,t=T,tw=Tw,rep=rep,uv=UV,pid=pid,side=side,h=h,under=under,**{'L_'+k_:v_ for k_,v_ in lines.items()})
e=np.linalg.norm(x[Tw[:,0]]-x[Tw[:,1]],axis=1)/np.linalg.norm(PM[T[:,0]]-PM[T[:,1]],axis=1);print("etirement p1/p50/p99",np.percentile(e,[1,50,99]).round(3),"duree",round(time.time()-t0,1))
