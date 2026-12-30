"""depot.py : copie dans le dépôt tout ce qu'il faut pour refaire le film « Apportez votre chaise » (scènes et modules, outils, montage, son, récit). Relançable : ne copie que ce qui a changé."""
import ast, os, sys, glob, shutil, filecmp
S = "/tmp/claude-0/s/484716051818/scratchpad"; B, F = S + "/b3d", S + "/feg26"; D = "/home/user/lafeg/video/feg-bilan-2026-3d"; sys.path.insert(0, F + "/montage"); from edl import PLANS
loc = {os.path.splitext(os.path.basename(p))[0]: p for d in ("plans", "tools", "") for p in glob.glob(os.path.join(B, d, "*.py"))}
N = [p for p, _ in PLANS if p != "f12_juin"] + ["f12a", "f12b", "f12c", "f12a3", "f12b4", "f12c3"]; vu, pile = {}, [B + "/plans/%s%s.py" % (n, e) for n in N for e in ("", "_fini")] + [B + "/tools/%s.py" % n for n in "calme_eclats flou_copeau efface_trainee lisse_contours suivi milieu milieu_flou fini pur planche suite vue clignotements regul bords filets zone_bouge ph finish b3d reproj ecrans".split()]
pile += [q for m in ("f21_voeux*", "jouet_*", "f12d_route*", "f12e_bateau*", "f12f_feuille*") for q in glob.glob(B + "/plans/%s.py" % m) if "_avant" not in q and "_essai" not in q]
while pile:
    p = pile.pop()
    if p in vu or not os.path.exists(p): continue
    vu[p] = 1
    for n in ast.walk(ast.parse(open(p).read())):
        M = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module] if isinstance(n, ast.ImportFrom) and n.module else []; pile += [loc[m.split(".")[0]] for m in M if m.split(".")[0] in loc]
C = {os.path.relpath(p, B): p for p in vu}
for n in N:
    for p in glob.glob(B + "/plans/%s*.md" % n) + glob.glob(B + "/plans/%s*.json" % n): C["plans/" + os.path.basename(p)] = p
for p in glob.glob(B + "/plans/f12_eclats.json") + glob.glob(B + "/plans/f15_lampe.json") + glob.glob(B + "/plans/ch_*.md"): C["plans/" + os.path.basename(p)] = p
for p in glob.glob(B + "/plans/f21_voeux*.sh") + glob.glob(B + "/plans/f12f_feuille*.sh") + glob.glob(B + "/plans/f12_v3*") + [q for m in ("f12b4*.sh", "f12b4*.py", "f12g_declaration*.py", "f12g_declaration*.sh") for q in glob.glob(B + "/plans/" + m)]: C["plans/" + os.path.basename(p)] = p
for n in "f02_gens_fab.sh f02b_crayon.py f04c_image.py f09_ardoises.py f09_gens_fab.sh f17_objets.py bl_gens_fab.py".split(): C["plans/" + n] = B + "/plans/" + n      # cités dans les notes des plans
for n in "ep.sh place.sh bout.sh rendu.sh rendu_suivi.sh rendu_doux.sh rendu_bord.sh controle_final.sh".split():
    if os.path.exists(B + "/" + n): C[n] = B + "/" + n
for p in glob.glob(F + "/montage/*"):
    n = os.path.basename(p)
    if n.endswith((".py", ".json", ".srt", ".ass")) and not n.startswith("_") and "_avant" not in n: C["montage/" + n] = p
for p in glob.glob(F + "/scripts/*"):
    n = os.path.basename(p)
    if n in ("file_rendus3.sh", "net_suite.py", "ecart2.py", "sheet.py", "suite.py", "essai_fini.py", "mixe.sh", "couverture.py", "carte.py", "message.py", "livrer.sh", "troncons.py", "controle_livraison.py", "pl.py", "notes_planche.py", "points.py", "fiches.py", "depot.py", "credits_modele.md", "adoucit.py", "dents.py", "fond_flou.py", "retouches_fin.py", "maj_faits_v2.py") or n.startswith(("gabon", "ardoise", "capture")): C["scripts/" + n] = p
for p in glob.glob(F + "/son/sons/*.json") + glob.glob(F + "/son/*.md"): C["son/" + os.path.basename(p)] = p
for p in glob.glob(F + "/son/outils_sons/*.py"):
    if "_avant" not in p and not os.path.basename(p).startswith(("essai_", "ia.")): C["son/outils/" + os.path.basename(p)] = p
for p in glob.glob(F + "/son/outils_sons/v2/r_*.py") + [F + "/son/outils_sons/v2/base2.py", F + "/son/outils_sons/v2/controle2.py"]: C["son/outils/v2/" + os.path.basename(p)] = p
for p in glob.glob(B + "/outils_f15/releve_lampe.py"): C["tools/f15_" + os.path.basename(p)] = p
for n in "f21_couches.sh f02_fenetre.sh f02_suite.sh f02_fusion.py f02_phares.py suite_f02b.sh".split(): C["scripts/v4_" + n] = F + "/v4/" + n      # version 4 : les voisins sans chapeau, dans les deux scènes de nuit
C["son/outils.py"] = B + "/son3/outils.py"; C["recit/traitement.md"] = F + "/traitements/FINAL.md"; C["rendus/rendus.txt"] = F + "/rendus2.txt"; C["rendus/rendus-fin.txt"] = F + "/rendus3.txt"
t = 0
for r, p in C.items():
    q = os.path.join(D, r); os.makedirs(os.path.dirname(q), exist_ok=True)
    if not (os.path.exists(q) and filecmp.cmp(p, q, False)): shutil.copy2(p, q); t += 1
for q in [x for d in ("plans", "tools", "montage", "scripts", "son", "son/outils") for x in glob.glob("%s/%s/*" % (D, d))]:
    if os.path.relpath(q, D) not in C and os.path.isfile(q): print("en trop dans le dépôt :", os.path.relpath(q, D))
print(len(C), "fichiers,", t, "copiés,", round(sum(os.path.getsize(p) for p in C.values()) / 1e6, 1), "Mo")
