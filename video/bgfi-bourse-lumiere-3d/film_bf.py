"""film_bf.py [--brouillon] [--son son3/mix.wav] [--st] --sortie x.mp4 [--taille 1920|1280|960|640] [--crf 18] [--cible Mo] [--de a03 --a a05] : assemble le film BGFIBourse « Le port, la nuit » (96,0 s, 2304 images) d'après plans/bf_commun.py.
Images : fini/bf_<plan>/fini_%04d.png. En brouillon, une image manquante est remplacée par l'épreuve la plus proche de ce plan (epreuves/bf_<plan>/, epreuves/bf_<plan>_mvt/), ou par un carton gris au nom du plan ; le nom du plan est alors écrit dans la bande noire.
--st incruste son3/soustitres.ass (--ass : un autre fichier)."""
import argparse, os, re, shutil, subprocess, sys, tempfile
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, B + "/plans")
import cv2, numpy as np
import bf_commun as K
ap = argparse.ArgumentParser(); A = ap.add_argument
A("--brouillon", action="store_true"); A("--son", default=B + "/son3/mix.wav"); A("--st", action="store_true"); A("--ass", default=B + "/son3/soustitres.ass"); A("--sortie", required=True); A("--taille", type=int, default=1920); A("--crf", type=float, default=18); A("--audio", default="256k"); A("--de"); A("--a"); A("--rapide", action="store_true"); A("--cible", type=float); A("--maxrate"); A("--noms", action="store_true")
a = ap.parse_args(); N = list(K.PLANS); i0 = N.index(a.de) if a.de else 0; i1 = N.index(a.a) + 1 if a.a else len(N); debut = K.PLANS[N[i0]][0]; os.makedirs(B + "/out", exist_ok=True); T = tempfile.mkdtemp(dir=B + "/out"); n = 0; manque, douteux = {}, []
def carton(p):
    q = "%s/%s.png" % (T, p)
    if not os.path.exists(q): im = np.zeros((1080, 1920, 3), np.uint8); im[138:942] = (42, 36, 32); cv2.putText(im, p.upper(), (800, 570), cv2.FONT_HERSHEY_SIMPLEX, 4, (160, 147, 138), 8, cv2.LINE_AA); cv2.imwrite(q, im)
    return q
def lot(d):
    o = []
    for f in (os.listdir(d) if os.path.isdir(d) else []):
        m = re.fullmatch(r"fini_(\d{4})\.png", f)
        if m and os.path.getsize(d + "/" + f) > 5000: o.append((int(m.group(1)), d + "/" + f))
    return sorted(o)
for p in N[i0:i1]:
    E = None
    for f in range(1, K.images(p) + 1):
        q = "%s/fini/bf_%s/fini_%04d.png" % (B, p, f)
        if not os.path.exists(q):
            manque[p] = manque.get(p, 0) + 1
            if not a.brouillon: continue
            if E is None:
                E = {}
                for d in ("epreuves/bf_%s" % p, "epreuves/bf_%s_mvt" % p, "fini/bf_%s" % p):
                    for k, x in lot("%s/%s" % (B, d)): E[k] = x if k not in E or os.path.getmtime(x) > os.path.getmtime(E[k]) else E[k]
            q = min(((abs(k - f), x) for k, x in E.items()), key=lambda e: e[0])[1] if E else carton(p)
        n += 1; os.symlink(q, "%s/%05d.png" % (T, n))
if manque: print("images absentes :", ", ".join("%s %d" % x for x in manque.items()))
if manque and not a.brouillon: shutil.rmtree(T); sys.exit("film incomplet : rien n'est écrit")
v = "scale=1920:1080:flags=bilinear,"
if a.noms: v += ",".join("drawtext=text='%s  %%{pts\\:flt}':fontsize=30:fontcolor=0x9aa3b0:x=40:y=60:enable='between(t,%.4f,%.4f)'" % (p.upper(), K.PLANS[p][0] - debut, K.PLANS[p][0] + K.PLANS[p][1] - debut - .001) for p in N[i0:i1]) + ","
if a.st: v += "%ssubtitles=%s:fontsdir=%s%s," % ("setpts=PTS+%.6f/TB," % debut if debut else "", os.path.abspath(a.ass), B + "/lib/bl/polices", ",setpts=PTS-%.6f/TB" % debut if debut else "")
if a.taille != 1920: v += "scale=%d:-2:flags=lanczos," % a.taille
v += "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1"; dur = n / 24
ENTREE = ["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", T + "/%05d.png"]; X = ["-vf", v, "-c:v", "libx264", "-preset", "veryfast" if a.rapide or a.brouillon else "slow", "-profile:v", "high", "-level", "4.1", "-refs", "4", "-g", "48", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]
if a.cible:
    d = (a.cible * 8e6 * .992 / dur - float(a.audio.rstrip("k")) * 1000) / 1000; Q = ["-b:v", "%dk" % d, "-maxrate", "%dk" % (d * 2.2), "-bufsize", "%dk" % (d * 3), "-passlogfile", T + "/passe"]
    subprocess.run(ENTREE + X + Q + ["-pass", "1", "-an", "-f", "null", "-"], check=True); Q += ["-pass", "2"]
else: Q = ["-crf", str(a.crf)] + (["-maxrate", a.maxrate, "-bufsize", a.maxrate] if a.maxrate else [])
S = ["-ss", "%.6f" % debut, "-i", a.son, "-map", "0:v", "-map", "1:a"] if os.path.exists(a.son) else []
subprocess.run(ENTREE + S + X + Q + (["-af", "apad", "-c:a", "aac", "-b:a", a.audio, "-ar", "48000"] if S else []) + ["-movflags", "+faststart", "-t", "%.6f" % dur, a.sortie], check=True)
for f in os.listdir(T): os.unlink(T + "/" + f)
os.rmdir(T); print("%d images, %.2f s, %.1f Mo : %s" % (n, dur, os.path.getsize(a.sortie) / 1e6, a.sortie))
