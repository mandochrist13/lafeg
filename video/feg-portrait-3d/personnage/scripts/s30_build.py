# assemble la collection HOMME
import bpy, sys, numpy as np, os, shutil
sys.path.insert(0,"personnage/scripts")
import mats as MT
W="work_human"
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; vn,pn=a[1],a[2]; tex=a[3] if len(a)>3 else W+"/tex/peau.png"
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
C=bpy.data.collections.new("HOMME"); bpy.context.scene.collection.children.link(C)
with bpy.data.libraries.load(W+"/blend/s20_skin.blend") as (src,dst): dst.objects=['Tete','Mains']
M=dict(wool=MT.wool(),pant=MT.wool("H_Laine_pantalon",ripple=0.0004),col=MT.wool('H_Laine_col',col=(0.0096,0.0142,0.0375),sheen=0.38,ripple=0.0002,seams=False,biais=-1.6),cot=MT.cotton(),skin=MT.skin(tex),leather=MT.simple("H_Cuir",(0.0085,0.0065,0.0055),0.27,coat=0.35,coatr=0.12,bump=(140,0.0004,0.25)),sole=MT.simple("H_Semelle",(0.012,0.009,0.007),0.55),metal=MT.simple("H_Monture",(0.30,0.24,0.16),0.24,metal=1.0),lens=MT.lens(),btn=MT.simple("H_Bouton",(0.010,0.011,0.018),0.30,coat=0.3),lin=MT.simple("H_Doublure",(0.012,0.014,0.028),0.42))
def mk(name,v,f,mat,uv=None,seam=None,sub=0,mi=None,mats=None):
    me=bpy.data.meshes.new(name); f=[tuple(dict.fromkeys(int(q) for q in t)) for t in f]; me.from_pydata(np.asarray(v).tolist(),[],f); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    if uv is not None:
        l=me.uv_layers.new(name="UVMap"); idx=np.empty(len(me.loops),int); me.loops.foreach_get("vertex_index",idx); u=np.asarray(uv); u=u if len(u)==len(idx) and len(u)!=len(v) else u[idx]; l.uv.foreach_set("vector",u.astype(np.float32).ravel())
    if seam is not None: at=me.attributes.new("seam",'FLOAT','POINT'); at.data.foreach_set("value",np.asarray(seam,np.float32))
    for m in (mats or [mat]): me.materials.append(m)
    if mi is not None: me.polygons.foreach_set("material_index",np.asarray(mi,np.int32))
    me.validate(); me.update(); o=bpy.data.objects.new(name,me); C.objects.link(o)
    if sub: s=o.modifiers.new("Lissage",'SUBSURF'); s.levels=sub; s.render_levels=sub; s.use_limit_surface=False
    return o
# --- veste et pantalon (coque + repli interieur pres des bords)
d=np.load(W+"/data/%s_r.npz"%vn); mk("Veste",d['v'],d['f'],None,d['uv'],d['seam'],1,d['mi'],[M['wool'],M['lin']])
d=np.load(W+"/data/%s_r.npz"%pn); mk("Pantalon",d['v'],d['f'],None,d['uv'],d['seam'],1,d['mi'],[M['pant'],M['pant']])
for nm,mt,s in (('assise','pant',0),('chemise','cot',0)):
    d=np.load(W+"/data/%s_r.npz"%nm); mk({'assise':"Pantalon_assise",'chemise':"Chemise"}[nm],d['v'],d['f'],M[mt],d['v'][:,[0,2]]*100,np.full(len(d['v']),0.03),s)
D=np.load(W+"/data/details.npz"); mk("Col_veste",D['col_veste__v'],D['col_veste__f'],M['col'],D['col_veste__uv'],np.full(len(D['col_veste__v']),0.03),1)
mk("Col_chemise",D['col_chemise__v'],D['col_chemise__f'],M['cot'],None,None,1); [mk("Poignet_"+s,D['poignet_%s__v'%s],D['poignet_%s__f'%s],M['cot'],None,None,1) for s in 'RL']
O=np.load(W+"/data/objets.npz"); mk("Lunettes",O['lunettes__v'],O['lunettes__f'],M['metal']); mk("Lunettes_verres",O['verres__v'],O['verres__f'],M['lens'])
for s in 'RL': mk("Soulier_"+s,O['tige_%s__v'%s],O['tige_%s__f'%s],M['leather'],None,None,1); q=mk("Semelle_"+s,O['semelle_%s__v'%s],O['semelle_%s__f'%s],M['sole']); q.data.polygons.foreach_set("use_smooth",[False]*len(q.data.polygons))
# --- boutons : tour + 4 creux suggeres
B=np.load(W+"/data/boutons.npz")['b']; pr=np.array([(0,.0010),(.0040,.0010),(.0052,.0022),(.0066,.0026),(.0075,.0018),(.0076,.0006),(.0070,-.0002)]); vv=[];ff=[];k=0; th=np.linspace(0,2*np.pi,20,endpoint=False)
for b in B:
    p,n_,ax=b[:3],b[3:6],b[6:]; e1=ax-n_*(ax@n_); e1/=np.linalg.norm(e1); e2=np.cross(n_,e1); rot=pr
    vv.append((p+n_*pr[0,1])[None]); 
    for r,z in pr[1:]: vv.append(p+n_*z+r*(np.cos(th)[:,None]*e1+np.sin(th)[:,None]*e2))
    m=len(th); ff+=[(k,k+1+j,k+1+(j+1)%m) for j in range(m)]; 
    for q in range(len(pr)-2): ff+=[(k+1+q*m+j,k+1+(q+1)*m+j,k+1+(q+1)*m+(j+1)%m,k+1+q*m+(j+1)%m) for j in range(m)]
    k+=1+m*(len(pr)-1)
