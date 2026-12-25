#!/bin/bash
# finition d'épreuves puis aperçus 1600x670 : n10b_vue.sh <images> <dossier des EXR> <suffixe>
cd "$(dirname "$0")/.."; venv/bin/python tools/fini.py n10b $1 $2 $2 | grep FINI
venv/bin/python - $1 $2 $3 <<'P'
import cv2,sys
for f in sys.argv[1].split(','):
    a=cv2.imread('%s/fini_%04d.png'%(sys.argv[2],int(f)))[138:942]; cv2.imwrite('epreuves/n10b/reprise2/%s%s.jpg'%(sys.argv[3],f),cv2.resize(a,(1600,670),interpolation=cv2.INTER_AREA),[1,93])
P
