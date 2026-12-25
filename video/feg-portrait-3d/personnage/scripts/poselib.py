import bpy, math
from mathutils import Vector, Matrix, Quaternion
def upd(): bpy.context.view_layer.update()
def head(r,b): return (r.matrix_world @ r.pose.bones[b].matrix).to_translation()
def rotw(r,b,q,pivot=None):
    """rotation monde q autour de la tete de l'os (espace armature = monde)"""
    pb=r.pose.bones[b]; h=Vector(pivot) if pivot is not None else pb.matrix.to_translation()
    pb.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ pb.matrix; upd()
def rot(r,b,axis,deg,pivot=None): rotw(r,b,Quaternion(Vector(axis),math.radians(deg)),pivot)
def aim(r,b,end,target):
    """tourne b pour que le segment tete(b)->tete(end) pointe vers target (position monde)"""
    h=head(r,b); d=(head(r,end)-h).normalized(); t=(Vector(target)-h).normalized(); rotw(r,b,d.rotation_difference(t))
def ik2(r,up,lo,en,target,pole):
    """cinematique inverse analytique a deux segments; pole = direction vers laquelle pointe l'articulation"""
    A=head(r,up); B=head(r,lo); C=head(r,en); T=Vector(target); a=(B-A).length; b=(C-B).length
    d=(T-A); D=min(d.length,(a+b)*0.9995); dn=d.normalized()
    ca=max(-1,min(1,(a*a+D*D-b*b)/(2*a*D))); p=Vector(pole); p=(p-dn*p.dot(dn)).normalized()
    K=A+dn*(a*ca)+p*(a*math.sqrt(max(0,1-ca*ca)))
    aim(r,up,lo,K); aim(r,lo,en,A+dn*D)
def twist(r,b,end,deg):
    ax=(head(r,end)-head(r,b)).normalized(); rot(r,b,ax,deg)
def hand_frame(r,s):
    w=head(r,'wrist.'+s); i=head(r,'finger2-1.'+s); m=head(r,'finger3-1.'+s); q=head(r,'finger4-1.'+s); p=head(r,'finger5-1.'+s)
    dh=((i+m+q+p)/4-w).normalized(); ac=(i-p); ac=(ac-dh*ac.dot(dh)).normalized()
    n=dh.cross(ac).normalized();  n = n if s=='L' else -n     # n sort de la paume
    return w,dh,ac,n
def palm_to(r,s,tn,dist=(0.35,0.35,0.30)):
    """tourne l'avant-bras puis le poignet pour que la paume regarde vers tn"""
    for b,e,f in (('lowerarm01.','wrist.',dist[0]),('lowerarm02.','wrist.',dist[1])):
        ax=(head(r,'wrist.'+s)-head(r,'lowerarm01.'+s)).normalized()
        w,dh,ac,n=hand_frame(r,s); a=n-ax*n.dot(ax); t=Vector(tn); t=t-ax*t.dot(ax); a.normalize(); t.normalize()
        ang=math.degrees(math.atan2(a.cross(t).dot(ax),a.dot(t)))
        k=f if b=='lowerarm01.' else f/(1-dist[0])
        rot(r,b+s,ax,ang*k)
    w,dh,ac,n=hand_frame(r,s); t=Vector(tn); a=n-dh*n.dot(dh); t=t-dh*t.dot(dh); a.normalize(); t.normalize()
    rot(r,'wrist.'+s,dh,math.degrees(math.atan2(a.cross(t).dot(dh),a.dot(t))))
def hand_dir(r,s,d,k=1.0):
    w,dh,ac,n=hand_frame(r,s); q=dh.rotation_difference(Vector(d).normalized())
    q=Quaternion().slerp(q,k); rotw(r,'wrist.'+s,q)
def fingers(r,s,flex,abd,thumb):
    """flex[f]=(a,b,c) degres cumules vers la paume ; abd[f]=ecartement"""
    w,dh,ac,n=hand_frame(r,s)
    for f in (2,3,4,5):
        tot=0
        for j in range(3):
            tot+=flex[f][j]; b='finger%d-%d.%s'%(f,j+1,s)
            ab=math.radians(abd[f]); base=(dh*math.cos(ab)+ac*math.sin(ab)).normalized()
            t=math.radians(tot); d=(base*math.cos(t)+n*math.sin(t)).normalized()
            pb=r.pose.bones[b]; cur=(pb.matrix.to_quaternion()@Vector((0,1,0))).normalized(); rotw(r,b,cur.rotation_difference(d))
    # pouce : le long de l'index, legerement devant la paume
    for j,(u,v,k) in enumerate(thumb):
        b='finger1-%d.%s'%(j+1,s); d=(dh*u+ac*v+n*k).normalized(); pb=r.pose.bones[b]
        cur=(pb.matrix.to_quaternion()@Vector((0,1,0))).normalized(); rotw(r,b,cur.rotation_difference(d))
