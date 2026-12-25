# Patronage 2D -> maillage de panneaux. Unites : cm dans le patron.
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import Delaunay, cKDTree
def curve(pts,n=300,straight=False):
    p=np.asarray(pts,float)
    if len(p)==2 or straight:
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; t=np.linspace(0,s[-1],n)
        return np.stack([np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])],1)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1)**0.75)]; t=np.linspace(0,s[-1],n)
    return CubicSpline(s,p,bc_type='natural')(t)
def length(c): return np.linalg.norm(np.diff(c,axis=0),axis=1).sum()
def resample(c,k):
    """k segments egaux -> k+1 points"""
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; t=np.linspace(0,s[-1],k+1)
    return np.stack([np.interp(t,s,c[:,0]),np.interp(t,s,c[:,1])],1)
def inside(poly,q):
    x,y=q[:,0],q[:,1]; r=np.zeros(len(q),bool); n=len(poly); j=n-1
    for i in range(n):
        xi,yi=poly[i]; xj,yj=poly[j]
        c=((yi>y)!=(yj>y))&(x<(xj-xi)*(y-yi)/((yj-yi) if yj!=yi else 1e-12)+xi); r^=c; j=i
    return r
class Panel:
    def __init__(s,name,edges,part):
        """edges : liste ordonnee (nom, courbe dense) formant un contour ferme (sens direct)"""
        s.name=name; s.edges=edges; s.part=part; s.n={}; s.idx={}
    def len(s,e): return length(dict(s.edges)[e])
    def mesh(s,h,relax=25):
        B=[]; s.idx={}; k=0
        for nm,c in s.edges:
            N=s.n.get(nm) or max(2,int(round(length(c)/h))); s.n[nm]=N; r=resample(c,N); B.append(r[:-1]); s.idx[nm]=np.arange(k,k+N+1); k+=N
        B=np.vstack(B); nb=len(B); s.idx[s.edges[-1][0]][-1]=0; s.nb=nb
        A=0.5*np.sum(B[:,0]*np.roll(B[:,1],-1)-np.roll(B[:,0],-1)*B[:,1]); assert A>0,(s.name,"contour horaire",A)
        lo,hi=B.min(0),B.max(0); dy=h*np.sqrt(3)/2; g=[]
        for j,y in enumerate(np.arange(lo[1],hi[1]+dy,dy)): xs=np.arange(lo[0]-(j%2)*h/2,hi[0]+h,h); g.append(np.stack([xs,np.full_like(xs,y)],1))
        g=np.vstack(g); g=g[inside(B,g)]; dense=np.vstack([resample(c,max(4,int(length(c)/h*4))) for _,c in s.edges]); g=g[cKDTree(dense).query(g)[0]>0.62*h]
        P=np.vstack([B,g])
        for it in range(relax+1):
            T=Delaunay(P).simplices; c=P[T].mean(1); T=T[inside(B,c)]
            a=P[T[:,1]]-P[T[:,0]]; b=P[T[:,2]]-P[T[:,0]]; ar=a[:,0]*b[:,1]-a[:,1]*b[:,0]; T[ar<0]=T[ar<0][:,::-1]; T=T[np.abs(ar)>1e-3*h*h]
            if it==relax: break
            S=np.zeros_like(P); C=np.zeros(len(P))
            for i,j in ((0,1),(1,2),(2,0)):
                np.add.at(S,T[:,i],P[T[:,j]]); np.add.at(S,T[:,j],P[T[:,i]]); np.add.at(C,T[:,i],1); np.add.at(C,T[:,j],1)
            Q=S/np.maximum(C,1)[:,None]; P[nb:]+=0.6*(Q[nb:]-P[nb:])
        s.P=P; s.T=T; return s
    def mirrored(s,name):
        m=Panel(name,s.edges,s.part); m.P=s.P*[-1,1]; m.T=s.T[:,::-1].copy(); m.idx={k:v.copy() for k,v in s.idx.items()}; m.n=dict(s.n); m.nb=s.nb; return m