mk("Boutons",np.vstack(vv),ff,M['btn'])
# --- tete et mains
for nm in ('Tete','Mains'):
    o=bpy.data.objects[nm]; C.objects.link(o); o.data.materials.clear(); o.data.materials.append(M['skin']); o.data.polygons.foreach_set("material_index",[0]*len(o.data.polygons)); o.parent=None
    s=o.modifiers.new("Lissage",'SUBSURF'); s.levels=1 if nm=='Mains' else 2; s.render_levels=s.levels
# --- echelle exacte 1,78 m et formes cles de vie (souffle, tete)
from mathutils import Matrix
sst=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
K_=1.78/1.77813
ax0,ax1=np.array([0.0362,0.0308,1.5391]),np.array([0.035,0.068,1.6282]); axd=(ax1-ax0)/np.linalg.norm(ax1-ax0)
def rota(P,deg,w):
    th=np.radians(deg)*w; q=P-ax0; c,s_=np.cos(th)[:,None],np.sin(th)[:,None]; return ax0+q*c+np.cross(np.broadcast_to(axd,q.shape),q)*s_+axd*(q@axd)[:,None]*(1-c)
armobj={'Mains','Poignet_R','Poignet_L','Boutons'}; still={'Soulier_R','Soulier_L','Semelle_R','Semelle_L','Pantalon','Pantalon_assise'}
vd=np.load(W+"/data/%s_r.npz"%vn)
for o in C.objects:
    me=o.data; n=len(me.vertices); co=np.empty(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    if o.name not in still:
        up=sst(co[:,2],1.08,1.46)
        if o.name in armobj: up=np.ones(n)
        elif o.name=='Veste':
            sl=vd['bras']; from_=np.zeros(n); m=min(n,len(sl)); arm=np.zeros(n,bool); arm[:m]=sl[:m]
            # repli interieur : meme valeur que le sommet externe le plus proche
            from mathutils import kdtree
            nx=int(vd['nx']); kd=kdtree.KDTree(nx); [kd.insert(co[i],i) for i in range(nx)]; kd.balance()
            for i in range(nx,n): arm[i]=arm[kd.find(co[i])[1]]
            up=np.where(arm,1.0,up)
        b=co.copy(); b[:,2]+=0.0045*up; ch=np.exp(-((co[:,2]-1.30)/0.13)**2)*(0 if o.name in armobj or o.name in('Tete','Lunettes','Lunettes_verres') else 1.0)
        if o.name=='Veste': ch=np.where(arm,0,ch)
        rad=co[:,:2]-np.array([0.03,0.03]); rad/=np.maximum(np.linalg.norm(rad,axis=1,keepdims=True),1e-6); b[:,:2]+=0.0030*ch[:,None]*rad; b[:,1]-=0.0025*up*(0 if o.name in armobj else 1)
        o.shape_key_add(name="Base",from_mix=False); k=o.shape_key_add(name="Souffle",from_mix=False); k.data.foreach_set("co",b.astype(np.float32).ravel()); k.value=0
        if o.name in('Tete','Lunettes','Lunettes_verres'):
            w=sst(co[:,2],1.545,1.625); r=rota(co,8.0,w); k=o.shape_key_add(name="Tete_gauche_8deg",from_mix=False); k.data.foreach_set("co",r.astype(np.float32).ravel()); k.value=0; k.slider_min=-1.0
    o.scale=(K_,K_,K_)
bpy.context.view_layer.update()
for o in C.objects:
    M_=Matrix.Scale(K_,4)
    o.data.transform(M_,shape_keys=True); o.scale=(1,1,1)
    n=len(o.data.vertices); co=np.empty(n*3,np.float32); o.data.vertices.foreach_get('co',co); at=o.data.attributes.new('repos','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',co)
ctl=bpy.data.objects.new("HOMME_controle",None); ctl.empty_display_type='PLAIN_AXES'; ctl.empty_display_size=0.4; objs=list(C.objects); C.objects.link(ctl)
for o in objs: o.parent=ctl
bpy.context.view_layer.update()
for me in list(bpy.data.meshes):
    if me.users==0: bpy.data.meshes.remove(me)
for m in list(bpy.data.materials):
    if m.users==0 and not m.name.startswith('H_'): bpy.data.materials.remove(m)
for i in list(bpy.data.images):
    if i.users==0: bpy.data.images.remove(i)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
bpy.context.scene.unit_settings.system='METRIC'
dg=bpy.context.evaluated_depsgraph_get(); tot=0; base=0; lo=np.full(3,9.0);hi=-lo
for o in objs:
    e=o.evaluated_get(dg); me=e.to_mesh(); k=sum(len(p.vertices)-2 for p in me.polygons); tot+=k; b=sum(len(p.vertices)-2 for p in o.data.polygons); base+=b; co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); lo=np.minimum(lo,co.min(0));hi=np.maximum(hi,co.max(0)); print("%-18s"%o.name,"base",b,"lisse",k,"z",co[:,2].min().round(4),co[:,2].max().round(4)); e.to_mesh_clear()
print("TOTAL triangles base",base,"lisse",tot,"boite",lo.round(3),hi.round(3))
for i in bpy.data.images:
    if i.source=='FILE' and not i.packed_file: i.pack()
print("images",[(i.name,tuple(i.size),bool(i.packed_file)) for i in bpy.data.images],"cles",{o.name:[k.name for k in o.data.shape_keys.key_blocks] for o in objs if o.data.shape_keys})
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
