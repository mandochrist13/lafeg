#!/bin/bash
# livrer.sh [dossier] : les trois vidéos (référence, sous-titrée, WhatsApp), la couverture et les sous-titres séparés, à partir de b3d/fini/f* et de montage/mix.wav
set -e; F=/tmp/claude-0/s/484716051818/scratchpad/feg26; B=/tmp/claude-0/s/484716051818/scratchpad/b3d; D=${1:-$F/livraison}; N=FEG-voeux-2027-apportez-votre-chaise; PY=$B/venv/bin/python; mkdir -p "$D"; cd $F/montage
$PY soustitres.py > /dev/null
$PY film.py --cible ${MO:-94} --preset ${PRESET:-slow} --sortie "$D/$N.mp4" & A=$!; $PY film.py --st --cible ${MO:-94} --preset ${PRESET:-slow} --sortie "$D/$N-sous-titres.mp4" & C=$!; wait $A; wait $C
$PY soustitres.py --grand > /dev/null      # copie WhatsApp : sous-titres plus grands, posés sur la version de référence
W=$(mktemp -d); V="hqdn3d=1.2:1.0:4:4,subtitles=$F/montage/soustitres_grand.ass:fontsdir=$F/montage/polices,scale=1280:720:flags=lanczos,format=yuv420p,setsar=1"      # deux passes à 500 kbit/s : environ 15,4 Mo pour 206 s, sous les 16 Mo de WhatsApp
X="-c:v libx264 -preset veryslow -b:v ${WA:-500}k -maxrate 1500k -bufsize 3000k -profile:v high -level 3.1 -refs 4 -g 96 -aq-mode 3 -passlogfile $W/passe -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"
ffmpeg -v error -y -i "$D/$N.mp4" -vf "$V" $X -pass 1 -an -f null -; ffmpeg -v error -y -i "$D/$N.mp4" -i $F/montage/mix.wav -map 0:v -map 1:a -vf "$V" $X -pass 2 -c:a aac -b:a 96k -ar 48000 -movflags +faststart "$D/$N-whatsapp.mp4"
cp soustitres.srt "$D/$N.srt"; [ -f $F/scripts/couverture.py ] && $PY -I $F/scripts/couverture.py "$D/$N-couverture.jpg"
ls -l "$D"
