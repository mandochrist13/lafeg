# Moteur de drape XPBD (petits pas) : trame/chaine/cisaillement, flexion diedre, coutures, SDF + frottement, auto-collision
import numpy as np, numba as nb
@nb.njit(cache=True,fastmath=True)
def s_strain(x,w,T,Binv,ku,kv,ks,A,dt):
    i2=1.0/(dt*dt)
    for t in range(T.shape[0]):
        a=T[t,0];b=T[t,1];c=T[t,2]; w0=w[a];w1=w[b];w2=w[c]
        if w0+w1+w2==0: continue
        b00=Binv[t,0];b01=Binv[t,1];b10=Binv[t,2];b11=Binv[t,3]
        for q in range(3):
            e1x=x[b,0]-x[a,0];e1y=x[b,1]-x[a,1];e1z=x[b,2]-x[a,2]; e2x=x[c,0]-x[a,0];e2y=x[c,1]-x[a,1];e2z=x[c,2]-x[a,2]
            if q==0 or q==1:
                if q==0: p=b00;r=b10;k=ku[t]
                else: p=b01;r=b11;k=kv[t]
                fx=e1x*p+e2x*r;fy=e1y*p+e2y*r;fz=e1z*p+e2z*r; L=np.sqrt(fx*fx+fy*fy+fz*fz)
                if L<1e-9: continue
                C=L-1.0
                if C<0: k=k*0.35            # compression plus souple que la traction
                fx/=L;fy/=L;fz/=L; g1=p;g2=r;g0=-(p+r)
                den=(w0*g0*g0+w1*g1*g1+w2*g2*g2)+i2/(k*A[t]); lam=-C/den
                x[a,0]+=w0*lam*g0*fx;x[a,1]+=w0*lam*g0*fy;x[a,2]+=w0*lam*g0*fz
                x[b,0]+=w1*lam*g1*fx;x[b,1]+=w1*lam*g1*fy;x[b,2]+=w1*lam*g1*fz
                x[c,0]+=w2*lam*g2*fx;x[c,1]+=w2*lam*g2*fy;x[c,2]+=w2*lam*g2*fz
            else:
                ux=e1x*b00+e2x*b10;uy=e1y*b00+e2y*b10;uz=e1z*b00+e2z*b10; vx=e1x*b01+e2x*b11;vy=e1y*b01+e2y*b11;vz=e1z*b01+e2z*b11
                C=ux*vx+uy*vy+uz*vz
                g1x=vx*b00+ux*b01;g1y=vy*b00+uy*b01;g1z=vz*b00+uz*b01; g2x=vx*b10+ux*b11;g2y=vy*b10+uy*b11;g2z=vz*b10+uz*b11
                g0x=-g1x-g2x;g0y=-g1y-g2y;g0z=-g1z-g2z
                den=w0*(g0x*g0x+g0y*g0y+g0z*g0z)+w1*(g1x*g1x+g1y*g1y+g1z*g1z)+w2*(g2x*g2x+g2y*g2y+g2z*g2z)+i2/(ks[t]*A[t]); lam=-C/den
                x[a,0]+=w0*lam*g0x;x[a,1]+=w0*lam*g0y;x[a,2]+=w0*lam*g0z; x[b,0]+=w1*lam*g1x;x[b,1]+=w1*lam*g1y;x[b,2]+=w1*lam*g1z; x[c,0]+=w2*lam*g2x;x[c,1]+=w2*lam*g2y;x[c,2]+=w2*lam*g2z
@nb.njit(cache=True)
def dihedral(x,h):
    """h : (arete a,b, oppose c, oppose d) -> angle signe"""
    out=np.empty(h.shape[0])
    for q in range(h.shape[0]):
        a=x[h[q,0]];b=x[h[q,1]];c=x[h[q,2]];d=x[h[q,3]]
        n1=np.cross(a-c,b-c); n2=np.cross(b-d,a-d); e=b-a; l=np.sqrt((e*e).sum())
        out[q]=np.arctan2((np.cross(n1,n2)*e).sum()/max(l,1e-12),(n1*n2).sum())
    return out
