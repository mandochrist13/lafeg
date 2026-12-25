#!/bin/bash
# installer.sh : télécharge Blender 5.3.1 (empreinte vérifiée), crée l'environnement Python et rapatrie les éléments CC0 de elements.json
set -e; cd "$(dirname "$0")"; V=5.3.1; N=blender-$V-linux-x64
if [ ! -x $N/blender ]; then
  curl -fL -o $N.tar.xz https://download.blender.org/release/Blender5.3/$N.tar.xz
  curl -fL https://download.blender.org/release/Blender5.3/blender-$V.sha256 | grep $N.tar.xz | sha256sum -c -
  tar xf $N.tar.xz && rm $N.tar.xz
fi
[ -d venv ] || python3 -m venv venv; venv/bin/pip install -q -r requirements.txt
python3 -I - <<'PY'
import json, subprocess, sys
for e in json.load(open("elements.json"))["poly_haven"]:
    subprocess.run([sys.executable, "-I", "tools/ph.py", e["type"], e["id"], *([e["resolution"]] if e.get("resolution") else [])], check=True)
PY
echo "Prêt : ./ep.sh p1 120 960x402 8 pour une première épreuve."
