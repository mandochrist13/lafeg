# Revue du film complet en 3D

## Ce qui a été contrôlé

| Contrôle | Résultat |
|---|---|
| Durée et cadence | 1908 images lues, 24 par seconde, 79,500 s ; image et son de même durée ; 1920 × 1080 (copie WhatsApp : 1280 × 720) |
| Couleurs | Au standard de la vidéo en ligne (Rec. 709) ; format H.264, lu partout |
| Volume | Au niveau habituel des vidéos en ligne, sans saturation (−16 LUFS, crête −1,6 dBFS ; copies WhatsApp : −1,3 et −1,5) |
| Images répétées, éclairs, ou sauts en dehors des changements de plan | Aucune image répétée avant le noir final, aucun éclair d'une image. Deux sauts, voulus : la maquette change de lieu à 51,0 s et à 52,6 s. Clignotements : 3 par seconde au plus, dans la limite des normes de télévision |
| Bandes noires | Noires partout, sauf la mention OpenStreetMap en haut (49,9 à 54,2 s) et les sous-titres en bas dans les copies sous-titrées |
| Textes à l'image | Relus un par un : orthographe, accents, dates, logos |
| Paroles | Les 30 sous-titres reprennent mot pour mot le texte dit. Reconnaissance vocale sur le mixage final : toutes les phrases sont comprises ; la machine ne bute que sur les noms propres et « BTP » |
| Variante prudente | Mêmes images que le film, même volume ; une phrase de moins, 29 sous-titres |

Les images ont été regardées par cinq relecteurs indépendants (des agents IA : image, mouvement et raccords, textes et faits, regard neuf), puis par cinq autres chargés de
contredire leurs remarques. Les défauts confirmés ont été corrigés, le plus souvent par un nouveau calcul 3D. Trois autres ont ensuite relu le fichier exporté, les passages refaits et ces
documents. **Aucun humain n'a encore vu le film en entier.**
Le son a été contrôlé par mesures, par courbes et par reconnaissance vocale : **il reste à écouter**.

## Choix de réalisation

- **Récit** : la voix et les phrases viennent des deux portraits déjà livrés. Trois phrases ont été dites à nouveau pour ce
  film : « Près de mille salariés… », « Colas Gabon. Bien plus qu'une opération financière… » et la dernière, corrigée en
  « Un nom qui **se** suffit à lui-même ».
- **Visage** : la photo officielle avec son fond d'origine, imprimée dans un cadre. Aucun visage recréé, aucune retouche.
  Ailleurs, un homme en costume est vu de dos ou à contre-jour : c'est un personnage de synthèse.
- **Plus d'année de naissance** (26 décembre 2026, à la demande de la FEG). Le film ne dit et n'écrit plus 1959 :
  - la voix dit « Il y a quelques années, il débute modestement, avec Mika Transports… » (même voix, nouvelle prise, 21,3 à 22,5 s) ; sous-titre identique ;
  - la montre remonte toujours le temps depuis 2026, mais ses chiffres continuent de filer : elle ne s'arrête sur aucune année (21,0 à 22,9 s) ;
  - le compteur de Lambaréné remonte de 2026 à 2009, au lieu de partir de 1959 (32,3 à 33,1 s).
  - Ces images ont été retouchées sur le film exporté, sans nouveau calcul 3D, puis le film a été encodé une seconde fois. Commande : `film_sans_annee.sh`.
- **Colas Gabon et Bouygues** : seul le nom COLAS GABON est gravé, en lettres simples, sur la forteresse ; aucun logo, aucune couleur de
  marque. Le nom de Bouygues est dit par la voix et écrit dans les sous-titres, il n'est pas montré.
- **Les trois chantiers** (Acaé, Camp de Gaulle, front de mer) sont montrés en maquettes de bois. La presse gabonaise confirme que Mika
  Services les a tous les trois : Acaé est livré ; le front de mer, 1,4 km entre le lycée Léon-Mba et le canal de Gué-Gué, et
  l'échangeur du Camp de Gaulle sont en cours. L'échangeur suit ce que la presse a publié : un pont droit d'environ 330 m au-dessus d'un seul
  rond-point de 108 m, deux passerelles. Chaque plaque de laiton dit où en est le chantier : LIVRÉ pour Acaé, EN CHANTIER pour les deux autres. Le
  terrain militaire voisin reste une plaque de bois nue.
