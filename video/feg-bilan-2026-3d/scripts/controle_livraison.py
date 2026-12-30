"""controle_livraison.py [dossier] [--prepare] : contrôle les trois vidéos livrées, dans les fichiers eux-mêmes : format, couleurs, nombre d'images, durée, lecture immédiate, poids, sonie, crête vraie ;
puis compare CHAQUE image de chaque fichier à l'image finie du plan (480 x 200, bandes noires exclues) : une image d'un autre instant, d'un autre plan ou d'une ancienne version ressort aussitôt. Écrit <dossier>/controle.txt. --prepare : réduit d'avance les images finies des plans complets, sans rien contrôler."""
import glob, json, os, re, struct, subprocess, sys
import cv2, hashlib, numpy as np
from concurrent.futures import ThreadPoolExecutor
S = "/tmp/claude-0/s/484716051818/scratchpad"; F, B = S + "/feg26", S + "/b3d"; sys.path.insert(0, F + "/montage"); from edl import PLANS, JUIN, debuts; import etiquettes
DEB, _ = debuts(); RANG = {}      # (plan calculé, image) → instant du film : les dates et les repères posés sur les images font partie de la référence
A_ = [x for x in sys.argv[1:] if not x.startswith("--")]; D = A_[0] if A_ else F + "/livraison"; M = {"f12_juin": [("f12a3", JUIN[0]), ("f12b3", JUIN[1]), ("f12c3", JUIN[2])]}; L = []; faute = 0; O = []
for p, d in PLANS: L += [(q, k) for q, n in M.get(p, [(p, round(d * 24))]) for k in range(1, n + 1)]
for i_, x_ in enumerate(L): RANG[x_] = i_ / 24
ESSAI = int(os.environ.get("ESSAI", 0)); L = L[:ESSAI] if ESSAI else L; n0 = len(L)      # ESSAI=240 : essai du contrôle lui-même sur les premières images
def dit(s, bon=True):
    global faute; faute += not bon; O.append(("   " if bon else "!! ") + s); print(O[-1], flush=True)
def atomes(p):
    o = []
    with open(p, "rb") as f:
        while len(o) < 6:
            h = f.read(8)
            if len(h) < 8: break
            t, c = struct.unpack(">I4s", h); s = 8
            if t == 1: t = struct.unpack(">Q", f.read(8))[0]; s = 16
            o.append(c.decode("latin1")); f.seek(t - s, 1)
            if t == 0: break
    return o
