# Données cartographiques : sources, licences, traitements

Dossier `video/feg-portrait-kit/geo/`, préparé le 20 décembre 2026.

| Fichier | Contenu |
| --- | --- |
| `gabon.json` | Carte du Gabon et de ses voisins, cadre 1920 × 1080 |
| `libreville.json` | Carte de Libreville (estuaire du Komo, Owendo, Pointe Denis), cadre 1920 × 1080 |
| `preview-gabon.png`, `preview-libreville.png` | Rendus de contrôle à 1×. Ce ne sont pas des images du film. |

## Mention à afficher

- Carte de Libreville : **« © les contributeurs d’OpenStreetMap »**
- Carte du Gabon : **« © les contributeurs d’OpenStreetMap · Natural Earth »**. La mention Natural Earth est
  facultative, car ses données sont dans le domaine public.

Il est conseillé de laisser la mention visible pendant chaque plan de carte, en petit dans un coin et lisible,
et de la reprendre au générique de fin. La même chaîne figure dans `meta.credit` de chaque JSON.

## Sources

| Source | Utilisation | Version ou date | Licence |
| --- | --- | --- | --- |
| **OpenStreetMap**, via l'API Overpass (instance publique maps.mail.ru) | Traits de côte, lagunes, estuaires et lacs ; fleuves ; villes et lieux ; routes, aéroport et Boulevard de l'Indépendance à Libreville ; frontières OSM servant à vérifier l'appartenance des îles | Base OSM du 2026-12-20, entre 09:34 et 10:27 UTC (`timestamp_osm_base` des réponses) | ODbL 1.0, © les contributeurs d’OpenStreetMap ([openstreetmap.org/copyright](https://www.openstreetmap.org/copyright)) |
| **Natural Earth** 1:10 m, *Admin 0 – Countries* (`ne_10m_admin_0_countries.geojson`, dépôt `nvkelso/natural-earth-vector`, branche `master`, VERSION 5.2.0-pre) | Frontières terrestres seulement, y compris les lignes `borders` | Téléchargé le 2026-12-20 | Domaine public |
| **Nominatim** (nominatim.openstreetmap.org) | Recherches de contrôle seulement : CESEC, centroïde du Camp de Gaulle. Les données sont celles d'OSM. | 2026-12-20 | ODbL (données OSM) |

**Licence des JSON.** Les deux JSON sont des bases de données dérivées d'OpenStreetMap. Les publier tels quels
(par exemple dans un dépôt public) suppose de les diffuser sous ODbL avec la même mention. Le film est une
« œuvre produite » au sens de l'ODbL : seule la mention est exigée.

## Projection (les deux fichiers)

Plate carrée, en pixels à 1× :

```
x = x0 + (lon − lon0) · k        y = y0 − (lat − lat0) · k
lon = lon0 + (x − x0) / k        lat = lat0 − (y − y0) / k
```

| Fichier | lon0 | lat0 | k (px/°) | x0 | y0 | Cadre (O, S, E, N) |
| --- | --- | --- | --- | --- | --- | --- |
| `gabon.json` | 11.6 | −0.8 | 130 | 1130 | 540 | 2.908 °E, 4.954 °S, 17.677 °E, 3.354 °N |
| `libreville.json` | 9.47 | 0.385 | 4000 | 960 | 540 | 9.23 °E, 0.25 °N, 9.71 °E, 0.52 °N |

Les tracés sont des chaînes SVG `d`, arrondies à 0,1 px. Les anneaux extérieurs tournent dans le sens horaire à
l'écran et les trous dans l'autre sens, ce qui fonctionne en `nonzero` comme en `evenodd`.

## Traitements

### Carte du Gabon

- **Terre.** Elle est assemblée à partir des 610 segments `natural=coastline` d'OSM. Les lagunes et estuaires
  reliés à la mer deviennent de l'eau, puisqu'OSM ferme leur entrée par un trait de côte : estuaire du Komo
  (« Gabon Estuary »), Nkomi (Fernan Vaz), Iguéla, Ndougou, Mbanio, Louri, Olendé, et les chenaux du delta de
  l'Ogooué près de la côte. Les lacs ne sont pas percés dans la terre : ils forment la couche `lakes`.
- **Île Mandji (Port-Gentil).** Dans OSM, l'île n'est séparée du delta que par des criques de mangrove trop
  fines pour l'œil. Un chenal d'environ 300 m a donc été creusé le long de son bord intérieur, d'après le contour
  de la relation OSM 11095342. C'est la seule exagération volontaire de la géographie.