- **Lambaréné et Libreville** : rues, rivages, îles et emprises des bâtiments viennent d'OpenStreetMap ; hauteurs, façades, chantiers et
  végétation sont inventés. Aucun bâtiment officiel n'est reconnaissable.
- **Près de mille salariés** : une foule de chantier vue du ciel. C'est un symbole, pas un comptage ; aucun visage n'est lisible. Ce sont les
  ombres qui montrent les familles.
- **258 recommandations** : 258 feuilles, comptées, alignées sur une longue table de conseil qui mène à la porte ouverte. Leur texte est illisible : aucune
  recommandation n'est inventée. La page de titre dit d'où elles viennent, d'après la biographie : 218 du Haut Conseil pour l'Investissement et
  40 du Gabon Economic Forum.
- **Trois légendes datées** prolongent le compteur de la montre : 2009 (Lambaréné), 2012 (la Holding ACK), 2026 (Colas Gabon). Sans elles, les
  relecteurs qui découvraient le film (des agents IA) ne savaient pas de quel événement on parlait ; l'un croyait que la FEG elle-même achetait Colas Gabon.
  2009 vient de la biographie et se recoupe [3]. 2012 est un calcul, car la biographie dit « trois années plus tard » ; le site de la Holding écrit bien
  « depuis 2012 » [4].
- **La forteresse** : une chaîne à crochet et des anneaux de fer scellés dans la pierre, dans un fort de la côte africaine, pouvaient évoquer la
  traite négrière. Ils sont retirés du film complet. **L'extrait de 24,5 s, déjà livré, les montre encore : mieux vaut ne plus l'utiliser.**
- **La fin** : la porte s'ouvre sur le pays. Vues d'en haut, la forêt, la plage et la mer prennent l'ordre et les couleurs du drapeau. Le plan
  d'abord prévu, un drapeau planté sur le donjon, a été abandonné : il parlait de conquête plus que de souveraineté.

## À valider par la FEG

**Avant toute diffusion**

