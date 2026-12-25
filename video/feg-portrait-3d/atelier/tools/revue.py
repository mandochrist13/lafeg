"""revue.py <film.mp4> <dossier> : contrôle du fichier exporté. Format, couleurs, volume, images répétées, sauts hors coupe, bandes noires, planches (coupes et une image sur 24)."""
import sys, subprocess, json, re, os, numpy as np, cv2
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
    F.append(cv2.resize(f[138:942], (480, 201), interpolation=cv2.INTER_AREA))
dif = np.array(dif); lum = np.array(lum); N = len(F); COUPES = [120, 210, 342, 450]; med = np.array([np.nanmedian(np.r_[dif[max(1, i - 5):i], dif[i + 1:i + 6]]) for i in range(1, N)]); med = np.r_[np.nan, med]
print("bandes : luminance maximale %.2f" % bandes); print("coupes : " + ", ".join("image %d écart %.1f" % (c + 1, dif[c]) for c in COUPES if c < N))
print("sauts hors coupe : " + (", ".join("%d (%.1f contre %.1f)" % (i + 1, dif[i], med[i]) for i in range(1, N) if i not in COUPES and dif[i] > 2.2 * med[i] + 1.2) or "aucun")); print("images répétées : " + (", ".join(str(i + 1) for i in range(1, N) if dif[i] < .05) or "aucune"))
J = [c for c in COUPES if c + 1 < N]
if J: cv2.imwrite(D + "/coupes.png", np.vstack([np.hstack([F[min(N - 1, c + k)] for k in (-2, -1, 0, 1)]) for c in J]))
K = [F[i] for i in range(0, N, 24)] + [F[-1]]
while len(K) % 4: K.append(np.zeros_like(F[0]))
cv2.imwrite(D + "/planche.png", np.vstack([np.hstack(K[i:i + 4]) for i in range(0, len(K), 4)])); np.savetxt(D + "/ecarts.csv", np.c_[np.arange(1, N + 1), dif, lum], fmt=["%d", "%.3f", "%.2f"], delimiter=",", header="image,ecart,luminosite")
