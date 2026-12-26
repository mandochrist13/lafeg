"""sons_neufs.py : prépare les quatre sons ajoutés après la revue (son-complet/telecharge/<nom>/ → audio/<nom>/<nom>_pret.wav, 48 kHz stéréo, -26 LUFS) et écrit
audio/index-complet.json : les crédits de tous les sons du film complet qui ne sont pas dans audio/index.json (lu par tools/credits_complet.py).
À lancer avec venv/bin/python -I son-complet/sons_neufs.py : les fichiers téléchargés ne sont jamais lus qu'à travers ffmpeg."""
import os, sys, json, glob, shutil
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(H + "/.."); sys.path.insert(0, R + "/son"); from mixlib import *
import soundfile as sf, pyloudnorm as pyln
MT = pyln.Meter(SR); N = lambda x, v=-26.0: x * db(v - MT.integrated_loudness(np.pad(x, ((0, max(0, SR - len(x))), (0, 0)))))
F = {k: glob.glob("%s/telecharge/%s/*.*" % (H, d)) for k, d in (("ecole-cour",) * 2, ("enfants-rires",) * 2, ("enfant-appel", "enfants-cour"), ("fanfare-rue",) * 2)}; F = {k: next(p for p in v if not p.endswith(".txt")) for k, v in F.items()}
QUOI = {"ecole-cour": "extrait 47 à 59 s, coupe-bas 200 Hz, fondus 0,6 et 1,0 s, -26 LUFS",
        "enfants-rires": "extrait 3,66 à 13,6 s (l'annonce parlée du début est laissée), coupe-bas 220 Hz, fondus 0,02 et 0,3 s, -26 LUFS",
        "enfant-appel": "un seul cri, extrait 317,62 à 318,55 s, coupe-bas 330 Hz, fondus 0,03 et 0,35 s, crête à -3 dB",
        "fanfare-rue": "extrait 97,0 à 104,2 s, relu 1,19 fois plus vite (trois demi-tons plus haut, pour s'accorder avec la musique du film), coupe-bas 150 Hz, fondus 0,3 et 0,6 s, -26 LUFS"}
def pret(k):
    p = F[k]
    if k == "ecole-cour": return N(fade(filt(load(p, 47, 12), 200), .6, 1.0))
    if k == "enfants-rires": return N(fade(filt(load(p, 3.66, 9.94), 220), .02, .3))
    if k == "enfant-appel": x = fade(filt(load(p, 317.62, .93), 330, None, 3), .03, .35); return x * db(-3 - peak(x))
    if k == "fanfare-rue": return N(fade(filt(pitch(load(p, 97.0, 7.2), 2 ** (3 / 12)), 150), .3, .6))
lire = lambda p: dict(l.split(":", 1) for l in open(p, encoding="utf8").read().splitlines() if ":" in l)
L_ = lambda s: s.replace("http://", "https://")
I = json.load(open(R + "/audio-tools2/index2.json", encoding="utf8"))
s = I["salle-rumeur"]["sources"][1]; assert s["author"] == "timothyd4y"; I["salle-rumeur"].update({k: s[k] for k in ("title", "author", "lic", "url", "file_url", "file")})      # seule la deuxième variante (CC0) est dans le film
I["fleuve"]["author"] = "maciej janasik ; avec « WavesOnTheShore.wav » de richardemoore (Freesound, CC0)"      # deux prises montées ensemble
CAT = {"camion": "Camion", "bouteilles": "Camion", "gravier": "Chantier", "rouleau": "Chantier", "vapeur": "Chantier", "montre": "Montre", "enfants": "Voix au loin", "ecole": "Voix au loin", "enfant": "Voix au loin", "fanfare": "Voix au loin", "foule": "Voix au loin", "salle": "Salle", "micro": "Salle", "vent": "Vent", "fleuve": "Eau et oiseaux", "oiseaux": "Eau et oiseaux", "papier": "Papier", "drapeau": "Drapeau", "applaudissements": "Salle"}
for k in "bouteilles-gaz camion-cahots-ferraille camion-moteur-proche enfants gravier-ecrase montre-couvercle montre-encliquetage montre-remontoir montre-tictac rouleau-compacteur-proche vapeur".split():
    q = {a.strip(): b.strip() for a, b in lire(R + "/audio/%s/provenance.txt" % k).items()}; I[k] = dict(title=q["title"], author=q["author"], lic=L_(q.get("licence_url") or q["license"]), url=q["page_url"], file_url=q.get("file_url", ""), file=q["file"])
for k, p in F.items():
    q = {a.strip(): b.strip() for a, b in lire(os.path.dirname(p) + "/provenance.txt").items()}; d = "%s/audio/%s" % (R, k); os.makedirs(d, exist_ok=True); x = pret(k); sf.write("%s/%s_pret.wav" % (d, k), x, SR, subtype="PCM_24")
    open(d + "/provenance.txt", "w", encoding="utf8").write(open(os.path.dirname(p) + "/provenance.txt", encoding="utf8").read() + "original: son-complet/telecharge/%s/\ntraitement %s_pret.wav: %s\n" % (os.path.basename(os.path.dirname(p)), k, QUOI[k]))
    au = q["author"] if q["author"] != "None" else "USC Cinema / Sunset Editorial (fonds en ligne sur Internet Archive)"; I[k] = dict(title=q["title"], author=au, lic=L_(q["license"]), url=q["page_url"], file_url=q["file_url"], file=q["file"], files=[dict(file=k + "_pret.wav", dur=round(len(x) / SR, 2), traitement=QUOI[k])])
    print("%-14s %5.2f s  rms %5.1f  crête %5.1f" % (k, len(x) / SR, rms(x), peak(x)))
for k, v in I.items(): v["cat"] = CAT[k.split("-")[0]]; v["lic"] = L_(v["lic"])
json.dump(I, open(R + "/audio/index-complet.json", "w", encoding="utf8"), ensure_ascii=False, indent=1); print(len(I), "sons dans index-complet.json")
