"""voisins_v4.py : les deux voisins à la fenêtre, version 4 (demande du client, 30 décembre : « le voisin en chapeau la nuit, ça fait un peu étrange »).
Le voisin n'a plus de chapeau : un homme jeune, tête nue, en tee-shirt (pas la chemise de Charles : dans f02_nuit on les voit ensemble). On devine leurs vêtements (la vraie étoffe, très assombrie) au lieu de deux ombres noires ; la peau reste dans l'ombre, avec le liseré bleu de la nuit.
deux_voisins(VI1, VI2) → (V1, V2, CHA) ; CHA : un repère vide, à la place du chapeau (les gestes écrits pour lui ne font plus rien)."""
import math, os
from b3d import *
import bl_gens as G_, f02_decor as D_
from bf_objets import mixc, wire
QUI = os.environ.get("VOISIN", "jeune")
KP = float(os.environ.get("KP", ".12"))                  # la peau : 0, à contre-jour comme avant ; sinon la vraie, assombrie d'autant
VISAGE = os.environ.get("VISAGE", "peau")                # ce que montre la calotte du foulard devant le visage : peau (comme le reste du visage), noir, ou foulard (comme avant)
PEAU = ("cheveux", "yeux", "tresse", "toque", "chignon") + (() if KP else ("corps", "mains"))


def sombre(m, k):
    """copie de la matière m, couleur multipliée par k"""
    n = "sombre_%.3f_%s" % (k[0], m.name)
    if n in bpy.data.materials: return bpy.data.materials[n]
    c = m.copy(); c.name = n; p = principled(c); q = p.inputs["Base Color"]
    if q.links: wire(c, mixc(c, 1., q.links[0].from_socket, tuple(k), "MULTIPLY"), "Base Color")
    else: q.default_value = [a * b for a, b in zip(q.default_value[:3], k)] + [1.]
    p.inputs["Specular IOR Level"].default_value = .06
    if "Sheen Weight" in p.inputs: p.inputs["Sheen Weight"].default_value = min(p.inputs["Sheen Weight"].default_value, .05)
    return c


def calotte(me, m):
    """sous les bandes du foulard, une calotte lisse descend devant le front et les yeux jusqu'au nez (première pièce du maillage). Quand la voisine se tourne vers nous, elle prenait la couleur claire du foulard : un visage en deux tons, comme un masque. Ce qui dépasse sous les bandes prend la matière de la peau"""
    import numpy as np
    n = len(me.polygons); v0 = np.empty(n, np.int32); me.polygons.foreach_get("loop_start", v0); L = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", L); c = np.empty(n * 3, np.float32); me.polygons.foreach_get("center", c); z = c.reshape(-1, 3)[:, 2]; v = L[v0]
    assert len(me.vertices) == 33496, "le maillage du foulard a changé : revoir quelle partie est la calotte"
    g = (v < 9600) & (z < 1.565); me.materials.append(m); i = np.empty(n, np.int32); me.polygons.foreach_get("material_index", i); i[g] = len(me.materials) - 1; me.polygons.foreach_set("material_index", i); me.update(); print("INFO calotte", int(g.sum()), "faces sur", n, m.name, flush=True)


def vetements(nom, collection_, k):
    """rend aux vêtements leur étoffe, assombrie"""
    S = {o.name.split(".")[0]: o for o in G_._personnage(nom, False, True).objects}; V = []
    for q in bpy.data.collections[collection_].objects:
        n = q.name.split(".")[0]; o = S.get(n)
        if o is None or n.startswith(PEAU) or not hasattr(o.data, "materials") or not len(o.data.materials): continue
        kk = (KP, KP, KP * 1.05) if n in ("corps", "mains") else k; q.data = o.data.copy(); M = [sombre(m, kk) if m else None for m in o.data.materials]
        for i, m in enumerate(M): q.data.materials[i] = m
        if n == "foulard" and "corps" in S and VISAGE != "foulard": calotte(q.data, sombre(S["corps"].data.materials[0], (KP, KP, KP * 1.05)) if VISAGE == "peau" else bpy.data.materials["contrejour"])
        V.append(n)
    print("INFO vêtements", nom, V, flush=True)


def deux_voisins(VI1, VI2, k1=None, k2=None):
    k1 = k1 or tuple(float(os.environ.get("K1", ".08")) * x for x in (1., 1., 1.05)); k2 = k2 or tuple(float(os.environ.get("K2", ".06")) * x for x in (1., 1.02, 1.10))
    V1 = D_.voisin("maman", VI1, -math.pi / 2 + .22); V2 = D_.voisin(QUI, VI2, -math.pi / 2 + .10); bpy.data.collections["noir_" + QUI].name = "noir_ancien"
    for o in list(bpy.data.collections["noir_ancien"].objects):                      # ni toque, ni sac à dos
        if o.name.startswith(("toque", "sac")): bpy.data.collections["noir_ancien"].objects.unlink(o)
    vetements("maman", "noir_maman", k1); vetements(QUI, "noir_ancien", k2); CHA = bpy.data.objects.new("sans_chapeau", None); CHA.rotation_mode = "XYZ"; link(CHA); return V1, V2, CHA
