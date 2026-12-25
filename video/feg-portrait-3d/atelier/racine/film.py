"""film.py [--brouillon] [--son mix.wav] [--st] [--sortie x.mp4] [--taille 1920|1280|960] [--crf 18] [--de plan --a plan] : assemble le film complet d'après son2/montage.json.
Images : fini/<plan>/fini_%04d.png. En brouillon, une image manquante est remplacée par l'image d'essai la plus proche (epreuves/<plan>_mvt/ ou epreuves/<plan>/), ou par un carton gris au nom du plan.
La mention de la carte (son2/mention.ass) est sur toutes les versions ; --st incruste les sous-titres."""
import argparse, json, os, re, subprocess, sys, tempfile
B = os.path.dirname(os.path.abspath(__file__)); ap = argparse.ArgumentParser(); A = ap.add_argument
A("--brouillon", action="store_true"); A("--son", default=B + "/son2/mix.wav"); A("--st", action="store_true"); A("--sortie", required=True); A("--taille", type=int, default=1920); A("--crf", type=float, default=18); A("--audio", default="256k"); A("--de"); A("--a"); A("--rapide", action="store_true"); A("--maxrate", default="")
a = ap.parse_args(); P = json.load(open(B + "/son2/montage.json"))["plans"]; noms = [p for p, _ in P]
i0 = noms.index(a.de) if a.de else 0; i1 = noms.index(a.a) + 1 if a.a else len(P); debut = sum(n for _, n in P[:i0]) / 24; T = tempfile.mkdtemp(dir=B + "/out"); n = 0; manque = {}
def carton(p):
    q = "%s/%s.png" % (T, p)
    if not os.path.exists(q): subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=0x20242a:s=1920x1080", "-frames:v", "1", "-vf", "drawbox=0:0:1920:138:black:fill,drawbox=0:942:1920:138:black:fill,drawtext=text='%s':fontsize=90:fontcolor=0x8a93a0:x=(w-tw)/2:y=(h-th)/2" % p, q], check=True)
    return q
for p, k in P[i0:i1]:
    lot = lambda d: sorted((int(m.group(1)), d + "/" + f) for f in (os.listdir(d) if os.path.isdir(d) else []) if (m := re.fullmatch(r"fini_(\d{4})\.png", f)))
    E = lot(B + "/epreuves/" + p + "_mvt"); E = E if len(E) >= 8 else lot(B + "/epreuves/" + p)      # brouillon : l'essai de mouvement s'il existe, sinon les épreuves fixes
    for f in range(1, k + 1):
        q = "%s/fini/%s/fini_%04d.png" % (B, p, f)
        if not os.path.exists(q):
            manque[p] = manque.get(p, 0) + 1
            if not a.brouillon: continue
            q = min(E, key=lambda e: abs(e[0] - f))[1] if E else carton(p)
        n += 1; os.symlink(q, "%s/%05d.png" % (T, n))
if manque: print("images absentes :", ", ".join("%s %d" % x for x in manque.items()))
if manque and not a.brouillon: sys.exit("film incomplet : rien n'est écrit")
v = "subtitles=%s/son2/mention.ass" % B + (",subtitles=%s/son2/soustitres.ass:fontsdir=%s/son/police" % (B, B) if a.st else "")
if debut: v = "setpts=PTS+%.6f/TB,%s,setpts=PTS-%.6f/TB" % (debut, v, debut)
if a.taille != 1920: v += ",scale=%d:-2:flags=lanczos" % a.taille
v += ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"; dur = n / 24
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", T + "/%05d.png", "-ss", "%.6f" % debut, "-i", a.son, "-map", "0:v", "-map", "1:a", "-vf", v, "-c:v", "libx264", "-preset", "veryfast" if a.rapide else "slow", "-crf", str(a.crf)] + (["-maxrate", a.maxrate, "-bufsize", a.maxrate] if a.maxrate else []) + ["-profile:v", "high", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", a.audio, "-ar", "48000", "-movflags", "+faststart", "-t", "%.6f" % dur, a.sortie], check=True)
for f in os.listdir(T): os.unlink(T + "/" + f)
os.rmdir(T); print("%d images, %.2f s, %.1f Mo : %s" % (n, dur, os.path.getsize(a.sortie) / 1e6, a.sortie))
