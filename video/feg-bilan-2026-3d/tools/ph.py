#!/usr/bin/env python3
"""ph.py : télécharge un élément CC0 de Poly Haven dans b3d/lib/<type>/<id>/ (chaque élément dans son dossier).
usage : python3 -I ph.py model|texture|hdri <id> [résolution=2k] [format]
  model   : fichier .blend et ses textures (chemins relatifs gardés), format « blend » (défaut) ou « gltf »
  texture : cartes jpg (Diffuse, nor_gl, Rough, Displacement, AO, Metal si présentes)
  hdri    : .hdr (défaut) ou .exr
Vérifie chaque md5 annoncé par l'API. Écrit lib/<type>/<id>/SOURCE.txt (auteur, licence, adresse).
"""
import sys, json, os, hashlib, urllib.request, concurrent.futures as cf

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib")
UA = {"User-Agent": "b3d-fetch/1.0"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
        return r.read()


def save(item):
    url, md5, dst = item
    if os.path.exists(dst) and hashlib.md5(open(dst, "rb").read()).hexdigest() == md5:
        return dst, 0
    data = get(url)
    if md5 and hashlib.md5(data).hexdigest() != md5:
        raise RuntimeError("md5 différent : " + url)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "wb") as f:
        f.write(data)
    return dst, len(data)


def safe(base, rel):
    p = os.path.normpath(os.path.join(base, rel))
    if not p.startswith(base + os.sep):
        raise RuntimeError("chemin refusé : " + rel)
    return p


def main():
    kind, aid = sys.argv[1], sys.argv[2]
    res = sys.argv[3] if len(sys.argv) > 3 else "2k"
    fmt = sys.argv[4] if len(sys.argv) > 4 else None
    files = json.loads(get("https://api.polyhaven.com/files/" + aid))
    info = json.loads(get("https://api.polyhaven.com/info/" + aid))
    base = os.path.join(ROOT, kind, aid)
    todo = []
    if kind == "model":
        fmt = fmt or "blend"
        opts = files[fmt]
        r = res if res in opts else sorted(opts, key=lambda k: int(k[:-1]))[0]
        node = opts[r][fmt]
        todo.append((node["url"], node["md5"], safe(base, os.path.basename(node["url"]))))
        for rel, n in node.get("include", {}).items():
            todo.append((n["url"], n["md5"], safe(base, rel)))
    elif kind == "texture":
        want = ("Diffuse", "nor_gl", "Rough", "Displacement", "AO", "Metal", "arm", "col_01", "col_1", "coll1")
        for m in want:
            if m in files:
                opts = files[m]
                r = res if res in opts else sorted(opts, key=lambda k: int(k[:-1]))[0]
                f = "jpg" if "jpg" in opts[r] else sorted(opts[r])[0]
                n = opts[r][f]
                todo.append((n["url"], n["md5"], safe(base, os.path.basename(n["url"]))))
    elif kind == "hdri":
        fmt = fmt or "hdr"
        opts = files["hdri"]
        r = res if res in opts else sorted(opts, key=lambda k: int(k[:-1]))[0]
        n = opts[r][fmt]
        todo.append((n["url"], n["md5"], safe(base, os.path.basename(n["url"]))))
    else:
        raise SystemExit(__doc__)
    with cf.ThreadPoolExecutor(8) as ex:
        out = list(ex.map(save, todo))
    with open(os.path.join(base, "SOURCE.txt"), "w", encoding="utf8") as f:
        f.write("%s\nAuteurs : %s\nLicence : CC0 (Poly Haven)\nhttps://polyhaven.com/a/%s\n" % (info.get("name"), ", ".join(info.get("authors", {})), aid))
    print(aid, r, "%d fichiers, %.1f Mo" % (len(out), sum(n for _, n in out) / 1e6))
    for d, _ in out[:1]:
        print(" ", d)


main()
