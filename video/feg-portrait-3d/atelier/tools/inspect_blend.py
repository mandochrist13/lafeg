"""inspect_blend.py : liste objets, dimensions, matériaux et polygones de fichiers .blend.
blender -b --factory-startup --disable-autoexec --python inspect_blend.py -- a.blend b.blend"""
import bpy, sys

for path in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False, use_scripts=False)
    print("\n==", path.split("/")[-1], "| échelle unité", bpy.context.scene.unit_settings.scale_length)
    tot = 0
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        n = len(o.data.polygons) if o.type == "MESH" else 0
        tot += n
        d = o.dimensions
        l = o.location
        print("  %-34s %-6s dim %6.2f %6.2f %6.2f  loc %6.2f %6.2f %6.2f  poly %7d  mat %s" % (
            o.name[:34], o.type, d.x, d.y, d.z, l.x, l.y, l.z, n, [m.name for m in o.data.materials] if o.type == "MESH" else ""))
    print("  total", tot, "polygones ; images :", [(i.name, tuple(i.size)) for i in bpy.data.images if i.type == "IMAGE"][:12])
