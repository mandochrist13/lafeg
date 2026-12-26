#!/bin/bash
# apres.sh "<ligne exacte de out/file_bf.txt>" "<commande>" : attend que ce rendu soit terminé dans la file des rendus finaux, puis lance la commande (finition, rangement).
cd "$(dirname "$0")"; until grep -qxF -- "$1" out/file_bf_fait.txt; do sleep 5; done; exec bash -c "$2"
