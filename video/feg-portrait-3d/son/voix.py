"""voix.py : pose les phrases de la voix off existante sur la ligne de temps de l'extrait (24,5 s). Des coupes entre deux phrases, et une seule retouche : la liaison fautive « croi-z-imprenables » de la prise d'origine (50 ms de « z ») est retirée."""
import numpy as np, soundfile as sf, sys, os
V = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..") + "/video/feg-portrait-")
# (fichier, début dans le fichier, fin dans le fichier, instant du film où commence la phrase, texte)
PHR = [("court/assets/voice/C01.wav", 0.0, 2.52, 1.35, "Il y a des forteresses que l'on croit imprenables."),
       ("court/assets/voice/C02.wav", 4.02, 5.72, 6.05, "Un homme en a pris le contrôle."),
       ("court/assets/voice/C03.wav", 0.0, 2.72, 9.80, "Cet homme, c'est Alain-Claude Kouakoua."),
       ("court/assets/voice/C03.wav", 3.08, 4.32, 12.86, "Le patron des patrons."),
       ("long/assets/voice/L23.wav", 0.86, 4.466, 14.46, "Chantier après chantier, le nouveau visage de la capitale se dessine."),
       ("court/assets/voice/C10.wav", 0.0, 1.36, 19.45, "Alain-Claude Kouakoua."),
       ("court/assets/voice/C10.wav", 1.66, 3.183, 21.05, "Un nom qui suffit à lui-même.")]
SR, DUR = 48000, 24.5
def fade(x, a=.008, b=.03):
    n, m = int(a*SR), int(b*SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n)**2; x[-m:] *= np.linspace(1, 0, m)**2; return x
if __name__ == "__main__":
    out = np.zeros(int(DUR*SR))
    for f, a, b, t, txt in PHR:
        x, sr = sf.read(V+f); assert sr == SR; x = x if x.ndim == 1 else x.mean(1); s = x[int(a*SR):int(b*SR)]
        if f.endswith("C01.wav"): t += .05; u = np.linspace(0, 1, 288)**.5; s = np.r_[s[:82272], s[82272:82560]*u[::-1]+s[84672:84960]*u, s[84960:]]      # la fin de la phrase ne bouge pas
        e = np.sqrt(np.convolve(s**2, np.ones(480)/480, "same")); on = np.where(e > 10**(-38/20))[0]; print("%6.2f → %6.2f  %s" % (t+on[0]/SR, t+on[-1]/SR, txt))
        s = fade(s); i = int(t*SR); out[i:i+len(s)] += s[:len(out)-i]
    sf.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voix.wav"), out, SR, subtype="PCM_24")
