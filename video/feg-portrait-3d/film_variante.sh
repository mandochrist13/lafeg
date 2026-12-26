#!/bin/bash
# film_variante.sh [dossier] : la variante prudente (sans « Un homme en a pris le contrôle ») en trois fichiers. À lancer après son-complet/variante.py et film_livrer.sh.
# Sans sous-titres, l'image est celle du film de référence, copiée sans nouvel encodage : seul le son change.
set -e; cd "$(dirname "$0")"; D=${1:-renders}; F=FEG-portrait-Kouakoua-3D-complet; N=$F-variante-prudente; SON=${SON:-son-complet/variante/mixage.flac}; ASS=${ASS:-son-complet/variante/soustitres.ass}; PY=${PY:-venv/bin/python}
[ -f "$D/$F.mp4" ] || { echo "il manque $D/$F.mp4 : lancez d'abord film_livrer.sh $D"; exit 1; }
ffmpeg -v error -y -i "$D/$F.mp4" -i "$SON" -map 0:v -map 1:a -c:v copy -af apad -c:a aac -b:a 256k -ar 48000 -t 79.5 -movflags +faststart "$D/$N.mp4"
$PY film.py --son "$SON" --st --ass "$ASS" --cible ${MO:-92} --sortie "$D/$N-sous-titres.mp4"
ffmpeg -v error -y -i "$D/$N-sous-titres.mp4" -vf "scale=1280:720:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow -crf 23 -maxrate 1700k -bufsize 3400k -profile:v high -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:a aac -b:a 128k -ar 48000 -movflags +faststart "$D/$N-whatsapp.mp4"
ls -l "$D"
