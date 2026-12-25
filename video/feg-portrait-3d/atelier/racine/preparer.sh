#!/bin/bash
# preparer.sh : à lancer une fois après installer.sh. Calcule les données que les scènes lisent dans lib/ (matières dérivées, ville, logo, reflet).
# Rien n'est refait si le résultat existe déjà. Il faut environ 6 Go de mémoire libre et l'accès aux données d'OpenStreetMap et de relief.
set -e; cd "$(dirname "$0")"; PY=venv/bin/python; mkdir -p epreuves out
blender() { blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python "$@"; }
dit() { echo; echo "== $*"; }

dit "Le personnage (plan 2)"
mkdir -p lib/human; cp -n personnage/homme.blend personnage/LICENCES.md lib/human/ || true

dit "La pierre et la lisière (plan 2)"
[ -f lib/texture/p2_mur/p2_mur_diff_3k.jpg ] || $PY plans/p2_mur.py
[ -f lib/p2_foret/rideau_3.png ] || blender plans/p2_foret.py

dit "Le tirage photo, la plaque, la pièce (plan 3)"
[ -f lib/texture/p3/p3_piece.hdr ] || $PY plans/p3_textures.py

dit "Libreville : rues, bâtiments et relief (plan 4)"
mkdir -p lib/p4_osm lib/p4_relief; cp -n donnees/osm/* lib/p4_osm/ || true
for q in bati reste; do [ -f lib/p4_osm/$q.json ] || (cd lib/p4_osm && bash get.sh q_$q.txt $q.json); done
for x in $(seq 4305 4312); do for y in $(seq 4081 4088); do t=lib/p4_relief/t_13_${x}_$y.png
  [ -s $t ] || curl -fsS -o $t https://s3.amazonaws.com/elevation-tiles-prod/terrarium/13/$x/$y.png; done; done
[ -f lib/p4_donnees/relief.npz ] || $PY plans/p4_prep.py

dit "Le bois, le laiton et le logo (plan 5)"
[ -d lib/ambientcg/SurfaceImperfections003 ] || python3 -I plans/p5_fetch_acg.py Metal009 Metal048B Fingerprints002 Scratches005 SurfaceImperfections003
[ -f lib/p5/bois_col.jpg ] || $PY plans/p5_bois.py
[ -f lib/p5/logo.json ] || $PY plans/p5_logo.py

echo; echo "Prêt. Le reflet du plan 3 se fabrique après la finition du plan 2 : $PY plans/p3_carte.py fini/p2/fini_0090.png"
