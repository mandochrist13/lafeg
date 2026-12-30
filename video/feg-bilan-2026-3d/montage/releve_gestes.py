"""releve_gestes.py : lit dans les fichiers des plans (constantes numériques, sans rien exécuter) l'image de chaque geste → montage/gestes.json (secondes dans le plan : (image − 1) / 24). À relancer dès qu'un plan change."""
import ast, json, os
P = "/tmp/claude-0/s/484716051818/scratchpad/b3d/plans/"; H = "/tmp/claude-0/s/484716051818/scratchpad/feg26/montage/"


def cst(nom):
    d = {}
    if not os.path.exists(P + nom + ".py"): return d
    for n in ast.walk(ast.parse(open(P + nom + ".py", encoding="utf8").read())):
        if isinstance(n, ast.Assign) and len(n.targets) == 1:
            t = n.targets[0]
            try: v = ast.literal_eval(n.value)
            except Exception: continue
            if isinstance(t, ast.Name): d.setdefault(t.id, v)
            elif isinstance(t, ast.Tuple) and isinstance(v, tuple) and len(v) == len(t.elts):
                for a, b in zip(t.elts, v):
                    if isinstance(a, ast.Name): d.setdefault(a.id, b)
    return d


s = lambda i: round((i - 1) / 24, 3); G = {}; MANQUE = []
def met(cle, plan, f):
    c = cst(plan)
    try: G[cle] = f(c)
    except KeyError as e: MANQUE.append("%s (%s : %s)" % (cle, plan, e))
G.update(f01_creve=1.27, f01_rai=3.20, f02b_sortie=3.917, f13_lumiere=5.167)      # le bois éclate ; la mèche sort ; la lumière entre par le dernier trou (relevés image par image, relecture du son)
met("f02_phares", "f02_nuit", lambda c: s((c["H0"] + c["H1"]) / 2)); met("f02b_contact", "f02b_perce", lambda c: s(c["TC"])); met("f02b_copeau", "f02b_perce", lambda c: s(c["TS"])); met("f02b_bas", "f02b_perce", lambda c: s(c["TT"]))
met("f03_voyants", "f03_salle", lambda c: [s(i) for i in c["VOY"]]); met("f03_copeau", "f03_salle", lambda c: s(c["TC1"]))
G["f04_choc"] = s(79); met("f04c_trait", "f04c_temps", lambda c: s(c["TB0"])); met("f04c_trait_fin", "f04c_temps", lambda c: s(c["TB1"])); met("f04c_ecrit", "f04c_temps", lambda c: s(c["TC0"])); met("f04c_marge", "f04c_temps", lambda c: s(c["TM0"])); met("f04c_feuilles", "f04c_temps", lambda c: [s(c["GL1"][0]), s(c["GL2"][0])])
G.update(f04_coups=[s(22), s(44), s(66)], f04c_tombe=[s(220), s(223), s(225)], f05_pose=.10, f06_pose=s(17), f06_bac=[s(23.5), s(32)], f06b_touche=s(19), f06b_pose=s(39));      # relevés par les relecteurs dans les essais de mouvement du 29 décembre
met("f08_clac", "f08_temps", lambda c: s(c["TC"]))
met("f12a_voyants", "f12a3", lambda c: s(c["TV"])); met("f12b_rapport", "f12b3", lambda c: s(c["TR"])); met("f12b_nuits", "f12b3", lambda c: [s(c["J0"] + (c["J1"] - c["J0"]) * k / c["NJ"]) for k in range(c["NJ"] + 1)])      # les trois nuits : 22 juin | 23 | 24 | 25
met("f12b_jours", "f12b3", lambda c: [s(c["J0"] + (c["J1"] - c["J0"]) * (k + .5) / c["NJ"]) for k in range(c["NJ"])] + [s(c["J1"] + .34 * (c["TP"] - c["J1"]))])      # midi du 23, midi du 24, la lumière du 25
met("f14_clic", "f14_commun", lambda c: s(c["TC"])); met("f17_arrivee", "f17_table", lambda c: s(c["TC1"])); met("f19_voyant", "f19_place", lambda c: s(c["TV"])); met("f19_assis", "f19_place", lambda c: s(c["TA"]))
met("f11_rabot", "f11_salles", lambda c: s(c["BELLE"])); G.update(f11_bouton=s(56), f11_passe=s(36), f10_arrive=s(58), f09_touches=[1.25, 3.54])
A = H + "gestes_main.json"                                                  # instants relevés à l'œil dans les images : ils passent devant
if os.path.exists(A): G.update(json.load(open(A)))
json.dump(G, open(H + "gestes.json", "w"), ensure_ascii=False, indent=1); print(json.dumps(G, ensure_ascii=False)); print("manquent :", MANQUE or "rien")
