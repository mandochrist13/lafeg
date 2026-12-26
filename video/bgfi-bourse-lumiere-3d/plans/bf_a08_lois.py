"""bf_a08_lois.py : instants et mouvements du transmetteur (A08), sans Blender : sert à la scène et au son. Temps du film en secondes ; angles en radians depuis le haut, sens horaire.
Coups de timbre : COUPS. Départs des aiguilles : ORDRES (dorée, puis noire)."""
import math
ACHAT, VENTE = math.radians(-38.), math.radians(38.)
ORDRES = {"doree": [(39.98, ACHAT), (42.18, VENTE)], "noire": [(40.46, ACHAT), (42.235, VENTE)]}
COUPS = (40.66, 42.42)                                                # le marteau touche le timbre quand la noire arrive
LOI = {"doree": (2 * math.pi * 3.5, .50, .13), "noire": (2 * math.pi * 3.1, .54, .15)}      # pulsation du ressort, amortissement, durée du mouvement de commande (s)
_t = {}
def _suit(nom, t0=39.4, t1=43.0, dt=1 / 2400):
    """aiguille entraînée par un ressort amorti : elle prend son élan, dépasse un peu, revient et se pose"""
    w, z, d = LOI[nom]; x = v = 0.; T = []; n = int((t1 - t0) / dt)
    for i in range(n + 1):
        t = t0 + i * dt; c = 0.
        for t_, a in ORDRES[nom]: u = min(1., max(0., (t - t_) / d)); c += (a - c) * (u * u * (3 - 2 * u))
        T.append(x); v += (w * w * (c - x) - 2 * z * w * v) * dt; x += v * dt
    return t0, dt, T
def _lit(nom, t):
    if nom not in _t: _t[nom] = _suit(nom)
    t0, dt, T = _t[nom]; k = min(len(T) - 2, max(0, (t - t0) / dt)); i = int(k); return T[i] + (T[i + 1] - T[i]) * (k - i)
def aiguilles(t): return _lit("doree", t), _lit("noire", t)
def marteau(t):
    """(écart angulaire du marteau au contact, en radians ; vibration du timbre, de -1 à 1)"""
    REPOS, a, v = .20, .20, 0.
    for c in COUPS:
        s = t - c
        if -.30 < s < -.085: a = REPOS + .10 * math.sin(math.pi / 2 * (s + .30) / .215) ** 2      # le marteau se relève
        elif -.085 <= s <= 0: a = (REPOS + .10) * (1 - ((s + .085) / .085) ** 2)                      # et tombe
        elif 0 < s < .5: a = REPOS * (1 - math.exp(-s / .055)) + .055 * math.exp(-s / .10) * math.sin(s * 2 * math.pi / .16)
        if s > 0: v += math.exp(-s / .30) * math.sin(2 * math.pi * 31 * s)
    return max(0., a), max(-1., min(1., v))
def course(s):
    """0 → 1 : passage du faisceau d'un bord à l'autre ; s : secondes depuis l'éclat (négatif avant). Lent au plus fort, il s'en va vers la droite"""
    return min(1., max(0., .5 + .5 * math.tanh(s / .34) + .10 * s))
if __name__ == "__main__":
    for f in list(range(1, 79, 3)): t = 39.5 + (f - 1) / 24; a, b = aiguilles(t); print(f, "%.3f" % t, "doree %6.1f noire %6.1f" % (math.degrees(a), math.degrees(b)), "marteau %.3f %.2f" % marteau(t))