@nb.njit(cache=True,fastmath=True)
def s_bend(x,w,H,K,rest,dt):
    i2=1.0/(dt*dt)
    for q in range(H.shape[0]):
        ia=H[q,0];ib=H[q,1];ic=H[q,2];id_=H[q,3]
        ax=x[ia,0];ay=x[ia,1];az=x[ia,2];bx=x[ib,0];by=x[ib,1];bz=x[ib,2];cx=x[ic,0];cy=x[ic,1];cz=x[ic,2];dx=x[id_,0];dy=x[id_,1];dz=x[id_,2]
        ex=bx-ax;ey=by-ay;ez=bz-az; L=np.sqrt(ex*ex+ey*ey+ez*ez)
        if L<1e-9: continue
        # n1=(a-c)x(b-c) ; n2=(b-d)x(a-d)
        px=ax-cx;py=ay-cy;pz=az-cz;qx=bx-cx;qy=by-cy;qz=bz-cz; n1x=py*qz-pz*qy;n1y=pz*qx-px*qz;n1z=px*qy-py*qx
        rx=bx-dx;ry=by-dy;rz=bz-dz;sx=ax-dx;sy=ay-dy;sz=az-dz; n2x=ry*sz-rz*sy;n2y=rz*sx-rx*sz;n2z=rx*sy-ry*sx
        s1=n1x*n1x+n1y*n1y+n1z*n1z; s2=n2x*n2x+n2y*n2y+n2z*n2z
        if s1<1e-22 or s2<1e-22: continue
        cxx=n1y*n2z-n1z*n2y;cxy=n1z*n2x-n1x*n2z;cxz=n1x*n2y-n1y*n2x
        th=np.arctan2((cxx*ex+cxy*ey+cxz*ez)/L,n1x*n2x+n1y*n2y+n1z*n2z); C=th-rest[q]
        if C>3.14159265: C-=6.2831853
        elif C<-3.14159265: C+=6.2831853
        if C>1.2: C=1.2
        if C<-1.2: C=-1.2
        # gradients (coquille discrete)
        u1=L/s1;u2=L/s2
        gcx=-u1*n1x;gcy=-u1*n1y;gcz=-u1*n1z; gdx=-u2*n2x;gdy=-u2*n2y;gdz=-u2*n2z
        # projections le long de l'arete
        tc=((cx-ax)*ex+(cy-ay)*ey+(cz-az)*ez)/(L*L); td=((dx-ax)*ex+(dy-ay)*ey+(dz-az)*ez)/(L*L)
        gax=-(1-tc)*gcx-(1-td)*gdx;gay=-(1-tc)*gcy-(1-td)*gdy;gaz=-(1-tc)*gcz-(1-td)*gdz
        gbx=-tc*gcx-td*gdx;gby=-tc*gcy-td*gdy;gbz=-tc*gcz-td*gdz
        den=w[ia]*(gax*gax+gay*gay+gaz*gaz)+w[ib]*(gbx*gbx+gby*gby+gbz*gbz)+w[ic]*(gcx*gcx+gcy*gcy+gcz*gcz)+w[id_]*(gdx*gdx+gdy*gdy+gdz*gdz)+i2/K[q]
        lam=-C/den
        x[ia,0]+=w[ia]*lam*gax;x[ia,1]+=w[ia]*lam*gay;x[ia,2]+=w[ia]*lam*gaz; x[ib,0]+=w[ib]*lam*gbx;x[ib,1]+=w[ib]*lam*gby;x[ib,2]+=w[ib]*lam*gbz
        x[ic,0]+=w[ic]*lam*gcx;x[ic,1]+=w[ic]*lam*gcy;x[ic,2]+=w[ic]*lam*gcz; x[id_,0]+=w[id_]*lam*gdx;x[id_,1]+=w[id_]*lam*gdy;x[id_,2]+=w[id_]*lam*gdz
