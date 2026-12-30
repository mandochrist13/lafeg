"""film.py [--brouillon] [--son montage/mix.wav] [--st] --sortie x.mp4 [--taille 1920|1280|960] [--crf 18] [--cible Mo] [--de plan --a plan] [--noms] : assemble « Apportez votre chaise » (24 images/s) d'après montage/edl.py.
Images : ../b3d/fini/<plan>/fini_%04d.png. En brouillon, une image absente est remplacée par l'épreuve la plus proche du même plan (../b3d/epreuves/<plan>, <plan>_mvt), ou par un carton. f12_juin = f12a3 + f12b4 + f12c3 mis bout à bout (MORCEAUX)."""
import argparse, collections, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); B = "/tmp/claude-0/s/484716051818/scratchpad/b3d"; sys.path.insert(0, H)
import cv2, numpy as np
from edl import PLANS, IPS, JUIN, debuts
import etiquettes
ap = argparse.ArgumentParser(); A = ap.add_argument
A("--brouillon", action="store_true"); A("--son", default=H + "/mix.wav"); A("--st", action="store_true"); A("--ass", default=H + "/soustitres.ass"); A("--sortie", required=True); A("--taille", type=int, default=1920); A("--crf", type=float, default=18); A("--audio", default="256k"); A("--de"); A("--a"); A("--cible", type=float); A("--maxrate"); A("--preset"); A("--images", type=int); A("--saute", type=int, default=0); A("--noms", action="store_true"); A("--mention"); A("--sans", action="store_true", help="sans les repères écrits"); A("--aussi", help="seconde sortie, sous-titrée, faite du même passage : les images ne sont lues et légendées qu'une fois"); A("--collable", action="store_true", help="en-têtes identiques d'un morceau à l'autre : scripts/troncons.py les colle sans réencoder")
a = ap.parse_args(); D, TOT = debuts(); N = [p for p, _ in PLANS]; i0 = N.index(a.de) if a.de else 0; i1 = N.index(a.a) + 1 if a.a else len(N); debut = D[N[i0]][0]
MORCEAUX = {"f12_juin": [(x, n / 24) for x, n in zip(("f12a3", "f12b4", "f12c3"), JUIN)]}           # plan du montage → plans calculés et leur durée (s)
T = tempfile.mkdtemp(dir=B + "/out"); n = 0; manque = {}; SUITE = []      # SUITE : (image, instant) dans l'ordre ; les images partent directement vers ffmpeg, sans copie sur le disque
def carton(p):
    q = "%s/%s.png" % (T, p)
    if not os.path.exists(q): im = np.zeros((1080, 1920, 3), np.uint8); im[138:942] = (42, 36, 32); cv2.putText(im, p, (620, 570), cv2.FONT_HERSHEY_SIMPLEX, 3, (160, 147, 138), 6, cv2.LINE_AA); cv2.imwrite(q, im)
    return q
def lot(d): return {int(m.group(1)): d + "/" + f for f in (os.listdir(d) if os.path.isdir(d) else []) if (m := re.fullmatch(r"fini_(\d{4})\.png", f)) and os.path.getsize(d + "/" + f) > 5000}
def trouve(p, f, cache={}):
    q = "%s/fini/%s/fini_%04d.png" % (B, p, f)
    if os.path.exists(q): return q
    manque[p] = manque.get(p, 0) + 1
    if not a.brouillon: return None
    if p not in cache:
        E = {}
        for d in ("epreuves/" + p, "epreuves/%s_mvt" % p, "fini/" + p):
            for k, x in lot(B + "/" + d).items(): E[k] = x if k not in E or os.path.getmtime(x) > os.path.getmtime(E[k]) else E[k]
        cache[p] = E
    E = cache[p]; return min((abs(k - f), x) for k, x in E.items())[1] if E else carton(p)
rang = 0
for p in N[i0:i1]:
    d, du = D[p]; k0 = int(round(d * IPS)); k1 = int(round((d + du) * IPS)); L = []
    for q, x in MORCEAUX.get(p, [(p, du)]): L += [(q, i + 1) for i in range(int(round(x * IPS)))]
    for i in range(k1 - k0):
        rang += 1
        if rang <= a.saute or a.images and rang > a.saute + a.images: continue      # --saute N --images M : seulement M images après les N premières (un plan encodé en deux morceaux)
        q = trouve(*L[min(i, len(L) - 1)]); t = (k0 + i) / IPS; n += 1
        if q is not None: SUITE.append((q, t))
