"""n6_gravures.py : compose une fois pour toutes ce qui est gravé sur les neuf plaques (lettres et vrais logos), en mètres, origine au centre de la plaque.
Lancement : blender -b --factory-startup --python plans/n6_gravures.py → lib/n6/gravures.json ; lit lib/n6/logos.json (n6_logos.py)."""
import sys, os, json, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
import bpy, numpy as np, n6_commun as C6
FP = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..") + "/public/Police Feg/Police Feg/HyundaiSansHeadOffice-%s.ttf"); L6 = os.path.join(H_, "..", "lib", "n6"); bpy.ops.wm.read_factory_settings(use_empty=True)
def area2(p): return .5*np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1])
def contours(ch, font, step):
    cu = bpy.data.curves.new("g", "FONT"); cu.body, cu.font, cu.size = ch, font, 1.; o = bpy.data.objects.new("g", cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); c2 = o.evaluated_get(dg).to_curve(dg); out = []
    for sp in c2.splines:
        B = sp.bezier_points; pts = []
        for i in range(len(B)):
            a, b = B[i], B[(i+1) % len(B)]; p0, p1, p2, p3 = (np.array(v[:2]) for v in (a.co, a.handle_right, b.handle_left, b.co)); L = np.linalg.norm(p3-p0); u = (p3-p0)/max(L, 1e-9); cr = lambda q: abs(u[0]*q[1]-u[1]*q[0]); dev = max(cr(p1-p0), cr(p2-p0)) if L > 1e-6 else 0
            n = 1 if dev < 1e-5 else max(4, int(math.ceil(L*1.1/step)))
            for t in np.arange(n)/n: pts.append((1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3)
        pts = np.array(pts); out.append(pts[np.linalg.norm(pts-np.roll(pts, 1, 0), axis=1) > 1e-6])
    bpy.data.objects.remove(o); return out
def dedans(q, P):
    c = False
    for (x0, y0), (x1, y1) in zip(P, np.roll(P, -1, 0)):
        if (y0 > q[1]) != (y1 > q[1]) and q[0] < (x1-x0)*(q[1]-y0)/(y1-y0)+x0: c = not c
    return c
def formes(polys):
    """regroupe des contours en pièces : un contour extérieur (sens direct) et ses trous (sens inverse)."""
    polys = sorted(polys, key=lambda p: -abs(area2(p))); ext = []
    for p in polys:
        mere = next((e for e in ext if dedans(p.mean(0) if dedans(p.mean(0), p) else p[0], e[0]) and all(dedans(q, e[0]) for q in p[::max(1, len(p)//8)])), None)
        if mere is None: ext.append([p if area2(p) > 0 else p[::-1], []])
        else: mere[1].append(p if area2(p) < 0 else p[::-1])
    return ext
def ligne(txt, font, cap, air, mot=.52, prof=.22):
    """capitales espacées à l'œil : même surface d'air entre deux lettres voisines. → pièces centrées en (0, 0), largeur."""
    k = cap/CAPH[font.name]; h = (np.arange(60)+.5)/60*cap; X, G, x = [], [], 0.; prec = dernier = None
    for ch in txt:
        if ch == " ": prec = "mot"; continue
        g = [p*k for p in contours(ch, font, .028)]; lo, hi = np.full(60, 9.), np.full(60, -9.); A = np.concatenate(g); a0, a1 = A[:, 0].min(), A[:, 0].max()
        for P in g:
            for (x0, z0), (x1, z1) in zip(P, np.roll(P, -1, 0)):
                q = (z0 > h) != (z1 > h); xx = np.where(q, x0+(x1-x0)*(h-z0)/((z1-z0) or 1e-12), np.nan); lo = np.fmin(lo, xx); hi = np.fmax(hi, xx)
        if G:
            f0, f1 = side; ga = np.minimum(f1-f0, prof*cap); gb = np.minimum(lo-a0, prof*cap); v = np.minimum(ga+gb, prof*cap*1.35); gap = max(air*cap-v.mean(), (.17 if "'" in (ch, dernier) else .07)*cap)
            if prec == "mot": gap = max(gap, 0)+mot*cap
            x += gap
        dernier = ch; prec = None; X.append(x-a0); G.append(g); x += a1-a0; side = (np.maximum(hi, -8.), a1)
        side = (np.where(hi < -8, a0, hi), a1)
    W = x; out = []
    for g, dx in zip(G, X): out += [[o+np.array([dx-W/2, -cap/2]), [q+np.array([dx-W/2, -cap/2]) for q in t]] for o, t in formes(g)]
    return out, W
LG = json.load(open(L6+"/logos.json"))
def logo(nom, haut, cx, cz):
    d = LG[nom]; x0, y0, x1, y1 = d["boite"]; k = haut/(y1-y0); to = lambda p: np.stack([(np.array(p)[:, 0]-(x0+x1)/2)*k+cx, ((y0+y1)/2-np.array(p)[:, 1])*k+cz], 1); out = []
    for p in d["pieces"]:
        o = to(p["outer"]); out.append([o if area2(o) > 0 else o[::-1], [(q if area2(q) < 0 else q[::-1]) for q in map(to, p["holes"])]])
    return out, (x1-x0)*k
MED = bpy.data.fonts.load(FP % "Medium"); CAPH = {MED.name: 1.}; CAPH[MED.name] = (lambda p: p[:, 1].max()-p[:, 1].min())(np.concatenate(contours("H", MED, .05)))
CAP, AIR = .0218, .36; OUT = []                                      # capitales de 21,8 mm
MARGE, COL, LOGO_H, ENTETE_H = -.2660, -.1700, .0338, .1020           # bord gauche des logos, bord gauche de tous les noms, hauteur des petits logos et du grand (m)
for k, (nom, _) in enumerate(C6.PLAQUES):
    if k == 8:                                                        # l'entête : logo complet, centré ; ses trois demi-soleils (à fond plat dans le vrai logo) seront du métal doré incrusté
        P, w = logo(C6.LOGO[nom], ENTETE_H, 0., 0.); print("%-20s logo %.1f x %.1f cm" % (nom, 100*w, 100*ENTETE_H)); soleil = lambda o: o[:, 1].max() < -ENTETE_H/2+.20*ENTETE_H
        OUT.append(dict(nom=nom, pieces=[dict(outer=o.round(7).tolist(), trous=[q.round(7).tolist() for q in t], genre="soleil" if soleil(o) else "logo") for o, t in P])); print(sum(soleil(o) for o, t in P), "demi-soleils"); continue
    P, w = ligne(nom, MED, CAP, AIR); D = [dict(outer=(o+[COL+w/2, 0]).round(7).tolist(), trous=[(q+[COL+w/2, 0]).round(7).tolist() for q in t], genre="lettre") for o, t in P]; info = ""
    if nom in C6.LOGO: _, lw = logo(C6.LOGO[nom], LOGO_H, 0., 0.); Q, lw = logo(C6.LOGO[nom], LOGO_H, MARGE+lw/2, 0.); D += [dict(outer=o.round(7).tolist(), trous=[q.round(7).tolist() for q in t], genre="logo") for o, t in Q]; info = ", logo %.1f cm" % (100*lw)
    print("%-20s %.1f cm, finit à x = %.3f%s, %d pièces" % (nom, 100*w, COL+w, info, len(D))); OUT.append(dict(nom=nom, pieces=D))
json.dump(OUT, open(L6+"/gravures.json", "w"))
