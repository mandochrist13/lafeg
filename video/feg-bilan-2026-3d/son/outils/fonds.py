"""fonds.py <expression> : cherche dans les listes (déjà sur le disque) du fonds libre USC / Sunset Editorial (CC0). Affiche recueil | fichier | durée | taille | licence."""
import json, glob, os, re, sys
B = "/tmp/claude-0/s/484716051818/scratchpad/b3d/"; vus = {}
for f in sorted(glob.glob(B + "audio-pages2/ia_*.json")) + sorted(glob.glob(B + "dl/son3_listes/*.json")):
    try: d = json.load(open(f))
    except Exception: continue
    i = d.get("metadata", {}).get("identifier"); lic = str(d.get("metadata", {}).get("licenseurl", ""))
    if not i or i in vus: continue
    vus[i] = 1; F = d.get("files", [])
    for x in F:
        n = x["name"]
        if x.get("source") != "original" or not re.search(r"\.(wav|flac|aif+|mp3)$", n, re.I): continue
        if len(sys.argv) > 1 and not re.search(sys.argv[1], (i + " " if len(sys.argv) > 2 else "") + n, re.I): continue
        L = x.get("length") or next((y.get("length") for y in F if y.get("original") == n and y.get("length")), None)
        if L and ":" in str(L): p = [float(q) for q in str(L).split(":")]; L = sum(q * 60 ** k for k, q in enumerate(reversed(p)))
        print("%s | %s | %s s | %.1f Mo | %s" % (i, n, "?" if L is None else "%.0f" % float(L), int(x.get("size", 0)) / 1e6, "CC0" if "zero" in lic else lic))
