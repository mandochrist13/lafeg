# petit decor d'essai : interieur sombre, sol de pierre polie, grande porte ouverte tres lumineuse
import bpy, math
import rlib as R
from mathutils import Vector
def box(name,lo,hi,mat):
    x0,y0,z0=lo;x1,y1,z1=hi; v=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]; me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new(name,me); bpy.data.collections['DECOR'].objects.link(o); me.materials.append(mat); return o
def pm(name,col,rough,spec=0.5):
    m=bpy.data.materials.new(name); b=[q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0]; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec; return m
SKY=5.0; SUN=4.5
def door(yd=2.6,w=2.3,h=3.9,power=1.0,haze=True):
    c=bpy.data.collections.new('DECOR'); bpy.context.scene.collection.children.link(c)
    wall=pm('D_mur',(0.16,0.13,0.10),0.85); floor=pm('D_sol',(0.10,0.085,0.07),0.16); wood=pm('D_bois',(0.055,0.028,0.014),0.35)
    box('sol',(-6,-9,-0.1),(6,yd+0.4,0.0),floor); box('murG',(-6,yd,0),(-w/2,yd+0.45,6),wall); box('murD',(w/2,yd,0),(6,yd+0.45,6),wall); box('linteau',(-w/2,yd,h),(w/2,yd+0.45,6),wall)
    box('plafond',(-6,-9,6),(6,yd+0.45,6.1),wall); box('mg',(-6.1,-9,0),(-6,yd+0.45,6),wall); box('md',(6,-9,0),(6.1,yd+0.45,6),wall); box('fond',(-6,-9.1,0),(6,-9,6),wall)
    # vantaux ouverts vers l'exterieur
    for sg in (-1,1):
        o=box('vantail%d'%sg,(0,0,0),(w/2,0.07,h),wood); o.location=(sg*w/2,yd+0.42,0.0); o.rotation_euler=(0,0,math.radians(100 if sg>0 else 80)) if sg>0 else (0,0,math.radians(80))
        if sg<0: o.location=(-w/2,yd+0.42,0.0)
    ext=pm('D_parvis',(0.62,0.56,0.48),0.7); box('parvis',(-20,yd+0.4,-0.12),(20,40,-0.02),ext)
    # ciel voile tres lumineux : panneau emissif degrade
    m=bpy.data.materials.new('D_ciel'); t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); g=t.nodes.new('ShaderNodeTexCoord'); s=t.nodes.new('ShaderNodeSeparateXYZ'); r=t.nodes.new('ShaderNodeValToRGB')
    t.links.new(g.outputs['Generated'],s.inputs[0]); t.links.new(s.outputs['Z'],r.inputs[0]); r.color_ramp.elements[0].color=(1.0,0.80,0.56,1); r.color_ramp.elements[1].color=(0.72,0.86,1.0,1); r.color_ramp.elements[1].position=0.55; t.links.new(r.outputs[0],e.inputs[0]); e.inputs[1].default_value=SKY*power; t.links.new(e.outputs[0],o.inputs[0])
    box('ciel',(-25,38,-1),(25,38.2,24),m)
    s=bpy.data.lights.new('soleil','SUN'); s.energy=SUN*power; s.angle=math.radians(4.0); s.color=(1.0,0.86,0.68); so=bpy.data.objects.new('soleil',s); c.objects.link(so); so.rotation_euler=(math.radians(-57),0,math.radians(20))
    # portail de lumiere : aide l'echantillonnage
    R.world((0.5,0.6,0.8),0.012)
    if haze:
        m=bpy.data.materials.new('D_brume'); t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); v=t.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value=0.012; v.inputs['Anisotropy'].default_value=0.55; t.links.new(v.outputs[0],o.inputs['Volume']); box('brume',(-5.9,-8.9,0.02),(5.9,yd+0.3,5.9),m)
def view(exposure=0.0):
    s=bpy.context.scene; s.view_settings.view_transform='AgX'; 
    try: s.view_settings.look='AgX - Medium High Contrast'
    except Exception as e: print(e)
    s.view_settings.exposure=exposure
