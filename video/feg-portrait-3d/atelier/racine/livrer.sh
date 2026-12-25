#!/bin/bash
# livrer.sh [dossier] : les trois fichiers livrés (référence, sous-titrée, WhatsApp) à partir de fini/ et du mixage. SON=<fichier> pour un autre mixage.
set -e; cd "$(dirname "$0")"; D=${1:-renders}; N=FEG-portrait-Kouakoua-3D; SON=${SON:-son/pistes/mixage.flac}; mkdir -p "$D"
./montage.sh fini "$SON" "$D/$N.mp4"
./montage.sh fini "$SON" "$D/$N-sous-titres.mp4" son/soustitres.ass
ffmpeg -v error -y -i "$D/$N-sous-titres.mp4" -vf "scale=1280:720:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow -crf 21 -profile:v high -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:a aac -b:a 128k -ar 48000 -movflags +faststart "$D/$N-whatsapp.mp4"
ls -l "$D"