- **Pays.** Les frontières terrestres viennent de Natural Earth. Elles sont prolongées en mer par des zones de
  Voronoï, qui rattachent chaque île au littoral le plus proche. Trois îles ont ensuite été corrigées d'après les
  frontières OSM (`is_in`, admin_level=2) : Corisco, Elobey Grande et l'île de l'estuaire du Muni (vers 9,77 °E,
  1,06 °N) appartiennent à la Guinée équatoriale. Port-Gentil a été vérifié côté Gabon.
- **Simplification.** Tolérance de 0,2 px à 1×, alors que 0,6 px était demandé : à 0,6 px, la côte paraissait
  facettée au zoom 3,5×. Les îles de moins de 0,5 px² (environ 0,37 km²) et les trous de moins de 1 px² sont
  retirés.
- **Fleuves** (relations OSM `waterway=river`), orientés de la source vers l'embouchure :
  - Ogooué (relation 1189421), environ 1 028 km depuis sa source au Congo. Il passe à 0,7 km du nœud de
    Lambaréné et se jette dans la baie du Cap Lopez, à environ 18 km à l'est de Port-Gentil.
  - Ngounié (relation 1192626), jusqu'à sa confluence avec l'Ogooué.
  - Komo (relation 1191530 et chemins `waterway=river` du Komo). La ligne s'arrête au fond de l'estuaire, qui est
    donné à part dans `komo_estuary`.
- **Lacs.** 27 surfaces d'eau OSM nommées, de type lac (`water=lake`, `reservoir` ou nom en « Lac … »), de plus
  de 3 km², dans la fenêtre du zoom 3,5× autour de Lambaréné (8,07 à 12,37 °E, 1,88 °S à 0,49 °N). Parmi elles :
  Onangué, Azingo, Anengué, Izanga et Oguemoué.
- **Villes.** Nœuds OSM `place=*`. Leurs identifiants figurent dans le JSON.

### Carte de Libreville

- **Terre.** Traits de côte OSM. Dans OSM, la côte ferme l'estuaire entre Pointe Denis et Libreville. L'estuaire
  intérieur (relation « Gabon Estuary », `water=lagoon`) et les autres surfaces d'eau cartographiées ont donc été
  retirés : lagunes, rivières et canaux à partir de 0,2 ha ; lacs à partir de 1,5 ha ; bassins à marée. Les îles et
  trous de moins de 12 px² (environ 0,9 ha) sont retirés. Les criques visibles en haut à droite sont des surfaces
  d'eau réelles d'OSM.
- **Routes.** OSM `highway`, en trois classes : motorway, trunk et primary ; secondary ; tertiary, ajoutée pour le
  contexte. Tolérance de 0,5 px. Les voies à chaussées séparées apparaissent en deux lignes.
- **Boulevard de l'Indépendance** (`seafront`). Ligne médiane entre ses deux chaussées OSM (écart maximal de
  16 m), longue de 2,5 km et orientée du sud vers le nord. Son milieu est dans `places`.
- **Aéroport Léon-Mba.** Piste 16/34 (chemin OSM 26671939, 3 000 m × 45 m) et emprise de l'aérodrome
  (relation 11258882).
- **Lieux.**
  - Acaé : nœud 5115327802.
  - Owendo : nœud 1253870271.
  - Camp de Gaulle : centroïde du chemin 255656351, `landuse=military`, calculé par Nominatim.
  - Libreville : nœud 27565068, nœud « capitale » d'OSM, situé à environ 2 km au nord du quartier Centre-Ville.
  - Centre-Ville : nœud 1832438129.
  - Pointe Denis : nœud 2583534323.
  - Port d'Owendo : nœud 4986614998.
  - Île Coniquet : chemin 146676804.

## Limites et points non résolus

- **CESEC : introuvable.** Aucun objet OSM ni aucune réponse Nominatim ne porte ce nom. Les recherches ont porté
  sur « CESEC » et sur le nom développé. OSM contient un bâtiment nommé « Conseil Économique, Social et
  Environnemental » (CESE), chemin 1138338679, au 155 impasse Henri Joachim Odouma, quartier Tahiti. Il est
  rangé à part dans `candidates_unconfirmed` et non dans `places`. Rien dans les données ne dit que le CESEC
  s'y trouve.
- **Frontières.** Les lignes Natural Earth sont généralisées au 1:10 000 000 et peuvent s'écarter de quelques
  centaines de mètres des tracés officiels. C'est sans effet visible à 1× et à peine visible à 3,5×.
- **Petits îlots.** Les îlots de la baie de Corisco et de l'estuaire du Muni de moins de 0,3 km² sont sous le
  seuil de taille et ne sont pas dessinés.
- **Komo.** Dans OSM, son cours amont s'arrête vers 0,78 °N. La ligne commence donc à cet endroit.
