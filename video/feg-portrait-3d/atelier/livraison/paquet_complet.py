"""paquet_complet.py : range dans le dépôt (video/feg-portrait-3d/) tout ce qu'il faut pour reconstruire le film complet et l'extrait, avec des chemins relatifs. Relançable.
Commence par paquet.py (l'extrait), puis ajoute les plans n1…n10, les outils, les fiches, le son et les trois vidéos du film complet, et contrôle l'ensemble."""
import os, re, shutil, sys, glob, subprocess, json, runpy
sys.argv = [sys.argv[0]]; P0 = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "paquet.py"))
B, D, lire, ecrire, rel, besoin_os = (P0[k] for k in ("B", "D", "lire", "ecrire", "rel", "besoin_os")); BR = B.rstrip("/")
def local(s, prof):
    """chemins absolus de l'atelier → relatifs (prof = dossiers entre le fichier et la racine du projet)"""
    haut = "".join(', ".."' for _ in range(prof)); base = "os.path.join(os.path.dirname(os.path.abspath(__file__))%s)" % haut
    s = re.sub(r'(?<![\w"])([rf]?)"%s/([^"]*)"' % re.escape(BR), lambda m: "(%s + %s\"/%s\")" % (base, m.group(1), m.group(2)), s); s = re.sub(r'(?<![\w"])"%s"' % re.escape(BR), "(%s)" % base, s)
    s = re.sub(r"(?<![\w'])([rf]?)'%s/([^']*)'" % re.escape(BR), lambda m: "(%s + %s'/%s')" % (base, m.group(1), m.group(2)), s); return s
def propre(p, prof):
    s = open(p, encoding="utf8").read()
    if p.endswith(".py"): s = besoin_os(rel(local(s, prof), prof + 2))
    return s.replace(BR + "/", "").replace(BR, ".")
def net(s):
    """textes : aucun chemin propre à la machine de fabrication"""
    for a, b in ((BR + "/", ""), (BR, "."), (os.path.dirname(BR) + "/", ""), (os.path.dirname(BR), "."), ("/home/user/lafeg/", ""), ("/home/user/lafeg", "du dépôt")): s = s.replace(a, b)
    return s
# --------------------------------------------------------------- plans du film complet : les fichiers appelés, sans les essais ni les inspections
sauf = re.compile(r"(essai|inspec|_vue|_test|_voir|brouillon|_coupe|^n7_carte|^n9b|^n9c_(page|feuilles|v\b|v_|prep\.sh)|^n10[._]|^n5_crete|^n2_b|^n3_(b|b_fini|sonde)\b|^n7_ombres|_mesure|_apercu)"); N = []
for p in sorted(sum((glob.glob(B + "plans/n[0-9]*" + e) for e in (".py", ".c", ".sh", ".md", ".json")), [])):
    n = os.path.basename(p)
    if sauf.search(n): continue
    N.append(n)
T = {n: open(B + "plans/" + n, encoding="utf8").read() for n in N}
for n in sorted(os.listdir(B + "plans")):                                       # un fichier écarté mais appelé par un autre revient
    if n not in ("n9b.py", "n2_b.py") and sauf.search(n) and re.match(r"n\d", n) and n.endswith(".py") and any(re.search(r"\b%s\b" % re.escape(n[:-3]), s) for m, s in T.items() if not m.endswith(".md")): N.append(n); print("gardé car appelé :", n)
