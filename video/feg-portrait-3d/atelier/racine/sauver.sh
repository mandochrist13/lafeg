#!/bin/bash
# sauver.sh "<message>" : copie les plans, fiches, outils, sons et l'atelier (dossier provisoire atelier/) dans le dépôt, puis commit et push. Un seul à la fois.
B=/tmp/claude-0/s/484716051818/scratchpad/b3d; R=/home/user/lafeg/video/feg-portrait-3d; exec 7>$B/out/.sauver; flock -w 120 7 || { echo "déjà en cours"; exit 0; }; set -e
cp $B/fiches/*.md $R/fiches/; cp $B/SPEC3D-complet.md $R/SPEC-complet.md; cp $B/audio/index*.json $B/audio/LICENCES.md $R/atelier/ 2>/dev/null || true; cp $B/legendes.py $R/; cp $B/son2/{mix,voix,musique,soustitres,sons_neufs}.py $B/son2/*.json $B/son2/*.ass $B/son2/*.srt $R/son-complet/ 2>/dev/null || true
for p in n1 n2 n3 n4 n5 n6 n7 n8 n9a n9b n9c n10 n10b; do for f in $B/plans/$p.py $B/plans/${p}_*.py $B/plans/${p}_*.c $B/plans/${p}_*.sh $B/plans/$p.md; do [ -f "$f" ] && cp "$f" $R/plans/; done; done
cp $B/{ep,bout,place,film_livrer}.sh $B/film.py $R/
A=$R/atelier; mkdir -p $A/{racine,tools,flux,out,livraison,plans,file}; cp $B/*.sh $B/*.py $B/*.md $A/racine/ 2>/dev/null || true; cp $B/tools/*.{py,json} $A/tools/; cp $B/flux/*.js $A/flux/; cp $B/out/*.md $B/out/*.py $B/out/*.sh $A/out/ 2>/dev/null || true
cp $B/livraison/* $A/livraison/ 2>/dev/null || true; cp $B/plans/*.{py,md,sh,c} $A/plans/ 2>/dev/null || true; cp $B/file/journal.txt $B/file/fait/*.sh $A/file/ 2>/dev/null || true; (cd $B/lib && find . -type f -size +20k -printf '%s %p\n' | sort -k2) > $A/fichiers_lib.txt
[ $R/son-complet/voix.flac -nt $B/son2/voix.wav ] || ffmpeg -v error -y -i $B/son2/voix.wav -c:a flac $R/son-complet/voix.flac; cmp -s $B/son2/musique.flac $R/son-complet/musique.flac || cp $B/son2/musique.flac $R/son-complet/
cd /home/user/lafeg; git add video/feg-portrait-3d; git diff --cached --quiet && { echo "rien de nouveau"; exit 0; }
G=$(git diff --cached --name-only -z | xargs -0 -I{} sh -c '[ -f "{}" ] && [ $(stat -c %s "{}") -gt 45000000 ] && echo "{}"' || true); [ -z "$G" ] || { echo "trop gros : $G"; exit 1; }
git commit -q -m "$1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01DhKWu9skJzqQVzgMwtQ5NB"; for i in 1 2 3 4; do git push -q -u origin claude/bold-tesla-4ih0ae && break || sleep $((2**i)); done; git log --oneline | head -1; git status -sb | head -1; du -sh $R $A | tr '\n' ' '
