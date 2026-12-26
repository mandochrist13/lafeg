import sys; sys.path.insert(0,(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + '/plans'))
import n4_commun as K, numpy as np, cv2, math
W,H=640,268
def proj(P,cam,pit,yaw,lens):
    P=np.atleast_2d(np.asarray(P,float))-np.array(cam); a=math.radians(yaw); c,s=math.cos(a),math.sin(a); x=P[:,0]*c-P[:,1]*s; y=P[:,0]*s+P[:,1]*c; z=P[:,2]; b=math.radians(pit); c,s=math.cos(b),math.sin(b); d=y*c+z*s; v=-y*s+z*c
    k=lens/36*W; return np.stack([W/2+k*x/np.maximum(d,1e-3), H/2-k*v/np.maximum(d,1e-3)],1), d
def seg(im,A,B,cam,p,y,l,col,n=40):
    A,B=np.array(A,float),np.array(B,float); q,d=proj(A+(B-A)*np.linspace(0,1,n)[:,None],cam,p,y,l)
    for i in range(n-1):
        if d[i]>.03 and d[i+1]>.03 and np.abs(q[i:i+2]).max()<5000: cv2.line(im,tuple(np.int32(q[i])),tuple(np.int32(q[i+1])),col,1,cv2.LINE_AA)
def boxe(im,x0,x1,y0,y1,z0,z1,*a):
    V=[(x,y,z) for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)]
    for i in range(8):
        for j in (1,2,4):
            if i^j>i: seg(im,V[i],V[i^j],*a)
rows=[]; fr=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else [1,8,15,22,29,36,43,50,57,64,70,74]
for f in fr:
    im=np.full((H,W,3),40,np.uint8); cam,p,yw=K.camera(f); l=K.FOCALE; ya=K.y_axe(f); a=(cam,p,yw,l)
    for x in (-4.5,-.95,1.12): seg(im,(x,-3,0),(x,60,0),*a,(120,120,120),200)
    seg(im,(-60,60,0),(60,60,0),*a,(90,90,90))
    x0,x1=K.X0-K.L/2,K.X0+K.L/2
    for x in (x0,x1):
        t=np.linspace(0,2*math.pi,60); 
        for i in range(59): seg(im,(x,ya+K.R*math.cos(t[i]),K.R+K.R*math.sin(t[i])),(x,ya+K.R*math.cos(t[i+1]),K.R+K.R*math.sin(t[i+1])),*a,(230,200,160),2)
    seg(im,(x0,ya,0),(x1,ya,0),*a,(255,255,255)); 
    # generatrice de silhouette
    dy,dz=ya-cam[1],K.R-cam[2]; dist=math.hypot(dy,dz)
    if dist>K.R:
        be=math.acos(K.R/dist); th=math.atan2(dz,dy)
        for sg in (1,-1): an=th+math.pi+sg*be; seg(im,(x0,ya+K.R*math.cos(an),K.R+K.R*math.sin(an)),(x1,ya+K.R*math.cos(an),K.R+K.R*math.sin(an)),*a,(255,255,120))
    boxe(im,x0-.17,x1+.17,ya-.2,ya+.2,1.46,2.02,*a,(0,190,255)); seg(im,(x0-.1,ya-.2,.6),(x0-.1,ya-.2,1.46),*a,(0,190,255)); seg(im,(x1+.1,ya-.2,.6),(x1+.1,ya-.2,1.46),*a,(0,190,255))
    boxe(im,K.X0-.64,K.X0+.64,ya-.2,ya-.2,1.53,1.96,*a,(255,255,255)); boxe(im,K.X0-.8,K.X0+.8,ya+1.0,ya+2.5,1.7,3.0,*a,(0,120,180))
    boxe(im,K.X0-.85,K.X0+.85,ya+.7,ya+3.3,1.18,1.72,*a,(0,120,180))
    for L_,c_ in ((K.CLE,(0,255,255)),(K.LOIN,(0,200,255)),(K.PHARES[0],(200,200,255)),(K.PHARES[1],(200,200,255))):
        s,d=proj(L_,*a)
        if d[0]>0 and np.abs(s).max()<4000: cv2.circle(im,tuple(np.int32(s[0])),5,c_,-1)
        if L_ is K.CLE and f==1: print('cle',s/[W,H])
    cv2.putText(im,'%d  %.2fs  z%.2f tang%.1f axe %.2f MAP %.2f'%(f,K.seconde(f),cam[2],p,ya-cam[1],K.point(f)),(6,H-8),0,.42,(200,255,200),1,cv2.LINE_AA); rows.append(im)
while len(rows)%3: rows.append(np.zeros_like(rows[0]))
cv2.imwrite((os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + '/out/n4_vues/filaire.jpg'),np.vstack([np.hstack(rows[i:i+3]) for i in range(0,len(rows),3)]))
