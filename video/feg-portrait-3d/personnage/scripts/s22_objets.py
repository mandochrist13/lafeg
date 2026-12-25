# lunettes rondes + souliers richelieu (modelisation originale) -> npz
import numpy as np, json
W="work_human"
js=json.load(open(W+"/data/joints.json")); J={k:np.array(q) for k,q in js['head'].items()}; JT={k:np.array(q) for k,q in js['tail'].items()}
nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
H=np.load(W+"/data/head_mesh.npz"); hv=H['v']
out={}
def tube(P,rad,m=10,closed=False,flat=1.0,up=None,capr=True):
    """tube le long de P ; rad scalaire ou tableau ; flat = aplatissement selon le binormal"""
    P=np.asarray(P,float); n=len(P); rad=np.broadcast_to(rad,n); T=nrm(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else nrm(np.gradient(P,axis=0)); u=np.array([0,0,1.0]) if up is None else np.asarray(up,float)
    A=nrm(np.cross(T,u)); Bn=nrm(np.cross(A,T)); th=np.linspace(0,2*np.pi,m,endpoint=False); v=(P[:,None]+rad[:,None,None]*(np.cos(th)[None,:,None]*A[:,None]*flat+np.sin(th)[None,:,None]*Bn[:,None])).reshape(-1,3); f=[]
    for i in range(n if closed else n-1):
        i2=(i+1)%n
        for j in range(m): f.append((i*m+j,i2*m+j,i2*m+(j+1)%m,i*m+(j+1)%m))
    if not closed:
        k=len(v); v=np.vstack([v,P[0]-T[0]*rad[0]*0.6,P[-1]+T[-1]*rad[-1]*0.6])
        for j in range(m): f.append((k,j,(j+1)%m,(j+1)%m)); f.append((k+1,(n-1)*m+(j+1)%m,(n-1)*m+j,(n-1)*m+j))
    return v,f
def join(L):
    v=[];f=[];k=0
    for a,b in L: v.append(np.asarray(a)); f+= [tuple(int(q)+k for q in t) for t in b]; k+=len(a)
    return np.vstack(v),np.array(f)
def cr(P,n=40):
    from scipy.interpolate import CubicSpline
    P=np.asarray(P,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**0.6)]; return CubicSpline(s,P)(np.linspace(0,s[-1],n))
# ---- lunettes : repere de la tete d'apres les yeux
eL,eR=J['eye.L'],J['eye.R']; gL,gR=JT['eye.L'],JT['eye.R']; rx=nrm(eR-eL); fw=nrm(nrm(gL-eL)+nrm(gR-eR)); fw=nrm(fw-rx*(fw@rx)); upv=np.cross(rx,fw); upv=upv if upv[2]>0 else -upv
c=0.5*(eL+eR); ipd=np.linalg.norm(eR-eL); print("ecart pupillaire",ipd.round(4),"axe",rx.round(3),fw.round(3),upv.round(3))
rl=0.0235; hc=ipd/2+0.003; front=0.040; parts=[]; th=np.linspace(0,2*np.pi,56,endpoint=False); Cn={}
for sg in (1,-1):
    o=c+rx*sg*hc+fw*front-upv*0.004; Cn[sg]=o; tilt=nrm(upv-fw*0.12); a=nrm(rx-fw*sg*0.07); ring=o+rl*(np.cos(th)[:,None]*a+np.sin(th)[:,None]*tilt); parts.append(tube(ring,0.0017,8,True,up=fw))
