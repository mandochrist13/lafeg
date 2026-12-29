#!/bin/bash
# livrer.sh [dossier] : les trois vidéos (référence, sous-titrée, WhatsApp), la couverture et les sous-titres séparés, à partir de b3d/fini/f* et de montage/mix.wav
set -e; F=/tmp/claude-0/s/484716051818/scratchpad/feg26; B=/tmp/claude-0/s/484716051818/scratchpad/b3d; D=${1:-$F/livraison}; N=FEG-bilan-2026-apportez-votre-chaise; PY=$B/venv/bin/python; mkdir -p "$D"; cd $F/montage
$PY soustitres.py > /dev/null
$PY film.py --cible ${MO:-94} --preset ${PRESET:-slower} --sortie "$D/$N.mp4" & A=$!; $PY film.py --st --cible ${MO:-94} --preset ${PRESET:-slower} --sortie "$D/$N-sous-titres.mp4" & C=$!; wait $A; wait $C
$PY soustitres.py --grand > /dev/null      # copie WhatsApp : sous-titres plus grands, posés sur la version de référence
ffmpeg -v error -y -i "$D/$N.mp4" -vf "subtitles=$F/montage/soustitres_grand.ass:fontsdir=$F/montage/polices,scale=1280:720:flags=lanczos,format=yuv420p,setsar=1" -c:v libx264 -preset slower -crf 24 -maxrate 1100k -bufsize 2200k -profile:v high -level 3.1 -refs 4 -g 48 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:a aac -b:a 128k -ar 48000 -movflags +faststart "$D/$N-whatsapp.mp4"
cp soustitres.srt "$D/$N.srt"; [ -f $F/scripts/couverture.py ] && $PY -I $F/scripts/couverture.py "$D/$N-couverture.jpg"
ls -l "$D"
