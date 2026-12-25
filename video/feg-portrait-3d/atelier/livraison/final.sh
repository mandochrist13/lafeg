#!/bin/bash
# final.sh : les trois fichiers livrés (référence, sous-titrée, WhatsApp) à partir de fini/ et du son
set -e; cd "$(dirname "$0")/.."; D=${1:-out/livraison}; N=FEG-portrait-Kouakoua-3D; mkdir -p $D
venv/bin/python son/mix.py --musique audio-work/edits24/epicvista_24s5.wav --sortie out/son_epic.wav --pistes out/pistes_epic
./montage.sh fini out/son_epic.wav $D/$N.mp4
./montage.sh fini out/son_epic.wav $D/$N-sous-titres.mp4 son/soustitres.ass
ffmpeg -v error -y -i $D/$N-sous-titres.mp4 -vf "scale=1280:720:flags=lanczos" -c:v libx264 -preset slow -crf 24 -profile:v high -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:a aac -b:a 128k -ar 48000 -movflags +faststart $D/$N-whatsapp.mp4
ls -la $D
