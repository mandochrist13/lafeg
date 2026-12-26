"""voix.py : pose les phrases de la voix off sur la ligne de temps du film complet (montage.json). Chaque phrase est donnée par (plan, décalage en secondes depuis le
début du plan, fichier, début, fin dans le fichier, texte[, début et fin du passage qui sert à régler le niveau]). Les cinq plans de l'extrait gardent exactement le même décalage qu'avant : lumières et reflets y sont calés.
Écrit voix.wav et phrases.json (instants réels, pour le mixage et les sous-titres)."""
import numpy as np, soundfile as sf, os, json
from scipy.signal import resample_poly
H = os.path.dirname(os.path.abspath(__file__)); V = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..") + "/video/feg-portrait-"); N = os.path.join(H, "..", "voix2", "assets", "voice") + "/"; SR = 48000; N3 = os.path.join(H, "..", "voix3", "assets", "voice") + "/"
V3 = H + "/voix/"; C = V + "court/assets/voice/"; L = V + "long/assets/voice/"
AVANCE = 8/24                                                              # CORRECTIONS n°3 : la fin de la phrase de n10b est dite 8 images plus tôt
QUEUE = 24/24                                                              # CORRECTIONS n°8 : fondu au noir et noir après la dernière image des plans
PHR = [("p1", 1.35, C + "C01.wav", 0.0, 2.52, "Il y a des forteresses que l'on croit imprenables."),
       ("n1", .32, V3 + "C02.wav", 0.0, 3.62, "Colas Gabon, filiale du puissant groupe français Bouygues."),
       ("p2", 1.05, V3 + "C02.wav", 4.02, 5.72, "Un homme en a pris le contrôle."),
       ("p3", 1.05, C + "C03.wav", 0.0, 2.72, "Cet homme, c'est Alain-Claude Kouakoua."),
       ("p3", 4.11, C + "C03.wav", 3.08, 4.32, "Le patron des patrons."),
       ("n2", .42, L + "L08.wav", 0.0, 1.98, "Pour le comprendre, il faut remonter le temps."),
       ("n2", 3.08, V3 + "N13.wav", 0.0, 1.20, "Il y a quelques années,"),
       ("n3", .12, V3 + "C05.wav", 0.0, 5.36, "il débute modestement, avec Mika Transports : produits pétroliers et gaz."),
       ("n4", .12, V3 + "C05.wav", 5.44, 8.10, "Puis Mika Services : hydrocarbures et BTP."),
       ("n5", .45, C + "C06.wav", 0.0, 4.10, "En deux mille neuf, à Lambaréné, le pays découvre son savoir-faire."),
       ("n6", .35, C + "C07.wav", 0.0, 5.30, "Trois ans plus tard, il réunit ses sociétés sous une seule bannière : la Holding A.C.K."),
       ("n7", .70, N + "N06.wav", 0.0, 5.00, "Près de mille salariés. Et, derrière eux, des milliers de familles gabonaises."),
       ("n8", .15, C + "C08.wav", 0.0, 3.76, "Carrefour Acaé, échangeur du Camp de Gaulle, front de mer :"),
       ("p4", .21, L + "L23.wav", .86, 4.466, "Chantier après chantier, le nouveau visage de la capitale se dessine."),
       ("n9a", .12, C + "C09.wav", 0.0, 7.40, "À la tête de la Fédération des Entreprises du Gabon, il porte la voix des entreprises : deux cent cinquante-huit recommandations en deux mille vingt-six."),
       ("n10", .22, N + "N10.wav", 0.0, 3.70, "Colas Gabon. Bien plus qu'une opération financière :", (0.0, 5.97)),
       ("n10", .22 + 3.70 - AVANCE, N + "N10.wav", 3.70, 5.97, "un acte de souveraineté économique.", (0.0, 5.97)),      # coupé dans le vrai silence (3,64 à 3,78 s, -64 dB), entre l'inspiration et « un »
       ("p5", .70, V3 + "C10.wav", 0.0, 1.36, "Alain-Claude Kouakoua."),
       ("p5", 2.26, N3 + "N12.wav", .42, 2.08, "Un nom qui se suffit à lui-même.")]
def fade(x, a=.008, b=.03):
    n, m = int(a*SR), int(b*SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n)**2; x[-m:] *= np.linspace(1, 0, m)**2; return x
def niveau(s):
    """niveau de la parole (médiane des tranches fortes), pour rapprocher les prises entre elles"""
    k = len(s)//2400; e = 10*np.log10((s[:k*2400].reshape(k, 2400)**2).mean(1)+1e-10); return np.median(e[e > e.max()-18])
if __name__ == "__main__":
    F = json.load(open(H+"/montage.json"))["plans"]; deb, t = {}, 0
    for n, k in F: deb[n] = t/24; t += k
    for a_, b_ in (("n9b", "n9c"), ("n10", "n10b")): deb.setdefault(a_, deb.get(b_))      # deux plans ont une autre version : même place dans le film
    out = np.zeros(int(round((t/24+QUEUE)*SR))); J = []; ref = None
    for plan, dt, f, a, b, txt, *nr in PHR:
        x, sr = sf.read(f); x = x if x.ndim == 1 else x.mean(1)
        if sr != SR: x = resample_poly(x, SR, sr)
        s = x[int(a*SR):int(b*SR)]; t0 = deb[plan]+dt
        if f.endswith("C01.wav"): t0 += .05; u = np.linspace(0, 1, 288)**.5; s = np.r_[s[:82272], s[82272:82560]*u[::-1]+s[84672:84960]*u, s[84960:]]      # liaison fautive retirée ; la fin de la phrase ne bouge pas
        nv = niveau(x[int(nr[0][0]*SR):int(nr[0][1]*SR)] if nr else s); ref = nv if ref is None else ref; g = float(np.clip(ref-nv, -4, 4)); s = s*10**(g/20)
        e = np.sqrt(np.convolve(s**2, np.ones(480)/480, "same")); on = np.where(e > 10**(-38/20))[0]; s = fade(s); i = int(t0*SR); s = s[:max(0, len(out)-i)]; out[i:i+len(s)] += s
        J.append(dict(plan=plan, debut=round(t0+on[0]/SR, 3), fin=round(t0+on[-1]/SR, 3), pose=round(t0, 3), fichier=os.path.basename(f), coupe=[a, b], gain=round(g, 2), texte=txt)); print("%-4s %6.2f → %6.2f  %+.1f dB  %s" % (plan, J[-1]["debut"], J[-1]["fin"], g, txt))
    sf.write(H+"/voix.wav", out, SR, subtype="PCM_24"); json.dump(J, open(H+"/phrases.json", "w"), ensure_ascii=False, indent=1)
    for q, r in zip(J, J[1:]):
        if r["debut"]-q["fin"] < .12: print("SERRÉ : %.2f s entre « %s… » et « %s… »" % (r["debut"]-q["fin"], q["texte"][:22], r["texte"][:22]))
    print("parole %.1f s sur %.1f s" % (sum(q["fin"]-q["debut"] for q in J), len(out)/SR))
