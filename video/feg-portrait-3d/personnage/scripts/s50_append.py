# scene vide -> ajoute la collection HOMME comme le fera le film, puis enchaine sur s40_shot
import bpy, sys
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
with bpy.data.libraries.load("./lib/human/homme.blend",link=False) as (src,dst): print("collections",src.collections); dst.collections=["HOMME"]
bpy.context.scene.collection.children.link(bpy.data.collections["HOMME"]); print("objets",len(bpy.data.collections["HOMME"].objects))
exec(compile(open("personnage/scripts/s40_shot.py").read(),"s40_shot.py","exec"))