@nb.njit(cache=True,fastmath=True)
def s_seam(x,w,S,k,dt,maxd):
    i2=1.0/(dt*dt)
    for q in range(S.shape[0]):
        a=S[q,0];b=S[q,1]; dx=x[b,0]-x[a,0];dy=x[b,1]-x[a,1];dz=x[b,2]-x[a,2]; L=np.sqrt(dx*dx+dy*dy+dz*dz)
        if L<1e-9: continue
        W=w[a]+w[b]
        if W==0: continue
        lam=L/(W+i2/k)
        if lam*W>maxd: lam=maxd/W
        dx*=lam/L;dy*=lam/L;dz*=lam/L
        x[a,0]+=w[a]*dx;x[a,1]+=w[a]*dy;x[a,2]+=w[a]*dz; x[b,0]-=w[b]*dx;x[b,1]-=w[b]*dy;x[b,2]-=w[b]*dz
@nb.njit(cache=True,fastmath=True)
def s_attach(x,w,S,L0,k,dt):
    """fil d'attache : distance maximale L0"""
    i2=1.0/(dt*dt)
    for q in range(S.shape[0]):
        a=S[q,0];b=S[q,1];dx=x[b,0]-x[a,0];dy=x[b,1]-x[a,1];dz=x[b,2]-x[a,2];L=np.sqrt(dx*dx+dy*dy+dz*dz)
        W=w[a]+w[b]
        if L<=L0[q] or W==0: continue
        lam=(L-L0[q])/(W+i2/k)
        if lam*W>0.0015: lam=0.0015/W
        dx*=lam/L;dy*=lam/L;dz*=lam/L
        x[a,0]+=w[a]*dx;x[a,1]+=w[a]*dy;x[a,2]+=w[a]*dz;x[b,0]-=w[b]*dx;x[b,1]-=w[b]*dy;x[b,2]-=w[b]*dz
@nb.njit(cache=True,fastmath=True)
def s_target(x,w,I,P,k,dt):
    i2=1.0/(dt*dt)
    for q in range(I.shape[0]):
        a=I[q]; f=w[a]/(w[a]+i2/k[q]) if w[a]>0 else 0.0
        for c in range(3): x[a,c]+=f*(P[q,c]-x[a,c])
@nb.njit(cache=True,fastmath=True)
def s_sdf(x,xp,use,off,phi,org,h,mu,zmin):
    nx,ny,nz=phi.shape
    for p in range(x.shape[0]):
        if not use[p] or x[p,2]<zmin: continue
        fx=(x[p,0]-org[0])/h;fy=(x[p,1]-org[1])/h;fz=(x[p,2]-org[2])/h
        if fx<0 or fy<0 or fz<0 or fx>=nx-1.001 or fy>=ny-1.001 or fz>=nz-1.001: continue
        i=int(fx);j=int(fy);k=int(fz);a=fx-i;b=fy-j;c=fz-k
        c000=phi[i,j,k];c100=phi[i+1,j,k];c010=phi[i,j+1,k];c110=phi[i+1,j+1,k];c001=phi[i,j,k+1];c101=phi[i+1,j,k+1];c011=phi[i,j+1,k+1];c111=phi[i+1,j+1,k+1]
        x00=c000+a*(c100-c000);x10=c010+a*(c110-c010);x01=c001+a*(c101-c001);x11=c011+a*(c111-c011)
        y0=x00+b*(x10-x00);y1=x01+b*(x11-x01); d=y0+c*(y1-y0)-off[p]
        if d>=0: continue
        gz=(y1-y0); gy=((x10-x00)*(1-c)+(x11-x01)*c); gx=(((c100-c000)*(1-b)+(c110-c010)*b)*(1-c)+((c101-c001)*(1-b)+(c111-c011)*b)*c)
        g=np.sqrt(gx*gx+gy*gy+gz*gz)
        if g<1e-9: continue
        gx/=g;gy/=g;gz/=g; m=-d
        if m>0.004: m=0.004
        x[p,0]+=m*gx;x[p,1]+=m*gy;x[p,2]+=m*gz
        tx=x[p,0]-xp[p,0];ty=x[p,1]-xp[p,1];tz=x[p,2]-xp[p,2]; dn=tx*gx+ty*gy+tz*gz; tx-=dn*gx;ty-=dn*gy;tz-=dn*gz; tl=np.sqrt(tx*tx+ty*ty+tz*tz)
        if tl>1e-12:
            f=min(1.0,mu*m/tl); x[p,0]-=f*tx;x[p,1]-=f*ty;x[p,2]-=f*tz
