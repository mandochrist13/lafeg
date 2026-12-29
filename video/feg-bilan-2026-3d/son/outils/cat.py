"""cat.py "Nom_de_categorie[@depuis]" … : lit la page publique d'une catégorie de Wikimedia Commons (/wiki/, permise aux robots), garde la page dans dl/_pages, et liste sous-catégories et sons. 12 s entre deux pages, arrêt au premier refus."""
import sys, os, re, subprocess, time, html, urllib.parse
P = "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/dl/_pages/"
UA = "sound-search/1.0 (generic low-rate client)"
def page(t):
    t, _, dep = t.partition("@"); f = P + "wm_" + re.sub(r"[^\w.-]", "_", t + ("_@" + dep if dep else ""))[:150] + ".html"
    if not os.path.exists(f) or os.path.getsize(f) < 500:
        u = "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(t, safe=":/_(),") + ("?filefrom=" + urllib.parse.quote(dep) if dep else "")
        c = subprocess.run(["curl", "-sSL", "--max-time", "50", "-A", UA, "-o", f, "-w", "%{http_code}", u], capture_output=True, text=True).stdout; time.sleep(12)
        if c != "200":
            print("   ", t, dep, c); os.remove(f) if os.path.exists(f) else None
            if c == "429": raise SystemExit("429 : on attend")
            return ""
    return open(f, encoding="utf8", errors="replace").read()
def sons(h): return sorted(set(html.unescape(urllib.parse.unquote(x)) for x in re.findall(r'href="/wiki/(File:[^"#?]+?\.(?:ogg|oga|wav|flac|mp3|opus|webm|ogv))"', h, re.I)))
if __name__ == "__main__":
    for t in sys.argv[1:]:
        h = page("Category:" + t if not t.startswith(("Category:", "File:")) else t)
        if not h: continue
        s = sorted(set(html.unescape(x) for x in re.findall(r'href="/wiki/(Category:[^"#?]+)"', h))); f = sons(h)
        print("==", t, "|", len(f), "sons"); print("  cat:", ", ".join(urllib.parse.unquote(x)[9:] for x in s)[:1500]); print("   " + " ; ".join(x[5:] for x in f))
