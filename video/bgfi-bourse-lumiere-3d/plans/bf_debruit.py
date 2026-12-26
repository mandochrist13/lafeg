"""Débruitage par couches de lumière, hors de Blender (OIDN livré avec Blender, appelé directement). Pour les plans rendus en UNE fois avec des groupes de lumières.

    from bf_debruit import groupes
    G = groupes("epreuves/bf_a12/0090.exr", ("chaud", "froid"))     # {"chaud": (h, w, 3), "froid": …} débruités, linéaires ; + "albedo", "normal" propres si gardes=True
Dans Blender (avant run) : separer({"chaud": [lampes…], "froid": [ciel…]}, monde="froid") pose les groupes et demande les passes utiles.
Le calcul coûte celui d'une seule image ; chaque groupe se règle ensuite en finition (force, masque, instant)."""
import ctypes, os, sys
import numpy as np
RACINE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); _dev = None


def _oidn(fils=2):
    global _dev
    if _dev is None:
        d = os.path.join(os.environ.get("BLENDER_DIR", RACINE + "/blender-5.3.1-linux-x64"), "lib"); L = ctypes.CDLL(d + "/libOpenImageDenoise.so.2"); P, C, I, Z, B = ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int, ctypes.c_size_t, ctypes.c_bool
        for n, r, a in (("oidnNewDevice", P, [I]), ("oidnCommitDevice", None, [P]), ("oidnSetDeviceInt", None, [P, C, I]), ("oidnNewFilter", P, [P, C]), ("oidnSetSharedFilterImage", None, [P, C, P, I, Z, Z, Z, Z, Z]), ("oidnSetFilterBool", None, [P, C, B]), ("oidnCommitFilter", None, [P]), ("oidnExecuteFilter", None, [P]), ("oidnReleaseFilter", None, [P]), ("oidnGetDeviceError", I, [P, ctypes.POINTER(C)])): f = getattr(L, n); f.restype, f.argtypes = r, a
        D = L.oidnNewDevice(1); L.oidnSetDeviceInt(D, b"numThreads", fils); L.oidnCommitDevice(D); _dev = (L, D)
    return _dev


def filtre(coul, albedo=None, normale=None, hdr=True, aux=None):
    """une passe de débruitage ; aux : nom de l'image quand on nettoie un guide seul (« albedo », « normal »)"""
    L, D = _oidn(); f = L.oidnNewFilter(D, b"RT"); h, w = coul.shape[:2]; out = np.zeros((h, w, 3), np.float32); K = []
    def pose(n, a): a = np.ascontiguousarray(a, np.float32); K.append(a); L.oidnSetSharedFilterImage(f, n, a.ctypes.data_as(ctypes.c_void_p), 3, w, h, 0, 0, 0); return a
    if aux: pose(aux.encode(), coul)
    else:
        pose(b"color", coul); L.oidnSetFilterBool(f, b"hdr", hdr)
        if albedo is not None: pose(b"albedo", albedo); L.oidnSetFilterBool(f, b"cleanAux", True)
        if normale is not None: pose(b"normal", normale)
    L.oidnSetSharedFilterImage(f, b"output", out.ctypes.data_as(ctypes.c_void_p), 3, w, h, 0, 0, 0); L.oidnCommitFilter(f); L.oidnExecuteFilter(f); m = ctypes.c_char_p(); e = L.oidnGetDeviceError(D, ctypes.byref(m)); L.oidnReleaseFilter(f)
    if e: raise RuntimeError(m.value)
    return out


def canaux(p):
    import OpenEXR
    with OpenEXR.File(p, separate_channels=True) as f: return {k: np.asarray(v.pixels, np.float32) for q in f.parts for k, v in q.channels.items()}


def _pile(ch, nom, suf):
    c = [next((v for k, v in ch.items() if k.endswith("." + nom + "." + s) or k == nom + "." + s), None) for s in suf]; return None if any(x is None for x in c) else np.stack(c, -1)


def groupes(p, noms, gardes=False):
    ch = canaux(p); a, n = _pile(ch, "Denoising Albedo", "RGB"), _pile(ch, "Denoising Normal", "XYZ"); a = None if a is None else filtre(a, aux="albedo"); n = None if n is None else filtre(n, aux="normal"); G = {}
    for g in noms:
        c = _pile(ch, "Combined_" + g, "RGB")
        if c is not None: G[g] = np.maximum(filtre(c, a, n), 0)
    if gardes: G["albedo"], G["normal"] = a, n
    return G


def separer(G, monde=None):
    """dans Blender : G = {groupe: [objets]} ; monde : groupe de la voûte"""
    import bpy
    s = bpy.context.scene; vl = s.view_layers[0]
    for g in G:
        if g not in vl.lightgroups: vl.lightgroups.add(name=g)
        for o in G[g]: o.lightgroup = g
    if monde:
        if monde not in vl.lightgroups: vl.lightgroups.add(name=monde)
        s.world.lightgroup = monde
    vl.cycles.denoising_store_passes = True
if __name__ == "__main__":
    r = np.random.default_rng(1); y, x = np.mgrid[0:670, 0:1600]; b = np.stack([np.sin(x / 90) * .5 + .5, np.cos(y / 60) * .5 + .5, x * 0 + .2], -1).astype(np.float32); n = (b * r.exponential(1, b.shape)).astype(np.float32); import time; t = time.time(); o = filtre(n); print("%.2f s, erreur %.4f -> %.4f" % (time.time() - t, np.abs(n - b).mean(), np.abs(o - b).mean()))
