"""fiches.py [--ecrire] : écrit SPEC.md, README.md et CREDITS.md du film dans le dépôt. Les durées et la voix viennent de montage/edl.py, les textes à l'image de montage/etiquettes.py,
les images calculées et les temps des journaux de rendu, les éléments 3D des scènes elles-mêmes, les sons de montage/pistes/evenements.json et des fiches de son/sons/."""
import os, re, sys, glob, json
S = "/tmp/claude-0/s/484716051818/scratchpad"; F, B = S + "/feg26", S + "/b3d"; D = "/home/user/lafeg/video/feg-bilan-2026-3d"
sys.path.insert(0, F + "/montage"); from edl import PLANS, VOIX, VOISINE, debuts; from etiquettes import ETI, MORCEAUX
DEB, DUR = debuts(); fr = lambda x, n=2: ("%.*f" % (n, x)).replace(".", ",")
VU = dict(
    f01_meche="L'envers d'une planche, dans le noir. Une mèche la crève ; un rai de lumière passe par le trou", f02_nuit="L'atelier, la nuit, sous une ampoule nue. Le menuisier est penché sur sa perceuse ; à la fenêtre, deux voisins regardent. Les phares d'une voiture montrent les commandes finies",
    f02b_perce="Tout près : la mèche entre dans la planche, un grand copeau blond s'envole", f03_salle="Le jour, une longue table face à la mer. Les voyants des micros s'allument un à un ; le copeau se pose devant le carton « FEG »",
    f04_charniere="L'établi : une charnière de laiton se referme", f04b_mer="La même charnière, à la même place dans l'image, sur la table de réunion ; au large, un porte-conteneurs", f04c_texte="Un texte imprimé, volontairement illisible. Un crayon rouge barre une ligne et en ajoute une ; on découvre les gens autour",
    f05_prise="L'établi : la fiche électrique de la perceuse", f05b_table="La même fiche sur la table de réunion", f06_cale="L'établi : une cale trop courte sous une caisse à outils", f06b_table="La même cale sur la table ; une seconde vient la compléter",
    f07_points="La planche, au ras du bois : cinq trous percés, chacun sous sa note au crayon ; d'autres petites dates autour", f08_mur="Le mur d'outils ; un téléphone vient se caler dans le contour vide", f09_guide="Le téléphone sur l'établi : les pages du Guide numérique", f10_cv="La tablette contre l'étau : l'aperçu des CV déposés, sans aucun nom ; derrière, un second menuisier arrive",
    f11_salles="Une salle de réunion et son bouton « Réserver cet espace » ; puis le rabot reprend, un long copeau s'enroule", f12_juin="Deux micros s'allument ensemble ; le rapport du Haut Conseil, sous sa couverture (refaite d'après l'image fournie), glisse sur la table, trois jours passent en une seconde ; les huit micros du forum battent quarante fois", f12g_declaration="La table du forum : le rapport général du Gabon Economic Forum, sous sa vraie couverture ; la Déclaration de Libreville sort de dessous et s'arrête au soleil", f12d_route="L'établi, la nuit : un petit camion de bois, chargé de planches, roule sur une route dessinée au crayon, « Feuille de route » ; il quitte la feuille, et la route continue pour de vrai dans la sciure, jusqu'au panneau « Libreville »",
    f12e_bateau="Un petit cargo de bois traverse une mer de copeaux ; sur le pont, la charnière de laiton du début. Il accoste", f12f_feuille="Trois formulaires, chacun avec son petit contrôleur de bois ; ils se rejoignent, et les trois feuilles n'en font plus qu'une",
    f13_dernier="Le dernier trou de l'année, à côté de sa date",
    f14_lampe="Le menuisier tire la chaînette : l'ampoule meurt, il ne reste que le bleu de la nuit", f15_gabon="Un point de lumière sur un mur noir, puis tous : c'est le Gabon. La planche tourne : c'est le dossier d'une chaise", f17_table="Vue d'en haut : la grande table, et autour, des sièges tous différents. La chaise percée prend la place vide",
    f18_charles="Le formulaire de l'Espace Membres : « Ex: Charles », en gris ; derrière, les dates écrites sur la chaise", f19_place="Le matin. On avance jusqu'à une place libre ; le micro s'allume", f20_president="Le jour se lève sur la photo officielle du président ; ses deux phrases s'écrivent sur le mur ; puis le logo et l'invitation, seuls avec la musique. Le film finit là",
    f21_voeux="La nuit de la Saint-Sylvestre, dans l'atelier : la guirlande, le sapin de menuisier, les deux jouets et leur ruban ; à la fenêtre, les deux voisins et un feu d'artifice lointain. Une nouvelle planche est posée sur la chaise ; la lampe s'allume, et 2027 s'écrit en points de lumière sur le mur")
