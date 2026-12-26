#!/bin/bash
# film_sans_annee.sh <film d'avant.mp4> <dossier de travail> : les six fichiers du film 3D complet, sans l'année 1959 (26/12/2026). Python : PY=... (numpy, opencv, pillow).
# Les images finies des plans ne sont pas dans le dépôt : on repart du film exporté sans sous-titres d'avant le changement (historique git, commit 6d8b348), on y remplace
# les images 68 à 113 de n2 (la montre) et 1 à 29 de n5 (le compteur), puis on encode comme film.py. Le son vient de son-complet/ (tools/sans_annee_son.py, déjà passé).
set -e; cd "$(dirname "$0")"; F=$(realpath "$1"); T=$(realpath -m "$2"); PY=${PY:-venv/bin/python}; D=renders; N=FEG-portrait-Kouakoua-3D-complet; mkdir -p "$T"/{n2,n5,n2_neuf,n5_neuf}
mkdir -p lib/n2 son/police; [ -f lib/n2/Gloock-Regular.ttf ] || cp donnees/polices/Gloock-Regular.ttf lib/n2/; for g in Regular Medium Bold; do [ -f son/police/HyundaiSansHeadOffice-$g.ttf ] || cp "../../public/Police Feg/Police Feg/HyundaiSansHeadOffice-$g.ttf" son/police/; done
R="scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb48"
ffmpeg -v error -y -i "$F" -vf "select='between(n,438,550)',$R" -fps_mode passthrough "$T/n2/%04d.png" & A=$!; ffmpeg -v error -y -i "$F" -vf "select='between(n,766,802)',$R" -fps_mode passthrough "$T/n5/%04d.png"; wait $A
git show 6d8b348:video/feg-portrait-3d/legendes.py > "$T/ancien.py"; $PY -B tools/sans_annee_n2.py "$T/n2" "$T/n2_neuf" > "$T/n2.txt"; $PY -B tools/sans_annee_n5.py "$T/n5" "$T/n5_neuf" "$T/ancien.py" > "$T/n5.txt"
[ $(ls "$T"/n2_neuf/*.png | wc -l) = 46 ] && [ $(ls "$T"/n5_neuf/*.png | wc -l) = 29 ]
ENT=(-i "$F" -framerate 24 -start_number 68 -i "$T/n2_neuf/%04d.png" -framerate 24 -start_number 1 -i "$T/n5_neuf/%04d.png")
P="scale=out_color_matrix=bt709:in_range=pc:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,setpts=PTS-STARTPTS"; t() { echo "[$1]trim=start_frame=$2:end_frame=$3,setpts=PTS-STARTPTS,setsar=1[$4]"; }
GR="[0:v]split=3[x][y][z];$(t x 0 505 a);$(t y 551 766 c);$(t z 795 1908 e);[1:v]$P[b];[2:v]$P[d];[a][b][c][d][e]concat=n=5:v=1:a=0,fps=24"
K=$($PY -c "print(int((${MO:-92}*8e6*.992/79.5-256e3)/1000))"); C="-preset slow -profile:v high -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -b:v ${K}k -maxrate $((K*22/10))k -bufsize $((K*3))k"
coder() { # <sous-titres ou rien> <son> <sortie>
  local g="$GR${1:+,subtitles=$1:fontsdir=son/police}[v]" p="$T/passe_$(basename "$3" .mp4)"
  ffmpeg -v error -y "${ENT[@]}" -filter_complex "$g" -map "[v]" -c:v libx264 $C -passlogfile "$p" -pass 1 -an -f null -
  ffmpeg -v error -y "${ENT[@]}" -i "$2" -filter_complex "$g" -map "[v]" -map 3:a -c:v libx264 $C -passlogfile "$p" -pass 2 -af apad -c:a aac -b:a 256k -ar 48000 -t 79.5 -movflags +faststart "$T/$(basename "$3")"; mv "$T/$(basename "$3")" "$3"; }
leger() { ffmpeg -v error -y -i "$1" -vf "scale=1280:720:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow -crf 23 -maxrate 1700k -bufsize 3400k -profile:v high -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:a aac -b:a 128k -ar 48000 -movflags +faststart "$2"; }
S=son-complet; coder "" $S/pistes/mixage.flac $D/$N.mp4 & A=$!; coder $S/soustitres.ass $S/pistes/mixage.flac $D/$N-sous-titres.mp4; wait $A
ffmpeg -v error -y -i $D/$N.mp4 -i $S/variante/mixage.flac -map 0:v -map 1:a -c:v copy -af apad -c:a aac -b:a 256k -ar 48000 -t 79.5 -movflags +faststart $D/$N-variante-prudente.mp4
coder $S/variante/soustitres.ass $S/variante/mixage.flac $D/$N-variante-prudente-sous-titres.mp4
leger $D/$N-sous-titres.mp4 $D/$N-whatsapp.mp4 & leger $D/$N-variante-prudente-sous-titres.mp4 $D/$N-variante-prudente-whatsapp.mp4; wait; ls -l $D/$N*
