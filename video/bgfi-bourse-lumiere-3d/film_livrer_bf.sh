#!/bin/bash
# film_livrer_bf.sh [dossier] : les trois fichiers du film BGFIBourse 3D (référence, sous-titrée, WhatsApp) à partir de fini/bf_* et de son3/mix.wav. Les deux versions 1080p sont calculées en même temps.
set -e; cd "$(dirname "$0")"; D=${1:-out/livraison-bf}; N=BGFIBourse-le-port-la-nuit-3D; SON=${SON:-son3/mix.wav}; PY=${PY:-venv/bin/python}; mkdir -p "$D"
$PY film_bf.py --son "$SON" --cible ${MO:-94} --sortie "$D/$N.mp4" & A=$!; $PY film_bf.py --son "$SON" --st --cible ${MO:-94} --sortie "$D/$N-sous-titres.mp4" & C=$!; wait $A; wait $C
ffmpeg -v error -y -i "$D/$N-sous-titres.mp4" -vf "scale=1280:720:flags=lanczos,format=yuv420p,setsar=1" -c:v libx264 -preset slow -crf 24 -maxrate 1300k -bufsize 2600k -profile:v high -level 3.1 -refs 4 -g 48 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:a aac -b:a 128k -ar 48000 -movflags +faststart "$D/$N-whatsapp.mp4"
ls -l "$D"