OBJ = dict(f12_juin="Haut Conseil pour l'Investissement, rapport général des travaux des huit groupes thématiques, période du 4 au 11 juin 2026 (la couverture du rapport)", f12g_declaration="Rapport général 2026, Gabon Economic Forum ; Déclaration de Libreville du secteur privé (les documents eux-mêmes)", f07_points="29 septembre, Fiche unique, ANPI ; CAF INVEST ; 18 août, NL-CONSULTING ; Forum de l'ANPI ; Kimba Connect (au crayon, sur la planche)", f13_dernier="24 décembre, accord Gouvernement - FEG (au crayon)", f09_guide="Guide numérique (craie) ; pages réelles du guide", f10_cv="CVthèque (craie) ; page réelle", f11_salles="Salles (craie) ; page réelle",
    f03_salle="FEG (carton de table)", f18_charles="Page réelle de l'Espace Membres ; les dates de l'année", f20_president="Alain-Claude Kouakoua, président de la FEG ; les deux citations, avec « Gabon Economic Forum, 27 juin 2026 » et « Aux entrepreneurs, 4 décembre 2026 » ; Rejoignez la FEG en 2027 ; +241 11 77 55 95 ; www.lafeg.ga",
    f12d_route="Feuille de route, corridor logistique (au crayon, sur le papier) ; Mouila ; Libreville (panneaux de bois)", f21_voeux="De notre table à la vôtre ; Joyeuses fêtes et bonne année ; À nos membres, à nos partenaires : merci ; Rendez-vous en 2027 ; Fédération des Entreprises du Gabon ; +241 11 77 55 95 ; www.lafeg.ga")
def colle(L):      # une ligne qui commence par une minuscule continue la précédente
    o = L[0]
    for x in L[1:]: o += (" " if x[0].islower() else " · ") + x
    return o
def etiquette(e):
    """un repère posé sur l'image, écrit sur une ligne : la date, puis ce que c'est (et ce qui la remplace, « puis »)"""
    G = []; d = e["date"]; d = (d[0][0] + " → " + d[-1][0]) if isinstance(d, list) else d
    for x, r, a, b in e["lignes"]:
        if G and r > 1: G[-1].append(x)
        else: G.append([x])
    return colle(([d] if d else []) + [colle(G[0])] if len(G) == 1 else [d, " ; puis ".join(colle(g) for g in G)])
def texte(p): o = [etiquette(e) for e in ETI if MORCEAUX.get(e["de"][0], (e["de"][0],))[0] == p]; return " ; ".join(o + ([OBJ[p]] if p in OBJ else []))
def voix(p):
    L = [(r, x) for q, r, a, b, x in VOIX if q == p] + [(r, "(une voisine) " + x.strip("« »")) for q, r, _, _, x in VOISINE if q == p]; return " ".join(x for _, x in sorted(L)).replace("|", "/")
