#!/bin/bash
# bl_gens_voir.sh <noms,séparés> <images> [NUIT 0|1] [taille] [échantillons] : épreuve + planche epreuves/bl_gens/<noms>_<nuit>.jpg
cd "$(dirname "$0")/.."; export QUI=$1 NUIT=${3:-0}; flock epreuves/bl_gens/.vue ./ep.sh bl_gens_vue $2 ${4:-480x700} ${5:-20}; L=""; for i in ${2//,/ }; do L="$L epreuves/bl_gens_vue/fini_$(printf %04d $i).png"; done
venv/bin/python - $1_$3${SUF} $L <<'P'
import sys, cv2, numpy as np
A = [cv2.imread(p) for p in sys.argv[2:]]; A = [a for a in A if a is not None]; B = []
for a in A:                                                 # la finition étire l'image dans un cadre 1920 × 804 : on la remet à ses proportions
    b = a[138:942]; B.append(b)
import json, os
w, h = json.load(open("epreuves/bl_gens_vue/cams.json"))[str(int(sys.argv[2][-8:-4]))]["res"]; H = 700; W = int(round(H * w / h)); B = [cv2.resize(b, (W, H), interpolation=cv2.INTER_AREA) for b in B]
cv2.imwrite("epreuves/bl_gens/%s.jpg" % sys.argv[1].replace(",", "+")[:80], np.concatenate(B, 1), [cv2.IMWRITE_JPEG_QUALITY, 92])
P
grep -E "IMAGE|rror|INFO" out/bl_gens_vue.log | tail -14
