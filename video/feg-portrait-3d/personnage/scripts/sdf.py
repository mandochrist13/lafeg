import numpy as np, numba as nb
from scipy import ndimage as ndi
@nb.njit(cache=True)
def parity(v,t,org,h,shape):
    """masque interieur par parite, vote sur 3 axes"""
    nx,ny,nz=shape; vote=np.zeros((nx,ny,nz),np.uint8)
    for ax in range(3):
        a1=(ax+1)%3; a2=(ax+2)%3; dims=(nx,ny,nz); n0=dims[ax]; n1=dims[a1]; n2=dims[a2]
        cnt=np.zeros((n1,n2,n0+1),np.int16)
        for k in range(t.shape[0]):
            A=v[t[k,0]];B=v[t[k,1]];C=v[t[k,2]]
            u0=(A[a1]-org[a1])/h;u1=(B[a1]-org[a1])/h;u2=(C[a1]-org[a1])/h
            w0=(A[a2]-org[a2])/h;w1=(B[a2]-org[a2])/h;w2=(C[a2]-org[a2])/h
            # decalage irrationnel pour eviter les aretes
            e1=0.00137+0.0001*ax; e2=0.00211
            i0=max(0,int(np.ceil(min(u0,u1,u2)-e1))); i1=min(n1-1,int(np.floor(max(u0,u1,u2)-e1)))
            j0=max(0,int(np.ceil(min(w0,w1,w2)-e2))); j1=min(n2-1,int(np.floor(max(w0,w1,w2)-e2)))
            det=(u1-u0)*(w2-w0)-(u2-u0)*(w1-w0)
            if abs(det)<1e-12: continue
            for i in range(i0,i1+1):
                for j in range(j0,j1+1):
                    pu=i+e1-u0; pw=j+e2-w0
                    s=(pu*(w2-w0)-(u2-u0)*pw)/det; r=((u1-u0)*pw-pu*(w1-w0))/det
                    if s>=0 and r>=0 and s+r<=1:
                        q=(A[ax]+s*(B[ax]-A[ax])+r*(C[ax]-A[ax])-org[ax])/h
                        c=int(np.ceil(q)); c=0 if c<0 else (n0 if c>n0 else c); cnt[i,j,c]+=1
        for i in range(n1):
            for j in range(n2):
                s=0
                for c in range(n0):
                    s+=cnt[i,j,c]
                    if s&1:
                        if ax==0: vote[c,i,j]+=1
                        elif ax==1: vote[j,c,i]+=1
                        else: vote[i,j,c]+=1
    return vote>=2
@nb.njit(cache=True)
def ptri(px,py,pz,a,b,c):
    abx=b[0]-a[0];aby=b[1]-a[1];abz=b[2]-a[2];acx=c[0]-a[0];acy=c[1]-a[1];acz=c[2]-a[2]
    apx=px-a[0];apy=py-a[1];apz=pz-a[2]
    d1=abx*apx+aby*apy+abz*apz; d2=acx*apx+acy*apy+acz*apz
    if d1<=0 and d2<=0: return apx*apx+apy*apy+apz*apz
    bpx=px-b[0];bpy=py-b[1];bpz=pz-b[2]; d3=abx*bpx+aby*bpy+abz*bpz; d4=acx*bpx+acy*bpy+acz*bpz
    if d3>=0 and d4<=d3: return bpx*bpx+bpy*bpy+bpz*bpz
    vc=d1*d4-d3*d2
    if vc<=0 and d1>=0 and d3<=0:
        w=d1/(d1-d3); x=apx-w*abx;y=apy-w*aby;z=apz-w*abz; return x*x+y*y+z*z
    cpx=px-c[0];cpy=py-c[1];cpz=pz-c[2]; d5=abx*cpx+aby*cpy+abz*cpz; d6=acx*cpx+acy*cpy+acz*cpz
    if d6>=0 and d5<=d6: return cpx*cpx+cpy*cpy+cpz*cpz
    vb=d5*d2-d1*d6
    if vb<=0 and d2>=0 and d6<=0:
        w=d2/(d2-d6); x=apx-w*acx;y=apy-w*acy;z=apz-w*acz; return x*x+y*y+z*z
    va=d3*d6-d5*d4
    if va<=0 and (d4-d3)>=0 and (d5-d6)>=0:
        w=(d4-d3)/((d4-d3)+(d5-d6)); x=bpx-w*(c[0]-b[0]);y=bpy-w*(c[1]-b[1]);z=bpz-w*(c[2]-b[2]); return x*x+y*y+z*z
    den=1.0/(va+vb+vc); s=vb*den; r=vc*den
    x=apx-abx*s-acx*r;y=apy-aby*s-acy*r;z=apz-abz*s-acz*r; return x*x+y*y+z*z