N = {p: "%02d" % (i + 1) for i, (p, _) in enumerate(PLANS)}
SPEC = ("""# « Apportez votre chaise » : le découpage

Film de fin d'année de la Fédération des Entreprises du Gabon, en 3D réaliste. %s s, %d images à 24 images/s, image 2,39:1
(1920 × 804 dans 1920 × 1080), %d plans.

## L'idée

À Libreville, un menuisier perce la même planche tous les soirs de l'année, un point après l'autre. Pendant ce temps, la FEG va d'une
table à l'autre : les douanes, l'électricité, le crédit, les papiers. Ses voisins se demandent ce qu'il fabrique ; lui se demande ce
qu'elle fabrique.

Le dernier soir, il éteint sa lampe. La lumière passe par les trous et se pose sur le mur : un point, puis tous les points. C'est le Gabon.
La planche était le dossier d'une chaise. Lui a fabriqué une chaise ; la FEG, une table. Chacun y vient avec sa chaise.

Il s'appelle Charles : un artisan, une petite entreprise. Le personnage est inventé, et il le dit lui-même : « Je suis l'exemple, dans le formulaire
de la FEG. Les rendez-vous, eux, sont vrais. » D'où l'invitation : suivez l'exemple.

La version 2 a ajouté quatre plans. Dans les plans de la version 1, quatre détails seulement ont changé : la phrase où Charles se présente, la page du
président (le merci et les vœux ont leur propre plan, la nuit), la date des travaux du Haut Conseil (4 au 11 juin), et
« Vœux 2027 » sur la première image. Après le forum de juin, la feuille de route **prend la route** : le menuisier rejoue sur son
établi, avec des jouets de bois, ce que le Conseil des ministres a adopté, puis la Déclaration unique des salaires, lancée par le Gouvernement avec la FEG. Et le film revient dans l'atelier, la nuit de
la Saint-Sylvestre : la lampe se rallume, une nouvelle planche écrit 2027 sur le mur, et la FEG présente ses vœux.

La version 3 répond à trois remarques de la FEG. Le passage du Haut Conseil est redit d'une seule traite, plus posément, sur un plan plus long de
quatre secondes. Les mots de la FEG, « bâtir ensemble une économie forte », ne sont plus annoncés ni écrits : à la voisine qui demande encore ce qu'il
fabrique, Charles répond « Une chaise de plus », puis pour quoi. Et les dates, qui étaient dans la bande noire du haut, sont posées sur les images.

La version 4 répond aux remarques suivantes. Le rapport remis au Gouvernement porte sa couverture, refaite d'après l'image fournie. Un plan nouveau montre la **Déclaration de Libreville**,
issue du forum : elle glisse de dessous son rapport. La date du 24 décembre s'écrit en grand, comme les autres, avec l'accord-cadre dessous. Charles redit qu'il est l'exemple. Le numéro de téléphone est
corrigé. À la fenêtre, le voisin n'a plus de chapeau. Et la fin est inversée : les vœux d'abord, la nuit ; puis le jour se lève sur le président, et le film finit sur lui.

## Les règles

1. **On cache la fin.** Ni dossier de chaise, ni carte du Gabon avant le plan %s : on ne montre que du bois et des trous. Seuls les papiers
   de juin portent un logo : ce sont les vrais documents.
2. **La voix dit le sujet avec des mots simples, l'écran écrit le nom exact, ou son sigle, et la date.** Aucun sigle dans la voix, sauf « FEG ».
3. **Le même objet, à la même place.** Ce qui est sur l'établi la nuit se retrouve sur la table le jour, sans bouger dans l'image : c'est
   la preuve de « elle parlait de moi ».
4. **Deux lumières.** Orange et basse dans l'atelier, blanche et large dans la salle. Elles ne se rejoignent qu'à la fin.
5. **Des gens, jamais des visages.** De dos, de loin, flous ou vus d'en haut ; tous sont des personnages de synthèse. Les seuls vrais
   visages sont celui du président, sur sa photo officielle, sans retouche, à peine recadrée en bas, et, un court instant, celui de la femme en
   photo sur l'accueil de `platform.lafeg.ga`, dans le téléphone (plan 13) ; s'y ajoutent les ouvriers dessinés sur la couverture du rapport du
   forum (plan 18).
6. **Une réunion n'est pas une victoire.** Le film dit « a parlé de », « a écouté », « a remis », jamais « a obtenu ». Un projet de loi reste écrit
   « projet de loi », et ce qui n'est pas décidé reste au crayon, sur le papier.
7. **Aucun reproche** : pas de panne de courant (il éteint lui-même), pas de taux de crédit, pas de file d'attente au port.
8. **De vrais écrans.** Les pages montrées sont celles de `platform.lafeg.ga` et de l'Espace Membres, prises le 28 décembre 2026, cadrées pour ne
   montrer ni nom de banque ni nom de vraie personne ; on y lit seulement les exemples du formulaire, « KOUMBA » et « Charles » (plan @@F18@@).
9. **Les dates sont dans l'image.** En grand, à côté de ce que l'on regarde, au moment où la voix en parle : un point d'or s'allume, la date
   sort de sa lumière, et dessous, en une ou deux lignes courtes, ce que c'est. Une seule façon de faire du début à la fin ; rien dans les
   bandes noires.

## Ce que chaque chose représente

| Dans le film | Dans la vraie vie |
|---|---|
| Un trou dans la planche | Un rendez-vous de l'année |
| La charnière | Ce qu'on importe : le Comité National de Facilitation des Échanges, le Guichet unique |
| La fiche électrique | Le courant : la réforme de la SEEG |
| La cale trop courte, puis complétée | Le crédit : la BEAC, la Banque mondiale |
| Le téléphone sur le mur d'outils | Le guide, la CVthèque et les salles à réserver : des outils comme les autres |
| Le dernier trou | L'accord-cadre du 24 décembre avec le Gouvernement |
| Un point seul, puis la carte | Une réunion isolée ne se voit pas ; l'année entière, si |
| La table | La FEG |
| Une chaise | Une entreprise |
| La place libre, micro allumé | La vôtre, en 2027 |
| La route dessinée, puis tracée dans la sciure | La feuille de route du Haut Conseil, approuvée en Conseil des ministres, qui sort du papier |
| Le petit camion chargé de planches | Le transport terrestre : la Compagnie Nationale de Transport |
| Le petit cargo, la charnière à bord | Le transport maritime : la compagnie de navigation CNNII |
| Les trois petits contrôleurs qui se rejoignent | Les brigades mixtes de contrôle |
| Trois feuilles qui n'en font plus qu'une | La Déclaration unique des salaires |
| La nouvelle planche, qui écrit 2027 | Le rendez-vous de l'année prochaine |

## Les plans

| Plan | Début | Durée | La voix dit | Ce qu'on voit | Texte à l'image |
|---|---|---|---|---|---|
""" % (fr(DUR), round(DUR * 24), len(PLANS), N["f15_gabon"]) + "\n".join("| **%s** `%s` | %s s | %s s | %s | %s | %s |" % (N[p], p, fr(DEB[p][0]), fr(d), voix(p), VU[p], texte(p)) for p, d in PLANS) + """

## Le son

- **Voix** : une seule voix de synthèse, celle du menuisier, et deux phrases de voisine, derrière le mur puis à la fenêtre. Les phrases du président sont
  **citées** par le menuisier et écrites sur le mur ; la voix du président n'est jamais imitée.
- **Musique** : elle naît avec le premier rai de lumière. Elle s'arrête net au clic de la lampe, au moment où elle allait s'ouvrir. Il ne reste que la nuit.
  Elle revient avec le grand accord quand la carte est complète, puis quand 2027 s'allume, et finit sur le président.
- **Balafon** : une note pour chaque trou de la planche ; les mêmes notes tombent en pluie quand les points s'allument. Le forum de juin
  a ses quarante notes, une par recommandation. Pour les vœux, deux mains se répondent sur le même balafon, comme
  dans un orchestre de xylophones, et de petites cloches sonnent quand 2027 s'allume.
- **La nuit du réveillon** : la fête d'un quartier et des feux d'artifice, au loin. Les feux viennent de deux
  vraies nuits du nouvel an, en Afrique du Sud (2017) et au Portugal (2019). La rumeur de la fête mêle la prise d'Afrique du Sud et une prise de sonothèque.
""").replace("@@F18@@", N["f18_charles"])
# ------------------------------------------------------------------ README
J = {p: [p] for p, _ in PLANS}; J["f12_juin"] = ["f12a", "f12b", "f12c", "f12a3", "f12b4", "f12c3"]
def compte(p):
    """images calculées (en entier, ou dans la seule zone qui bouge) : les copies légères quand elles existent encore, sinon les journaux ; temps : tous les journaux de rendu du plan"""
    n, s, D = 0, 0., dict(PLANS)[p]
    for q in J[p]:
        vus = set()
        for j in glob.glob("%s/out/%s_final*.log" % (B, q)) + glob.glob("%s/out/%s_bord*.log" % (B, q)):
            for l in open(j, errors="ignore"):
                m = re.match(r"(?:\w+ )?IMAGE (\S+) (\d+)(?:, couche \S+(?: \S+)*?)? : ([\d.]+) s", l)
                if m and m.group(1) == q: s += float(m.group(3)); vus.add(int(m.group(2)))
        c = {int(x[:4]) for x in os.listdir("%s/final/%s_c" % (B, q)) if x.endswith(".npz") and x[:4].isdigit()} if os.path.isdir("%s/final/%s_c" % (B, q)) else set()
        n += len(c or vus)
    return min(n, round(D * 24)), s