if manque: print("images absentes :", ", ".join("%s %d" % x for x in manque.items()))
if manque and not a.brouillon: shutil.rmtree(T); sys.exit("film incomplet : rien n'est écrit")
debut += a.saute / IPS; dur = n / IPS
def filtre(st):
    v = "scale=1920:1080:flags=bilinear,"
    if a.noms: v += ",".join("drawtext=text='%s  %%{pts\\:flt}':fontsize=26:fontcolor=0x7a8390:x=30:y=1040:enable='between(t,%.4f,%.4f)'" % (p, D[p][0] - debut, D[p][0] + D[p][1] - debut - .001) for p in N[i0:i1]) + ","
    if a.mention: v += "drawtext=fontfile=%s:text='%s':fontsize=22:fontcolor=0x9a9389:x=36:y=18," % ([H + "/polices/" + q for q in sorted(os.listdir(H + "/polices")) if q.endswith("Medium.ttf")][0], a.mention)      # « version de travail », en haut à gauche de la bande noire
    if st: v += "%ssubtitles=%s:fontsdir=%s%s," % ("setpts=PTS+round(%.6f/TB)," % debut if debut else "", os.path.abspath(a.ass), H + "/polices", ",setpts=PTS-round(%.6f/TB)" % debut if debut else "")      # arrondi : sinon un morceau qui commence à un tiers de seconde a ses sous-titres une image en retard
    if a.taille != 1920: v += "scale=%d:-2:flags=lanczos," % a.taille
    v += "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1"; return v
E = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-framerate", str(IPS), "-i", "-"]; X = ["-vf", filtre(a.st), "-c:v", "libx264", "-preset", a.preset or ("veryfast" if a.brouillon else "slow"), "-profile:v", "high", "-level", "4.1", "-refs", "4", "-g", "48", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"] + (["-x264-params", "stitchable=1"] if a.collable else [])
def charge(x):
    im = cv2.imread(x[0]); assert im is not None and im.shape == (1080, 1920, 3), x[0]
    return (im if a.sans or not etiquettes.actives(x[1]) else etiquettes.pose(im, x[1])).tobytes()
def lance(cmd):
    P = subprocess.Popen(cmd, stdin=subprocess.PIPE); R = iter(SUITE); F = collections.deque()
    with ThreadPoolExecutor(2) as ex:
        for x in R:
            F.append(ex.submit(charge, x))
            if len(F) >= 6: P.stdin.write(F.popleft().result())
        while F: P.stdin.write(F.popleft().result())
    P.stdin.close()
    if P.wait(): sys.exit("ffmpeg a échoué")
if a.aussi:                                                                 # la référence et la copie sous-titrée ensemble, en deux passes
    d = (a.cible * 8e6 * .992 / dur - float(a.audio.rstrip("k")) * 1000) / 1000; FC = ["-filter_complex", "[0:v]split=2[a][b];[a]%s[o1];[b]%s[o2]" % (filtre(False), filtre(True))]
    def sorties(p, S): return sum((["-map", "[o%d]" % i] + X[2:] + ["-b:v", "%dk" % d, "-maxrate", "%dk" % (d * 2.2), "-bufsize", "%dk" % (d * 3), "-passlogfile", "%s/passe%d" % (T, i), "-pass", str(p), "-an"] + s for i, s in S), [])
    lance(E + FC + sorties(1, [(i, ["-f", "null", "-"]) for i in (1, 2)])); lance(E + FC + sorties(2, [(i, ["-movflags", "+faststart", "-t", "%.6f" % dur, s]) for i, s in ((1, a.sortie), (2, a.aussi))])); shutil.rmtree(T)
    print("%d images, %.2f s : %s, %s" % (n, dur, a.sortie, a.aussi)); sys.exit()
if a.cible:
    d = (a.cible * 8e6 * .992 / dur - float(a.audio.rstrip("k")) * 1000) / 1000; Q = ["-b:v", "%dk" % d, "-maxrate", "%dk" % (d * 2.2), "-bufsize", "%dk" % (d * 3), "-passlogfile", T + "/passe"]; lance(E + X + Q + ["-pass", "1", "-an", "-f", "null", "-"]); Q += ["-pass", "2"]
else: Q = ["-crf", str(a.crf)] + (["-maxrate", a.maxrate, "-bufsize", a.maxrate] if a.maxrate else [])
S = ["-ss", "%.6f" % debut, "-i", a.son, "-map", "0:v", "-map", "1:a"] if os.path.exists(a.son) else []
lance(E + S + X + Q + (["-af", "apad", "-c:a", "aac", "-b:a", a.audio, "-ar", "48000"] if S else []) + ["-movflags", "+faststart", "-t", "%.6f" % dur, a.sortie]); shutil.rmtree(T)
print("%d images, %.2f s, %.1f Mo : %s" % (n, dur, os.path.getsize(a.sortie) / 1e6, a.sortie))
