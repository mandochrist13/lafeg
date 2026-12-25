#!/bin/bash
# file.sh : exécute l'un après l'autre les travaux déposés dans file/*.sh (ordre alphabétique), en priorité basse. Un travail réussi va dans file/fait, un raté dans file/echec. S'arrête quand file/FIN existe et que la file est vide.
cd "$(dirname "$0")"; exec 8>file/.verrou; flock -n 8 || { echo "la file tourne déjà"; exit 0; }
while :; do t=$(ls file/*.sh 2>/dev/null | head -1); if [ -z "$t" ]; then [ -e file/FIN ] && exit 0; sleep 4; continue; fi
  while [ "$(df -m --output=avail . | tail -1)" -lt ${LIBRE:-3000} ]; do echo "$(date -u +%T) disque presque plein, j'attends" >> file/journal.txt; sleep 60; done
  n=$(basename "$t" .sh); echo "$(date -u +%T) début $n" >> file/journal.txt; s=$(date +%s); mv "$t" file/en_cours; bash file/en_cours > out/file_$n.log 2>&1; r=$?; [ $r = 0 ] && d=fait || d=echec; mv file/en_cours file/$d/$n.sh
  echo "$(date -u +%T) fin $n ($d, code $r, $(( $(date +%s) - s )) s)" >> file/journal.txt; done
