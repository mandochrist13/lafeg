"""f02_phares.py <images…> : range les images entières de final/f02_phares (le passage des phares, calculé à toutes les images) dans les copies légères de f02_nuit, voisins compris (reflet de lune adouci comme aux autres images)"""
import sys, os, json, numpy as np
B = "/tmp/claude-0/s/484716051818/scratchpad/b3d"; sys.path[:0] = [B + "/tools", B + "/plans"]
from finish import read_exr, load_cam
from f02_fenetre import pose
C, N, J = B + "/final/f02_nuit_c", B + "/final/f02_phares", B + "/final/f02_nuit/cams.json"
for f in (int(x) for x in sys.argv[1:]):
    E = read_exr("%s/%04d.exr" % (N, f)); cam = load_cam(J, f); o = np.asarray(cam["matrix"], float)[:3, 3]; P = E["pos"]; q = np.where(np.abs(P).sum(-1) < 1e-6, 0, np.sqrt(((P - o) ** 2).sum(-1))).astype(np.float32)
    Z = dict(rgb=E["rgb"].astype(np.float16), alpha=(np.clip(E["alpha"], 0, 1) * 255 + .5).astype(np.uint8), dist=q); Z = pose(Z, E, cam); p = "%s/%04d.npz" % (C, f); np.savez_compressed(p + ".tmp.npz", **Z); os.replace(p + ".tmp.npz", p)
    v = np.load("%s/%04d.npz" % (C, f - 1)); print("rangée", f, Z["rgb"].shape, "luminance %.5f (image d'avant %.5f)" % (Z["rgb"].astype(np.float32).mean(), v["rgb"].astype(np.float32).mean()), flush=True)
