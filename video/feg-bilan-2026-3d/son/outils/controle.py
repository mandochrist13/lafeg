"""controle.py [nom…] : contrôle de mes sons finis (format, crête, vraie attaque, fin de fichier, compatibilité mono, équilibre, continu) et de leur notice"""
import sys; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/outils_sons")
from base import *
J = json.load(open(NOT)); N = sys.argv[1:] or list(J)
print("%-18s %6s %-6s %6s | %6s %6s %6s | %5s %5s | %5s %5s %6s" % ("nom", "durée", "format", "crête", "début", "30%", "json", "mono", "G-D", "bord1", "bord2", "souffle"))
for n in N:
    f = SONS + n + ".wav"; i = sf.info(f); x, _ = sf.read(f, always_2d=True); a = np.abs(x).max(1); p = a.max(); d = lambda v: 20 * np.log10(max(v, 1e-9))
    e = env(x, 3); m = e.max(); deb = np.argmax(e > m - 26) / SR; t30 = np.argmax(a >= .3 * p) / SR; mo = d(np.sqrt((x.mean(1) ** 2).mean())) - d(np.sqrt((x ** 2).mean())); lr = d(np.sqrt((x[:, 0] ** 2).mean())) - d(np.sqrt((x[:, 1] ** 2).mean()))
    ok = i.samplerate == 48000 and i.channels == 2 and i.subtype == "PCM_24"; e20 = env(x, 20); c = [k for k in ("source", "auteur", "licence", "page", "fait", "duree", "attaque") if not str(J[n].get(k, "")).strip()]
    print("%-18s %6.3f %-6s %6.2f | %6.4f %6.4f %6.4f | %5.1f %5.1f | %5.0f %5.0f %6.1f %s" % (n, len(x) / SR, "ok" if ok else "NON", d(p), deb, t30, J[n]["attaque"], mo, lr, d(a[:24].max()), d(a[-24:].max()), np.percentile(e20, 4), "MANQUE " + ",".join(c) if c else ""))
