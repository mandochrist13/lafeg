"""voix_montee.py : pose chaque phrase de la prise retenue sur le montage → montage/voix.wav (48 kHz, mono, flottant 32 → PCM 24) et montage/voisine.wav"""
import sys, wave, os, numpy as np, subprocess
H = "/tmp/claude-0/s/484716051818/scratchpad/feg26/"; sys.path.insert(0, H + "montage"); from edl import *
SR = 48000


def lit(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-af", "aresample=resampler=soxr", "-f", "f32le", "-"], capture_output=True)
    if r.returncode: r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def ecrit(p, x):
    import soundfile as sf; sf.write(p, np.clip(x, -1, 1), SR, subtype="PCM_24")
# deux phrases reprises (la première prise avalait « quarante re… ») : même voix, autre prise, ramenée au timbre et au niveau de la première
REPRISE = {"Puis son forum :": ("juin-Algenib-1.wav", 16.74, 17.48), "quarante recommandations.": ("juin-Algenib-1.wav", 14.86, 15.96),
           "En juin, avec l’État,": ("travaux-monte.wav", .03, 1.56), "elle a coprésidé les travaux du Haut Conseil pour l’Investissement.": ("travaux-monte.wav", 1.975, 4.76),      # « les travaux du » : plus exact que « coprésidé le Haut Conseil » (voix/monte_travaux.py)
           "Alain-Claude Kouakoua,": ("nom-lite-2.wav", 5.90, 6.765)}      # la première prise disait « Kouakou » : le « a » final manquait (relecture du son, S01)


REPRISE.update({v_[4]: ("../" + PRISE[v_[4]], v_[2], v_[3]) for v_ in VOIX if v_[4] in PRISE})      # phrases de la version 2


def accorde(r, ref):
    """filtre doux (± 4 dB, tiers d'octave) et gain qui ramènent la prise r au timbre moyen de la prise ref"""
    from scipy import signal
    ac = lambda z: z[np.abs(z) > 0]; f, a = signal.welch(ref, SR, nperseg=4096); f, b = signal.welch(r, SR, nperseg=4096); c = np.geomspace(80, 12000, 24); q = lambda P: np.array([P[(f > k / 1.19) & (f < k * 1.19)].mean() for k in c]); g = 10 * np.log10(q(a) / q(b)); g = np.convolve(np.pad(g, 1, "edge"), [.25, .5, .25], "valid"); m = np.median(g); g = np.clip(g - m, -4, 4) + m
    h = signal.firwin2(2047, np.r_[0, c, SR / 2], 10 ** (np.r_[g[0], g, g[-1]] / 20), fs=SR); return signal.fftconvolve(r, h, "same").astype(np.float32), g
D, T = debuts(); x = lit(H + "voix/prises/film-Algenib-1.wav"); NEUF = {}
for q_ in {v[0] for v in REPRISE.values()}: NEUF[q_], g_ = accorde(lit(H + "voix/prises/" + q_), x); print("reprise", q_, "gain moyen %.1f dB, de %.1f à %.1f" % (np.median(g_), g_.min(), g_.max()))
y = np.zeros(int((T + 1) * SR), np.float32); av, ap = .045, .11
for i, (p, r, a, b, _) in enumerate(VOIX):
    av_, ap_ = [v_ for v_ in VOIX[:i] if v_[4] not in PRISE], [v_ for v_ in VOIX[i + 1:] if v_[4] not in PRISE]      # voisines dans la même prise
    a0 = max(a - av, (av_[-1][3] + .02) if av_ else 0); b0 = min(b + ap, (ap_[0][2] - .02) if ap_ else len(x) / SR); s = x[int(a0 * SR):int(b0 * SR)].copy()
    if _ in REPRISE:
        q, a, b = REPRISE[_]; a0, b0 = max(0., a - av), b + ap; s = NEUF[q][int(a0 * SR):int(b0 * SR)].copy()
        if _.startswith("quarante"):                                        # l'attaque du « qua » dépasse le reste de 10 dB : on l'égalise (rapport 2,5) puis on remonte la phrase
            m_ = int(.008 * SR); env = np.sqrt(np.convolve(s ** 2, np.ones(m_) / m_, "same") + 1e-9); r_ = np.zeros(len(s)); v_ = 0.; cib = np.maximum(20 * np.log10(env) + 21., 0) * .6; ka, kr = np.exp(-1 / (.004 * SR)), np.exp(-1 / (.09 * SR))
            for j_ in range(len(s)): v_ = cib[j_] + (v_ - cib[j_]) * (ka if cib[j_] > v_ else kr); r_[j_] = v_
            s = (s * 10 ** (-r_ / 20)).astype(np.float32); k_ = np.where(np.abs(s) > .02)[0]; s *= 10 ** ((-20.3 - 20 * np.log10(np.sqrt((s[k_[0]:k_[-1]] ** 2).mean()))) / 20)
            from scipy.ndimage import maximum_filter1d, uniform_filter1d
            w_ = int(.006 * SR); g_ = np.minimum(1, .72 / (maximum_filter1d(np.abs(s), 2 * w_ + 1) + 1e-9)); s = (s * uniform_filter1d(g_, w_)).astype(np.float32)      # la consonne d'attaque : jamais au-dessus de −3 dB
    n = int(.020 * SR); s[:n] *= np.linspace(0, 1, n) ** 2; m = int(min(.07, b0 - b + .01) * SR); s[-m:] *= np.linspace(1, 0, m) ** 1.5
    t = D[p][0] + r - (a - a0); k = int(round(t * SR)); y[k:k + len(s)] += s
# ---- les « s » et les « ch » : la bande 4,5–11 kHz ramenée à 6 dB sous les voyelles de la phrase, 10 dB au plus, attaque 1 ms, relâchement 40 ms (relecture du son, S05)
from scipy import signal
from scipy.ndimage import maximum_filter1d
bp = lambda z, lo, hi: signal.sosfiltfilt(signal.butter(4, [lo, hi], "bp", fs=SR, output="sos"), z)
def energie(z, d): n = max(1, int(d * SR)); c = np.r_[0, np.cumsum(z.astype(np.float64) ** 2)]; k = np.arange(len(z)); a = np.clip(k - n // 2, 0, len(z)); b = np.clip(k + n // 2, 0, len(z)); return 10 * np.log10((c[b] - c[a]) / np.maximum(b - a, 1) + 1e-14)
FEN = [(D[p][0] + r, D[p][0] + r + (REPRISE[x_][2] - REPRISE[x_][1] if x_ in REPRISE else b - a), x_) for p, r, a, b, x_ in VOIX]
y = y.astype(np.float64); hi_ = bp(y, 4500, 11000); eh, el = energie(hi_, .006), energie(bp(y, 100, 4000), .06); seuil = np.full(len(y), 99.)
for t0, t1, _ in FEN: i, j = int((t0 - av) * SR), int((t1 + ap) * SR); seuil[i:j] = np.percentile(el[i:j], 90) - 6
q = maximum_filter1d(np.clip(eh - seuil, 0, 10)[::48], 3); o = np.zeros(len(q)); v_ = 0.; ka, kr = np.exp(-1.), np.exp(-1 / 40.)
for i, z in enumerate(q): v_ = z + (v_ - z) * (ka if z > v_ else kr); o[i] = v_
y = y + hi_ * (10 ** (-np.interp(np.arange(len(y)), np.arange(len(o)) * 48, o) / 20) - 1); print("« s » adoucis : %.0f %% du temps, %.1f dB au plus" % ((o > 1).mean() * 100, o.max()))
# ---- un gain par phrase : le plus fort de chaque phrase (fenêtre de 0,4 s) ramené vers la même hauteur, entre −3 et +6 dB (relecture du son, S06) ; la voix tient d'un bout à l'autre sans qu'on touche au volume
PLAFOND = {"ça ne dit rien.": 3., "Le tout sans quitter l’établi.": 1.5}; PLANCHER = {"Le tout sans quitter l’établi.": 0.}      # dans le silence de la nuit, le menuisier parle plus bas
k_ = [signal.tf2sos([1.53512485958697, -2.69169618940638, 1.19839281085285], [1., -1.69065929318241, .73248077421585]), signal.tf2sos([1., -2., 1.], [1., -1.99004745483398, .99007225036621])]
def fort(z, t0, t1): c = np.r_[0, np.cumsum(signal.sosfilt(k_[1], signal.sosfilt(k_[0], z)) ** 2)]; g_ = np.arange(t0 - .1, max(t0 + .05, t1 - .25), .02); return max(-.691 + 10 * np.log10((c[int((u + .4) * SR)] - c[int(u * SR)]) / (.4 * SR) + 1e-14) for u in g_)
M_ = np.array([fort(y[int((t0 - .5) * SR):int((t1 + .9) * SR)], .5, .5 + t1 - t0) for t0, t1, _ in FEN]); REF = np.median(M_) + float(os.environ.get("REF", ".8")); g = np.zeros(len(y)); print("phrases avant : %.1f à %.1f (écart-type %.1f)" % (M_.min(), M_.max(), M_.std()), "référence %.1f" % REF); APRES = []
for (t0, t1, x_), m_ in zip(FEN, M_):
    d = 0. if abs(REF - m_) <= 1.5 else float(np.clip(REF - m_, PLANCHER.get(x_, -3.), PLAFOND.get(x_, 6.))); g[int((t0 - av) * SR):int((t1 + ap) * SR)] = d; APRES.append(m_ + d)
    if abs(d) >= 3: print("   %6.2f  %+.1f dB  %s" % (t0, d, x_))
n = int(.012 * SR); g = np.convolve(np.pad(g, n, "edge"), np.hanning(2 * n + 1) / np.hanning(2 * n + 1).sum(), "valid"); y = y * 10 ** (g / 20); A_ = np.array(APRES); print("phrases après : %.1f à %.1f (écart-type %.1f)" % (A_.min(), A_.max(), A_.std())); y = (y * min(1., .89 / np.abs(y).max())).astype(np.float32)
SO = os.environ.get("SORTIE_VOIX", H + "montage/")
ecrit(SO + "voix.wav", y); z = np.zeros_like(y)
for p, r, q_, fin_, _ in VOISINE: v = lit(H + q_); k = int((D[p][0] + r) * SR); v = v[:len(z) - k]; z[k:k + len(v)] += v
ecrit(SO + "voisine.wav", z); print("voix %.1f s, crête %.2f" % (T, np.abs(y).max()))