h = lambda s: "%d h %02d" % divmod(round(s / 60), 60) if s >= 3570 else "%d min" % max(1, round(s / 60))
L, tn, ts = [], 0, 0.
for p, d in PLANS: n, s = compte(p); tn += n; ts += s; L.append("| **%s** `%s` | %s s | %s s | %d | %d | %s |" % (N[p], p, fr(DEB[p][0]), fr(d), round(d * 24), n, h(s)))
README = """# « Apportez votre chaise », le bilan 2026 de la FEG en 3D réaliste

Le film de fin d'année de la Fédération des Entreprises du Gabon : ce qu'elle a fait en 2026, les outils numériques qu'elle a créés, et une
invitation à la rejoindre en 2027. %s, 1920 × 1080, 24 images/s, %d plans calculés dans Blender 5.3 (moteur Cycles, sur processeur),
finis et étalonnés en Python, avec voix, musique, bruitages et sous-titres.

**Version 4, après les remarques du 30 décembre, l'après-midi.** La couverture du rapport du Haut Conseil, refaite d'après l'image fournie, un plan nouveau avec la Déclaration de Libreville, la date
du 24 décembre en grand, la phrase de Charles (« Je suis l'exemple »), le bon numéro de téléphone, un voisin sans chapeau, et la fin inversée : les vœux, puis le président.
La version 3 reste dans l'historique du dépôt (commit `23c2e09`).

**Version 3, après les remarques du 30 décembre au matin.** Le passage du Haut Conseil et du rapport est redit d'une seule traite, plus posément. La vision de
la FEG n'est plus annoncée ni écrite : ses mots sont dans la réponse du menuisier à sa voisine, la nuit des vœux. Les dates et les repères, qui étaient
dans la bande noire du haut, sont posés sur les images. La version 2 reste dans l'historique du dépôt (commit `9f9f796`).

**Version 2, les vœux 2027.** Au film de la version 1 s'ajoutent les mesures passées en Conseil des ministres (la route, la mer, les contrôles) et la
Déclaration unique des salaires, les vœux de fin d'année et le rendez-vous en 2027. Dans les plans de la version 1, quatre détails
seulement ont changé : la façon dont Charles se présente, la page du président, la date des travaux du Haut Conseil et « Vœux 2027 » sur la
première image. La version 1 reste dans l'historique du dépôt (commit `327f737`).

- [`REVIEW.md`](REVIEW.md) : **les points à valider par la FEG avant diffusion**, puis la revue et les mesures du fichier livré.
- [`SPEC.md`](SPEC.md) : l'idée, les règles, ce que chaque chose représente, le découpage plan par plan.
- [`CREDITS.md`](CREDITS.md) : les sources et les licences, avec **le texte à recopier en publication**.
- [`recit/faits.md`](recit/faits.md) : chaque fait dit ou écrit dans le film, avec sa source.

## Les vidéos (`renders/`)

| Fichier | Usage |
|---|---|
| `FEG-voeux-2027-apportez-votre-chaise.mp4` | Le film, version de référence |
| `FEG-voeux-2027-apportez-votre-chaise-sous-titres.mp4` | Le même, sous-titré dans la bande noire du bas : pour un écran sans le son |
| `FEG-voeux-2027-apportez-votre-chaise-whatsapp.mp4` | Copie sous-titrée légère (@@POIDS@@), pour l'envoi par téléphone |
| `FEG-voeux-2027-apportez-votre-chaise-couverture.jpg` | Image de couverture pour une publication ; sur WhatsApp, l'envoyer juste avant la vidéo |
| `FEG-voeux-2027-carte.jpg` | Carte de vœux fixe : le mur des vœux, quand tout est écrit |
| `FEG-voeux-2027-apportez-votre-chaise.srt` | Les sous-titres seuls, à joindre sur une plateforme qui les accepte |
| `FEG-voeux-2027-message-a-coller.txt` | Le message d'accompagnement et les crédits obligatoires, sans mise en forme : à copier dans WhatsApp ou sous la vidéo |

## Les plans

| Plan | Début | Durée | Images dans le film | Images calculées en 3D | Temps de calcul |
|---|---|---|---|---|---|
""" % ("%d min %02d" % divmod(round(DUR), 60), len(PLANS)) + "\n".join(L) + """

%d images dans le film, %d calculées en 3D (en entier, ou seulement là où quelque chose bouge), environ %s de calcul en tout, trois calculs à la
fois sur une machine à quatre cœurs, sans carte graphique. Les autres images sont reconstruites à partir de leurs voisines (`tools/milieu.py`).

## Fichiers

| Dossier | Rôle |
|---|---|
| `plans/` | Une scène par plan (`fNN_nom.py`) : décor, matières, lumière, caméra, animation ; `_fini.py` : la finition ; `.md` : le mode d'emploi du plan |
| `plans/ch_*.py` | Ce que les plans partagent : l'atelier, la salle, la planche et ses notes, la chaise, les outils, les personnages |
| `montage/edl.py` | **Le montage** : l'ordre et la durée des plans, la place de chaque phrase. Tout le reste en découle |
| `montage/` | `film.py` assemble les images, les textes et le son ; `mix.py` mélange la voix, la musique et les bruits ; `soustitres.py` écrit les sous-titres |
| `son/` | Les fiches des sons et les notes de fabrication |
| `tools/`, `*.sh` | Rendu, finition, images reconstruites, contrôles |

## Reconstruire ou corriger

La même installation que le portrait 3D (voir [`../feg-portrait-3d/README.md`](../feg-portrait-3d/README.md)) : Linux, Python 3.13, ffmpeg, 16 Go de
mémoire, environ 40 Go de disque. Les matières, les objets et les sons se retéléchargent depuis les pages citées dans `CREDITS.md` ; ils ne sont pas
fournis ici, et les scripts gardent des chemins de la machine de fabrication. Un plan se corrige sans refaire les autres. Une date ou un nom
posé sur l'image se change en quelques minutes (`montage/etiquettes.py`), sans recalcul 3D. Les textes de la page du président (nom, phrases du
président, invitation, téléphone, adresse) et ceux du plan des vœux sont écrits à la finition : `plans/f20_president_fini.py`, `plans/f20_commun.py` (`FIN`, instants `T`) et `plans/f21_voeux_commun.py` (`TEXTES`),
sans recalcul 3D non plus.
Après une nouvelle finition des plans @@RET@@, repasser les petites retouches sans 3D, dans l'ordre donné en tête de `scripts/retouches_fin.py`.
""" % (round(DUR * 24), tn, h(ts))
# ------------------------------------------------------------------ CREDITS
def elements():
    P = B + "/plans/"; vus, pile, qui = {}, [], {}
    for p, _ in PLANS:
        for q in J[p]:
            for e in ("", "_fini"): pile.append((q + e, N[p]))
    while pile:
        m, a = pile.pop(); f = P + m + ".py"
        if (m, a) in vus or not os.path.exists(f): continue
        vus[(m, a)] = 1; s = open(f).read(); qui.setdefault(m, set()).add(a)
        for x in re.findall(r"(?:from|import)\s+([a-z][\w]*(?:\s+as\s+\w+)?(?:\s*,\s*[a-z]\w*(?:\s+as\s+\w+)?)*)", s):
            for y in re.split(r"\s*,\s*", x): pile.append((y.split()[0], a))
    T = {}; src = {m: open(P + m + ".py").read() for m in qui}
    for d in sorted(glob.glob(B + "/lib/*/*/SOURCE.txt")):
        t, i = d.split("/")[-3:-1]
        for m, A in qui.items():
            if re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(i), src[m]): T.setdefault((t, i), set()).update(A)
    nom = {"hdri": "Ciel", "texture": "Matière", "model": "Objet", "ambientcg": "Matière"}; lien = lambda t, i: "https://ambientcg.com/a/" + i if t == "ambientcg" else "https://polyhaven.com/a/" + i; o = []
    for (t, i), A in sorted(T.items(), key=lambda e: (e[0][0], e[0][1])):
        s = open("%s/lib/%s/%s/SOURCE.txt" % (B, t, i)).read(); g = lambda k: (re.search(r"(?im)^\s*%s[^:]*:\s*(.+)$" % k, s) or [0, "?"])[1].strip(); A = sorted(A); o.append("| %s | %s | %s | %s | %s |" % ("tous" if len(A) == len(PLANS) else ", ".join(A), nom.get(t, t), "[%s](%s)" % (i.replace("_", " ").capitalize() if t != "ambientcg" else i, lien(t, i)), g("aut"), g("lic")))
    return o
