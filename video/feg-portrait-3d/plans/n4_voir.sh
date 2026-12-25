#!/bin/bash
# n4_voir.sh <images…> : assemble les images finies de epreuves/n4 (sans bandes) dans out/n4_vues/voir.jpg
cd /tmp/claude-0/s/484716051818/scratchpad/b3d; venv/bin/python - "$@" <<'P'
import cv2,numpy as np,sys
im=[cv2.imread("epreuves/n4/fini_%04d.png"%int(f))[138:942] for f in sys.argv[1:]]
for f,i in zip(sys.argv[1:],im): print(f,"moyenne",i.mean((0,1))[::-1].round(),"médiane %.3f"%(np.median(i.max(2))/255))
cv2.imwrite("out/n4_vues/voir.jpg",np.vstack([cv2.resize(i,(1440,603),interpolation=cv2.INTER_AREA) for i in im]),[1,92])
P
