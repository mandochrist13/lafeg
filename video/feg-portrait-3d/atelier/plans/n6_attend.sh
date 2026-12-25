#!/bin/bash
# attend la fin d'une épreuve (48 s au plus) : n6_attend.sh <journal> 
for i in $(seq 47); do [ "$1" -nt plans/n6_debut ] && grep -q ^TERMINE "$1" && break; sleep 1; done; tail -${2:-8} "$1"; ls .places/t | wc -l