FICHES = {}
for f in glob.glob(F + "/son/sons/sons*.json"):
    try: FICHES.update(json.load(open(f)))
    except Exception: pass
LOC = open(B + "/audio/LICENCES.md").read(); S3 = json.load(open(B + "/son3/sons/sons.json"))
def court(u): return "CC0 1.0" if "publicdomain/zero" in u else "Domaine public (PDM 1.0)" if "publicdomain/mark" in u else "CC BY 4.0" if "licenses/by/4.0" in u else "?? " + u
def ancienne(src):
    """(titre, auteur, licence, page) d'un son déjà utilisé dans un film précédent"""
    if src.startswith("audio/"):
        n = src[6:]; m = re.search(r"^\| `%s` \| (.*?) \| (.*?) \| \[(.*?)\]\((.*?)\) \| (\S+) \|" % re.escape(n), LOC, re.M)
        if m: return m[1], m[2], court(m[4]), m[5]
        q = open("%s/audio/%s/provenance.txt" % (B, n)).read(); g = lambda *c: next(x[1].strip() for x in (re.search(r"^(?:%s): (.*)$" % k, q, re.M) for k in c) if x); return g("title", "titre"), g("author", "auteur"), court(g("licence_url")), g("page_url")
    d = json.load(open("%s/dl/son3_%s/provenance.json" % (B, src))); return "%s (%s)" % (os.path.basename(d["titre"]).rsplit(".", 1)[0], d["recueil"]), d.get("auteur") or "USC Cinema / Sunset Editorial", court(d["licence"]), d["page"]
