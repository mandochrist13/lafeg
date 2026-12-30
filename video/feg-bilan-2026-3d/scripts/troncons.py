"""troncons.py encode <a|b|c|d|e>…  : encode en avance un ou plusieurs morceaux du film, sans le son, dans les trois versions (référence, sous-titres, WhatsApp)
troncons.py colle <dossier>       : colle les cinq morceaux (a, b, c, d, e : ordre du film), ajoute le son (montage/mix.wav), la couverture et les sous-titres séparés ; ce sont les fichiers livrés
troncons.py telephone <a|b|c|d|e>… : refait seulement la copie WhatsApp de ces morceaux, à partir de la référence déjà encodée
troncons.py etat                  : ce qui est encodé, et si une image finie a changé depuis
Mêmes réglages que livrer.sh ; seul l'ordre des calculs change. Le contrôle image par image reste scripts/controle_livraison.py."""
import glob, json, os, re, subprocess, sys
F = "/tmp/claude-0/s/484716051818/scratchpad/feg26"; B = "/tmp/claude-0/s/484716051818/scratchpad/b3d"; T = F + "/troncons"; PY = B + "/venv/bin/python"; N = "FEG-voeux-2027-apportez-votre-chaise"
sys.path.insert(0, F + "/montage"); os.chdir(F + "/montage")
from edl import PLANS, debuts
MORCEAUX = {"a": ("f01_meche", "f06b_table"), "b": ("f07_points", "f11_salles"), "c": ("f12_juin", "f12f_feuille"), "d": ("f13_dernier", "f19_place"), "e": ("f21_voeux", "f20_president")}      # cinq morceaux de 33 à 53 s (version 3 : les dates sont posées sur les images, tout est réencodé)
if os.environ.get("ESSAI"): MORCEAUX = json.loads(os.environ["ESSAI"]); T += "_essai"      # {"a": ["f05_prise","f05_prise"], "b": [...]}
PROV = bool(os.environ.get("BROUILLON"))      # copie provisoire pour la relecture : une image pas encore calculée est remplacée par sa voisine, dans un dossier à part
if PROV: T += "_prov"
D, TOT = debuts(); NOMS = [p for p, _ in PLANS]; MO = float(os.environ.get("MO", 94)); WA = int(os.environ.get("WA", 475)); PRESET = os.environ.get("PRESET", "slow"); os.makedirs(T, exist_ok=True)
def bornes(m):
    x, y, *q = MORCEAUX[m]; d = D[x][0]; return (d + (q[0] - 1) / 24, (q[1] - q[0] + 1) / 24) if q else (d, D[y][0] + D[y][1] - d)      # q : première et dernière image, quand un plan est encodé en deux morceaux
def images(m):
    x, y, *z = MORCEAUX[m]; q = []
    if z: return [B + "/fini/%s/fini_%04d.png" % (x, i) for i in range(z[0], z[1] + 1)]
    for p in NOMS[NOMS.index(x):NOMS.index(y) + 1]:
        for r in (("f12a3", "f12b4", "f12c3") if p == "f12_juin" else (p,)): q += glob.glob(B + "/fini/%s/fini_*.png" % r)
    return q