for n in N: ecrire("plans/" + n, propre(B + "plans/" + n, 1), n.endswith(".sh"))
# --------------------------------------------------------------- outils et scripts communs
for p in sorted(glob.glob(B + "tools/retouche_*.py")) + [B + "tools/%s.py" % n for n in ("bords", "clignotements", "n2_flash", "vue")]: ecrire("tools/" + os.path.basename(p), propre(p, 1))      # retouches sur les images finies, et contrôles
ecrire("tools/retouche_n1_ombre.json", lire("tools/retouche_n1_ombre.json")); ecrire("plans/RETOUCHES.md", net(lire("plans/RETOUCHES.md")))
for n in ("inventaire", "revue_film"): ecrire("tools/%s.py" % n, propre(B + "tools/%s.py" % n, 1))
ecrire("tools/credits.py", propre(B + "tools/credits_complet.py", 1)); ecrire("tools/credits_plans.json", lire("tools/credits_plans.json"))
os.makedirs(D + "tools/flux", exist_ok=True); [ecrire("tools/flux/" + n, net(lire("flux/" + n))) for n in ("construire.js", "reprendre.js", "retoucher.js", "revue_brouillon.js", "corriger.js", "relire_plan.js", "revue_film.js", "controle_film.js")]
os.makedirs(D + "rendus", exist_ok=True)                                         # les commandes exactes de chaque rendu final, dans l'ordre où elles ont été lancées
for p in sorted(glob.glob(B + "file/fait/*.sh")): ecrire("rendus/" + os.path.basename(p), open(p, encoding="utf8").read().replace(BR + "/", "").replace(BR, "."), True)
for n in ("place.sh", "film_livrer.sh", "file.sh", "preparer_complet.sh", "controle_final.sh"):
    if os.path.exists(B + n): ecrire(n, lire(n).replace(BR + "/", "").replace(BR, "."), True)
for n in ("film.py", "planche_film.py", "legendes.py"): ecrire(n, propre(B + n, 0))
for n in ("greffe_fenetres.py", "greffe.py", "p3_net.py"):                          # chaîne et anneaux retirés de p2, p3 et n1 : fenêtres recalculées puis greffées
    if os.path.exists(B + "plans/" + n): ecrire("plans/" + n, propre(B + "plans/" + n, 1))
for f in glob.glob(D + "fiches/*"): os.remove(f)
for p in sorted(glob.glob(B + "fiches/*.md")): ecrire("fiches/" + os.path.basename(p), open(p, encoding="utf8").read().replace(BR + "/", "").replace("/home/user/lafeg/", ""))
ecrire("SPEC-complet.md", net(lire("SPEC3D-complet.md").replace(" Dossier de travail : b3d = `%s`." % BR, "")))
# --------------------------------------------------------------- son
for n in "mix.py sons_neufs.py voix.py soustitres.py musique.py montage.json phrases.json soustitres.ass soustitres.srt mention.ass legendes.json".split():
    if os.path.exists(B + "son2/" + n): ecrire("son-complet/" + n, propre(B + "son2/" + n, 1).replace("son2/", "son-complet/"))
for d, src in (("voix", "voix2/assets/voice/"), ("voix", "voix3/assets/voice/")):
    os.makedirs(D + "son-complet/" + d, exist_ok=True)
    for f in glob.glob(B + src + "N*.wav"):
        if os.path.basename(f)[:3] in ("N06", "N10", "N12"): shutil.copy2(f, D + "son-complet/" + d)
os.makedirs(D + "son-complet/pistes", exist_ok=True)
for n in "voix ambiances bruitages musique mixage".split():
    p = B + ("son2/mix.wav" if n == "mixage" else "son2/pistes/%s.wav" % n)      # encodées depuis le dernier mixage, sans perte
    if os.path.exists(p): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-c:a", "flac", D + "son-complet/pistes/%s.flac" % n], check=True)
    else: print("absent pour l'instant : son-complet/pistes/%s.flac" % n)
for a, b in (("audio/index.json", "donnees/sons.json"), ("audio/index-complet.json", "donnees/sons-complet.json")):      # d'où vient chaque son et comment il a été découpé
    if os.path.exists(B + a): os.makedirs(D + "donnees", exist_ok=True); ecrire(b, lire(a).replace(BR + "/", "").replace(BR, "."))
# --------------------------------------------------------------- données que rien ne recalcule facilement : polices libres, requêtes de cartes, familles et public (créations du film), dehors du plan n9c
def copier(src, dossier, nom=None):
    if not os.path.exists(B + src): print("absent pour l'instant :", src); return
    os.makedirs(D + dossier, exist_ok=True); shutil.copy2(B + src, D + dossier + "/" + (nom or os.path.basename(src)))
