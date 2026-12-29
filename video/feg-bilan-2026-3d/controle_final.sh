#!/bin/bash
# controle_final.sh <plan> <a-b> : après la finition d'un plan : toutes les images présentes et de bonne taille, régularité (regul.py), scintillement (clignotements.py), planche de 12 images, bandes « juste avant / juste après » les coupes, extrait vidéo. Tout va dans out/qualite/<plan>/
cd "$(dirname "$0")"; P=$1; A=${2%-*}; Z=${2#*-}; D=fini/$P; O=out/qualite/$P; mkdir -p $O; m=0
for i in $(seq $A $Z); do f=$(printf $D/fini_%04d.png $i); [ -s $f ] || { echo "MANQUE $f"; m=1; }; done; [ $m = 0 ] || exit 2
( venv/bin/python - $D $A $Z <<'PY'
import sys, cv2, numpy as np, hashlib
D, a, z = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); H = {}; pb = []
for f in range(a, z + 1):
    im = cv2.imread("%s/fini_%04d.png" % (D, f)); 
    if im is None or im.shape != (1080, 1920, 3): pb.append("%d illisible ou mauvaise taille" % f); continue
    if im[:136].max() > 3 or im[944:].max() > 3: pb.append("%d bandes non noires" % f)
    k = hashlib.md5(cv2.resize(im[138:942], (480, 201), interpolation=cv2.INTER_AREA).tobytes()).hexdigest()
    if k in H: pb.append("%d identique à %d" % (f, H[k]))
    H[k] = f
print("images %d-%d :" % (a, z), "bien" if not pb else " ; ".join(pb[:12]))
PY
) > $O/images.txt 2>&1 &
venv/bin/python tools/regul.py $D $A-$Z -v > $O/regul.txt 2>&1 &
venv/bin/python tools/clignotements.py $D 24 > $O/clignotements.txt 2>&1 &
venv/bin/python tools/filets.py $D $A-$Z > $O/bords.txt 2>&1 &      # filets d'un pixel au ras de l'image
wait
L=""; for k in 0 1 2 3 4 5 6 7 8 9 10 11; do L="$L $(printf $D/fini_%04d.png $((A + (Z - A) * k / 11)))"; done; venv/bin/python tools/vue.py $O/planche.jpg 940 $L > /dev/null
ffmpeg -v error -y -framerate 24 -start_number $A -i $D/fini_%04d.png -frames:v $((Z - A + 1)) -vf "crop=1920:804:0:138,scale=960:402" -pix_fmt yuv420p -c:v libx264 -preset veryfast -crf 20 $O/clip.mp4
cat $O/images.txt; head -4 $O/regul.txt; tail -3 $O/clignotements.txt; cat $O/bords.txt; echo "planche : $O/planche.jpg"
