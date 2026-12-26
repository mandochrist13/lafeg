"""compare_livraison.py <dossier> : chaque image des trois fichiers livrés est-elle bien l'image finie du plan, à sa place, dans sa dernière version ?
Compare les 2304 images de chaque fichier à fini/bf_aNN (480 x 200, bandes noires et sous-titres exclus). Une image d'un autre instant, d'un autre plan ou d'une version précédente ressort aussitôt.
    venv/bin/python tools/compare_livraison.py out/livraison-bf3
Seuil d'écart : 12 pour les fichiers 1080p, 40 pour la copie légère (la compression y laisse jusqu'à 16) ; une image fausse dépasse 600."""
import sys, os, re, glob, subprocess, tempfile, shutil
from concurrent.futures import ThreadPoolExecutor
B = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path.insert(0, B + "/plans")
import bf_commun as K
D = sys.argv[1]; T = tempfile.mkdtemp(prefix="cmp", dir=B + "/out"); L = []
for p, (deb, dur) in ((p, v[:2]) for p, v in K.PLANS.items()):
    n = round(dur * 24); L += [(p, k) for k in range(1, n + 1)]
for i, (p, k) in enumerate(L): os.symlink("%s/fini/bf_%s/fini_%04d.png" % (B, p, k), "%s/%05d.png" % (T, i + 1))
FI = sorted(glob.glob(D + "/*.mp4")); rec = max(os.path.getmtime(os.path.realpath("%s/%05d.png" % (T, i + 1))) for i in range(len(L))); deb = min(os.path.getmtime(f) for f in FI)
print(len(L), "images ;", "ATTENTION : une image finie est plus récente que les fichiers" if rec > deb else "aucune image finie n'est plus récente que les fichiers")
def compare(f):
    s = "%s/%s.txt" % (T, os.path.basename(f)); z = "scale=480:270:flags=area%s,format=yuv420p,crop=480:200:0:34"
    r = subprocess.run(["nice", "-n", "5", "ffmpeg", "-v", "error", "-xerror", "-threads", "1", "-framerate", "24", "-i", T + "/%05d.png", "-threads", "1", "-i", f, "-filter_complex", "[0:v]%s[a];[1:v]%s[b];[a][b]psnr=stats_file=%s" % (z % ":out_color_matrix=bt709:out_range=tv", z % "", s), "-f", "null", "-"], capture_output=True, text=True)
    m = [float(x) for x in re.findall(r"mse_y:([\d.]+)", open(s).read())]; return f, r.returncode, r.stderr[-300:], m
ok = True
with ThreadPoolExecutor(3) as ex:
    for f, c, e, m in ex.map(compare, FI):
        med = sorted(m)[len(m) // 2]; seuil = 40 if os.path.getsize(f) < 3e7 else 12; mauvais = [(L[i], round(x, 1)) for i, x in enumerate(m) if x > seuil]; bon = c == 0 and len(m) == len(L) and not mauvais; ok &= bon; i = max(range(len(m)), key=m.__getitem__)
        print("%-52s %d images, écart médian %.2f, le plus fort %.2f (%s image %d) : %s" % (os.path.basename(f), len(m), med, m[i], *L[i], "BON" if bon else "À REGARDER %s %s" % (mauvais[:12], e)))
shutil.rmtree(T); print("TOUTES LES IMAGES SONT LES BONNES" if ok and rec <= deb else "À REGARDER"); sys.exit(not (ok and rec <= deb))
