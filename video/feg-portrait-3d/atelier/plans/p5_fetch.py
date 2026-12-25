#!/usr/bin/env python3
"""p5_fetch.py : télécharge dans lib/texture/<id>/ les cartes CC0 dont le plan 5 a besoin (Poly Haven), md5 vérifiés.
usage : python3 -I plans/p5_fetch.py <id> <carte:résolution:format> …   ex. stone_block_wall Diffuse:8k:jpg Displacement:8k:png"""
import sys, json, os, hashlib, urllib.request, concurrent.futures as cf
LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib", "texture"); UA = {"User-Agent": "b3d-fetch/1.0"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=300).read()
def main():
    a = sys.argv[1]; F = json.loads(get("https://api.polyhaven.com/files/" + a)); I = json.loads(get("https://api.polyhaven.com/info/" + a)); d = os.path.join(LIB, a); os.makedirs(d, exist_ok=True)
    def one(s):
        m, r, f = s.split(":"); n = F[m][r][f]; p = os.path.join(d, os.path.basename(n["url"]))
        if not (os.path.exists(p) and hashlib.md5(open(p, "rb").read()).hexdigest() == n["md5"]):
            b = get(n["url"])
            if hashlib.md5(b).hexdigest() != n["md5"]: raise RuntimeError("md5 différent : " + n["url"])
            open(p + ".part", "wb").write(b); os.replace(p + ".part", p)
        return p, os.path.getsize(p)
    with cf.ThreadPoolExecutor(4) as ex:
        for p, n in ex.map(one, sys.argv[2:]): print("%s %.1f Mo" % (p, n / 1e6), flush=True)
    open(os.path.join(d, "SOURCE.txt"), "w", encoding="utf8").write("%s\nAuteurs : %s\nLicence : CC0 (Poly Haven)\nhttps://polyhaven.com/a/%s\ndimensions : %s mm\n" % (I.get("name"), ", ".join(I.get("authors", {})), a, I.get("dimensions")))
    print(open(os.path.join(d, "SOURCE.txt")).read())
main()
