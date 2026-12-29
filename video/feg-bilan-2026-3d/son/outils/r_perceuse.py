"""perceuse à colonne : la même machine d'un bout à l'autre (IMA IG 30-8, atelier de Finlande), ralentie de 7 % (plus vieille, plus lourde), sifflement des pignons baissé ; dans les morsures, très bas, de vraies fibres et de vrais éclats de bois."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/outils_sons")
from base import *
V = .93; F_IMA = DL + "perceuse-ima/original.ogg"; F_MOR = DL + "mortaiseuse-bedane/original.ogg"; F_CAL = D48 + "son3_moteur-calme/original.flac"; F_ECL = DL + "usc-eclats/original.wav"; F_SCU = DL + "usc-sculpte/original.wav"
S_IMA = WWS + " : « IMA geared head drill press » (perceuse à colonne)"; S_MOR = "« Hollow chisel mortiser » (mortaiseuse Jonsered des années 1920, perce du pin)"; S_USC = "« Wood Splinters and Creaks », « Wood Carving » (USC / Sunset Editorial)"
A_IMA = "Work With Sounds / Werstas"; A_MOR = "Work With Sounds / Torsten Nilsson"; A_USC = "USC Cinema / Sunset Editorial"; P_IMA = wm("WWS_IMAGearedHeadDrillPress.ogg"); P_MOR = wm("WWS_Hollowchiselmortiser.ogg"); P_USC = "https://archive.org/details/Red_Library_Creaks ; https://archive.org/details/Red_Library_Foley_Props_2"
EQ = [(30, -20), (70, -8), (140, -3), (300, 0), (700, 0), (2000, 2), (4000, 4), (8000, 7), (15000, 6)]
def creux(x, raies):
    m = len(x); X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(m, 1 / SR); g = np.ones(len(f))
    for fc, p, l in raies: g *= 1 - (1 - db(-p)) * np.exp(-.5 * ((f - fc) / l) ** 2)
    return np.fft.irfft(X * g[:, None], m, axis=0)
def ima(a, b, sif=5, v=V):
    """morceau de la perceuse, temps d'origine a..b, ralenti (sort (b-a)/v secondes)"""
    m = .25; x = lis(F_IMA, a - m, b + m); x = creux(x, [(798, sif, 11), (609, 5, 4), (1396, 5, 6), (1548, 5, 6), (1587, 5, 6)]); x = pitch(x, v); return x[n_(m / v):n_(m / v) + n_((b - a) / v)]
def anneau(x, n, k):
    """boucle parfaite : la fin rejoint le début sans couture ; longueur ajustée de quelques millisecondes pour que les raies tombent en phase"""
    m = x.mean(1); r = m[:k]; C = [float(np.dot(r, m[n + d:n + d + k])) for d in range(0, 960, 2)]; n = n + 2 * int(np.argmax(C)); y = x[:n].copy(); t = np.linspace(0, 1, k)[:, None]; g = np.sqrt((x[n:n + k] ** 2).mean() / max(1e-12, ((x[n:n + k] * .5 + x[:k] * .5) ** 2).mean()))
    u = 1 + (g - 1) * (1 - (2 * t - 1) ** 2); y[:k] = (x[n:n + k] * (1 - t) + x[:k] * t) * u; return y
def courroie(y, tours=37, creux_db=.3, flot=.0016):
    """la courroie : à chaque tour, le niveau et la vitesse respirent à peine ; nombre entier de tours, la boucle reste parfaite"""
    n = len(y); p = 2 * np.pi * tours * np.arange(n) / n; f = tours / (n / SR); q = np.arange(n) + SR * flot / (2 * np.pi * f) * np.sin(p); i = np.floor(q).astype(int); w = (q - i)[:, None]; z = y[i % n] * (1 - w) + y[(i + 1) % n] * w
    return z * (10 ** ((creux_db * np.sin(p + .7) + .35 * creux_db * np.sin(2 * p + 2.1)) / 20))[:, None]