@nb.njit(cache=True)
def band(v,t,org,h,shape,bw):
    nx,ny,nz=shape; D=np.full((nx,ny,nz),1e9)
    for k in range(t.shape[0]):
        a=v[t[k,0]];b=v[t[k,1]];c=v[t[k,2]]
        lo=np.empty(3,np.int64);hi=np.empty(3,np.int64);dm=(nx,ny,nz)
        for q in range(3):
            lo[q]=max(0,int((min(a[q],b[q],c[q])-bw-org[q])/h)); hi[q]=min(dm[q]-1,int((max(a[q],b[q],c[q])+bw-org[q])/h)+1)
        for i in range(lo[0],hi[0]+1):
            for j in range(lo[1],hi[1]+1):
                for l in range(lo[2],hi[2]+1):
                    d=ptri(org[0]+i*h,org[1]+j*h,org[2]+l*h,a,b,c)
                    if d<D[i,j,l]: D[i,j,l]=d
    return D
def mesh_sdf(v,t,org,h,shape,bw=0.02):
    ins=parity(v.astype(np.float64),t.astype(np.int64),np.asarray(org,float),h,shape)
    D=np.sqrt(band(v.astype(np.float64),t.astype(np.int64),np.asarray(org,float),h,shape,bw))
    far=np.where(ins,-(ndi.distance_transform_edt(ins)-0.5)*h,(ndi.distance_transform_edt(~ins)-0.5)*h)
    near=D<bw; out=np.where(near,np.where(ins,-D,D),far); return out.astype(np.float32),ins
def mask_sdf(m,h,sig=1.0):
    d=np.where(m,-(ndi.distance_transform_edt(m)-0.5)*h,(ndi.distance_transform_edt(~m)-0.5)*h)
    return ndi.gaussian_filter(d,sig).astype(np.float32)
@nb.njit(cache=True)
def sample(phi,org,h,x,out,grad):
    nx,ny,nz=phi.shape
    for p in range(x.shape[0]):
        fx=(x[p,0]-org[0])/h;fy=(x[p,1]-org[1])/h;fz=(x[p,2]-org[2])/h
        fx=min(max(fx,0.0),nx-1.001);fy=min(max(fy,0.0),ny-1.001);fz=min(max(fz,0.0),nz-1.001)
        i=int(fx);j=int(fy);k=int(fz);a=fx-i;b=fy-j;c=fz-k
        c000=phi[i,j,k];c100=phi[i+1,j,k];c010=phi[i,j+1,k];c110=phi[i+1,j+1,k];c001=phi[i,j,k+1];c101=phi[i+1,j,k+1];c011=phi[i,j+1,k+1];c111=phi[i+1,j+1,k+1]
        x00=c000+a*(c100-c000);x10=c010+a*(c110-c010);x01=c001+a*(c101-c001);x11=c011+a*(c111-c011)
        y0=x00+b*(x10-x00);y1=x01+b*(x11-x01); out[p]=y0+c*(y1-y0)
        grad[p,2]=(y1-y0)/h; grad[p,1]=((x10-x00)*(1-c)+(x11-x01)*c)/h
        grad[p,0]=(((c100-c000)*(1-b)+(c110-c010)*b)*(1-c)+((c101-c001)*(1-b)+(c111-c011)*b)*c)/h