def sons():
    """[(nom, titre, auteur, licence, page)] des sons réellement posés dans le mixage"""
    f = F + "/montage/pistes/evenements.json"; util = json.load(open(f)).get("sons", []) if os.path.exists(f) else []; o = {}
    for u in util:
        n = os.path.basename(u)[:-4]
        if "/feg26/son/" in u: q = FICHES.get(n, {}); o[n] = (q.get("source", "?"), q.get("auteur", "?"), q.get("licence", "?"), q.get("page", "?"))
        elif "/audio/" in u: n = u.split("/audio/")[1].split("/")[0]; o[n] = ancienne("audio/" + n)
        elif u.startswith("sons/"):
            for k in S3[n]["source"]: o[n if len(S3[n]["source"]) == 1 else n + " / " + os.path.basename(k)] = ancienne(k)
    return [(n,) + tuple(str(x).replace("|", "/") for x in o[n]) for n in sorted(o)]
SO = sons(); PARS = [x for x in SO if "CC BY" in x[3]]
def lignes_sons(): return ["| `%s` | %s | %s | %s | %s |" % (n, t, a, l, " ".join("<%s>" % u for u in re.findall(r"https?://[^\s;+]+", p)) or p) for n, t, a, l, p in SO]
BY4 = "licence Creative Commons Attribution 4.0 International (https://creativecommons.org/licenses/by/4.0/)"
PHRASES = {   # une phrase par page en CC BY 4.0, telle que le contrôle des licences l'a établie (spec/critique-sons.md)
    "https://commons.wikimedia.org/wiki/File:WWS_Planinglutherie.ogg": "« WWS Planinglutherie.ogg » (rabot de luthier), par Work With Sounds / La Fonderie, prise de son de Gaëlle Courtois, " + BY4 + ", %s. Son modifié pour ce film : extraits coupés et assemblés, souffle retiré, timbre corrigé, mixés.",
    "https://commons.wikimedia.org/wiki/File:WWS_IMAGearedHeadDrillPress.ogg": "« WWS IMAGearedHeadDrillPress.ogg » (perceuse à colonne), par Work With Sounds / Werstas, " + BY4 + ", %s. Son modifié pour ce film : extraits coupés, vitesse changée, filtrés, mélangés à d'autres sons.",
    "https://freesound.org/people/BathroomCrooner/sounds/242548/": "« TOOLS PLACED ON WOODEN SURFACE », par BathroomCrooner (Freesound), " + BY4 + ", %s. Son modifié pour ce film : extraits coupés, filtrés, hauteur changée, mélangés à d'autres sons."}
