"""paquet.py : range dans le dépôt (video/feg-portrait-3d/) tout ce qu'il faut pour reconstruire l'extrait, avec des chemins relatifs. Relançable."""
import os, re, shutil, sys, glob, subprocess
B = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")) + "/"; D = "/home/user/lafeg/video/feg-portrait-3d/"; R = "/home/user/lafeg/"
def lire(p): return open(B + p, encoding="utf8").read()
def ecrire(p, s, x=False):
    q = D + p; os.makedirs(os.path.dirname(q), exist_ok=True); open(q, "w", encoding="utf8").write(s); os.chmod(q, 0o755 if x else 0o644)
def rel(s, prof):
    """remplace les chemins absolus par des chemins relatifs au fichier (prof = nombre de dossiers entre le fichier et la racine du dépôt)"""
    haut = ", ".join(['".."'] * prof); base = "os.path.join(os.path.dirname(os.path.abspath(__file__)), %s)" % haut
    s = re.sub(r'"/home/user/lafeg/([^"]*)"', lambda m: '(%s + "/%s")' % (base, m.group(1)), s); return s
def besoin_os(s):
    if "os.path" in s and not re.search(r"^\s*(import|from)[^\n]*\bos\b", s, re.M): s = re.sub(r"^(import )", r"import os\n\1", s, count=1, flags=re.M)
    return s
# --------------------------------------------------------------- plans
sauf = {"essai_foret.py", "fini_essai.py", "p3_bloc.py", "p3_essai.py", "p5_mur.py", "p5_fetch.py"}
for q in glob.glob(D + "plans/*"): os.remove(q)
for p in sorted(glob.glob(B + "plans/p*.py") + glob.glob(B + "plans/p*.md")):
    n = os.path.basename(p)
    if n in sauf: continue
    s = open(p, encoding="utf8").read(); ecrire("plans/" + n, besoin_os(rel(s, 3)) if n.endswith(".py") else s.replace("/tmp/claude-0/s/484716051818/scratchpad/b3d/", ""))
# --------------------------------------------------------------- outils
for n in "b3d finish reproj suite fini ph regul revue peau inventaire credits contours zone retouches".split(): ecrire("tools/%s.py" % n, besoin_os(rel(lire("tools/%s.py" % n), 3)))
ecrire("tools/coulisses.sh", lire("tools/coulisses.sh"), True)
for n in "rendu.sh montage.sh livrer.sh ep.sh bout.sh preparer.sh".split(): ecrire(n, lire(n), True)
# --------------------------------------------------------------- son
for n in "mix.py mixlib.py voix.py soustitres.py soustitres.ass soustitres.srt mention.ass".split():
    s = lire("son/" + n); ecrire("son/" + n, besoin_os(rel(s, 3)) if n.endswith(".py") else s)
os.makedirs(D + "son/pistes", exist_ok=True); shutil.copy2(B + "son/musique.flac", D + "son/musique.flac")
for n in "voix ambiances bruitages musique mixage".split(): shutil.copy2(B + "son/pistes/%s.flac" % n, D + "son/pistes/%s.flac" % n)
# --------------------------------------------------------------- vidéos et revue
os.makedirs(D + "renders", exist_ok=True)
for n in ("FEG-portrait-Kouakoua-3D.mp4", "FEG-portrait-Kouakoua-3D-sous-titres.mp4", "FEG-portrait-Kouakoua-3D-whatsapp.mp4"):
    if os.path.exists(B + "out/livraison/" + n): shutil.copy2(B + "out/livraison/" + n, D + "renders/" + n)
    else: print("absent pour l'instant : renders/" + n)
if os.path.exists(B + "out/REVIEW.md"): ecrire("REVIEW.md", lire("out/REVIEW.md"))
else: print("absent pour l'instant : REVIEW.md")
g = open(D + ".gitignore", encoding="utf8").read().replace("renders/\n", "").replace("son/police\n", "") + "son/police\n"; open(D + ".gitignore", "w", encoding="utf8").write(g)
# --------------------------------------------------------------- personnage
os.makedirs(D + "personnage/scripts", exist_ok=True)
garde = re.compile(r"^(s\d\d_|sim_|mats|pattern|jacket_pat|poselib|rlib|sdf|xpbd|decor|bl\.sh)")
for p in sorted(glob.glob(B + "work_human/scripts/*")):
    n = os.path.basename(p)
    if not os.path.isfile(p) or not garde.match(n): continue
    s = open(p, encoding="utf8").read().replace("/tmp/claude-0/s/484716051818/scratchpad/b3d/work_human/scripts", "personnage/scripts").replace("/tmp/claude-0/s/484716051818/scratchpad/b3d/work_human", "work_human").replace("/tmp/claude-0/s/484716051818/scratchpad/b3d", ".")
    ecrire("personnage/scripts/" + n, s, n.endswith(".sh"))
shutil.copy2(B + "lib/human/homme_depot.blend", D + "personnage/homme.blend"); shutil.copy2(B + "lib/human/LICENCES.md", D + "personnage/LICENCES.md")
# --------------------------------------------------------------- données de la ville
os.makedirs(D + "donnees/osm", exist_ok=True)
for n in ("get.sh", "q_bati.txt", "q_reste.txt", "terre.json"): shutil.copy2(B + "lib/p4_osm/" + n, D + "donnees/osm/" + n)
# --------------------------------------------------------------- fiche
os.makedirs(D + "fiche", exist_ok=True)
for n in "fiche.js fiche-brief-video-3d.docx comparaison.py coulisses.py coulisses.jpg comparaison.jpg".split():
    if not os.path.exists(B + "fiche/" + n): print("absent pour l'instant : fiche/" + n); continue
    if n.endswith(".py"): ecrire("fiche/" + n, besoin_os(rel(lire("fiche/" + n), 3)))
    else: shutil.copy2(B + "fiche/" + n, D + "fiche/" + n)
# --------------------------------------------------------------- inventaire et crédits
py = B + "venv/bin/python"
subprocess.run([py, B + "tools/inventaire.py", D + "elements.json"], check=True, stdout=subprocess.DEVNULL); subprocess.run([py, B + "tools/credits.py", D + "CREDITS.md"], check=True, stdout=subprocess.DEVNULL)
# --------------------------------------------------------------- contrôles
mauvais = []
for r, _, F in os.walk(D):
    if "/renders" in r: continue
    for f in F:
        p = os.path.join(r, f)
        if f.endswith((".py", ".sh", ".md", ".js", ".json", ".txt", ".ass", ".srt")):
            t = open(p, encoding="utf8").read()
            for k in ("/tmp/claude", "/home/user", "scratchpad", "g.eyama", "claude-opus", "Opus"):
                if k in t: mauvais.append((p.replace(D, ""), k, t.count(k)))
            if f.endswith(".py"):
                try: compile(t, p, "exec")
                except SyntaxError as e: mauvais.append((p.replace(D, ""), "SYNTAXE", str(e)))
print("à corriger :", mauvais or "rien"); subprocess.run(["du", "-sh", D])
