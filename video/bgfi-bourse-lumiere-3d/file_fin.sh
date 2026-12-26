#!/bin/bash
# file_fin.sh : fait, l'une après l'autre, les commandes de out/file_fin.txt (une par ligne, relatives à ce dossier). On peut ajouter des lignes pendant qu'il tourne.
# Une ligne finie est recopiée dans out/file_fin_fait.txt et n'est pas refaite. Un seul exemplaire à la fois. S'arrête quand la file reste vide 6 heures.
cd "$(dirname "$0")"; exec 9> out/file_fin.verrou; flock -n 9 || { echo "déjà en route"; exit 0; }
touch out/file_fin.txt out/file_fin_fait.txt; vide=0
while [ $vide -lt 4320 ]; do
  L=""; while IFS= read -r l; do [ -z "$l" ] && continue; case "$l" in \#*) continue;; esac; grep -qxF -- "$l" out/file_fin_fait.txt || { L="$l"; break; }; done < out/file_fin.txt
  if [ -z "$L" ]; then vide=$((vide + 1)); sleep 5; continue; fi
  vide=0; echo "$(date -u +%H:%M:%S) DEBUT $L" >> out/file_fin.log; bash -c "$L" 9>&- >> out/file_fin_sortie.log 2>&1; c=$?; echo "$(date -u +%H:%M:%S) FIN ($c) $L" >> out/file_fin.log
  if [ $c = 0 ]; then echo "$L" >> out/file_fin_fait.txt; else n=$(grep -cF "FIN ($c) $L" out/file_fin.log); if [ $n -ge 2 ]; then echo "$L" >> out/file_fin_fait.txt; echo "$(date -u +%H:%M:%S) ABANDON $L" >> out/file_fin.log; fi; sleep 3; fi
done
