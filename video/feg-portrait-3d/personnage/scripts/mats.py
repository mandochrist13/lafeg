import bpy, math
def nt_new(name):
    m=bpy.data.materials.new(name); t=m.node_tree; t.nodes.clear(); return m,t
class N:
    def __init__(s,t): s.t=t
    def __call__(s,typ,loc=(0,0),**kw):
        n=s.t.nodes.new(typ); n.location=loc
        for k,v in kw.items():
            if k.startswith('i_'):
                key=k[2:].replace('_',' '); n.inputs[key].default_value=v
            else: setattr(n,k,v)
        return n
    def link(s,a,b): s.t.links.new(a,b)
def sock(n,name,kind=None):
    for i in n.inputs:
        if i.name==name and i.enabled: return i
    return n.inputs[name]
def skin(img_path):
    m,t=nt_new("H_Peau"); n=N(t); out=n('ShaderNodeOutputMaterial',(900,0)); b=n('ShaderNodeBsdfPrincipled',(600,0)); n.link(b.outputs[0],out.inputs[0])
    uv=n('ShaderNodeUVMap',(-1200,0)); im=n('ShaderNodeTexImage',(-1000,100)); im.image=bpy.data.images.load(img_path,check_existing=True); im.interpolation='Cubic'; n.link(uv.outputs[0],im.inputs[0])
    hsv=n('ShaderNodeHueSaturation',(-650,100)); hsv.inputs['Saturation'].default_value=0.86; hsv.inputs['Value'].default_value=0.50; hsv.inputs['Hue'].default_value=0.503; n.link(im.outputs[0],hsv.inputs['Color'])
    geo=n('ShaderNodeAttribute',(-1200,-300)); geo.attribute_name='repos'; big=n('ShaderNodeTexNoise',(-900,-250)); big.inputs['Scale'].default_value=22; big.inputs['Detail'].default_value=5; n.link(geo.outputs['Vector'],big.inputs['Vector'])
    mix=n('ShaderNodeMix',(-350,100),data_type='RGBA',blend_type='MULTIPLY'); mix.inputs[0].default_value=0.42; n.link(hsv.outputs[0],mix.inputs[6]); ramp=n('ShaderNodeValToRGB',(-650,-200)); ramp.color_ramp.elements[0].position=0.3; ramp.color_ramp.elements[0].color=(0.55,0.5,0.48,1); ramp.color_ramp.elements[1].position=0.7; ramp.color_ramp.elements[1].color=(1,1,1,1); n.link(big.outputs[0],ramp.inputs[0]); n.link(ramp.outputs[0],mix.inputs[7]); n.link(mix.outputs[2],b.inputs['Base Color'])
    # pores + ridules : bump fin
    v=n('ShaderNodeTexVoronoi',(-700,-500)); v.inputs['Scale'].default_value=900; n.link(geo.outputs['Vector'],v.inputs['Vector'])
    f=n('ShaderNodeTexNoise',(-700,-700)); f.inputs['Scale'].default_value=260; f.inputs['Detail'].default_value=6; n.link(geo.outputs['Vector'],f.inputs['Vector'])
    ad=n('ShaderNodeMath',(-450,-550),operation='ADD'); n.link(v.outputs[0],ad.inputs[0]); n.link(f.outputs[0],ad.inputs[1])
    bu=n('ShaderNodeBump',(-150,-450)); bu.inputs['Strength'].default_value=0.35; bu.inputs['Distance'].default_value=0.0006; n.link(ad.outputs[0],bu.inputs['Height'])
    b2=n('ShaderNodeBump',(100,-450)); b2.inputs['Strength'].default_value=0.4; b2.inputs['Distance'].default_value=0.0025; n.link(big.outputs[0],b2.inputs['Height']); n.link(bu.outputs[0],b2.inputs['Normal']); px=n('ShaderNodeSeparateXYZ',(-900,-900)); n.link(geo.outputs['Vector'],px.inputs[0]); X,Y,Z=px.outputs; wob=n('ShaderNodeTexNoise',(-900,-1100)); wob.inputs['Scale'].default_value=28; wob.inputs['Detail'].default_value=2; n.link(geo.outputs['Vector'],wob.inputs['Vector'])
    dx=_math(n,'SUBTRACT',X,0.0355); dx2=_math(n,'MULTIPLY',dx,dx); tot=None
    for z0,k,w_,am in ((1.6040,-2.6,0.0030,1.0),(1.5860,-1.8,0.0024,0.55),(1.6250,-4.0,0.0050,0.25)):
        zc=_math(n,'SUBTRACT',Z,_math(n,'ADD',z0,_math(n,'MULTIPLY',dx2,k))); zc=_math(n,'ADD',zc,_math(n,'MULTIPLY',_math(n,'SUBTRACT',wob.outputs[0],0.5),0.016)); q=_math(n,'DIVIDE',zc,w_); g_=_math(n,'EXPONENT',_math(n,'MULTIPLY',_math(n,'MULTIPLY',q,q),-1.0)); up_=_math(n,'DIVIDE',_math(n,'SUBTRACT',zc,w_*2.6),w_*2.2); g2=_math(n,'EXPONENT',_math(n,'MULTIPLY',_math(n,'MULTIPLY',up_,up_),-1.0)); e=_math(n,'ADD',_math(n,'MULTIPLY',g_,-am),_math(n,'MULTIPLY',g2,am*0.45)); tot=e if tot is None else _math(n,'ADD',tot,e)
    lat=_math(n,'EXPONENT',_math(n,'MULTIPLY',_math(n,'POWER',_math(n,'ABSOLUTE',_math(n,'DIVIDE',dx,0.046)),4.0),-1.0)); bk=n('ShaderNodeMapRange',(-300,-900),interpolation_type='SMOOTHSTEP'); bk.inputs['From Min'].default_value=0.050; bk.inputs['From Max'].default_value=0.020; n.link(Y,bk.inputs['Value'])
    fold=_math(n,'MULTIPLY',_math(n,'MULTIPLY',tot,lat),bk.outputs[0]); n.link(_bump(n,fold,0.0022,1.0,b2.outputs[0],(300,-600)),b.inputs['Normal'])
    r=n('ShaderNodeMapRange',(-150,-150)); r.inputs['To Min'].default_value=0.36; r.inputs['To Max'].default_value=0.56; n.link(f.outputs[0],r.inputs['Value']); n.link(r.outputs[0],b.inputs['Roughness'])
    b.inputs['Subsurface Weight'].default_value=0.12; b.inputs['Subsurface Radius'].default_value=(1.0,0.35,0.18); b.inputs['Subsurface Scale'].default_value=0.006; b.inputs['IOR'].default_value=1.42; b.inputs['Specular IOR Level'].default_value=0.45
    b.inputs['Coat Weight'].default_value=0.06; b.inputs['Coat Roughness'].default_value=0.28
    return m
