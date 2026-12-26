#!/bin/bash
# ranger.sh <dossier des images finies> <plan> <première-dernière> : pose les images fini_%04d.png d'un plan dans fini/<plan>/ (lien, sans copie) et vérifie qu'il n'en manque aucune.
cd "$(dirname "$0")"; S=$1; P=$2; A=${3%-*}; Z=${3#*-}; mkdir -p fini/$P; n=0
for i in $(seq $A $Z); do f=$(printf fini_%04d.png $i); if [ -s $S/$f ]; then ln -f $S/$f fini/$P/$f 2>/dev/null || cp $S/$f fini/$P/$f; n=$((n + 1)); else echo "MANQUE $P $i"; fi; done
echo "RANGE $P : $n images"; [ $n = $((Z - A + 1)) ]
