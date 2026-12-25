import bpy, sys
print("user ext path:", bpy.utils.user_resource('EXTENSIONS'))
r = bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
print("enable:", r)
bpy.ops.wm.save_userpref()
import importlib
for n in list(sys.modules):
    if n.endswith("mpfb"): print("module", n)
