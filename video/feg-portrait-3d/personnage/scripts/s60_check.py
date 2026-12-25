import bpy, numpy as np
print("lib",[l.filepath for l in bpy.data.libraries],"textes",len(bpy.data.texts),"cameras",len(bpy.data.cameras),"lampes",len(bpy.data.lights))
C=bpy.data.collections['HOMME']; dg=bpy.context.evaluated_depsgraph_get(); lo=np.full(3,9.);hi=-lo; tot=0;base=0
for o in C.objects:
    if o.type!='MESH': print('controle',o.name,o.type,tuple(o.location)); continue
    e=o.evaluated_get(dg);me=e.to_mesh();co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);M=np.array(o.matrix_world);co=co@M[:3,:3].T+M[:3,3];lo=np.minimum(lo,co.min(0));hi=np.maximum(hi,co.max(0));tot+=sum(len(p.vertices)-2 for p in me.polygons);base+=sum(len(p.vertices)-2 for p in o.data.polygons)
    if o.name=='Lunettes_verres': print('verres y moyen',co[:,1].mean().round(3))
    if o.name=='Tete': print('sommet du crane z',co[:,2].max().round(4))
    if o.name.startswith('Semelle'): print(o.name,'z min',co[:,2].min().round(5),'y',co[:,1].min().round(3),co[:,1].max().round(3))
    e.to_mesh_clear()
print("boite",lo.round(4),hi.round(4),"triangles base",base,"rendu",tot)
print("images",[(i.name,tuple(i.size),'empaquetee' if i.packed_file else i.filepath) for i in bpy.data.images if i.source=='FILE'])
print("pilotes",sum(1 for o in bpy.data.objects if o.animation_data and o.animation_data.drivers),"materiaux",[m.name for m in bpy.data.materials])