def rms_(x): return np.sqrt((x ** 2).mean())
def etale(x, y, k): n = min(len(x), len(y)); m = x[:n].mean(1); s = y[:n].mean(1); return np.stack([m + k * s, m - k * s], 1)
def pose(y, x, t, g=0.0, p=0.0):
    i = n_(t); m = min(len(x), len(y) - i); q = x[:m] * db(g); y[i:i + m] += np.stack([q[:, 0] * (1 - max(p, 0)), q[:, 1] * (1 + min(p, 0))], 1); return y
def courbe(x, pts): return suit(x, pts)
def coupe_pin(a, b, v=.92):
    """la morsure seule de la mortaiseuse dans le pin : marche à vide retirée, 250 Hz et plus"""
    r = filt(lis(F_MOR, 3.0, 5.6), 250, None, 2); x = filt(lis(F_MOR, a, b), 250, None, 2); return pitch(debruit(x, r, 16), v)
def fibres(a, b, v=.9):
    """bois qu'on sculpte : craquements serrés, souffle de bande retiré"""
    r = filt(lis(F_SCU, 9.6, 10.4), 350, None, 2); return pitch(debruit(filt(lis(F_SCU, a, b), 350, None, 2), r, 14), v)
def eclat(a, b, v=1.0):
    r = filt(lis(F_ECL, 1.2, 1.9), 180, None, 2); return pitch(debruit(filt(lis(F_ECL, a, b), 180, None, 2), r, 14), v)
VIDE = None
def vide():
    global VIDE
    if VIDE is None: VIDE = egal(ima(61.4, 64.4), EQ)
    return VIDE
def morsure(a, b, force=9):
    """la mèche qui coupe : la marche à vide est retirée de `force` dB, reste l'effort"""
    return debruit(egal(ima(a, b), EQ), vide(), force)