@nb.njit(cache=True)
def build_pairs(x,rest,comp,rad,cell,rmin,maxp,nogo):
    """paires proches (hachage spatial) hors voisinage au repos"""
    n=x.shape[0]; lo=np.empty(3)
    for c in range(3): lo[c]=x[:,c].min()-cell
    M=1<<17; head=np.full(M,-1,np.int32); nxt=np.full(n,-1,np.int32); ci=np.empty((n,3),np.int64)
    for p in range(n):
        for c in range(3): ci[p,c]=int((x[p,c]-lo[c])/cell)
        k=((ci[p,0]*73856093)^(ci[p,1]*19349663)^(ci[p,2]*83492791))&(M-1); nxt[p]=head[k]; head[k]=p
    out=np.empty((maxp,2),np.int32); m=0; r2=rad*rad; rm2=rmin*rmin
    for p in range(n):
        if nogo[p]: continue
        for i in range(-1,2):
            for j in range(-1,2):
                for l in range(-1,2):
                    a=ci[p,0]+i;b=ci[p,1]+j;c=ci[p,2]+l; k=((a*73856093)^(b*19349663)^(c*83492791))&(M-1); q=head[k]
                    while q>=0:
                        if q>p and ci[q,0]==a and ci[q,1]==b and ci[q,2]==c and not nogo[q]:
                            d=(x[p,0]-x[q,0])**2+(x[p,1]-x[q,1])**2+(x[p,2]-x[q,2])**2
                            if d<r2:
                                ok=True
                                if comp[p]==comp[q]:
                                    dr=(rest[p,0]-rest[q,0])**2+(rest[p,1]-rest[q,1])**2
                                    if dr<rm2: ok=False
                                if ok and m<maxp: out[m,0]=p;out[m,1]=q;m+=1
                        q=nxt[q]
    return out[:m]
@nb.njit(cache=True,fastmath=True)
def s_pairs(x,xp,w,P,dmin,mu):
    for q in range(P.shape[0]):
        a=P[q,0];b=P[q,1]; dx=x[b,0]-x[a,0];dy=x[b,1]-x[a,1];dz=x[b,2]-x[a,2]; L2=dx*dx+dy*dy+dz*dz
        if L2>=dmin*dmin or L2<1e-14: continue
        W=w[a]+w[b]
        if W==0: continue
        L=np.sqrt(L2); c=(dmin-L)/W/L
        x[a,0]-=w[a]*c*dx;x[a,1]-=w[a]*c*dy;x[a,2]-=w[a]*c*dz; x[b,0]+=w[b]*c*dx;x[b,1]+=w[b]*c*dy;x[b,2]+=w[b]*c*dz
        # frottement entre couches
        ux=(x[b,0]-xp[b,0])-(x[a,0]-xp[a,0]);uy=(x[b,1]-xp[b,1])-(x[a,1]-xp[a,1]);uz=(x[b,2]-xp[b,2])-(x[a,2]-xp[a,2]); nx=dx/L;ny=dy/L;nz=dz/L; dn=ux*nx+uy*ny+uz*nz
        ux-=dn*nx;uy-=dn*ny;uz-=dn*nz; f=mu*0.5/W
        x[a,0]+=w[a]*f*ux;x[a,1]+=w[a]*f*uy;x[a,2]+=w[a]*f*uz; x[b,0]-=w[b]*f*ux;x[b,1]-=w[b]*f*uy;x[b,2]-=w[b]*f*uz
