# place.sh : à sourcer au début d'une épreuve. Prend une des 3 places de Blender (rendue à la fin du script) et attend 3,5 Go libres.
_d="$PWD/.places"; mkdir -p "$_d"
while :; do for _k in 1 2 3; do exec 9>"$_d/$_k"; flock -n 9 && break 2; done; sleep .5; done
while [ "$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)" -lt 3500 ]; do sleep 1; done
