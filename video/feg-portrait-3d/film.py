"""film.py [--brouillon] [--son mix.wav] [--st] [--sortie x.mp4] [--taille 1920|1280|960] [--crf 18] [--de plan --a plan] : assemble le film complet d'après son-complet/montage.json.
Images : fini/<plan>/fini_%04d.png. En brouillon, une image manquante est remplacée par l'image d'essai la plus proche (epreuves/<plan>_mvt/ ou epreuves/<plan>/), ou par un carton gris au nom du plan.
Légendes datées (n5, n6, n10b) : images de fini/<plan>_leg, écrites par legendes.py ; si elles manquent ou sont plus vieilles que l'image finie, le film complet est refusé et le brouillon les calcule au passage.
Fin au noir après la dernière image de p5 : 10 images de fondu, puis 14 images noires (1908 images, 79,500 s) ; le son est complété par du silence s'il est plus court.
La mention de la carte (son-complet/mention.ass) est sur toutes les versions ; --st incruste les sous-titres (--ass : un autre fichier que son-complet/soustitres.ass)."""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
import cv2, numpy as np
B = os.path.dirname(os.path.abspath(__file__)); ap = argparse.ArgumentParser(); A = ap.add_argument
A("--brouillon", action="store_true"); A("--son", default=B + "/son-complet/pistes/mixage.flac"); A("--st", action="store_true"); A("--ass", default=B + "/son-complet/soustitres.ass"); A("--sortie", required=True); A("--taille", type=int, default=1920); A("--crf", type=float, default=18); A("--audio", default="256k"); A("--de"); A("--a"); A("--rapide", action="store_true"); A("--maxrate", default=""); A("--cible", type=float, default=0, help="poids visé en Mo : deux passes au lieu de --crf")
a = ap.parse_args(); P = json.load(open(B + "/son-complet/montage.json"))["plans"]; noms = [p for p, _ in P]
i0 = noms.index(a.de) if a.de else 0; i1 = noms.index(a.a) + 1 if a.a else len(P); debut = sum(n for _, n in P[:i0]) / 24; os.makedirs(B + "/out", exist_ok=True); T = tempfile.mkdtemp(dir=B + "/out"); n = 0; manque = {}; vieux = {}; q = None
import legendes
NOIR_FONDU, NOIR = 10, 14                                            # fin du film (son-complet/CORRECTIONS.md, point 8)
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
        if legendes.etat(p, f):
            g = "%s/fini/%s_leg/fini_%04d.png" % (B, p, f); fini = "/fini/%s/" % p in q
            if fini and os.path.exists(g) and os.path.getmtime(g) >= os.path.getmtime(q): q = g
            elif not a.brouillon: vieux[p] = vieux.get(p, 0) + 1
            else: g = "%s/leg_%s_%04d.png" % (T, p, f); cv2.imwrite(g, legendes.applique(p, f, cv2.imread(q)), [cv2.IMWRITE_PNG_COMPRESSION, 1]); q = g
        n += 1; os.symlink(q, "%s/%05d.png" % (T, n))
if manque: print("images absentes :", ", ".join("%s %d" % x for x in manque.items()))
if vieux: print("légendes absentes ou plus vieilles que l'image finie :", ", ".join("%s %d" % x for x in vieux.items()), "; à refaire : venv/bin/python legendes.py " + " ".join(vieux))
if (manque or vieux) and not a.brouillon: shutil.rmtree(T); sys.exit("film incomplet : rien n'est écrit")
if q and i1 == len(P) and P[-1][0] == "p5":                              # fin au noir : la dernière image s'éteint en lumière, puis noir
    der = legendes._lin[cv2.imread(q)]
    for i in range(1, NOIR_FONDU + NOIR + 1):
        k = max(0.0, 1 - i / (NOIR_FONDU + 1)); k = k * k * (3 - 2 * k); n += 1; cv2.imwrite("%s/%05d.png" % (T, n), np.round(legendes._cod(der * k)).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
v = "subtitles=%s/son-complet/mention.ass" % B + (",subtitles=%s:fontsdir=%s/son/police" % (os.path.abspath(a.ass), B) if a.st else "")
if debut: v = "setpts=PTS+%.6f/TB,%s,setpts=PTS-%.6f/TB" % (debut, v, debut)
if a.taille != 1920: v += ",scale=%d:-2:flags=lanczos" % a.taille
v += ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"; dur = n / 24
ENTREE = ["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", T + "/%05d.png"]; X = ["-vf", v, "-c:v", "libx264", "-preset", "veryfast" if a.rapide else "slow", "-profile:v", "high", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]
if a.cible:                                                              # poids fixé d'avance (GitHub refuse les fichiers de plus de 100 Mo) : le débit se répartit selon la difficulté de chaque plan
    d = (a.cible * 8e6 * .992 / dur - float(a.audio.rstrip("k")) * 1000) / 1000; Q = ["-b:v", "%dk" % d, "-maxrate", "%dk" % (d * 2.2), "-bufsize", "%dk" % (d * 3), "-passlogfile", T + "/passe"]
    subprocess.run(ENTREE + X + Q + ["-pass", "1", "-an", "-f", "null", "-"], check=True); Q += ["-pass", "2"]
else: Q = ["-crf", str(a.crf)] + (["-maxrate", a.maxrate, "-bufsize", a.maxrate] if a.maxrate else [])
subprocess.run(ENTREE + ["-ss", "%.6f" % debut, "-i", a.son, "-map", "0:v", "-map", "1:a"] + X + Q + ["-af", "apad", "-c:a", "aac", "-b:a", a.audio, "-ar", "48000", "-movflags", "+faststart", "-t", "%.6f" % dur, a.sortie], check=True)
for f in os.listdir(T): os.unlink(T + "/" + f)
os.rmdir(T); print("%d images, %.2f s, %.1f Mo : %s" % (n, dur, os.path.getsize(a.sortie) / 1e6, a.sortie))