@nb.njit(cache=True,fastmath=True)
def s_sdf_rot(x,xp,use,off,phi,org,h,mu,zmin,R,Rp,piv):
    """SDF rigide tourne de R autour de piv (Rp = rotation au sous-pas precedent) ; frottement relatif au support mobile"""
    nx,ny,nz=phi.shape
    for p in range(x.shape[0]):
        if not use[p]: continue
        dx=x[p,0]-piv[0];dy=x[p,1]-piv[1];dz=x[p,2]-piv[2]
        lx=R[0,0]*dx+R[1,0]*dy+R[2,0]*dz;ly=R[0,1]*dx+R[1,1]*dy+R[2,1]*dz;lz=R[0,2]*dx+R[1,2]*dy+R[2,2]*dz
        if lz+piv[2]<zmin: continue
        fx=(lx+piv[0]-org[0])/h;fy=(ly+piv[1]-org[1])/h;fz=(lz+piv[2]-org[2])/h
        if fx<0 or fy<0 or fz<0 or fx>=nx-1.001 or fy>=ny-1.001 or fz>=nz-1.001: continue
        i=int(fx);j=int(fy);k=int(fz);a=fx-i;b=fy-j;c=fz-k
        c000=phi[i,j,k];c100=phi[i+1,j,k];c010=phi[i,j+1,k];c110=phi[i+1,j+1,k];c001=phi[i,j,k+1];c101=phi[i+1,j,k+1];c011=phi[i,j+1,k+1];c111=phi[i+1,j+1,k+1]
        x00=c000+a*(c100-c000);x10=c010+a*(c110-c010);x01=c001+a*(c101-c001);x11=c011+a*(c111-c011)
        y0=x00+b*(x10-x00);y1=x01+b*(x11-x01); d=y0+c*(y1-y0)-off[p]
        if d>=0: continue
        hz=(y1-y0);hy=((x10-x00)*(1-c)+(x11-x01)*c);hx=(((c100-c000)*(1-b)+(c110-c010)*b)*(1-c)+((c101-c001)*(1-b)+(c111-c011)*b)*c)
        gx=R[0,0]*hx+R[0,1]*hy+R[0,2]*hz;gy=R[1,0]*hx+R[1,1]*hy+R[1,2]*hz;gz=R[2,0]*hx+R[2,1]*hy+R[2,2]*hz
        g=np.sqrt(gx*gx+gy*gy+gz*gz)
        if g<1e-9: continue
        gx/=g;gy/=g;gz/=g;m=-d
        if m>0.004: m=0.004
        # deplacement du support en ce point
        ox=Rp[0,0]*lx+Rp[0,1]*ly+Rp[0,2]*lz;oy=Rp[1,0]*lx+Rp[1,1]*ly+Rp[1,2]*lz;oz=Rp[2,0]*lx+Rp[2,1]*ly+Rp[2,2]*lz
        sx=dx-ox;sy=dy-oy;sz=dz-oz
        x[p,0]+=m*gx;x[p,1]+=m*gy;x[p,2]+=m*gz
        tx=x[p,0]-xp[p,0]-sx;ty=x[p,1]-xp[p,1]-sy;tz=x[p,2]-xp[p,2]-sz;dn=tx*gx+ty*gy+tz*gz;tx-=dn*gx;ty-=dn*gy;tz-=dn*gz;tl=np.sqrt(tx*tx+ty*ty+tz*tz)
        if tl>1e-12:
            f=min(1.0,mu*m/tl);x[p,0]-=f*tx;x[p,1]-=f*ty;x[p,2]-=f*tz
