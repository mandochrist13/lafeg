#!/bin/bash
# plans/n3_voir.sh <dossier epreuves> <images> : finition dans epreuves/n3_essais/f, sans toucher aux épreuves (aucun calcul Blender)
cd "$(dirname "$0")/.."; mkdir -p epreuves/n3_essais/f; venv/bin/python tools/fini.py n3 $2 epreuves/$1 epreuves/n3_essais/f
