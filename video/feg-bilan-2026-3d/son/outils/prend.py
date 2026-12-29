"""prend.py <nom> <identifiant archive.org> [fichier] : télécharge UN son libre d'Internet Archive dans son/dl/<nom>/ (dossier neuf), licence relue dans la fiche ; écrit provenance.json. Refuse tout ce qui n'est pas CC0, domaine public ou CC BY.
MP3=1 : prend la copie MP3 (écoute d'essai). Le FLAC (même son, plus petit) est préféré au WAV quand le WAV pèse plus de 12 Mo ; env MAXMO : taille maximale (120)."""
import sys, json, re, os, subprocess, urllib.parse, hashlib, time
D = "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/dl/"; UA = "sound-fetch/1.0"; MAXMO = float(os.environ.get("MAXMO", 120))
nom, ident = sys.argv[1], sys.argv[2]; veut = sys.argv[3] if len(sys.argv) > 3 else ""; d = D + nom
if os.path.exists(d): print(nom, ": dossier déjà là"); sys.exit()
def curl(*a): return subprocess.run(["curl", "-sSL", "--retry", "3", "--retry-delay", "4", "-A", UA, *a], capture_output=True)
r = curl("--max-time", "60", "https://archive.org/metadata/" + urllib.parse.quote(ident))
try: M = json.loads(r.stdout)
except Exception: print(nom, "fiche illisible", r.stdout[:120], r.stderr[:200]); sys.exit(1)
m = M["metadata"]; lic = str(m.get("licenseurl", ""))
if not re.search(r"publicdomain/(mark|zero)|licenses/by/[1234]", lic): print(nom, "LICENCE REFUSÉE", lic); sys.exit(1)
A = [f for f in M["files"] if re.search(r"\.(wav|flac|aif+|mp3|ogg|m4a)$", f["name"], re.I)]
F = [f for f in A if f.get("source") == "original"]
if veut: F = [f for f in A if f["name"] == veut] or [f for f in F if veut.lower() in f["name"].lower()]
if not F: print(nom, "aucun fichier", [f["name"] for f in A][:8]); sys.exit(1)
F.sort(key=lambda f: (f["name"].lower().endswith("mp3"), -int(f.get("size", 0)))); o = F[0]; f = o
if f["name"].lower().endswith((".wav", ".aif", ".aiff")) and int(f.get("size", 0)) > 12e6:
    g = [x for x in A if x.get("original") == o["name"] and x["name"].lower().endswith(".flac")]; f = g[0] if g else f
if os.environ.get("MP3"):                                                      # écoute d'essai : la copie MP3 suffit
    g = [x for x in A if x["name"].lower().endswith(".mp3") and (x.get("original") == o["name"] or x["name"] == o["name"])]; f = g[0] if g else f
if int(f.get("size", 0)) > MAXMO * 1e6:
    g = [x for x in A if x.get("original") == o["name"] and x["name"].lower().endswith(".mp3")]; f = g[0] if g else f
if int(f.get("size", 0)) > MAXMO * 1e6: print(nom, "trop gros", f["name"], f.get("size")); sys.exit(1)
os.makedirs(d); ext = f["name"].rsplit(".", 1)[1].lower(); u = "https://archive.org/download/%s/%s" % (ident, urllib.parse.quote(f["name"])); p = d + "/original." + ext
r = curl("--max-time", "560", "-o", p, "-w", "%{http_code} %{size_download} %{speed_download}", u); ok = os.path.exists(p) and os.path.getsize(p) == int(f.get("size", 0))
g = lambda k: re.sub(r"<[^>]+>|\s+", " ", " / ".join(m[k]) if isinstance(m.get(k), list) else str(m.get(k, "")))
json.dump(dict(nom=nom, titre=f["name"], titre_original=o["name"], recueil=g("title"), auteur=g("creator"), licence=lic, page="https://archive.org/details/" + ident, url=u, octets=os.path.getsize(p) if os.path.exists(p) else 0, attendu=int(f.get("size", 0)), md5_annonce=f.get("md5"), sha256=hashlib.sha256(open(p, "rb").read()).hexdigest() if ok else None, date=time.strftime("%Y-%m-%d"), description=g("description")[:900]), open(d + "/provenance.json", "w"), ensure_ascii=False, indent=1)
print(nom, "ok" if ok else "INCOMPLET", r.stdout.decode(), f["name"], "|", lic); time.sleep(.6)
