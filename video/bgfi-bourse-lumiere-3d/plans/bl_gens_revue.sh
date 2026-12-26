#!/bin/bash
# bl_gens_revue.sh <noms,séparés> <vues> [nuits "0 1"] [taille] [échantillons] : un seul lancement pour plusieurs personnages → epreuves/bl_gens/<nom>_<nuit>.jpg
cd "$(dirname "$0")/.."; export QUI=$1; N=${3:-0 1}; I=""; i=0; for q in ${1//,/ }; do for n in $N; do for v in ${2//,/ }; do I="$I,$((i * 100 + n * 10 + v))"; done; done; i=$((i + 1)); done
exec 7>epreuves/bl_gens/.revue; flock 7; ./ep.sh bl_gens_revue ${I#,} ${4:-480x700} ${5:-16}
i=0; for q in ${1//,/ }; do for n in $N; do L=""; for v in ${2//,/ }; do L="$L epreuves/bl_gens_revue/fini_$(printf %04d $((i * 100 + n * 10 + v))).png"; done
venv/bin/python - $q"_"$n $L <<'P'
import sys, cv2, numpy as np, json
A = [(p, cv2.imread(p)) for p in sys.argv[2:]]; C = json.load(open("epreuves/bl_gens_revue/cams.json")); B = []
for p, a in A:
    if a is None: continue
    w, h = C[str(int(p[-8:-4]))]["res"]; b = a[138:942] if a.shape[0] >= 1000 else a; B.append(cv2.resize(b, (int(round(700 * w / h)), 700), interpolation=cv2.INTER_AREA))
if B: cv2.imwrite("epreuves/bl_gens/%s.jpg" % sys.argv[1], np.concatenate(B, 1), [cv2.IMWRITE_JPEG_QUALITY, 92])
P
done; i=$((i + 1)); done; grep -E "IMAGE|rror|INFO" out/bl_gens_revue.log | tail -40
