#!/bin/bash
# mémoire de crête du Blender de n3 (Go), écrite dans out/n3_mem.txt ; s'arrête après l'épreuve
M=0; for i in $(seq 900); do R=$(ps -eo rss,args | awk '/blender-5.*plans\/n3.py/ && !/awk|timeout/{if($1>m)m=$1}END{print m+0}'); [ "$R" -gt "$M" ] && M=$R && echo $M > "$(dirname "$0")/../out/n3_mem.txt"; [ "$M" -gt 0 ] && [ "$R" = 0 ] && break; sleep 1; done
