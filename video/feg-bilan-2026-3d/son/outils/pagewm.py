"""pagewm.py "Fichier.ogg" … : lit la page Commons (cache dl/_pages) et imprime la phrase de licence EXACTE du fichier, l'auteur, la description. 15 s entre deux pages, arrêt au premier refus."""
import sys, re, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wmfile as W
def corps(h):
    i = h.find('id="mw-imagepage-content"'); return h[i:] if i > 0 else h
def notice(n):
    h = W.lire(n)
    if not h: return None
    c = corps(h); t = W.txt(c)
    lic = re.findall(r"This (?:file|work) (?:is|has been) [^.]{0,60}(?:licensed under|released into|made available under)[^.]{0,200}\d?\.?\d? ?[A-Za-z]* license|This (?:file|work) has been (?:identified as being free|released into the public domain)[^.]{0,200}|(?:I, the copyright holder|The copyright holder)[^.]{0,200}|released (?:this work )?into the public domain[^.]{0,120}|Creative Commons CC0[^.]{0,120}|This work is in the public domain[^.]{0,160}", t)
    d = re.search(r"Description (.{0,700}?)(?: Date | Source | Author )", t); a = re.search(r" Author (.{0,160}?)(?: Permission| Other versions| Licensing|This file)", t); s = re.search(r" Source (.{0,200}?) Author ", t)
    return dict(fichier=n, page="https://commons.wikimedia.org/wiki/File:" + n.replace(" ", "_"), licence=lic[:4], auteur=a and a[1], source=s and s[1], description=d and d[1])
if __name__ == "__main__":
    for n in sys.argv[1:]: print(json.dumps(notice(n), ensure_ascii=False, indent=1))
