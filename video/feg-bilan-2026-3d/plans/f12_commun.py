"""f12_commun.py : objets propres au plan f12 (juin). rapport(loc, rz) : un épais rapport relié, toile vert foncé, sans aucun texte ; signet ocre. Mètres, à plat sur la table, le dos (reliure) du côté -x."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from f03_commun import *


def toile_verte(nom="toile_verte", c=(.0045, .030, .0155)):
    """toile de reliure : trame fine, coins un peu frottés"""
    m = material(nom, c, .78, 0., Specular_IOR_Level=.16); co = objco(m); t1 = noise(m, etire(m, co, (260, 2600, 400)), 1., 2, .5); t2 = noise(m, etire(m, co, (2600, 260, 400)), 1., 2, .5); t = math_(m, "ADD", math_(m, "MULTIPLY", t1, .5), math_(m, "MULTIPLY", t2, .5)); g = noise(m, co, 14, 5, .62)
    k = mixc(m, remap(m, t, .38, .62), tuple(.62 * x for x in c), tuple(1.35 * x for x in c)); k = mixc(m, math_(m, "MULTIPLY", remap(m, g, .45, .75), .30), k, tuple(1.5 * x + .004 for x in c)); k = mixc(m, math_(m, "MULTIPLY", attr(m, "bord"), .30), k, (.045, .10, .065)); wire(m, k, "Base Color"); wire(m, math_(m, "ADD", .68, math_(m, "MULTIPLY", g, .22)), "Roughness"); wire(m, bump(m, t, .00012, .55, bump(m, g, .0006, .25)), "Normal"); return m


def tranche(nom="tranche"):
    """bloc de pages vu de côté : feuilles fines, inégales"""
    m = material(nom, (.74, .69, .58), .7); co = objco(m); q = N_(m, "ShaderNodeSeparateXYZ", {0: co}).outputs[2]; a = noise(m, etire(m, co, (6, 6, 3400)), 1., 3, .7); b_ = noise(m, etire(m, co, (2, 2, 700)), 1., 2, .5); wire(m, mixc(m, remap(m, a, .34, .66), (.46, .41, .32), (.84, .80, .70)), "Base Color"); wire(m, bump(m, math_(m, "ADD", a, math_(m, "MULTIPLY", b_, .8)), .0006, .8), "Normal"); return m


def rapport(loc=(0, 0, 0), rz=0., l=.214, h=.302, ep=.040, nom="rapport", signet=True):
    """→ vide ; largeur l (x), hauteur h (y), épaisseur ep"""
    e = vide(nom, loc); e.rotation_euler = (0, 0, rz); tv = bpy.data.materials.get("toile_verte") or toile_verte(); tr = bpy.data.materials.get("tranche") or tranche(); c = .0030; n = 7
    # couvertures : deux plats aux coins à peine arrondis
    for z, s_ in ((c / 2, "bas"), (ep - c / 2, "haut")): b = Bois(7 if s_ == "bas" else 8); b.piece((l - .010, h, c), (.005, 0, 0), 1, .0010, 3); o = b.objet(nom + "_" + s_, tv); o.parent = e; o.location = (0, 0, z)
    # mors et dos arrondi
    a = np.linspace(-1, 1, 25); R_ = ep / 2; P = np.stack([-l / 2 + .0105 - .0125 * np.sqrt(np.clip(1 - (a * .985) ** 2, 0, 1)) ** .8, a * R_ * .985 + R_], 1); P2 = np.stack([-l / 2 + .0135 - .0125 * np.sqrt(np.clip(1 - (a * .93) ** 2, 0, 1)) ** .8, a * (R_ - .0022) + R_], 1); Q = np.concatenate([P, P2[::-1]]); y = np.array([-h / 2, -h / 2 + .0012, h / 2 - .0012, h / 2]); V = np.stack([np.stack([Q[:, 0], np.full(len(Q), yy), Q[:, 1]], 1) for yy in y]); N = len(Q); F = [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for i in range(3) for j in range(N)] + [tuple(range(N))[::-1], tuple(3 * N + j for j in range(N))]
    o = mesh(nom + "_dos", [tuple(v) for v in V.reshape(-1, 3)], F, tv, True); o.parent = e; attribut(o, "bord", np.zeros(4 * N)); o.data.set_sharp_from_angle(angle=math.radians(40))
    # bloc de pages : gouttière creuse, têtes à peine inégales
    g = np.random.default_rng(4); k = 13; zz = np.linspace(c, ep - c, k); cx = l / 2 - .0055 - .0052 * (1 - ((zz - ep / 2) / (ep / 2 - c)) ** 2); xg = -l / 2 + .006; yy = np.array([-h / 2 + .0042, h / 2 - .0042]); V, F = [], []
    for j, z in enumerate(zz): V += [(xg, yy[0], z), (cx[j], yy[0], z), (cx[j], yy[1], z), (xg, yy[1], z)]
    for j in range(k - 1):
        for i in range(4): F.append((4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i))
    o = mesh(nom + "_pages", V, F, tr); o.parent = e
    if signet:
        m = bpy.data.materials.get("signet") or material("signet", (.62, .33, .045), .5, 0., Sheen_Weight=.4); t = np.linspace(0, 1, 20); w = .0032; C = np.stack([.030 + .012 * np.sin(t * 2.4), -h / 2 + .012 - .060 * t, ep * .52 * (1 - t ** 1.6) * np.cos(t * .8) + .0012], 1); V = np.concatenate([C + (-w, 0, 0), C + (w, .001, .0004)]); F = [(i, i + 1, 20 + i + 1, 20 + i) for i in range(19)]; o = mesh(nom + "_signet", [tuple(v) for v in V], F, m, True); o.parent = e; q = o.modifiers.new("ep", "SOLIDIFY"); q.thickness = .0005
    return e