br=cr([Cn[-1]+rx*(rl+0.0003)+upv*0.006,c+fw*(front+0.004)+upv*0.0075-upv*0.004,Cn[1]-rx*(rl+0.0003)+upv*0.006],14); parts.append(tube(br,0.0015,8,up=fw))
for sg in (1,-1):
    e=hv[H['f'][H['mi']==5].ravel()]; e=e[(e[:,0]-0.035)*sg>0]; root=e[(e[:,0]*sg).argsort()[:60]]      # attache de l'oreille
    top=e[e[:,2].argmax()]; back=e[e[:,1].argmin()]; low=e[e[:,2].argmin()]
    hinge=Cn[sg]+rx*sg*(rl+0.006)-fw*0.004+upv*0.007; side=nrm(rx*sg)
    # passe entre le haut du pavillon et le crane puis redescend derriere l'oreille
    q=hv[(np.abs(hv[:,2]-(top[2]+0.001))<0.012)&(np.abs(hv[:,1]-top[1])<0.02)&((hv[:,0]-0.035)*sg>0.05)]; xs=(q@side).max()
    P1=hinge; P0=Cn[sg]+rx*sg*(rl+0.0012)+upv*0.007+fw*0.0005
    base=root.mean(0); tp=np.array([base[0],top[1]-0.004,top[2]-0.0005])+side*0.0035
    bk=np.array([base[0],back[1]-0.0035,back[2]+0.004])+side*0.001; lw=np.array([base[0],back[1]+0.004,back[2]-0.017])+side*-0.002
    P=cr([P0,P1,hinge*0.5+tp*0.5+side*0.004,tp,bk,lw],60); rad=np.interp(np.linspace(0,1,60),[0,.08,.6,.75,1],[.0016,.0014,.0014,.0019,.0023]); parts.append(tube(P,rad,8,up=(0,0.3,1),flat=0.8)); print("branche",sg,"oreille haut",top.round(3),"passage",tp.round(3),"arriere",bk.round(3),"cotes crane",xs.round(3))
v,f=join(parts); out['lunettes']=(v,f)
lens=[]
for sg in (1,-1):
    o=Cn[sg]; tilt=nrm(upv-fw*0.12); a=nrm(rx-fw*sg*0.07); vv=[o+fw*0.0015]; ff=[]
    for k in range(32): t=2*np.pi*k/32; vv.append(o+(rl-0.0008)*(np.cos(t)*a+np.sin(t)*tilt)); ff.append((0,1+k,1+(k+1)%32,1+(k+1)%32))
    lens.append((np.array(vv),ff))
