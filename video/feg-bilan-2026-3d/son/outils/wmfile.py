"""wmfile.py <dossier> "Nom du fichier.ogg" … : page du fichier (licence, auteur) puis fichier d'origine de Wikimedia Commons, dans dl/<dossier>/ ; licence vérifiée sur la page (domaine public, CC0, CC BY) avant tout téléchargement ; 12 s entre deux requêtes ; arrêt au premier 429."""
import sys, os, re, subprocess, time, html, hashlib, urllib.parse, json
S = "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/"
def get(u, f):
    c = subprocess.run(["curl", "-sSL", "--max-time", "240", "-o", f, "-w", "%{http_code}", u], capture_output=True, text=True).stdout; time.sleep(15)
    if c != "200":
        os.remove(f) if os.path.exists(f) else None
        if c == "429": raise SystemExit("429 : on attend (%s)" % u)
    return c
def txt(h): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<(script|style)[\s\S]*?</\1>|<[^>]+>", " ", h)))
def licences(h):
    L = sorted(set(re.findall(r'https?://creativecommons\.org/(?:licenses|publicdomain)/[a-z\-+]+/[0-9.]+', h))); return L
def lire(n):
    n = n.replace(" ", "_"); f = S + "dl/_pages/wmf_" + re.sub(r"[^\w.-]", "_", n) + ".html"
    if not os.path.exists(f): get("https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(n, safe="()_,"), f)
    return open(f, encoding="utf8", errors="replace").read() if os.path.exists(f) else ""
def ok(L): return bool(L) and all(re.search(r"/licenses/by/|/publicdomain/", l) for l in L if "/by-sa/" not in l and "/by-nc" not in l) and any(re.search(r"/licenses/by/|/publicdomain/", l) for l in L)
if __name__ == "__main__":
    d = sys.argv[1]; os.makedirs(S + "dl/" + d, exist_ok=True); os.makedirs(S + "dl/_pages", exist_ok=True)
    for n in sys.argv[2:]:
        n = n.replace(" ", "_"); h = lire(n)
        if not h: print(n, ": page absente"); continue
        L = licences(h); T = txt(h); m = re.search(r"Description (.{0,900}?)(?:Licensing|This file is licensed|This file is made|File history)", T); print("##", n, "|", L); print("   ", (m[1] if m else T[:600])[:900])
        pd = "public domain" in T.lower()
        if not (ok(L) or pd): print("    LICENCE NON ADMISE"); continue
        k = hashlib.md5(n.encode()).hexdigest(); u = "https://upload.wikimedia.org/wikipedia/commons/%s/%s/%s" % (k[0], k[:2], urllib.parse.quote(n, safe="()_,")); f = S + "dl/" + d + "/" + re.sub(r"[^\w.-]", "_", n)
        if not os.path.exists(f): print("    ", get(u, f))
        if os.path.exists(f): print("    ", f, os.path.getsize(f)); json.dump(dict(fichier=n, page="https://commons.wikimedia.org/wiki/File:" + n, url=u, licences=L, sha256=hashlib.sha256(open(f, "rb").read()).hexdigest()), open(f + ".json", "w"), indent=1)
