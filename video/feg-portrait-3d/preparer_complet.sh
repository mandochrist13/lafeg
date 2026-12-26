#!/bin/bash
# preparer_complet.sh : à lancer une fois après installer.sh et preparer.sh. Prépare ce que lisent les onze plans du film complet (n1 à n10b).
# Chaque étape est sautée si son résultat existe. Il faut 25 Go de disque ; le plus long est la mer de n10b (5 à 10 minutes).
# Usage : ./preparer_complet.sh [plans]      par exemple ./preparer_complet.sh n2 n8 ; sans argument, tous les plans.
set -e; cd "$(dirname "$0")"; PY=venv/bin/python; mkdir -p epreuves out lib
CHARTE="../../public/Police Feg/Police Feg"                                            # la police de la FEG, déjà dans le dépôt
blender() { blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python "$@"; }
veut() { [ -z "$CHOIX" ] || [[ " $CHOIX " == *" $1 "* ]]; }
dit() { echo; echo "== $*"; }
CHOIX="$*"

dit "Polices"
mkdir -p lib/n1/police lib/n2 lib/n3/polices son/police
cp -n donnees/polices/cinzel.ttf lib/n1/police/ || true
cp -n donnees/polices/Gloock-Regular.ttf lib/n2/ || true
cp -n donnees/polices/AllertaStencil-Regular.ttf lib/n3/polices/ || true
for g in Regular Medium Bold; do [ -f son/police/HyundaiSansHeadOffice-$g.ttf ] || cp "$CHARTE/HyundaiSansHeadOffice-$g.ttf" son/police/; done

if veut n1; then dit "n1 : la muraille et ses lettres creusées"
  [ -f lib/n1/pres_h.npy ] || $PY plans/n1_prep.py; fi

if veut n2; then dit "n2 : les matières de la montre"
  [ -f lib/n2/tambour.png ] || $PY plans/n2_textures.py; fi

if veut n3; then dit "n3 : la ridelle peinte et les bouteilles"
  [ -f lib/n3/ridelle_col.png ] || $PY plans/n3_prep.py; fi

if veut n4; then dit "n4 : le capot, le cylindre, la vapeur (le reste s'écrit au premier rendu)"
  [ -f lib/n4/tambour.png ] || $PY plans/n4_prep.py
  [ -f lib/n4/vapeur.npy ] || $PY plans/n4_vapeur.py; fi

if veut n5; then dit "n5 : Lambaréné, carte et relief"
  mkdir -p lib/n5_osm lib/n5_relief; cp -n donnees/osm/get.sh donnees/osm/q_lambarene.txt lib/n5_osm/ || true
  [ -s lib/n5_osm/lamb.json ] || (cd lib/n5_osm && bash get.sh q_lambarene.txt lamb.json)
  for x in $(seq 4322 4335); do for y in $(seq 4106 4118); do t=lib/n5_relief/t_13_${x}_$y.png
    [ -s $t ] || curl -fsS -o $t https://s3.amazonaws.com/elevation-tiles-prod/terrarium/13/$x/$y.png; done; done
  [ -f lib/n5_donnees/relief.npz ] || $PY plans/n5_prep.py --tout; fi

if veut n6; then dit "n6 : les logos, les gravures, l'aluminium et la pierre"
  [ -d lib/ambientcg/Travertine009 ] || python3 -I plans/p5_fetch_acg.py Travertine009
  [ -f lib/n6/logos.json ] || $PY plans/n6_logos.py
  [ -f lib/n6/gravures.json ] || blender plans/n6_gravures.py
  { [ -f lib/n6/alu.png ] && [ -f lib/n6/pierre_col.jpg ] && [ -f lib/n6/rue.hdr ]; } || $PY plans/n6_textures.py alu pierre ciel; fi

if veut n7; then dit "n7 : les familles et la terre du chantier"
  mkdir -p lib/n7; cp -n personnage/familles/*.npz lib/n7/ || true
  [ -f lib/n7/semis.npz ] || $PY plans/n7_semis.py
  [ -f lib/n7/tex/sol_couleur.jpg ] || $PY plans/n7_sol.py; fi

if veut n8; then dit "n8 : la maquette de Libreville (après preparer.sh, qui apporte la ville et le relief)"
  mkdir -p lib/n8_osm; cp -n donnees/osm/get.sh donnees/osm/q_acae.txt donnees/osm/q_cdg.txt lib/n8_osm/ || true
  for q in acae cdg; do [ -s lib/n8_osm/$q.json ] || (cd lib/n8_osm && bash get.sh q_$q.txt $q.json); done
  [ -f lib/n8_donnees/c.npz ] || $PY plans/n8_prep.py; fi

if veut n9a; then dit "n9a : le public de l'hémicycle"
  mkdir -p lib/n9a; cp -n personnage/public/*.npz lib/n9a/ || true; fi

if veut n10b; then dit "n10b : la plage, le ciel, la mer"
  [ -f lib/n10b/plage_c.png ] || $PY plans/n10b_prep.py plage
  [ -f lib/n10b/lumiere.hdr ] || $PY plans/n10b_prep.py ciel
  [ -d lib/n10b/mer2 ] || MER=lib/n10b/mer2 $PY plans/n10b_prep.py mer; fi

if veut n9c; then dit "n9c : l’impression des feuilles, le dehors vu par la porte"
  mkdir -p lib/n9b lib/n9c; cp -n donnees/n9c/* lib/n9c/ || true
  [ -f lib/n9b/papier.png ] || $PY plans/n9b_textures.py
  [ -f lib/n9c/page.png ] || $PY plans/n9c_textures.py; fi

echo; echo "Prêt. Les commandes de rendu de chaque plan sont dans rendus/ et dans plans/<plan>.md."
