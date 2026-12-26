"""verif_livraison.py [dossier] : contrôle les trois fichiers livrés du film BGFIBourse 3D, dans les fichiers eux-mêmes.
Pour chacun : format, couleurs, nombre d'images et durées, lecture immédiate (moov en tête), poids, sonie et crête vraie ; puis trois images par plan (première, milieu, dernière) comparées aux images finies : un plan absent, décalé ou d'un ancien calcul saute aux yeux. Écrit out/livraison.txt."""
import json, os, struct, subprocess, sys, re
import numpy as np, cv2
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, B + "/plans")
import bf_commun as K
D = sys.argv[1] if len(sys.argv) > 1 else B + "/out/livraison-bf"; L = []; faute = 0
def dit(s, bon=True):
    global faute
    if not bon: faute += 1
    L.append(("   " if bon else "!! ") + s); print(L[-1], flush=True)
F, n0 = [], 0                                                                          # (numéro dans le film, image finie)
for p in K.PLANS:
    n = K.images(p)
    for k in (1, n // 2, n): F.append((n0 + k - 1, "%s/fini/bf_%s/fini_%04d.png" % (B, p, k), p, k))
    n0 += n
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
for nom, w, h in (("BGFIBourse-le-port-la-nuit-3D.mp4", 1920, 1080), ("BGFIBourse-le-port-la-nuit-3D-sous-titres.mp4", 1920, 1080), ("BGFIBourse-le-port-la-nuit-3D-whatsapp.mp4", 1280, 720)):
    q = os.path.join(D, nom); L.append("\n" + nom); print(L[-1])
    if not os.path.exists(q): dit("absent", False); continue
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-show_streams", "-show_format", "-of", "json", q], capture_output=True, text=True).stdout); v = [s for s in j["streams"] if s["codec_type"] == "video"][0]; a = [s for s in j["streams"] if s["codec_type"] == "audio"][0]; mo = os.path.getsize(q) / 1e6
    dit("image : %s %s, %dx%d, %s, %s images/s, %s images, %.3f s" % (v["codec_name"], v["profile"], v["width"], v["height"], v["pix_fmt"], v["r_frame_rate"], v["nb_read_packets"], float(v["duration"])), (v["codec_name"], v["width"], v["height"], v["pix_fmt"], v["r_frame_rate"], v["avg_frame_rate"], int(v["nb_read_packets"])) == ("h264", w, h, "yuv420p", "24/1", "24/1", n0) and abs(float(v["duration"]) - n0 / 24) < .002)
    dit("couleurs : %s / %s / %s / %s" % tuple(v.get(k) for k in ("color_range", "color_space", "color_transfer", "color_primaries")), all(v.get(k) == x for k, x in (("color_range", "tv"), ("color_space", "bt709"), ("color_transfer", "bt709"), ("color_primaries", "bt709"))))
    dit("son : %s, %s Hz, %s voies, %.3f s" % (a["codec_name"], a["sample_rate"], a["channels"], float(a["duration"])), a["codec_name"] == "aac" and a["channels"] == 2 and abs(float(a["duration"]) - n0 / 24) < .03)
    at = atomes(q); dit("lecture immédiate : %s ; %.1f Mo" % (" ".join(at), mo), "moov" in at and ("mdat" not in at or at.index("moov") < at.index("mdat")) and mo < 95)
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", q, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; i, t = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1]); dit("sonie %.1f LUFS, crête vraie %.1f dBTP" % (i, t), abs(i + 16) < .4 and t <= -1.)
    s = "+".join("eq(n\\,%d)" % f for f, _, _, _ in sorted(set(F))); r = subprocess.run(["ffmpeg", "-v", "error", "-i", q, "-map", "0:v", "-vf", "select='%s',scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24" % s, "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True).stdout; I = np.frombuffer(r, np.uint8).reshape(-1, h, w, 3); E = []
    y0, y1 = 138 * h // 1080, 942 * h // 1080
    for x, (f, p, n, k) in zip(I, sorted(F)):
        im = cv2.imread(p); im = im if w == 1920 else cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA); E.append((float(np.abs(x[y0:y1].astype(np.int16) - im[y0:y1]).mean()), n, k))
    pire = sorted(E, reverse=True)[:4]; dit("%d images comparées aux images finies : écart moyen %.2f, les plus forts : %s" % (len(E), np.mean([e[0] for e in E]), ", ".join("%s %d (%.2f)" % (n, k, e) for e, n, k in pire)), len(E) == len(F) and pire[0][0] < 6)
L.append("\n%s" % ("TOUT EST BON" if not faute else "%d POINT(S) À REGARDER" % faute)); print(L[-1]); open(B + "/out/livraison.txt", "w").write("\n".join(L).strip() + "\n"); sys.exit(1 if faute else 0)