for s_, n in (("lib/n1/police/cinzel.ttf", None), ("lib/n1/police/OFL.txt", "Cinzel-OFL.txt"), ("lib/n2/Gloock-Regular.ttf", None), ("lib/n2/Gloock-OFL.txt", None), ("lib/n3/polices/AllertaStencil-Regular.ttf", None)): copier(s_, "donnees/polices", n)
L_ = open(B + "lib/n1/police/OFL.txt", encoding="utf8").read().split("\n", 1)[1]; ecrire("donnees/polices/AllertaStencil-OFL.txt", "Copyright (c) 2009, Matt McInerney <matt@pixelspread.com> with Reserved Font Name Allerta.\n" + L_)
copier("lib/n5_osm/q.txt", "donnees/osm", "q_lambarene.txt"); [copier("lib/n8_osm/q_%s.txt" % q, "donnees/osm") for q in ("acae", "cdg")]
[copier("lib/n9c/" + n, "donnees/n9c") for n in ("pays.npz", "ciel.npy", "cote.npz")]; [copier("plans/" + n, "plans") for n in ("n7_semis.npz", "n7_semis_base.npz")]; copier("lib/n7/semis.npz", "personnage/familles")
[copier(os.path.relpath(p, B), "personnage/familles") for p in sorted(glob.glob(B + "lib/n7/p_*.npz"))]; [copier(os.path.relpath(p, B), "personnage/public") for p in sorted(glob.glob(B + "lib/n9a/g_*.npz"))]
r_ = lire("requirements.txt") if os.path.exists(B + "requirements.txt") else open(D + "requirements.txt", encoding="utf8").read()
if "shapely" not in r_: ecrire("requirements.txt", r_.rstrip("\n") + "\nshapely==2.2.0\n")
# --------------------------------------------------------------- vidéos, revue, crédits
for n in ("FEG-portrait-Kouakoua-3D-complet.mp4", "FEG-portrait-Kouakoua-3D-complet-sous-titres.mp4", "FEG-portrait-Kouakoua-3D-complet-whatsapp.mp4"):
    if os.path.exists(B + "out/livraison-complet/" + n): shutil.copy2(B + "out/livraison-complet/" + n, D + "renders/" + n)
    else: print("absent pour l'instant : renders/" + n)
for a, b in (("out/README-complet.md", "README.md"), ("out/REVIEW-complet.md", "REVIEW.md"), ("out/planche_film.jpg", "fiche/planche-film-complet.jpg")):
    if not os.path.exists(B + a): print("absent pour l'instant :", a); continue
    if a.endswith(".md"): ecrire(b, lire(a))
    else: shutil.copy2(B + a, D + b)
py = B + "venv/bin/python"
subprocess.run([py, B + "tools/inventaire.py", D + "elements.json"], check=True, stdout=subprocess.DEVNULL); subprocess.run([py, B + "tools/credits_complet.py", D + "CREDITS.md"], check=True)
# --------------------------------------------------------------- contrôles
mauvais = []
for r, _, F in os.walk(D):
    if "/renders" in r: continue
    for f in F:
        p = os.path.join(r, f)
        if f.endswith((".py", ".sh", ".md", ".js", ".json", ".txt", ".ass", ".srt", ".c")):
            t = open(p, encoding="utf8").read()
            for k in ("/tmp/claude", "/home/user", "scratchpad", "g.eyama", "claude-opus", "Opus"):
                if k in t: mauvais.append((p.replace(D, ""), k, t.count(k)))
            if f.endswith(".py"):
                try: compile(t, p, "exec")
                except SyntaxError as e: mauvais.append((p.replace(D, ""), "SYNTAXE", str(e)))
        if os.path.getsize(p) > 45e6: mauvais.append((p.replace(D, ""), "TROP GROS", os.path.getsize(p) // 1000000))
print("à corriger :", mauvais or "rien"); subprocess.run(["du", "-sh", D])
