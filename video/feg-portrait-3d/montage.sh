#!/bin/bash
# montage.sh <dossier des plans finis> <son.wav> <sortie.mp4> [sous-titres.ass] : assemble les 588 images (24 i/s) et la piste son ; sous-titres incrustés si on en donne ; la mention de la carte (son/mention.ass) est sur toutes les versions
# attend <dossier>/p1/fini_0001.png … p1 1-120, p2 1-90, p3 1-132, p4 1-108, p5 1-138
set -e; cd "$(dirname "$0")"; [ -e son/police ] || ln -s "../../../public/Police Feg/Police Feg" son/police   # police de la FEG, rangée dans public/
F=$(realpath "$1"); W=$(realpath "$2"); O=$3; ST="subtitles=son/mention.ass${4:+,subtitles=$4:fontsdir=son/police}"; T=$(mktemp -d); n=0
for s in p1:120 p2:90 p3:132 p4:108 p5:138; do p=${s%%:*}; k=${s##*:}
  for i in $(seq 1 $k); do n=$((n+1)); a=$(printf "%s/%s/fini_%04d.png" "$F" $p $i); [ -f "$a" ] || { echo "image absente : $a"; exit 2; }; ln -s "$a" $(printf "%s/%05d.png" $T $n); done; done
echo "$n images"
ffmpeg -v error -y -framerate 24 -i $T/%05d.png -i "$W" -map 0:v -map 1:a -vf "$ST,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 14 -profile:v high -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:a aac -b:a 256k -ar 48000 -movflags +faststart -t 24.5 "$O"
rm -r $T; ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration -of csv=p=0 "$O"
