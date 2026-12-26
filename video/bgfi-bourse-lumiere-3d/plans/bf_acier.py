"""Petite forge pour le portique et le quai : pièces d'acier assemblées dans un seul maillage (boîtes chanfreinées, tubes, rivets, plaques), avec usure des arêtes (attribut « ar »).
    A = Acier(); A.boite((l, p, h), (x, y, z), rot=None, ch=.006); A.tube(points, r); A.rivets(points, normale, r); o = A.objet("nom", matiere)
    peinture(nom, couleur, usure) : acier peint, éclats de rouille sur les arêtes, coulures ; cable(), galva(), fonte()"""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
import numpy as np
from bf_fanal import N_
_m = {}


def memo(n, f):
    if n not in _m or _m[n].name not in bpy.data.materials: _m[n] = f()
    return _m[n]


def _gabarit():
    """boîte chanfreinée : 6 faces avec un liseré (où l'usure s'éteint), 12 chanfreins, 8 coins"""
    S, A, B, F = [], [], [], []; idx = {}
    for k in range(3):
        a, b = (k + 1) % 3, (k + 2) % 3
        for s in (-1, 1):
            q = []
            for be in (0, 1):
                for (u, v) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    sg = [0, 0, 0]; sg[k], sg[a], sg[b] = s, u, v; al = [1, 1, 1]; al[k] = 0; bt = [be, be, be]; bt[k] = 0; q.append(len(S))
                    if not be: idx[k, tuple(sg)] = len(S)
                    S.append(sg); A.append(al); B.append(bt)
            F.append([q[4], q[5], q[6], q[7]])
            for i in range(4): j = (i + 1) % 4; F.append([q[i], q[j], q[4 + j], q[4 + i]])
    for k in range(3):                                                               # chanfreins : arêtes parallèles à l'axe k
        a, b = (k + 1) % 3, (k + 2) % 3
        for u in (-1, 1):
            for v in (-1, 1):
                p = []
                for s in (-1, 1): sg = [0, 0, 0]; sg[k], sg[a], sg[b] = s, u, v; p.append(tuple(sg))
                F.append([idx[a, p[0]], idx[a, p[1]], idx[b, p[1]], idx[b, p[0]]])
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1): F.append([idx[0, (x, y, z)], idx[1, (x, y, z)], idx[2, (x, y, z)]])
    S, A, B = np.array(S, float), np.array(A, float), np.array(B, float); P = S * (1 - .1 * A - .2 * B)
    for f in F:
        n = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])
        if n @ P[f].mean(0) < 0: f.reverse()
    return S, A, B, [f for f in F if len(f) == 4], [f for f in F if len(f) == 3]


_G = _gabarit()


def mat3(rx=0, ry=0, rz=0): return np.array(Matrix.Rotation(rz, 3, "Z") @ Matrix.Rotation(ry, 3, "Y") @ Matrix.Rotation(rx, 3, "X"))


def vers(d):
    """matrice qui amène z sur la direction d"""
    return np.array(Vector(d).normalized().to_track_quat("Z", "Y").to_matrix())


