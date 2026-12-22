S=/tmp/claude-0/s/686452549472/scratchpad; V=~/.claude/skills/diorama-animal/motor/variantes/burro
python3 - <<'P'
S='/tmp/claude-0/s/686452549472/scratchpad/'; c=open(S+'cu_c.py').read().split('if OPT.get("chequeo")')[0]
open('/root/.claude/skills/diorama-animal/motor/variantes/burro/escena_estilos.py','w').write(''.join(open(S+f).read() for f in('fr_cab.py','cu_a.py','cu_b.py','cu_l.py'))+c+open(S+'es3d.py').read())
P
mkdir -p $S/est; for e in "$@"; do ~/.club-videos/blender-py/blender -b --factory-startup --python-exit-code 1 -P $V/escena_estilos.py -- /home/user/Alex/mis-videos/curry $S/est --estilo $e 2>&1 | grep "LISTO\|Error\|line"; done