REF = B + ("/out/ref_essai" if ESSAI else "/out/ref_ctl"); os.makedirs(REF, exist_ok=True); VF = "scale=480:270:flags=area%s,format=yuv420p,crop=480:200:0:34,extractplanes=y"; TI = 480 * 200      # chaque image réduite à 480 x 200, luminance seule
ETQ = hashlib.md5(b"".join(open(F + "/montage/" + x, "rb").read() for x in ("edl.py", "etiquettes.py"))).hexdigest()      # les références sont refaites si un texte posé change
def png(p, k): return "%s/fini/%s/fini_%04d.png" % (B, p, k)
def reference(x):
    """les images finies d'un plan, réduites une seule fois et gardées ; refaites dès qu'une image a changé (date ou taille)"""
    p, n = x; o = "%s/%s.y" % (REF, p); e = json.dumps([[os.path.getmtime(png(p, k)), os.path.getsize(png(p, k))] for k in range(1, n + 1)] + [ETQ])
    if os.path.exists(o) and os.path.exists(o + ".json") and open(o + ".json").read() == e and os.path.getsize(o) == n * TI: return "gardé"
    q = subprocess.Popen(["ffmpeg", "-v", "error", "-xerror", "-y", "-threads", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-framerate", "24", "-i", "-", "-frames:v", str(n), "-vf", VF % ":out_color_matrix=bt709:out_range=tv", "-f", "rawvideo", "-pix_fmt", "gray", o], stdin=subprocess.PIPE)
    for k in range(1, n + 1): im = cv2.imread(png(p, k)); t = RANG[(p, k)]; q.stdin.write((etiquettes.pose(im, t) if etiquettes.actives(t) else im).tobytes())
    q.stdin.close(); assert q.wait() == 0, p
    assert os.path.getsize(o) == n * TI, (p, "images en trop ou en moins"); open(o + ".json", "w").write(e); return "refait"
PL = {}
for p, k in L: PL[p] = max(PL.get(p, 0), k)
complets = [(p, n) for p, n in PL.items() if all(os.path.exists(png(p, k)) for k in range(1, n + 1))]
with ThreadPoolExecutor(4) as ex: E_ = dict(zip(complets, ex.map(reference, complets)))
print("références :", list(E_.values()).count("gardé"), "gardées,", list(E_.values()).count("refait"), "refaites", "" if len(complets) == len(PL) else "; plans incomplets : %s" % [p for p in PL if (p, PL[p]) not in complets], flush=True)
if "--prepare" in sys.argv: sys.exit()
FI = sorted(glob.glob(D + "/*.mp4")); rec = max(os.path.getmtime(png(p, k)) for p, k in L); dit("%d images attendues ; %d fichiers" % (n0, len(FI)), len(FI) == 3); dit("aucune image finie n'est plus récente que les fichiers" if rec <= min(os.path.getmtime(f) for f in FI) else "une image finie est PLUS RÉCENTE que les fichiers", rec <= min(os.path.getmtime(f) for f in FI))
def compare(f):
    q = subprocess.Popen(["ffmpeg", "-v", "error", "-xerror", "-threads", "2", "-i", f, "-vf", VF % "", *(["-frames:v", str(ESSAI)] if ESSAI else []), "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE); m = []; R = {p: open("%s/%s.y" % (REF, p), "rb") for p in PL}
    for p, k in L:
        b = q.stdout.read(TI)
        if len(b) < TI: break
        R[p].seek((k - 1) * TI); a = np.frombuffer(R[p].read(TI), np.uint8).astype(np.float32) - np.frombuffer(b, np.uint8); m.append(float((a * a).mean()))
    reste = len(q.stdout.read()) // TI; e = q.stderr.read().decode()[-300:]; return f, q.wait() or reste, e, m
def mesure(q):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-show_streams", "-show_format", "-of", "json", q], capture_output=True, text=True).stdout); e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", q, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; return j, float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
with ThreadPoolExecutor(3) as ex: C = {f: (c, e, m) for f, c, e, m in ex.map(compare, FI)}; ME = dict(zip(FI, ex.map(mesure, FI)))
for q in FI:
    O.append("\n" + os.path.basename(q)); print(O[-1]); j, i, t = ME[q]; v = [s for s in j["streams"] if s["codec_type"] == "video"][0]; a = [s for s in j["streams"] if s["codec_type"] == "audio"][0]; mo = os.path.getsize(q) / 1e6; w, h = (1280, 720) if "whatsapp" in q else (1920, 1080)
    dit("image : %s %s, %dx%d, %s, %s images/s, %s images, %.3f s" % (v["codec_name"], v["profile"], v["width"], v["height"], v["pix_fmt"], v["r_frame_rate"], v["nb_read_packets"], float(v["duration"])), (v["codec_name"], v["width"], v["height"], v["pix_fmt"], v["r_frame_rate"], int(v["nb_read_packets"])) == ("h264", w, h, "yuv420p", "24/1", n0) and abs(float(v["duration"]) - n0 / 24) < .002)
    dit("couleurs : %s / %s / %s / %s" % tuple(v.get(k) for k in ("color_range", "color_space", "color_transfer", "color_primaries")), all(v.get(k) == x for k, x in (("color_range", "tv"), ("color_space", "bt709"), ("color_transfer", "bt709"), ("color_primaries", "bt709"))))
    dit("son : %s, %s Hz, %s voies, %.3f s" % (a["codec_name"], a["sample_rate"], a["channels"], float(a["duration"])), a["codec_name"] == "aac" and a["channels"] == 2 and abs(float(a["duration"]) - n0 / 24) < .03)
    at = atomes(q); dit("lecture immédiate : %s ; %.1f Mo" % (" ".join(at), mo), "moov" in at and ("mdat" not in at or at.index("moov") < at.index("mdat")) and mo < (16 if "whatsapp" in q else 97))
    dit("sonie %.1f LUFS, crête vraie %.1f dBTP" % (i, t), abs(i + 16) < .4 and t <= -1.)
    c, e, m = C[q]; seuil = 60 if "whatsapp" in q else 25; ma = [(L[i], round(x, 1)) for i, x in enumerate(m) if x > seuil]; k = max(range(len(m)), key=m.__getitem__) if m else 0
    dit("chaque image comparée : %d, écart médian %.2f, le plus fort %.2f (%s image %d)%s" % (len(m), sorted(m)[len(m) // 2] if m else -1, m[k] if m else -1, *L[k], "" if not ma else " ; à regarder : %s %s" % (ma[:10], e)), c == 0 and len(m) == n0 and not ma)
O.append("\n" + ("TOUT EST BON" if not faute else "%d POINT(S) À REGARDER" % faute)); print(O[-1]); open(D + "/controle.txt", "w").write("\n".join(O)); sys.exit(bool(faute))
