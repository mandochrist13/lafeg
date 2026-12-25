#!/usr/bin/env python3
"""p5_fetch_acg.py : télécharge des matières CC0 d'ambientCG (zip 2K-JPG) dans lib/ambientcg/<id>/ ; chaque archive dans son dossier, chemins contrôlés.
usage : python3 -I plans/p5_fetch_acg.py Metal009 Fingerprints002 …"""
import sys, os, io, json, zipfile, urllib.request, urllib.parse
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib", "ambientcg"); UA = {"User-Agent": "b3d-fetch/1.0"}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=240).read()
for a in sys.argv[1:]:
    if not a.isalnum(): raise SystemExit("identifiant refusé")
    b = get("https://ambientcg.com/get?" + urllib.parse.urlencode({"file": a + "_2K-JPG.zip"})); z = zipfile.ZipFile(io.BytesIO(b)); d = os.path.join(D, a); os.makedirs(d, exist_ok=True)
    for i in z.infolist():
        n = os.path.basename(i.filename)
        if n and n.lower().endswith((".jpg", ".png")) and i.file_size < 80e6: open(os.path.join(d, n), "wb").write(z.read(i))
    open(os.path.join(d, "SOURCE.txt"), "w", encoding="utf8").write("%s\nAuteur : ambientCG (Lennart Demes)\nLicence : CC0 1.0\nhttps://ambientcg.com/a/%s\n" % (a, a)); print(a, len(b)//1000, "ko", sorted(os.listdir(d)), flush=True)
