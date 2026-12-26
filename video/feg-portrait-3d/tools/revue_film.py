"""revue_film.py <film.mp4> <dossier> [montage.json] : contrôle du film complet exporté (les coupes viennent de son-complet/montage.json). Format, couleurs, volume, images répétées, sauts hors coupe, bandes noires, planches (coupes et une image sur 24)."""
import sys, subprocess, json, re, os, numpy as np, cv2
H = os.path.dirname(os.path.abspath(__file__)); PL = json.load(open(sys.argv[3] if len(sys.argv) > 3 else H + "/../son-complet/montage.json"))["plans"]; NOM = [p for p, _ in PL]; COUPES = [int(x) for x in np.cumsum([k for _, k in PL])[:-1]]
V, D = sys.argv[1], sys.argv[2]; os.makedirs(D, exist_ok=True); run = lambda *a: subprocess.run(a, capture_output=True, text=True)
p = json.loads(run("ffprobe", "-v", "error", "-count_frames", "-show_streams", "-show_format", "-of", "json", V).stdout); v = next(s for s in p["streams"] if s["codec_type"] == "video"); a = next((s for s in p["streams"] if s["codec_type"] == "audio"), {})
print("image  : %s %sx%s %s i/s, %s images lues, %.3f s, %s, %s/%s/%s %s" % (v["codec_name"], v["width"], v["height"], v["r_frame_rate"], v["nb_read_frames"], float(v["duration"]), v["pix_fmt"], v.get("color_primaries"), v.get("color_transfer"), v.get("color_space"), v.get("color_range")))
print("son    : %s %s Hz, %s voies, %.3f s ; fichier %.1f Mo" % (a.get("codec_name"), a.get("sample_rate"), a.get("channels"), float(a.get("duration", 0)), int(p["format"]["size"]) / 1e6))
e = run("ffmpeg", "-hide_banner", "-nostats", "-i", V, "-af", "ebur128=peak=true", "-f", "null", "-").stderr; r = e[e.rfind("Summary"):]; print("volume : " + ", ".join(re.sub(r"\s+", " ", x.strip()) for x in r.splitlines() if re.search(r"I:|LRA:|Peak:", x)))
C = cv2.VideoCapture(V); F = []; G = []; P = None; dif = []; bandes = 0; lum = []
while True:
    ok, f = C.read()
    if not ok: break
    if f.shape[0] != 1080: f = cv2.resize(f, (1920, 1080), interpolation=cv2.INTER_CUBIC)      # copie réduite : mêmes repères
    n = len(dif); g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32); s = cv2.GaussianBlur(g[138:942], (0, 0), 1.0); dif.append(np.nan if P is None else float(np.abs(s - P).mean())); P = s; lum.append(float(g[138:942].mean())); bandes = max(bandes, float(g[2:134].mean()), float(g[946:1000].mean()))
    F.append(cv2.resize(f[138:942], (384, 161), interpolation=cv2.INTER_AREA))
dif = np.array(dif); lum = np.array(lum); N = len(F); med = np.array([np.nanmedian(np.r_[dif[max(1, i - 5):i], dif[i + 1:i + 6]]) for i in range(1, N)]); med = np.r_[np.nan, med]
print("bandes : luminance maximale %.2f" % bandes); print("coupes : " + ", ".join("%s à l'image %d (écart %.1f)" % (NOM[i + 1], c + 1, dif[c]) for i, c in enumerate(COUPES) if c < N))
print("sauts hors coupe : " + (", ".join("%d (%.1f contre %.1f)" % (i + 1, dif[i], med[i]) for i in range(1, N) if i not in COUPES and dif[i] > 2.2 * med[i] + 1.2) or "aucun")); print("images répétées : " + (", ".join(str(i + 1) for i in range(1, N) if dif[i] < .05) or "aucune"))
J = [c for c in COUPES if c + 1 < N]
if J: cv2.imwrite(D + "/coupes.jpg", np.vstack([np.hstack([F[min(N - 1, c + k)] for k in (-2, -1, 0, 1)]) for c in J]), [cv2.IMWRITE_JPEG_QUALITY, 88])
K = [F[i] for i in range(0, N, 24)] + [F[-1]]
while len(K) % 6: K.append(np.zeros_like(F[0]))
for q in range(0, len(K), 42): cv2.imwrite(D + "/planche_%d.jpg" % (q // 42 + 1), np.vstack([np.hstack(K[i:i + 6]) for i in range(q, min(len(K), q + 42), 6)]), [cv2.IMWRITE_JPEG_QUALITY, 88]); np.savetxt(D + "/ecarts.csv", np.c_[np.arange(1, N + 1), dif, lum], fmt=["%d", "%.3f", "%.2f"], delimiter=",", header="image,ecart,luminosite")
E = [i for i in range(2, N - 2) if i not in COUPES and i - 1 not in COUPES and abs(lum[i] - lum[i - 1]) > 6 and abs(lum[i + 1] - lum[i]) > 6 and np.sign(lum[i] - lum[i - 1]) != np.sign(lum[i + 1] - lum[i])]
print("éclairs d'une image : " + (", ".join(str(i + 1) for i in E) or "aucun")); d = 0
for p, k in PL:
    if d < N: x = lum[d:d + k]; print("  %-4s images %4d à %4d : clarté %5.1f → %5.1f (moyenne %5.1f), mouvement moyen %.2f" % (p, d + 1, d + k, x[0], x[-1], x.mean(), np.nanmean(dif[d + 1:d + k])))
    d += k