def egalise(x, fen=.4):
    """niveau parfaitement régulier d'un bout à l'autre (fenêtre circulaire), pour que la boucle ne se remarque pas"""
    n = len(x); k = n_(fen); e = (x ** 2).mean(1); c = gaussian_filter1d(e.reshape(-1)[:n // 48 * 48].reshape(-1, 48).mean(1), k / 48 / 2.5, mode="wrap"); c = np.interp(np.arange(n) / 48, np.arange(len(c)) + .5, c, period=len(c)); return x * np.sqrt(e.mean() / c)[:, None]
def tourne():
    n = n_(12.0); k = n_(1.0); a = ima(61.35, 70.2); b = ima(37.0, 45.9); x = boucle(a, n + k + 2000, .8); y = boucle(b, n + k + 2000, .8)
    x = egal(etale(x, y, .3), EQ); x = courroie(egalise(anneau(x, n, k)))
    ecrit("perceuse-tourne", x, S_IMA, A_IMA, CCBY4, P_IMA, "marche à vide de la perceuse (61,4 à 70,2 s, prolongée sur elle-même), ralentie de 7 %, sifflement des pignons (800 Hz) baissé de 5 dB, graves de la pièce coupés, aigus un peu relevés, niveau égalisé ; largeur faite avec un autre moment du même régime ; légère respiration de niveau et de vitesse à chaque tour de courroie (3 par seconde) ; boucle parfaite, la fin rejoint le début", attaque_=0.0)
def grave(a, d):
    """l'effort : la machine tremble quand la mèche travaille"""
    x = filt(ima(a, a + d * V + .05), 90, 260, 2); return x[:n_(d)]
def joint(A, B, k):
    """raccord de deux morsures de la même machine"""
    k = n_(k); t = np.linspace(0, np.pi / 2, k)[:, None]; a = rms_(A[-k:]); b = rms_(B[:k]); m = min(len(B), 3 * k); g = np.ones(len(B)); g[:m] = np.linspace(a / max(b, 1e-9), 1, m); B = B * g[:, None]; return np.concatenate([A[:-k], A[-k:] * np.cos(t) + B[:k] * np.sin(t), B[k:]])
F_MORD = "la mèche entre (51,7 s), force puis sort (77,4 à 78,7 s) ; marche à vide retirée de 5 dB pour se poser sur « perceuse-tourne » ; ralentie de 7 % ; très bas dessous, de vraies fibres de bois qu'on arrache (-12 dB) et les vibrations de la machine en charge"
def mord():
    t0 = .012; y = np.zeros((n_(3.8), 2))
    m = joint(morsure(51.70, 52.88, 5), morsure(77.35, 79.0, 5), .22); m = fade(m, .002, .30); m = courbe(m, [(0, 0), (.25, -1.5), (.9, 0), (2.0, 1), (2.45, 0), (len(m) / SR, 0)]); pose(y, m, t0, 0); e = (len(m) / SR) - .36 / V + t0
    r = rms_(filt(m[:n_(2.2)], 1000, 5000, 2)); f = np.concatenate([fibres(.45, 2.35), fibres(1.3, 2.35)]); f = fade(f[:n_(2.5)], .004, .30); f = f * r / rms_(filt(f, 1000, 5000, 2)); pose(y, courbe(f, [(0, 4), (.15, 0), (1.2, 0), (len(f) / SR, 2)]), t0, -12, .12)
    g = fade(grave(24.0, 2.5), .06, .22); pose(y, g, t0, -4); q = fade(eclat(4.28, 4.62, 1.15), .001, .12); pose(y, q * r / rms_(q), t0 - .004, -5)
    z = fade(egal(ima(62.0, 62.0 + 1.3 * V), EQ), .35, .7); pose(y, z, 2.35, -7); y = cale(y, .010, .22)[:n_(3.6)]
    ecrit("perceuse-mord", fade(y, .002, .5), S_IMA + " + " + S_USC, A_IMA + " ; " + A_USC, CCBY4 + " ; CC0 1.0", P_IMA + " ; " + P_USC, F_MORD, sortie=round(e, 2))
def mord2():
    """version courte, calée sur f02b : contact à 1,9 s, sortie à 3,2 s"""
    t0 = .012; y = np.zeros((n_(2.4), 2)); m = morsure(51.70, 53.25, 5); m = fade(m, .002, .30); pose(y, m, t0, 0); r = rms_(filt(m[:n_(1.2)], 1000, 5000, 2))
    f = fade(fibres(.95, 2.35)[:n_(1.32)], .004, .12); f = f * r / rms_(filt(f, 1000, 5000, 2)); pose(y, f, t0, -11, -.12); pose(y, fade(grave(47.9, 1.3), .05, .12), t0, -4); q = fade(eclat(8.22, 8.5, 1.2), .001, .12); pose(y, q * r / rms_(q), t0 - .004, -6)
    z = fade(egal(ima(64.0, 64.0 + 1.1 * V), EQ), .30, .6); pose(y, z, 1.2, -7); y = cale(y, .010, .22)[:n_(2.3)]
    ecrit("perceuse-mord-2", fade(y, .002, .4), S_IMA + " + " + S_USC, A_IMA + " ; " + A_USC, CCBY4 + " ; CC0 1.0", P_IMA + " ; " + P_USC, "morsure courte d'un seul tenant (51,7 à 53,2 s), pour f02b (contact 1,9 s, sortie 3,2 s) ; même traitement que « perceuse-mord »", sortie=1.32)
def perce(k, a, b, v, ecl, ev, gv, gg=-4, gf=-11, pan_=0.0, queue=.16):
    """une morsure courte qui finit par la traversée : effort, le bois cède (petit éclat vrai), la mèche tourne libre un instant"""
    t0 = .012; m = debruit(egal(ima(a, b, 5, v), EQ), vide(), 5); d = len(m) / SR; m = fade(m, .002, .07); y = np.zeros((n_(d + queue + .25), 2)); pose(y, m, t0, 0); r = rms_(filt(m[n_(d * .4):], 1000, 5000, 2))
    f = fibres(.45 + .27 * k, 2.4)[:n_(d)]; f = fade(f, .004, .05); f = f * r / rms_(filt(f, 1000, 5000, 2)); pose(y, courbe(f, [(0, 2), (d * .3, 0), (d, 4)]), t0, gf, pan_); pose(y, fade(grave(gv, d), .04, .05), t0, gg)
    e = eclat(*ecl, ev); e = fade(cale(e, .004, .4), .001, .10); pose(y, e * r / rms_(e[:n_(.06)]), t0 + d - .045, 2, -pan_)          # le bois cède
    z = ima(62.0 + k, 62.0 + k + (queue + .2) * v, 5, v * 1.02); z = fade(egal(z, EQ), .03, queue); pose(y, z, t0 + d - .04, -5); y = cale(y, .010, .22); n = n_(d + queue + .02); y = fade(y[:n], .002, queue * .8)
    ecrit("perceuse-perce-%d" % k, y, S_IMA + " + " + S_USC, A_IMA + " ; " + A_USC, CCBY4 + " ; CC0 1.0", P_IMA + " ; " + P_USC, "morsure prise à %.1f s, vitesse x%.2f, marche à vide retirée de 5 dB ; à la fin le bois cède : un vrai éclat de bois (USC), puis la mèche tourne libre un instant ; très bas, fibres de bois et vibrations de la machine" % (a, v), traversee=round(t0 + d - .045, 2), attaque_=.010)
def perce4(): perce(4, 29.03, 29.76, 1.05, (8.235, 8.43), 1.1, 25.0, pan_=-.05, queue=.19)
def perces():
    perce(1, 51.72, 52.62, .95, (4.30, 4.62), 1.10, 48.0, pan_=.10)
    perce(2, 29.75, 30.45, .90, (11.19, 11.32), 1.0, 24.2, pan_=-.12, queue=.17)
    perce(3, 77.62, 78.56, 1.0, (14.48, 14.85), 1.15, 75.0, pan_=.05, queue=.18)
    perce(4, 29.03, 29.76, 1.05, (8.235, 8.43), 1.1, 25.0, pan_=-.05, queue=.19)
def etire(x, tempo):
    """raccourcit sans changer la hauteur (ffmpeg rubberband)"""
    E = R + "essais-atelier/"; os.makedirs(E, exist_ok=True); import subprocess; sf.write(E + "_a.wav", x, SR, subtype="PCM_24"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", E + "_a.wav", "-af", "rubberband=tempo=%g:transients=crisp:detector=compound:window=standard" % tempo, "-c:a", "pcm_f32le", E + "_b.wav"], check=True); y = lis(E + "_b.wav"); os.remove(E + "_a.wav"); os.remove(E + "_b.wav"); return y
def arret():
    m = .25; x = lis(F_IMA, 79.60, 86.2); x = creux(x, [(798, 4, 11)]); x = egal(x, EQ); a = x[:n_(.52)] * 1; b = etire(sans_tics(x)[n_(.50):], 1.85); y = joint(a, b, .02); y = pitch(y, V)
    r = pitch(egal(lis(F_IMA, 86.0, 86.9), EQ), V); y = debruit(y, r, 8); i = n_((79.93 - 79.60) / V); y = y[i - n_(.012):]; y = np.concatenate([fade(y[:n_(.012)], .004, .0) if False else y[:n_(.012)] * np.linspace(0, 1, n_(.012))[:, None], y[n_(.012):]])
    y = courbe(y, [(0, -5), (.07, -4), (.16, 0), (.6, 0), (2.0, 2), (3.0, 3), (len(y) / SR, 3)]); y = fade(y[:n_(3.05)], .001, .9); y = etale(y, np.roll(y, n_(.0113), 0), .12)
    ecrit("perceuse-arret", cale(y, .010, .30), S_IMA, A_IMA, CCBY4, P_IMA, "l'interrupteur au pied (79,9 s), puis la broche ralentit jusqu'à s'arrêter ; ralentie de 7 %, la descente raccourcie de 5,5 à 3 s sans changer la hauteur (rubberband), souffle retiré (-8 dB), petits chocs d'atelier effacés, déclic baissé de 5 dB, fin relevée de 3 dB")
if __name__ == "__main__":
    q = sys.argv[1:] or ["tourne"]
    for f in q: globals()[f]()
