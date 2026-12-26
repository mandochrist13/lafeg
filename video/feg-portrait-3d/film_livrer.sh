#!/bin/bash
# film_livrer.sh [dossier] : les trois fichiers du film complet (référence, sous-titrée, WhatsApp) à partir de fini/ et du mixage. Les deux versions 1080p sont calculées en même temps.
set -e; cd "$(dirname "$0")"; D=${1:-renders}; N=FEG-portrait-Kouakoua-3D-complet; SON=${SON:-son-complet/pistes/mixage.flac}; PY=${PY:-venv/bin/python}; mkdir -p "$D"
$PY film.py --son "$SON" --cible ${MO:-92} --sortie "$D/$N.mp4" & A=$!; $PY film.py --son "$SON" --st --cible ${MO:-92} --sortie "$D/$N-sous-titres.mp4" & C=$!; wait $A; wait $C
ffmpeg -v error -y -i "$D/$N-sous-titres.mp4" -vf "scale=1280:720:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow -crf 23 -maxrate 1700k -bufsize 3400k -profile:v high -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:a aac -b:a 128k -ar 48000 -movflags +faststart "$D/$N-whatsapp.mp4"
ls -l "$D"
