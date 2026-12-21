# fr.sh <salida> <escala> <samples> <frames>
S=/tmp/claude-0/s/686452549472/scratchpad; V=~/.claude/skills/diorama-animal/motor/variantes/burro
cat $S/fr_cab.py $S/franken_cuerpo.py > $V/escena_frankenstein.py
~/.club-videos/blender-py/blender -b --factory-startup --python-exit-code 1 -P $V/escena_frankenstein.py -- /home/user/Alex/mis-videos/frankenstein "$1" --escala $2 --samples $3 --frames $4 $5 $6 $7 $8 2>&1 | grep -v "EGL\|use_nodes\|Warn"