@nb.njit(cache=True,fastmath=True)
def s_sdf_rigid(x,xp,use,off,phi,org,h,mu,zmin,R,t,Rp,tp,cap=0.004):
    """SDF rigide : monde = R*local + t (Rp,tp : sous-pas precedent) ; frottement relatif au support mobile"""
    nx,ny,nz=phi.shape
    for p in range(x.shape[0]):
        if not use[p]: continue
        dx=x[p,0]-t[0];dy=x[p,1]-t[1];dz=x[p,2]-t[2]
        lx=R[0,0]*dx+R[1,0]*dy+R[2,0]*dz;ly=R[0,1]*dx+R[1,1]*dy+R[2,1]*dz;lz=R[0,2]*dx+R[1,2]*dy+R[2,2]*dz
        if lz<zmin: continue
        fx=(lx-org[0])/h;fy=(ly-org[1])/h;fz=(lz-org[2])/h
        if fx<0 or fy<0 or fz<0 or fx>=nx-1.001 or fy>=ny-1.001 or fz>=nz-1.001: continue
        i=int(fx);j=int(fy);k=int(fz);a=fx-i;b=fy-j;c=fz-k
        c000=phi[i,j,k];c100=phi[i+1,j,k];c010=phi[i,j+1,k];c110=phi[i+1,j+1,k];c001=phi[i,j,k+1];c101=phi[i+1,j,k+1];c011=phi[i,j+1,k+1];c111=phi[i+1,j+1,k+1]
        x00=c000+a*(c100-c000);x10=c010+a*(c110-c010);x01=c001+a*(c101-c001);x11=c011+a*(c111-c011)
        y0=x00+b*(x10-x00);y1=x01+b*(x11-x01); d=y0+c*(y1-y0)-off[p]
        if d>=0: continue
        hz=(y1-y0);hy=((x10-x00)*(1-c)+(x11-x01)*c);hx=(((c100-c000)*(1-b)+(c110-c010)*b)*(1-c)+((c101-c001)*(1-b)+(c111-c011)*b)*c)
        gx=R[0,0]*hx+R[0,1]*hy+R[0,2]*hz;gy=R[1,0]*hx+R[1,1]*hy+R[1,2]*hz;gz=R[2,0]*hx+R[2,1]*hy+R[2,2]*hz
        g=np.sqrt(gx*gx+gy*gy+gz*gz)
        if g<1e-9: continue
        gx/=g;gy/=g;gz/=g;m=-d
        if m>cap: m=cap
        sx=x[p,0]-(Rp[0,0]*lx+Rp[0,1]*ly+Rp[0,2]*lz+tp[0]);sy=x[p,1]-(Rp[1,0]*lx+Rp[1,1]*ly+Rp[1,2]*lz+tp[1]);sz=x[p,2]-(Rp[2,0]*lx+Rp[2,1]*ly+Rp[2,2]*lz+tp[2])
        x[p,0]+=m*gx;x[p,1]+=m*gy;x[p,2]+=m*gz
        tx=x[p,0]-xp[p,0]-sx;ty=x[p,1]-xp[p,1]-sy;tz=x[p,2]-xp[p,2]-sz;dn=tx*gx+ty*gy+tz*gz;tx-=dn*gx;ty-=dn*gy;tz-=dn*gz;tl=np.sqrt(tx*tx+ty*ty+tz*tz)
        if tl>1e-12:
            f=min(1.0,mu*m/tl);x[p,0]-=f*tx;x[p,1]-=f*ty;x[p,2]-=f*tz
def plast(x,H,rest,yld,rate,lim,mask):
    """memoire des plis : l'angle de repos suit l'angle courant au-dela du seuil"""
    th=dihedral(x,H);d=th-rest;f=np.sign(d)*np.maximum(np.abs(d)-yld,0)*rate;r=rest+np.where(mask,f,0.0);return np.where(mask,np.clip(r,-lim,lim),rest)
def split_limb(mask,h,org,J,d,rball,sdf,sig=1.3):
    """coupe un membre a l'articulation J (d = direction vers l'extremite) avec recouvrement spherique -> (proximal, distal)"""
    I=np.argwhere(mask);P=org+I*h;s=(P-J)@d;b=np.linalg.norm(P-J,axis=1)<rball;A=np.zeros_like(mask);B=np.zeros_like(mask)
    q=I[(s<=0)|b];A[q[:,0],q[:,1],q[:,2]]=True;q=I[(s>=0)|b];B[q[:,0],q[:,1],q[:,2]]=True
    return sdf.mask_sdf(A,h,sig),sdf.mask_sdf(B,h,sig)
def graph(T,n,pos):
    """graphe d'aretes CSR avec longueurs"""
    E=np.unique(np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0); L=np.linalg.norm(pos[E[:,0]]-pos[E[:,1]],axis=1)
    I=np.r_[E[:,0],E[:,1]];Jx=np.r_[E[:,1],E[:,0]];LL=np.r_[L,L];o=np.argsort(I,kind='stable');I,Jx,LL=I[o],Jx[o],LL[o];ptr=np.zeros(n+1,np.int64);np.add.at(ptr,I+1,1);return np.cumsum(ptr),Jx.astype(np.int32),LL