def _uv_cm(n,loc=(-1500,0)):
    u=n('ShaderNodeUVMap',loc); return u.outputs[0]
def _math(n,op,a,b=None,loc=(0,0)):
    m=n('ShaderNodeMath',loc,operation=op)
    for i,x in enumerate((a,b)):
        if x is None: continue
        if isinstance(x,(int,float)): m.inputs[i].default_value=x
        else: n.link(x,m.inputs[i])
    return m.outputs[0]
def _bump(n,h,dist,strength=1.0,prev=None,loc=(0,0)):
    b=n('ShaderNodeBump',loc); b.inputs['Strength'].default_value=strength; b.inputs['Distance'].default_value=dist; n.link(h,b.inputs['Height'])
    if prev is not None: n.link(prev,b.inputs['Normal'])
    return b.outputs[0]
def wool(name="H_Laine",col=(0.0080,0.0120,0.0320),sheen=0.30,pitch=0.085,ripple=0.00055,seams=True,biais=1.0):
    """serge de laine : couleur chinee, armure sergee, duvet (sheen), coutures en creux, legere ondulation"""
    m,t=nt_new(name); n=N(t); out=n('ShaderNodeOutputMaterial',(1100,0)); b=n('ShaderNodeBsdfPrincipled',(800,0)); n.link(b.outputs[0],out.inputs[0])
    uv=_uv_cm(n); sep=n('ShaderNodeSeparateXYZ',(-1300,0)); n.link(uv,sep.inputs[0]); U,V=sep.outputs[0],sep.outputs[1]; tc=n('ShaderNodeTexCoord',(-1500,-500)); ob=tc.outputs['Object']
    # serge : cotes a ~63 deg
    d=_math(n,'ADD',_math(n,'MULTIPLY',U,0.89/pitch*2*math.pi),_math(n,'MULTIPLY',V,0.454*biais/pitch*2*math.pi),(-1000,100)); tw=_math(n,'SINE',d,None,(-850,100))
    th=n('ShaderNodeTexNoise',(-1000,-150)); th.inputs['Scale'].default_value=9.0; th.inputs['Detail'].default_value=3; n.link(uv,th.inputs['Vector'])   # fil irregulier (~1 mm)
    cam=n('ShaderNodeCameraData',(-1000,400)); fade=n('ShaderNodeMapRange',(-800,400)); fade.inputs['From Min'].default_value=1.2; fade.inputs['From Max'].default_value=5.0; fade.inputs['To Min'].default_value=1.0; fade.inputs['To Max'].default_value=0.12; n.link(cam.outputs['View Distance'],fade.inputs['Value'])
    twf=_math(n,'MULTIPLY',tw,fade.outputs[0],(-700,150))
    fz=n('ShaderNodeTexNoise',(-1000,-350)); fz.inputs['Scale'].default_value=2.4; fz.inputs['Detail'].default_value=8; fz.inputs['Roughness'].default_value=0.62; n.link(uv,fz.inputs['Vector'])
    rp=n('ShaderNodeTexNoise',(-1000,-550)); rp.inputs['Scale'].default_value=0.26; rp.inputs['Detail'].default_value=3; rp.inputs['Roughness'].default_value=0.45; rp.inputs['Distortion'].default_value=0.6; n.link(uv,rp.inputs['Vector'])
    # couleur : melange chine
    r=n('ShaderNodeValToRGB',(-500,300)); r.color_ramp.elements[0].position=0.30; r.color_ramp.elements[0].color=(*[c*0.72 for c in col],1); r.color_ramp.elements[1].position=0.72; r.color_ramp.elements[1].color=(*[c*1.38 for c in col],1)
    mixv=_math(n,'ADD',_math(n,'MULTIPLY',fz.outputs[0],0.6),_math(n,'MULTIPLY',th.outputs[0],0.4),(-650,300)); mixv=_math(n,'ADD',mixv,_math(n,'MULTIPLY',twf,0.07),(-560,300)); n.link(mixv,r.inputs[0]); colout=r.outputs[0]
    if seams:   # ombre dans le creux des coutures
        a0=n('ShaderNodeAttribute',(-600,600)); a0.attribute_name='seam'; mr0=n('ShaderNodeMapRange',(-400,600),interpolation_type='SMOOTHSTEP'); mr0.inputs['From Min'].default_value=0.0004; mr0.inputs['From Max'].default_value=0.0026; mr0.inputs['To Min'].default_value=0.30; mr0.inputs['To Max'].default_value=1.0; n.link(a0.outputs['Fac'],mr0.inputs['Value'])
        mx=n('ShaderNodeMix',(-150,400),data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=1.0; n.link(colout,mx.inputs[6]); cb=n('ShaderNodeCombineColor',(-250,600)); [n.link(mr0.outputs[0],cb.inputs[i]) for i in range(3)]; n.link(cb.outputs[0],mx.inputs[7]); colout=mx.outputs[2]
    n.link(colout,b.inputs['Base Color'])
    # relief
    nb=_bump(n,rp.outputs[0],ripple*4,1.0,None,(-300,-500)); nb=_bump(n,fz.outputs[0],0.0007,0.35,nb,(-100,-450)); 
    fin=_math(n,'ADD',_math(n,'MULTIPLY',twf,0.5),_math(n,'MULTIPLY',th.outputs[0],1.0),(-350,-250)); nb=_bump(n,fin,0.00022,0.8,nb,(100,-400))
    if seams:
        a=n('ShaderNodeAttribute',(-600,-750)); a.attribute_name='seam'; mr=n('ShaderNodeMapRange',(-400,-750),interpolation_type='SMOOTHSTEP'); mr.inputs['From Min'].default_value=0.0; mr.inputs['From Max'].default_value=0.0040; n.link(a.outputs['Fac'],mr.inputs['Value'])
        wv=n('ShaderNodeMapRange',(-400,-950),interpolation_type='SMOOTHSTEP'); wv.inputs['From Min'].default_value=0.003; wv.inputs['From Max'].default_value=0.014; wv.inputs['To Min'].default_value=1.0; wv.inputs['To Max'].default_value=0.0; n.link(a.outputs['Fac'],wv.inputs['Value'])
        # froncis tres leger le long des coutures
        pk=n('ShaderNodeTexNoise',(-600,-1100)); pk.inputs['Scale'].default_value=0.9; pk.inputs['Detail'].default_value=2; n.link(uv,pk.inputs['Vector']); pw=_math(n,'MULTIPLY',wv.outputs[0],pk.outputs[0],(-200,-950))
        nb=_bump(n,mr.outputs[0],0.00080,1.0,nb,(300,-600)); nb=_bump(n,pw,0.0010,0.6,nb,(480,-600))
    n.link(nb,b.inputs['Normal'])
    b.inputs['Roughness'].default_value=0.80; b.inputs['Specular IOR Level'].default_value=0.28; b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Sheen Roughness'].default_value=0.38; b.inputs['Sheen Tint'].default_value=(0.72,0.80,1.0,1)
    return m
def cotton(name="H_Coton"):
    m,t=nt_new(name); n=N(t); out=n('ShaderNodeOutputMaterial',(800,0)); b=n('ShaderNodeBsdfPrincipled',(500,0)); n.link(b.outputs[0],out.inputs[0]); tc=n('ShaderNodeAttribute',(-900,0)); tc.attribute_name='repos'; f=n('ShaderNodeTexNoise',(-600,-200)); f.inputs['Scale'].default_value=60; f.inputs['Detail'].default_value=6; n.link(tc.outputs['Vector'],f.inputs['Vector'])
    w=n('ShaderNodeTexNoise',(-600,-450)); w.inputs['Scale'].default_value=1400; n.link(tc.outputs['Vector'],w.inputs['Vector']); nb=_bump(n,f.outputs[0],0.0010,0.5,None,(-200,-200)); nb=_bump(n,w.outputs[0],0.0002,0.4,nb,(50,-300)); n.link(nb,b.inputs['Normal'])
    b.inputs['Base Color'].default_value=(0.80,0.80,0.785,1); b.inputs['Roughness'].default_value=0.7; b.inputs['Sheen Weight'].default_value=0.12; b.inputs['Subsurface Weight'].default_value=0.10; b.inputs['Subsurface Scale'].default_value=0.003; b.inputs['Subsurface Radius'].default_value=(1,1,1); return m
def simple(name,col,rough,metal=0.0,spec=0.5,coat=0.0,coatr=0.1,bump=None):
    m,t=nt_new(name); n=N(t); out=n('ShaderNodeOutputMaterial',(600,0)); b=n('ShaderNodeBsdfPrincipled',(300,0)); n.link(b.outputs[0],out.inputs[0]); b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=spec; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=coatr
    if bump:
        tc=n('ShaderNodeAttribute',(-600,0)); tc.attribute_name='repos'; f=n('ShaderNodeTexNoise',(-400,-200)); f.inputs['Scale'].default_value=bump[0]; f.inputs['Detail'].default_value=6; n.link(tc.outputs['Vector'],f.inputs['Vector']); n.link(_bump(n,f.outputs[0],bump[1],bump[2],None,(0,-200)),b.inputs['Normal'])
    return m
def lens(name="H_Verre"):
    m,t=nt_new(name); n=N(t); out=n('ShaderNodeOutputMaterial',(600,0)); mx=n('ShaderNodeMixShader',(400,0)); a=n('ShaderNodeBsdfTransparent',(100,100)); g=n('ShaderNodeBsdfGlossy',(100,-100)); g.inputs['Roughness'].default_value=0.03; f=n('ShaderNodeFresnel',(100,250)); f.inputs[0].default_value=1.5; n.link(f.outputs[0],mx.inputs[0]); n.link(a.outputs[0],mx.inputs[1]); n.link(g.outputs[0],mx.inputs[2]); n.link(mx.outputs[0],out.inputs[0]); return m
