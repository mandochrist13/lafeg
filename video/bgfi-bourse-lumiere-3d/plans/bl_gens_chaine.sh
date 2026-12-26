#!/bin/bash
# bl_gens_chaine.sh <nom> … : fabrique les personnages l'un après l'autre
cd "$(dirname "$0")/.."; for n in "$@"; do plans/bl_gens_fab.sh $n; done; echo CHAINE TERMINEE >> out/bl_gens_chaine.log