@nb.njit(cache=True)
def geo_near(ptr,J,L,n,rmax,maxn):
    """voisins geodesiques a moins de rmax (Dijkstra borne) -> CSR trie"""
    out=np.empty((n,maxn),np.int32);cnt=np.zeros(n,np.int32);dist=np.full(n,1e9)
    for s in range(n):
        st=np.empty(4*maxn,np.int32);m=0;st[0]=s;m=1;dist[s]=0;seen=np.empty(maxn+8,np.int32);ns=0;seen[0]=s;ns=1;i=0
        while i<m:
            a=st[i];i+=1
            for e in range(ptr[a],ptr[a+1]):
                b=J[e];d=dist[a]+L[e]
                if d<rmax and d<dist[b]-1e-9:
                    if dist[b]>1e8:
                        if ns<maxn: seen[ns]=b;ns+=1
                        else: continue
                    dist[b]=d
                    if m<4*maxn: st[m]=b;m+=1
        k=0
        for q in range(ns):
            if seen[q]!=s and k<maxn: out[s,k]=seen[q];k+=1
            dist[seen[q]]=1e9
        out[s,:k].sort();cnt[s]=k
    return out,cnt
@nb.njit(cache=True)
def pairs_geo(x,nb_,cnt,rad,cell,maxp,skip,zone):
    """paires proches non voisines geodesiques ; zone[p]&zone[q]!=0 -> ignorees"""
    n=x.shape[0];lo=np.empty(3)
    for c in range(3): lo[c]=x[:,c].min()-cell
    M=1<<17;head=np.full(M,-1,np.int32);nxt=np.full(n,-1,np.int32);ci=np.empty((n,3),np.int64)
    for p in range(n):
        if skip[p]: continue
        for c in range(3): ci[p,c]=int((x[p,c]-lo[c])/cell)
        k=((ci[p,0]*73856093)^(ci[p,1]*19349663)^(ci[p,2]*83492791))&(M-1);nxt[p]=head[k];head[k]=p
    out=np.empty((maxp,2),np.int32);m=0;r2=rad*rad
    for p in range(n):
        if skip[p]: continue
        for i in range(-1,2):
            for j in range(-1,2):
                for l in range(-1,2):
                    a=ci[p,0]+i;b=ci[p,1]+j;c=ci[p,2]+l;k=((a*73856093)^(b*19349663)^(c*83492791))&(M-1);q=head[k]
                    while q>=0:
                        if q>p and ci[q,0]==a and ci[q,1]==b and ci[q,2]==c and (zone[p]&zone[q])==0:
                            d=(x[p,0]-x[q,0])**2+(x[p,1]-x[q,1])**2+(x[p,2]-x[q,2])**2
                            if d<r2:
                                u=0;w=cnt[p];hit=False
                                while u<w:
                                    mid=(u+w)//2
                                    if nb_[p,mid]<q: u=mid+1
                                    else: w=mid
                                if u<cnt[p] and nb_[p,u]==q: hit=True
                                if not hit and m<maxp: out[m,0]=p;out[m,1]=q;m+=1
                        q=nxt[q]
    return out[:m]
def hinges(T,n):
    E={}
    for t,(a,b,c) in enumerate(T):
        for i,j,k in ((a,b,c),(b,c,a),(c,a,b)): E.setdefault((min(i,j),max(i,j)),[]).append((i,j,k,t))
    H=[];TT=[]
    for l in E.values():
        if len(l)==2:
            (i,j,k,t),(i2,j2,k2,t2)=l; H.append((i,j,k,k2)); TT.append((t,t2))
    return np.array(H,np.int32),np.array(TT,np.int32),{e:l for e,l in E.items() if len(l)==1}
def selftest():
    rng=np.random.default_rng(1); x=np.array([[0,0,0],[1,0.1,0],[0.4,0.9,0.15],[0.5,-0.8,0.3]],float)*0.01
    H=np.array([[0,1,2,3]],np.int32); th=dihedral(x,H)[0]; g=np.zeros((4,3)); e=1e-8
    for i in range(4):
        for c in range(3): y=x.copy(); y[i,c]+=e; g[i,c]=(dihedral(y,H)[0]-th)/e
    y=x.copy(); w=np.ones(4); s_bend(y,w,H,np.array([1e30]),np.array([th-1e-6]),1.0); d=(y-x); r=(d/(-g*1e-6/(g*g).sum())); print("angle",th,"rapport gradient (doit valoir 1)",r.round(3).ravel())
if __name__=="__main__": selftest()