class Acier:
    def __init__(s): s.V, s.A, s.Q, s.T, s.sq, s.st, s.al, s.n = [], [], [], [], [], [], [], 0; s.rng = np.random.default_rng(3)
    def _plus(s, V, A, Q=(), T=(), lisse=False):
        s.V.append(np.asarray(V, float)); s.A.append(np.broadcast_to(np.asarray(A, float), len(V))); s.al.append(np.full(len(V), s.rng.random()))
        if len(Q): s.Q.append(np.asarray(Q) + s.n); s.sq.append(np.full(len(Q), lisse))
        if len(T): s.T.append(np.asarray(T) + s.n); s.st.append(np.full(len(T), lisse))
        s.n += len(V); return s
    def boite(s, taille, loc=(0, 0, 0), rot=None, ch=.006, w=.035):
        S, A, B, Q, T = _G; h = np.asarray(taille, float) / 2; c = min(ch, h.min() * .45); ww = np.minimum(w, (h - c) * .5); V = S * (h - A * c - B * ww)
        if rot is not None: V = V @ np.asarray(rot).T
        return s._plus(V + np.asarray(loc, float), 1 - B.max(1), Q, T)
    def barre(s, p, q, la, ha, ch=.005, w=.03, rz=0.):
        """profilé rectangulaire (la x ha) tendu de p à q"""
        p, q = np.asarray(p, float), np.asarray(q, float); d = q - p; L = np.linalg.norm(d); d = d / L; up = np.array([0, 0, 1.]) if abs(d[2]) < .9 else np.array([0, 1., 0]); x = np.cross(up, d); x /= np.linalg.norm(x); y = np.cross(d, x); R = np.stack([x, y, d], 1) @ mat3(0, 0, rz); return s.boite((la, ha, L), (p + q) / 2, R, ch, w)
    def tube(s, P, r, n=10, ar=.15, bouts=True):
        P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); a0 = np.array([.31, .23, .92]) if abs(T[0][2]) < .9 else np.array([1., .1, 0]); a = a0 - T[0] * (a0 @ T[0]); A = [a / np.linalg.norm(a)]
        for i in range(1, len(P)): v = A[-1] - T[i] * (A[-1] @ T[i]); A.append(v / np.linalg.norm(v))
        A = np.array(A); B = np.cross(T, A); t = np.arange(n) / n * math.tau; r = np.broadcast_to(np.asarray(r, float), len(P)); V = (P[:, None] + (A[:, None] * np.cos(t)[None, :, None] + B[:, None] * np.sin(t)[None, :, None]) * r[:, None, None]).reshape(-1, 3); Q = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)]; s._plus(V, ar, Q, lisse=True)
        if bouts:
            for i, sg in ((0, -1), (len(P) - 1, 1)): c = P[i]; W = np.concatenate([V[i * n:(i + 1) * n], [c]]); s._plus(W, .6, T=[(j, (j + 1) % n, n) if sg > 0 else ((j + 1) % n, j, n) for j in range(n)])
        return s
    def disque(s, c, axe, r, e, n=28, ch=.004, trou=0.):
        """galet, flasque, roue : cylindre court chanfreiné d'axe donné"""
        R = vers(axe); prof = [(trou, -e / 2), (r - ch, -e / 2), (r, -e / 2 + ch), (r, e / 2 - ch), (r - ch, e / 2), (trou, e / 2)]; t = np.arange(n) / n * math.tau; V = np.concatenate([np.stack([p[0] * np.cos(t), p[0] * np.sin(t), np.full(n, p[1])], 1) for p in prof]); m = len(prof); Q = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j) for i in range(m - (0 if trou else 1)) for j in range(n)]; ar = np.repeat([.2, .8, 1, 1, .8, .2], n); return s._plus(V @ R.T + np.asarray(c, float), ar, Q)
    def rivets(s, P, nor, r=.014, n=8):
        """têtes rondes posées aux points P, tournées vers nor"""
        P = np.asarray(P, float).reshape(-1, 3); R = vers(nor); t = np.arange(n) / n * math.tau; pr = [(1., 0.), (.88, .34), (.50, .58)]; B = np.concatenate([np.stack([a * np.cos(t), a * np.sin(t), np.full(n, b)], 1) for a, b in pr] + [[(0, 0, .66)]]) * r; Q = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(2) for j in range(n)]; T = [(2 * n + j, 2 * n + (j + 1) % n, 3 * n) for j in range(n)]; V = (B @ R.T)[None] + P[:, None]; m = len(B); k = np.arange(len(P))[:, None, None] * m; return s._plus(V.reshape(-1, 3), np.tile(np.r_[np.full(n, .1), np.full(n, .5), np.full(n, .9), 1.], len(P)), (np.array(Q)[None] + k).reshape(-1, 4), (np.array(T)[None] + k).reshape(-1, 3), True)
    def objet(s, nom, mat, parent=None):
        V, A, al = np.concatenate(s.V), np.concatenate(s.A), np.concatenate(s.al); Q = np.concatenate(s.Q) if s.Q else np.zeros((0, 4), int); T = np.concatenate(s.T) if s.T else np.zeros((0, 3), int); me = bpy.data.meshes.new(nom); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); li = np.r_[Q.ravel(), T.ravel()].astype(np.int32); me.loops.add(len(li)); me.loops.foreach_set("vertex_index", li); me.polygons.add(len(Q) + len(T)); me.polygons.foreach_set("loop_start", np.r_[np.arange(len(Q)) * 4, len(Q) * 4 + np.arange(len(T)) * 3].astype(np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.concatenate(s.sq + s.st))
        for k, v in (("ar", A), ("al", al)): me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", v.astype(np.float32))
        me.materials.append(mat); o = link(bpy.data.objects.new(nom, me)); o.parent = parent; return o


# ------------------------------------------------------------------ matières
def peinture(nom, couleur, usure=.5, rug=.42, sale=.5, metal=(.17, .16, .15)):
    """acier peint : la peinture saute sur les arêtes, rouille autour des éclats, coulures vers le bas, brillance inégale"""
    def f():
        m = material(nom, couleur, rug); q = N_(m); ob = q.n("ShaderNodeTexCoord").outputs["Object"]; ar = q.att("ar").outputs["Fac"]; al = q.att("al").outputs["Fac"]; g, t, p = q.bruit(ob, 1.7, 4., .6), q.bruit(ob, 19, 5., .62), q.bruit(ob, 120, 3., .6)
        k = q.f("ADD", q.f("MULTIPLY_ADD", t, .66, q.f("MULTIPLY", p, .34)), q.f("MULTIPLY_ADD", ar, .20, q.f("MULTIPLY_ADD", g, .30, -.15))); s0 = .735 - .11 * usure; ecl = q.rampe(k, s0, s0 + .018); aur = q.rampe(k, s0 - .075, s0 + .01)
        cou = q.bruit(q.ech(ob, (7., 7., .45)), 1., 4., .6); c = q.mel(1., couleur, q.n("ShaderNodeCombineColor", _0=(v := q.f("ADD", q.f("MULTIPLY_ADD", g, .42, .74), q.f("MULTIPLY", al, .10))), _1=v, _2=v).outputs[0], "MULTIPLY"); c = q.mel(q.f("MULTIPLY", q.rampe(cou, .52, .74), sale), c, tuple(x * .30 for x in couleur))
        c = q.mel(q.f("MULTIPLY", aur, .55), c, (.115, .045, .018)); roui = q.mel(q.rampe(q.bruit(ob, 55, 3.), .40, .62), (.058, .022, .010), metal); c = q.mel(ecl, c, roui); q.met(q.p.inputs["Base Color"], c)
        r = q.f("ADD", q.f("MULTIPLY_ADD", t, .26, rug - .13), q.f("MULTIPLY", ecl, .22)); q.met(q.p.inputs["Roughness"], r); h = q.f("ADD", q.f("MULTIPLY", ecl, -.0007), q.f("ADD", q.f("MULTIPLY", p, .00025), q.f("MULTIPLY", g, .004))); b = q.n("ShaderNodeBump", Height=h, Strength=.8, Distance=1.); q.L(b.outputs[0], q.p.inputs["Normal"]); return m
    return memo(nom, f)


def cable(nom="cable_acier", couleur=(.10, .095, .09)):
    """câble torsadé et graissé"""
    def f():
        m = material(nom, couleur, .38, .85); q = N_(m); ob = q.n("ShaderNodeTexCoord").outputs["Object"]; se = q.n("ShaderNodeSeparateXYZ", Vector=ob); on = q.f("SINE", q.f("ADD", q.f("MULTIPLY", se.outputs[2], 210.), q.f("MULTIPLY", q.f("ARCTAN2", se.outputs[1], se.outputs[0]), 6.))); g = q.bruit(ob, 6, 3.); q.met(q.p.inputs["Base Color"], q.mel(g, tuple(x * .4 for x in couleur), tuple(x * 1.7 for x in couleur))); b = q.n("ShaderNodeBump", Height=on, Strength=.5, Distance=.002); q.L(b.outputs[0], q.p.inputs["Normal"]); return m
    return memo(nom, f)


def galva(nom="galva", couleur=(.34, .345, .35), rug=.42):
    def f():
        m = material(nom, couleur, rug, .9); q = N_(m); ob = q.n("ShaderNodeTexCoord").outputs["Object"]; g = q.bruit(ob, 14, 4., .6); q.met(q.p.inputs["Base Color"], q.mel(g, tuple(x * .55 for x in couleur), tuple(min(1, x * 1.35) for x in couleur))); q.met(q.p.inputs["Roughness"], q.f("MULTIPLY_ADD", g, .35, rug - .18)); return m
    return memo(nom, f)


def fonte(nom="fonte", couleur=(.030, .030, .032)):
    """fonte peinte et rouillée des bollards et des galets"""
    return peinture(nom, couleur, .9, .5, .3)
