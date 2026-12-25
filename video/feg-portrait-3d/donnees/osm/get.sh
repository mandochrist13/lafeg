#!/bin/bash
# get.sh <requete> <sortie> : Overpass, petit volume, plusieurs miroirs
UA="map-data-fetch/1.0 (low volume)"
for i in 1 2 3 4 5 6; do
 for M in https://maps.mail.ru/osm/tools/overpass/api/interpreter https://overpass-api.de/api/interpreter https://overpass.private.coffee/api/interpreter; do
  code=$(curl -sS -m 300 -A "$UA" --data-urlencode "data@$1" -o "$2.part" -w "%{http_code}" "$M" 2>/dev/null)
  if [ "$code" = 200 ] && python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if len(d["elements"])>0 and "remark" not in d else 1)' "$2.part"; then mv "$2.part" "$2"; echo "OK $M $(stat -c %s $2)"; exit 0; fi
  echo "essai $i $M -> $code $(head -c 160 $2.part | tr '\n' ' ')"; sleep 6
 done
done
echo ECHEC
