# place.sh : à sourcer au début d'une épreuve. File d'attente dans l'ordre d'arrivée : on prend un ticket, le plus ancien prend la première des 3 places de Blender qui se libère (rendue à la fin du script), puis on attend 3,5 Go libres.
# la priorité « nice » ne joue qu’à l’intérieur d’une session : c’est le groupe entier qu’il faut avancer (épreuves) ou reculer (calculs longs)
echo -4 > /proc/$$/autogroup 2>/dev/null
_d="$PWD/.places"; mkdir -p "$_d/t"; _t="$(date +%s%N)-$$"; : > "$_d/t/$_t"
while :; do
  for _f in "$_d"/t/*; do [ -d "/proc/${_f##*-}" ] || rm -f "$_f"; done
  if [ "$(ls "$_d/t" | head -1)" = "$_t" ]; then for _k in 1 2 3; do exec 9>"$_d/$_k"; flock -n 9 && break 2; done; fi
  sleep .5
done
rm -f "$_d/t/$_t"
while [ "$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)" -lt 4300 ]; do sleep 1; done