def mentions():
    """les phrases des pages CC BY réellement employées ; s'arrête si une source CC BY n'a pas la sienne"""
    pages = {u.rstrip(".,") for n, t, a, l, p in SO for u in re.findall(r"https?://[^\s;+]+", p)}; seuls = [x for x in PARS if not any(u in PHRASES for u in re.findall(r"https?://[^\s;+]+", x[4]))]
    if seuls: raise SystemExit("source CC BY sans phrase de crédit : %s" % seuls)
    return ["> " + PHRASES[u] % u for u in PHRASES if u in pages]
README = README.replace("@@RET@@", "%s, %s, %s, %s ou %s" % tuple(N[p] for p in ("f03_salle", "f11_salles", "f14_lampe", "f17_table", "f18_charles")))
if __name__ == "__main__":
    E = elements(); print("éléments 3D :", len(E), "| sons :", len(SO), "dont CC BY", len(PARS), "| licences :", sorted(set(x[3] for x in SO))); print("images calculées", tn, h(ts))
    if "--ecrire" in sys.argv:
        open(D + "/SPEC.md", "w").write(SPEC); w = D + "/renders/FEG-voeux-2027-apportez-votre-chaise-whatsapp.mp4"; open(D + "/README.md", "w").write(README.replace("@@POIDS@@", ("%.1f Mo" % (os.path.getsize(w) / 1e6)).replace(".", ",") if os.path.exists(w) else "@@POIDS@@")); print("SPEC.md et README.md écrits")
        open(D + "/CREDITS.md", "w").write(re.sub(r"@@N:(\w+)@@", lambda m: N[m.group(1)], open(F + "/scripts/credits_modele.md").read()).replace("@@ELEMENTS@@", "\n".join(E)).replace("@@SONS@@", "\n".join(lignes_sons())).replace("@@MENTIONS@@", "\n>\n".join(mentions()))); print("CREDITS.md écrit")