1. **La vente de Colas Gabon est-elle close ?** À 10 s, la voix dit « Un homme en a pris le contrôle », comme la biographie. La presse, elle, annonce le
   19 avril 2026 un accord pour 90 % du capital (l'État garde 10 %), avec une clôture attendue entre juin et septembre 2026 [1, 2]. Je n'ai trouvé
   aucune preuve de cette clôture (dernière recherche : 26 décembre 2026). Un seul site,
   [Bénin Web TV](https://beninwebtv.bj/gabon-la-holding-privee-ack-acquiert-colas-gabon-principale-societe-de-construction-routiere/), écrit que la vente a été
   « finalisée » le 19 avril, le jour même de l'annonce : ce n'est pas une preuve.
   - Si vous avez une preuve écrite : diffusez le film.
   - **Sinon, diffusez la variante prudente** (les trois fichiers `…-variante-prudente…`) : c'est le même film, sans la phrase « Un homme en a pris le
     contrôle ». Elle dit toujours « un acte de souveraineté économique » (à 70 s), et la légende de 2026 écrit « La Holding ACK signe le rachat de
     Colas Gabon ». Pour moi, les deux restent valables avec un accord signé : est-ce que cela vous convient ?
   - Les trois autres portraits (court, long, cinétique) ont été corrigés le 26 décembre 2026 : ils ne le disent plus. **Ne diffusez plus leurs anciennes versions.**
2. **Gardez-vous le passage « 2009, Lambaréné » ?** (de 32 à 37 s) La voix dit « En 2009, à Lambaréné, le pays découvre son savoir-faire ». La biographie
   parle, elle, d'une « série de marchés publics » obtenus « lors des fêtes tournantes de l'indépendance ». Au Gabon, ces fêtes rappellent une affaire connue :
   en 2014, un audit de l'État cite celles de 2003 à 2009 pour des fonds détournés [5] ; en août 2015, la police judiciaire convoque 38 chefs
   d'entreprises pour celles de 2002 à 2008 [6].
   - Je n'ai rien trouvé qui vise M. Kouakoua ni ses sociétés. Mais je n'ai pas vu la liste entière : les articles ne nomment que sept entreprises, dont Colas
     Gabon, alors filiale de Bouygues.
   - J'ai donc écrit « une série de chantiers » à l'image, sans parler de marchés ni de fêtes. Est-ce que cela vous convient ainsi ?
   - Le portrait long, qui disait ces mots à voix haute, est corrigé de la même façon (26 décembre 2026).
3. L'accord de M. Kouakoua sur le film, et celui de l'auteur de sa photo officielle.
4. **Qui signe le film ?** Il parle à la fois du président de la FEG et de ses sociétés privées. Est-ce que cela convient à la FEG ?
5. **L'homme sur le seuil** (à 66 s) : un homme de dos, dans la porte d'un fort ouvert sur la mer. Pour certains, cette image peut rappeler le départ des
   captifs de la traite. Pour l'éviter, la porte donne sur une plage et une forêt toutes proches. Demandez à deux personnes ce que l'image leur évoque
   avant de diffuser.

**À confirmer**

6. **Son titre.** La voix dit « à la tête de la Fédération des Entreprises du Gabon » (à 59 s) ; la plaque à côté de sa photo écrit « Président de la FEG » (à
   17 s) [7]. Est-ce le titre exact ?
7. **Les sociétés** (à 42 s). L'orthographe est-elle bonne pour LSA (la presse écrit aussi ELESA) et La Ruche Assurances (on lit aussi « Laruche ») ?
   Cinq logos manquent, faute de fichier : LSA, GME, Smith Services, La Ruche Assurances et MBA. Envoyez-les si vous voulez les voir sur leurs plaques.
8. **Colas Gabon en forteresse** (de 5 à 12 s) : le nom COLAS GABON est gravé sur un fort. L'image vient de la voix, « des forteresses que l'on croit
   imprenables ». Est-ce que cela vous convient, vis-à-vis de Colas et de Bouygues ?
9. **Les chantiers en maquette** (de 50 à 54 s) : le dessin de l'échangeur est interprété d'après les images de la presse. Si vous avez le plan officiel, ou la portion
   exacte du front de mer, je peux corriger. L'état des chantiers sur les plaques vient de la presse [8 à 12] : est-il à jour ?
10. **Ce qui est inventé** : le camion et ses lettres MIKA TRANSPORTS, le rouleau compresseur, la foule, la maquette, les 258 feuilles et la table. Y a-t-il un
    élément que vous préférez voir remplacé par une image réelle ?
11. La dernière phrase est corrigée ici : « Un nom qui se suffit à lui-même ». Le court, le long et le cinétique sont corrigés aussi
    (26 décembre 2026) ; seul l'extrait de 24,5 s garde l'ancienne, sans « se ».

**À la publication**

12. Signaler que la voix et les images sont de synthèse, si la plateforme le demande.
13. Garder les mentions : OpenStreetMap (déjà à l'image) et un bruitage sous licence CC BY 4.0 (texte prêt dans `CREDITS.md`).
14. La police du dossier « Police Feg » (« Hyundai Sans Head Office ») est réservée au groupe Hyundai d'après son propre fichier. Elle sert dans les
    noms gravés et les sous-titres : à vérifier avec votre graphiste.

## Limites connues

- **Le son n'a jamais été écouté**, seulement mesuré. À vérifier au casque en priorité : les enfants derrière les ouvriers (46,5 à 49 s), l'appel
  d'un enfant (48,3 s) et le chantier lointain de Lambaréné (34 à 37 s).
- Les images sont calculées en 1600 × 670 points, puis agrandies à 1920 × 804 dans l'image de 1920 × 1080.
- Vues à l'arrêt et agrandies, les maisons de Lambaréné sont des volumes simples, et les arbres de la côte se ressemblent.
- Au tableau des sociétés, l'ombre d'une palme grise quelques lettres ; tout reste lisible. Les plus petites mentions des logos ne se lisent pas
  sur un téléphone, mais le nom est écrit à côté.
- Dans la forteresse, les anneaux qui servent à tirer la porte sont restés : ce sont ses poignées.
- Le nombre de personnes sur le chantier vu du ciel est voulu proche de mille ; ce n'est pas un comptage du personnel.

## Sources

Pages lues le 26 décembre 2026.

1. [La Holding ACK rachète Colas Gabon : la fin d'un oligopole, l'émergence d'un champion national](https://www.gabonreview.com/la-holding-ack-rachete-colas-gabon-la-fin-dun-oligopole-lemergence-dun-champion-national/),
   Gabonreview, 19 avril 2026 (accord signé, 90 %, l'État garde 10 %).
2. [ACK Holding Takes Over Colas Gabon Assets in Infrastructure Push](https://www.ecofinagency.com/news-finances/2004-54817-ack-holding-takes-over-colas-gabon-assets-in-infrastructure-push),
   Ecofin Agency, 20 avril 2026, en anglais (clôture attendue entre juin et septembre 2026).
3. [Lambaréné](https://fr.wikipedia.org/wiki/Lambar%C3%A9n%C3%A9), Wikipédia (travaux de 2003 et de 2009 « dans le cadre des fêtes tournantes »).
4. [Site de la Holding ACK](https://www.holding-ack.org/acceuil/) (« depuis 2012 »).
5. [Les flibustiers des finances publiques](https://www.gabonreview.com/flibustiers-finances-publiques/), Gabonreview, 21 juillet 2014 (audit des fêtes de 2003 à 2009).
6. [Fêtes tournantes : audition de 38 chefs d'entreprises à la PJ](https://www.gabonreview.com/fetes-tournantes-audition-de-38-chefs-dentreprises-a-la-pj/), Gabonreview, 12 août 2015.
7. [Alain-Claude Kouakoua élu président du patronat gabonais à l'unanimité](https://www.gabonreview.com/feg-alain-claude-kouakoua-elu-president-du-patronat-gabonais-a-lunanimite/),
   Gabonreview, 12 juin 2026.
8. Acaé, livré : [Mika Services livre les travaux de réfection du rond-point d'Acaé](https://gabonmediatime.com/libreville-mika-services-livre-les-travaux-de-refection-du-rond-point-dacae/),
   Gabon Media Time, 6 avril 2024.
9. Camp de Gaulle, en chantier : [Le gigantesque chantier exécuté à 30 %](https://directinfosgabon.com/carrefour-camp-de-gaulle-le-gigantesque-chantier-execute-a-30/), Direct Infos Gabon, 28 mai 2025.
10. Camp de Gaulle, toujours en chantier : [L'échangeur du Camp de Gaulle, un chantier stratégique](https://gabonmediatime.com/gabon-lechangeur-du-camp-de-gaulle-un-chantier-strategique-pour-fluidifier-la-circulation-entre-libreville-et-akanda/),
    Gabon Media Time, 23 octobre 2026.
11. Front de mer, confié à Mika Services : [1,4 km de berges réaménagées entre Léon-Mba et Gué-Gué](https://topinfosgabon.com/2026/06/11/14-km-de-berges-reamenagees-entre-leon-mba-et-gue-gue-un-chantier-confie-a-mika-services-pour-lutter-contre-lerosion-et-creer-un-nouveau-front-de-mer-recreatif/),
    Top Infos Gabon, 11 juin 2026.
12. Front de mer, douze mois de travaux : [Sur le front de mer, l'expertise locale bâtit le Gabon de demain](https://afrique.le360.ma/societe/libreville-sur-le-front-de-mer-lexpertise-locale-batit-le-gabon-de-demain_7XV4EGRCUVHI5EPKM44K3NP5XE/),
    Le360 Afrique, 11 juillet 2026.
