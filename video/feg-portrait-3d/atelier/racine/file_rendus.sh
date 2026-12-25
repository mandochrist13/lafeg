#!/bin/bash
# file_rendus.sh : exécute l'un après l'autre les rendus inscrits dans out/file_rendus.txt (une commande par ligne, à ajouter même pendant qu'il tourne). La ligne FIN l'arrête.
cd "$(dirname "$0")"; F=out/file_rendus.txt; J=out/file_rendus.log; n=1; touch $F
while true; do
  L=$(sed -n "${n}p" $F); if [ -z "$L" ]; then sleep 3; continue; fi
  [ "$L" = FIN ] && break
  echo "$(date -u +%T) DEBUT $L" >> $J; bash -c "$L" >> $J 2>&1; echo "$(date -u +%T) FINI ($?) $L" >> $J; n=$((n+1))
done
echo "$(date -u +%T) FILE TERMINEE" >> $J
