"""f09_gens_noms.py : à importer avant bl_gens.personne("menuisier_rabot" | "menuisier_pousse", …) : même peau, mêmes cheveux que homme_chemise (poses fabriquées par f09_gens_fab.sh).
  poing(h, cote)  où se ferme la main ; au_rabot(h) : un rabot dans sa main
  tablier(h, …)   tablier de cuir posé sur un personnage déjà placé (h = dictionnaire de personne()) : devant, bavette, lien de taille et de cou"""
import numpy as np, bpy, math
import bl_gens as G
from ch_chaise import npmesh, grille
for n in ("menuisier_rabot", "menuisier_pousse"): G.PEAUX[n] = G.PEAUX["homme_chemise"]; G.CHEVEUX[n] = G.CHEVEUX["homme_chemise"]


def poing(h, cote="R"):
    """centre du poing (repère du personnage) d'après les os des doigts"""
    D = h["D"]; B = dict(zip([str(x) for x in D["os_noms"]], D["os_t"])); return .45 * np.mean([B["finger%d-2.%s" % (j, cote)] for j in (2, 3, 4, 5)], 0) + .55 * np.mean([B["finger%d-3.%s" % (j, cote)] for j in (2, 3, 4, 5)], 0)


def au_rabot(h, cote="R"):
    """met un vrai rabot dans la main du personnage (solidaire de lui) → objet du rabot ; bouche du rabot vers l'avant"""
    from b3d import ph_model, link, Matrix, Vector
    o = link(next(q for q in ph_model("hand_plane_no4").values() if q.type == "MESH")); o.parent = h["vide"]; o.matrix_parent_inverse = Matrix(); o.matrix_basis = Matrix.Translation(Vector([float(x) for x in poing(h, cote)])) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Translation(Vector((-.125, 0, -.095))); return o


def _flou(Y, s):
    k = np.exp(-.5 * (np.arange(-int(3 * s) - 1, int(3 * s) + 2) / s) ** 2); k /= k.sum(); r = len(k) // 2
    for ax in (0, 1): Y = np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, "edge"), k, "valid"), ax, Y)
    return Y


def tablier(h, couleur=(.165, .088, .042), bas=.50, haut=1.20, large=.235, bavette=.125, nom="tablier"):
    """repère du personnage : devant = -y. Le cuir suit le devant du corps en haut, pend droit sous la taille ; plis souples, bords un peu gondolés"""
    D = h["D"]; V = np.concatenate([D["chemise/v"], D["pantalon/v"]]).astype(float); nu, nz = 61, 91; u = np.linspace(-1, 1, nu); zz = np.linspace(haut, bas, nz); tr = float(np.median(D["chemise/v"][np.abs(D["chemise/v"][:, 2] - 1.02) < .05][:, 0])); taille = 1.02
    l = np.where(zz > taille + .05, bavette + (large - bavette) * np.clip((haut - zz) / (haut - taille - .05), 0, 1) ** 2.4, large + .02 * np.clip((taille - zz) / .4, 0, 1)); X = tr + u[None] * l[:, None]; Y = np.zeros_like(X)
    for i, z in enumerate(zz):                                                       # face avant du corps : plus petit y voisin
        W = V[np.abs(V[:, 2] - z) < .016]
        for j in range(nu): k = np.abs(W[:, 0] - X[i, j]) < .020; Y[i, j] = W[k, 1].min() if k.any() else np.nan
    m = np.nanmedian(Y); Y = np.where(np.isnan(Y), np.nanmax(Y), Y); it = int(np.argmin(np.abs(zz - taille))); Y[it:] = np.minimum(Y[it:], np.minimum.accumulate(Y[it:], 0) + .02); Y = _flou(Y, 2.2); g = np.random.default_rng(8); t = np.clip((taille - zz) / .45, 0, 1)[:, None]
    Y = Y - .011 - t * (.012 * np.sin(u[None] * 7.5 + .8 + 1.2 * t) + .007 * np.sin(u[None] * 15 + 2.1)) - .003 * np.sin(zz[:, None] * 38 + u[None] * 3); Z = np.broadcast_to(zz[:, None], X.shape) + .004 * np.sin(u[None] * 9); P = np.stack([X, Y, Z], -1); U = np.stack([X * 2, Z * 2], -1)
    mt = G.simple("cuir_" + nom, couleur, .58, 0., .5, 55., Specular_IOR_Level=.35); o = npmesh(nom, P.reshape(-1, 3), grille(nz, nu, False), mt, None, U.reshape(-1, 2)); so = o.modifiers.new("ep", "SOLIDIFY"); so.thickness = .0028; so.offset = 1; o.parent = h["vide"]; return o
