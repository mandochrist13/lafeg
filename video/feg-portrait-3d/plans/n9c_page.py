# n9c_page.py : trajectoire de la page 258 (exécuté par n9c_feuilles.py) : elle flotte devant l'objectif, un coup d'air la prend, elle bascule, file vers la porte, plane au-dessus du chemin et se pose la dernière.
def page_vol():
    t = TEMPS; f0, f1 = K.F_ENVOL, K.F_DERNIERE; cam = np.array([K.chemin(np.clip(f, 1, K.LAST))[0] for f in t]); n = len(t)
    # --- repère de départ : devant l'objectif, suit l'appareil (même courant d'air)
    dist, dec = ENV("PD", .352), np.array([ENV("PX_", -.012), ENV("PZ_", -.030)]); p0 = np.stack([cam[:, 0] + dec[0], cam[:, 1] + dist, cam[:, 2] + dec[1]], -1)
    s = (t - 1) / 24; p0 += np.stack([.0045 * np.sin(2.1 * s + .6), .004 * np.sin(1.7 * s), .0042 * np.sin(2.6 * s + 1.2)], -1)
    # --- vol : vitesse le long du trajet, puis pose
    u = np.clip((t - f0) / 24, 0, None); D_ = (f1 - f0) / 24; g = lambda q: (1 - np.exp(-(q / .16) ** 1.6)) * np.exp(-q / .52) + .055 * (1 - np.exp(-(q / .3) ** 2)); qq = np.linspace(0, D_ + .7, 4000); G = np.concatenate([[0], np.cumsum(.5 * (g(qq[1:]) + g(qq[:-1])) * np.diff(qq))]); glis = .10                                    # derniers centimètres : glissade
    L = np.interp(np.minimum(u, D_), qq, G) / np.interp(D_, qq, G); L = L * (1 - .006) + .006 * np.where(u > D_, 1 - np.exp(-(u - D_) / .10), 0) * 1.; k0 = np.interp(f0, t, np.arange(n)); y0 = np.interp(f0, t, p0[:, 1]); pf = np.array([CP[0], CP[1], 0])
    # avant f0 : p0 ; après : mélange continu de p0 (qui continue d'avancer avec la caméra) vers la place finale
    X = p0[:, 0] * (1 - L) + pf[0] * L + .16 * np.sin(np.pi * L ** .8) * np.sin(2 * np.pi * L * .75 + .4) * (L > 0); Y = p0[:, 1] * (1 - L) + pf[1] * L
    zsol = np.interp(0, [0], [0]) + np.median(REPOSP[:, 2]); hz = p0[:, 2] - zsol; r_ = np.clip(u / D_, 0, 1); Zc = np.interp(r_, [0, .08, .18, .32, .48, .64, .78, .90, 1.0], [1., 1.03, 1.13, 1.16, .98, .66, .36, .115, 0.]); k = np.ones(9) / 9; Zc = np.convolve(np.pad(Zc, 4, mode="edge"), k, "valid"); Zc = np.where(r_ >= 1, 0, Zc); Hc = hz * Zc * (1 - s3((r_ - .97) / .03))
    # --- attitude : tangage (0 = dressée face à nous, 90° = à plat, texte vers le haut), roulis, cap
    I = lambda K_, V_: (lambda z: np.convolve(np.pad(z, 6, mode="edge"), np.hanning(15)[1:-1] / np.hanning(15).sum(), "valid"))(np.interp(t, K_, np.radians(V_)))
    TAN = I([0, 9, 18, 21, 25, 30, 36, 43, 50, 57, 62, 63, 78], [20, 23, 21, 34, 74, 118, 78, 104, 74, 99, 91, 90, 90]) + np.radians(1.6) * np.sin(3.1 * s) * (1 - s3((t - 14) / 6)); ROU = I([0, 9, 18, 23, 29, 36, 43, 50, 57, 62, 63, 78], [-3.2, -2.2, -3.4, 7, 24, -20, 16, -12, 6, 0, 0, 0]); CAPV = I([0, 10, 18, 26, 36, 48, 58, 63, 78], [-7, -5.5, -7, 6, 34, 66, 87, 94.5, 94.5])
    # --- souplesse : frémissement, coin bas droit qui se courbe, ventre dans le coup d'air, puis plis lents du vol
    x, y = PU / (K.LO / 2), PV / (K.LA / 2); vol = s3((t - f0) / 5)[:, None]; calme = (1 - s3((t - f1 + 7) / 8))[:, None]; ss = s[:, None]
    fl = (1 - vol) * (.011 * (x ** 2 - .35) * (1 + .18 * np.sin(4.2 * ss)) + .0022 * np.sin(2 * np.pi * (.62 * x + .25 * y) - 7.5 * ss) * (.4 + .6 * np.abs(x)) + .0014 * np.sin(2 * np.pi * (.5 * x - .8 * y) - 11. * ss + 1.) - .0045 * y * x)
    coin = np.clip((x - 1.05 * y - .95) / 1.05, 0, 1.2); fl = fl - (1 - vol) * (.030 + .010 * np.sin(5.3 * ss + .8) + .006 * np.sin(9.1 * ss)) * coin ** 2
    ventre = np.exp(-((t - f0 - 4) / 3.2) ** 2)[:, None]; fl = fl - .055 * ventre * (x ** 2 + .55 * y ** 2 - .5) + .020 * ventre * np.sin(1.6 * np.pi * (.5 * y - .35 * x) + 2.) + vol * calme * (.022 * np.sin(9.5 * ss) * (x ** 2 - .35) + .013 * np.sin(12.5 * ss + .8) * x * y + .010 * np.sin(np.pi * (x - .4 * y) - 13. * ss))
    # --- assemblage : axes U (sens de lecture), V (haut de page), W = U x V (face imprimée)
    c, s_ = np.cos(CAPV), np.sin(CAPV); Uh = np.stack([c, s_, 0 * c], -1); Av = np.stack([-s_, c, 0 * c], -1); Z = np.array([0, 0, 1.]); ct, st = np.cos(TAN)[:, None], np.sin(TAN)[:, None]; V = Z * ct + Av * st; Wn = np.cross(Uh, V); cr, sr = np.cos(ROU)[:, None], np.sin(ROU)[:, None]; U_ = Uh * cr + V * sr; V_ = V * cr - Uh * sr; W_ = np.cross(U_, V_)
    Q = np.stack([X, Y, zsol + Hc], -1)[:, None] + PU[None, :, None] * U_[:, None] + PV[None, :, None] * V_[:, None] + fl[..., None] * W_[:, None]
    # --- pose : au ras du sol, chaque point rejoint sa forme posée sans jamais passer dessous
    b = s3((t - f1 + 5) / 5)[:, None]; h = Q[..., 2] - zsol; e = .008 * (1 - b); h = .5 * (h + np.sqrt(h * h + e * e)); ap = np.clip((t - f1) / 24, 0, None)[:, None]; h = h * (1 - b) + (t[:, None] >= f1) * .016 * np.sin(np.pi * np.clip(ap / .22, 0, 1)) ** 2 * np.clip(x, 0, 1) ** 3; Q[..., 2] = np.where(b > 0, REPOSP[:, 2] * b + (zsol) * (1 - b) + h, Q[..., 2])
    k = b[..., None] * np.array([1., 1., 0.]); dxy = np.zeros((n, 1, 3)); dxy[:, 0, 1] = -.05 * np.exp(-np.maximum(t - f1, 0) / 24 / .10) * (t >= f1); R_ = REPOSP[None] + dxy; Q = Q * (1 - k) + R_ * k; return Q