v,f=join(lens); out['verres']=(v,f)
# ---- souliers : repere d'apres les anciens volumes
S=np.load(W+"/data/mesh_shoes.npz"); sv=S['v']
def shoe(sg,side):
    q=sv[((sv[:,0]>0.02) if sg==1 else (sv[:,0]<0.0))&(sv[:,2]<0.03)][:,:2]; c=q.mean(0); u,s,vt=np.linalg.svd(q-c,full_matrices=False); d=vt[0]; d=d if d[1]>0 else -d; a=(q-c)@d; heel=c+d*a.min(); L=a.max()-a.min(); n=np.array([d[1],-d[0]]); w=(q-c)@n; print(side,"longueur",L.round(3),"largeur",(w.max()-w.min()).round(3),"cap",np.degrees(np.arctan2(d[0],d[1])).round(1))
    heel=heel+n*0.5*(w[a<a.min()+0.06].max()+w[a<a.min()+0.06].min()); L=0.298; heel=heel-d*0.004
    # n = droite du porteur (+X) ; interieur du pied : gauche pour le pied droit
    inn=-1 if sg==1 else 1
    yy=np.array([0,.015,.04,.07,.10,.13,.165,.20,.225,.25,.27,.285,.298])/0.298*L; wo=np.array([0,.0215,.0305,.0315,.0325,.0365,.0430,.0465,.0445,.0385,.0300,.0195,0]); wi=np.array([0,.0215,.0305,.0305,.0270,.0280,.0350,.0415,.0410,.0360,.0285,.0190,0])
    from scipy.interpolate import PchipInterpolator as PC
    t=0.5*(1-np.cos(np.linspace(0,np.pi,46)))*L; 
    def wid(tab,y): 
        w=PC(yy,tab)(y); h_=np.sqrt(np.clip(1-((0.022-np.minimum(y,0.022))/0.022)**2,0,1))*PC(yy,tab)(np.maximum(y,0.022)); w=np.where(y<0.022,h_,w); e=0.030; z=np.maximum(y,L-e); te=PC(yy,tab)(L-e)*np.sqrt(np.clip(1-((y-(L-e))/e)**2,0,1)); return np.where(y>L-e,te,w)
    WO,WI=wid(wo,t),wid(wi,t)
    def world(X,Y,Z): return np.stack([heel[0]+d[0]*Y+n[0]*X,heel[1]+d[1]*Y+n[1]*X,Z],-1)
    P=[]; 
    # semelle : contour en plan, tranche arrondie ; cambrure sous la voute
    lift=np.interp(t,[0,.07,.085,.14,.19,.25,.298],[.0265,.0262,.0245,.0125,.0070,.0075,.0120])  # dessous de la tige
    def ribbon(grow,z0,z1,y0=0,y1=None,m=5):
        k=np.arange(len(t)) if y1 is None else np.where((t>=y0)&(t<=y1))[0]; tt=t[k]; mid=0.5*L; yg=mid+(tt-mid)*(1+grow/ (0.5*L)); o_=WO[k]+grow*np.sqrt(np.clip(np.minimum(tt,L-tt)/0.01,0,1)); i_=WI[k]+grow*np.sqrt(np.clip(np.minimum(tt,L-tt)/0.01,0,1)); xs_=[];
        cs=[(-1,0),(-1,.5),(-1,1),(-.5,1),(0,1),(.5,1),(1,1),(1,.5),(1,0),(.5,0),(0,0),(-.5,0)]; v=[]
        for a_,b_ in cs: x=np.where(a_>0,a_*(o_ if inn==-1 else i_),a_*(i_ if inn==-1 else o_)); bul=0.0008 if b_==.5 else 0; x=x+np.sign(a_)*bul; z=(z0[k] if np.ndim(z0) else z0)*(1-b_)+(z1[k] if np.ndim(z1) else z1)*b_; v.append(world(x,yg,z))
        v=np.stack(v,1); nn,mm=v.shape[:2]; f=[(i*mm+j,(i+1)*mm+j,(i+1)*mm+(j+1)%mm,i*mm+(j+1)%mm) for i in range(nn-1) for j in range(mm)]
        kk=nn*mm; vv=v.reshape(-1,3); vv=np.vstack([vv,v[0].mean(0),v[-1].mean(0)]); f+=[(kk,j,(j+1)%mm,(j+1)%mm) for j in range(mm)]+[(kk+1,(nn-1)*mm+(j+1)%mm,(nn-1)*mm+j,(nn-1)*mm+j) for j in range(mm)]; return vv,f
    sole=ribbon(0.0030,lift-0.0060,lift-0.0002); heelb=ribbon(0.0016,0*t,lift-0.0062,0,0.072); topl=ribbon(0.0022,0*t,0*t+0.0055,0,0.073)
    # tige : sections en dome
    hh=np.interp(t,[0,.004,.03,.06,.10,.13,.165,.20,.235,.265,.285,.298],[.050,.056,.064,.066,.072,.066,.055,.046,.040,.036,.031,.022]); m=21; g=np.linspace(-1,1,m); v=[]
    for a_ in g:
        an=a_*np.pi/2; pw=np.interp(t,[0,.09,.16,.298],[.42,.50,.72,.70]); x=np.sign(np.sin(an))*np.abs(np.sin(an))**pw; zz=np.abs(np.cos(an))**np.interp(t,[0,.09,.16,.298],[.40,.55,.85,.80]); wd=np.where(a_>0,(WO if inn==-1 else WI),(WI if inn==-1 else WO)); zr=zz; tap=1-0.20*np.interp(t,[0,.08,.14],[1,1,0])*zr**1.5; bulge=1+0.03*np.sin(np.pi*np.clip(zr,0,1)); X=x*wd*tap*bulge; lean=np.where(t<0.03,0.0065*zr**2-0.0022*np.sin(np.pi*zr),0)*(1-t/0.03).clip(0,1); v.append(world(X,t+lean,lift+hh*zz))
    v=np.stack(v,1); nn,mm=v.shape[:2]; f=[(i*mm+j,i*mm+j+1,(i+1)*mm+j+1,(i+1)*mm+j) for i in range(nn-1) for j in range(mm-1)]; upper=(v.reshape(-1,3),f)
    return upper,join([sole,heelb,topl])
for sg,sd in ((1,'R'),(-1,'L')):
    u,s=shoe(sg,sd); out['tige_'+sd]=(u[0],np.array(u[1])); out['semelle_'+sd]=s; print(sd,"tige z",u[0][:,2].min().round(4),u[0][:,2].max().round(4),"semelle",s[0][:,2].min().round(4))
np.savez(W+"/data/objets.npz",**{k+'__'+a:x for k,(v,f) in out.items() for a,x in (('v',v),('f',f))}); print({k:(len(v),len(f)) for k,(v,f) in out.items()})