def va(c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: sys.exit("échec : %s\n%s" % (" ".join(c)[:300], r.stderr[-1500:]))
    return r.stdout
def encode(m):
    d, du = bornes(m); mo = MO * du / TOT; va([PY, "soustitres.py"]); C = [PY, "film.py", "--collable", "--son", "aucun", "--de", MORCEAUX[m][0], "--a", MORCEAUX[m][1], "--cible", "%.4f" % mo, "--preset", PRESET] + (["--brouillon"] if PROV else []) + (["--saute", str(MORCEAUX[m][2] - 1), "--images", str(MORCEAUX[m][3] - MORCEAUX[m][2] + 1)] if len(MORCEAUX[m]) > 2 else [])
    if subprocess.call(C + ["--sortie", "%s/ref_%s.tmp.mp4" % (T, m), "--aussi", "%s/st_%s.tmp.mp4" % (T, m)]): sys.exit("film.py a échoué (morceau %s)" % m)
    for k in ("ref", "st"): os.replace("%s/%s_%s.tmp.mp4" % (T, k, m), "%s/%s_%s.mp4" % (T, k, m))
    telephone(m)
    json.dump({"debut": d, "duree": du, "textes": empreinte()}, open("%s/%s.json" % (T, m), "w")); print("morceau", m, "encodé :", "%.3f → %.3f s" % (d, d + du), ["%s %.1f Mo" % (k, os.path.getsize("%s/%s_%s.mp4" % (T, k, m)) / 1e6) for k in ("ref", "st", "wa")], flush=True)
def telephone(m):
    """la copie WhatsApp du morceau : 1280 x 720, légère (le film entier doit rester sous 16 Mo), sous-titres plus grands"""
    d, du = bornes(m); va([PY, "soustitres.py", "--grand"]); W = "%s/passe_%s" % (T, m)
    V = "hqdn3d=1.2:1.0:4:4,setpts=PTS+%.6f/TB,subtitles=%s/montage/soustitres_grand.ass:fontsdir=%s/montage/polices,setpts=PTS-%.6f/TB,scale=1280:720:flags=lanczos,format=yuv420p,setsar=1" % (d, F, F, d)
    X = ("-c:v libx264 -x264-params stitchable=1 -preset veryslow -b:v %dk -maxrate 1500k -bufsize 3000k -profile:v high -level 3.1 -refs 4 -g 96 -aq-mode 3 -passlogfile %s -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv" % (WA, W)).split()
    E = ["ffmpeg", "-v", "error", "-y", "-i", "%s/ref_%s.mp4" % (T, m), "-vf", V] + X; va(E + ["-pass", "1", "-an", "-f", "null", "-"]); va(E + ["-pass", "2", "-an", "%s/wa_%s.tmp.mp4" % (T, m)]); os.replace("%s/wa_%s.tmp.mp4" % (T, m), "%s/wa_%s.mp4" % (T, m))
    print("copie WhatsApp du morceau", m, ": %.2f Mo" % (os.path.getsize("%s/wa_%s.mp4" % (T, m)) / 1e6), flush=True)
def empreinte():
    import hashlib
    return {f: hashlib.md5(open(F + "/montage/" + f, "rb").read()).hexdigest() for f in ("edl.py", "etiquettes.py", "soustitres.ass", "soustitres_grand.ass") if os.path.exists(F + "/montage/" + f)}
def etat():
    ok = True
    for m in MORCEAUX:
        L = ["%s/%s_%s.mp4" % (T, k, m) for k in ("ref", "st", "wa")]
        if not all(map(os.path.exists, L)): print(m, "absent"); ok = False; continue
        t = min(map(os.path.getmtime, L[:2])); n = [x for x in images(m) if os.path.getmtime(x) > t - 1]; j = json.load(open("%s/%s.json" % (T, m))); e = empreinte(); c = [k for k in e if e[k] != j["textes"].get(k)]
        print(m, "encodé", "%.3f + %.3f s" % (j["debut"], j["duree"]), "| images finies plus récentes que l'encodage : %d" % len(n), sorted(n)[:3], "| textes changés depuis :", c); ok &= not n
    return ok
def colle(S):
    os.makedirs(S, exist_ok=True); H = {}
    for k in ("ref", "st", "wa"): H[k] = {m: re.search(r"extradata_hash=(\S+)", va(["ffprobe", "-v", "error", "-select_streams", "v", "-show_streams", "-show_data_hash", "md5", "%s/%s_%s.mp4" % (T, k, m)])).group(1) for m in MORCEAUX}; assert len(set(H[k].values())) == 1, ("en-têtes différents", k, H[k])
    dur = sum(bornes(m)[1] for m in MORCEAUX); s0 = bornes(next(iter(MORCEAUX)))[0]
    # à 96 kbit/s, l'encodage fait remonter quelques crêtes (−0,3 dBTP mesuré) : un limiteur léger sur la seule copie WhatsApp les ramène vers −1,4, sonie −16,2 au lieu de −16,0
    doux = "alimiter=limit=0.741:attack=2:release=60:level=disabled:latency=1,"
    for k, suf, br in (("ref", "", "256k"), ("st", "-sous-titres", "256k"), ("wa", "-whatsapp", "96k")):
        l = "%s/%s.txt" % (T, k); open(l, "w").write("".join("file '%s/%s_%s.mp4'\nduration %.6f\n" % (T, k, m, bornes(m)[1]) for m in MORCEAUX))
        va(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", l, "-ss", "%.6f" % s0, "-i", F + "/montage/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", (doux if k == "wa" else "") + "apad", "-c:a", "aac", "-b:a", br, "-ar", "48000", "-video_track_timescale", "12288", "-movflags", "+faststart", "-t", "%.6f" % dur, "%s/%s%s.mp4" % (S, N, suf)])
    if not os.environ.get("ESSAI"):
        va([PY, "soustitres.py"]); va(["cp", "soustitres.srt", "%s/%s.srt" % (S, N)]); va([PY, "-I", F + "/scripts/couverture.py", "%s/%s-couverture.jpg" % (S, N)]); va([PY, F + "/scripts/carte.py", "%s/FEG-voeux-2027-carte.jpg" % S])
    for x in sorted(os.listdir(S)): print("%10d  %s" % (os.path.getsize(S + "/" + x), x))
if __name__ == "__main__":
    if sys.argv[1] == "encode":
        for m in sys.argv[2:]: encode(m)
    elif sys.argv[1] == "telephone":
        for m in sys.argv[2:]: telephone(m)
    elif sys.argv[1] == "etat": sys.exit(0 if etat() else 1)
    elif sys.argv[1] == "colle": colle(sys.argv[2])
