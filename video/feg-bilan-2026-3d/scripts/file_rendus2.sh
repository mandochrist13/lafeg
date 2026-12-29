#!/bin/bash
echo 5 > /proc/$$/autogroup 2>/dev/null   # derrière les épreuves des équipes
# file_rendus2.sh <numéro> <nice> [pid à attendre] : prend l'une après l'autre les lignes de feg26/rendus2.txt non encore faites. Trois sortes de lignes :
#   plan a-b pas [échantillons]                         images entières, une sur <pas>
#   bord plan a-b échantillons objets marges [Mo]       toutes les images, mais seulement la zone où bougent ces objets (attend que le plan soit calculé en entier)
#   refait plan a-b [options de suivi.py]               refait la finition (attend de même)
# Plusieurs ouvriers peuvent tourner ensemble. Se relance sans refaire ce qui est fait. feg26/rendus_stop : s'arrête quand il n'y a plus rien à prendre.
F=/tmp/claude-0/s/484716051818/scratchpad/feg26; B=/tmp/claude-0/s/484716051818/scratchpad/b3d; mkdir -p $F/rendus_pris; cd $B; export NICE=${2:-5}
[ -n "$3" ] && while [ -d /proc/$3 ]; do sleep 10; done
libre() {   # vrai si aucune ligne de ce plan n'est en train de tourner et qu'au moins un calcul entier est fini
  local q; ls $F/rendus_pris/$1.*.fait >/dev/null 2>&1 || return 1
  for q in $F/rendus_pris/$1.*/ $F/rendus_pris/bord.$1.*/ $F/rendus_pris/refait.$1.*/; do q=${q%/}; [ -d "$q" ] && [ ! -e "$q.fait" ] && [ -s "$q/pid" ] && [ -d /proc/$(cat $q/pid) ] && [ "$(cat $q/pid)" != $$ ] && return 1; done; return 0; }
prend() {   # réserve une ligne (mort de l'ouvrier précédent : on la reprend)
  local k=$F/rendus_pris/$1; [ -e $k.fait ] && return 1
  if mkdir $k 2>/dev/null; then echo $$ > $k/pid; return 0; elif [ -s $k/pid ] && [ ! -d /proc/$(cat $k/pid) ]; then echo $$ > $k/pid; return 0; fi; return 1; }
while :; do
  L=""; while read -r a b c d e f g; do
    case "$a" in ""|\#*) continue;; esac
    case "$a" in
      bord) libre $b || continue; prend "bord.$b.$c" || continue; L="$a $b $c $d $e $f $g"; K="bord.$b.$c"; break;;
      refait) libre $b || continue; prend "refait.$b.$c" || continue; L="$a $b $c $d $e"; K="refait.$b.$c"; break;;
      *) prend "$a.$b.$c" || continue; L="$a $b $c ${d:-12}"; K="$a.$b.$c"; break;; esac
  done < $F/rendus2.txt
  if [ -z "$L" ]; then sleep 20; [ -e $F/rendus_stop2 ] && exit 0; continue; fi
  set -- $L; echo "$(date -u +%H:%M) ouvrier $$ : $L" >> $F/rendus.log; ok=1
  case "$1" in
    bord) ./rendu_bord.sh $2 $3 $4 "$5" "$6" ${7:-3800} >> $F/rendus.log 2>&1; n=0; for i in $(seq ${3%-*} ${3#*-}); do [ -s final/$2_c/$(printf %04d $i).npz ] && n=$((n + 1)); done; echo "$2 $3 : $n images complètes ou sans objet mobile sur $((${3#*-} - ${3%-*} + 1))" >> $F/rendus.log; grep -q "TERMINE $3" out/$2_bord.log || ok=0;;
    refait) nice -n $NICE venv/bin/python tools/suivi.py $2 $3 --refait --dispo $4 $5 >> out/$2_refait.log 2>&1 || ok=0;;
    *) if ./rendu_doux.sh $1 $2 $3 1600x670 $4 3800 >> $F/rendus.log 2>&1; then [ $(ls -d $F/rendus_pris/$1.*.fait 2>/dev/null | wc -l) -ge 1 ] && nice -n $NICE venv/bin/python tools/suivi.py $1 1-$(ls final/$1_c | grep -o "^[0-9]*" | sort -n | tail -1 | sed "s/^0*//") --refait --dispo --sautees >> $F/rendus.log 2>&1; else ok=0; fi;; esac
  if [ $ok = 1 ]; then touch $F/rendus_pris/$K.fait; echo "$(date -u +%H:%M) FINI : $L" >> $F/rendus.log; else echo "$(date -u +%H:%M) ÉCHEC : $L" >> $F/rendus.log; sleep 30; fi
done
