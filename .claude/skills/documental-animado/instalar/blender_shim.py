#!/usr/bin/env python3
"""Lanzador «blender» para la nube o un Linux sin Blender instalado.

Blender oficial como módulo de Python (paquete «bpy» de PyPI) + este lanzador, que entiende las mismas
opciones que usan las skills:  blender -b [--factory-startup] [--python-exit-code N] [archivo.blend]
                                       [-P script.py | --python-expr "código"] [-- argumentos del script]
También responde a «blender --version». Sin tarjeta de video renderiza con la CPU (Mesa): funciona igual, más lento.
"""
import os, runpy, sys, traceback

args = sys.argv[1:]
if "--version" in args or "-v" in args:
    import bpy
    print("Blender", bpy.app.version_string)
    sys.exit(0)

antes = args[:args.index("--")] if "--" in args else list(args)
script = expr = blend = None
codigo_error = 0
fabrica = False
i = 0
while i < len(antes):
    a = antes[i]
    if a in ("-b", "--background", "-noaudio", "--noaudio", "-d", "--debug", "--disable-autoexec", "-y", "--enable-autoexec"):
        pass
    elif a == "--factory-startup":
        fabrica = True
    elif a == "--python-exit-code":
        i += 1; codigo_error = int(antes[i])
    elif a in ("-P", "--python"):
        i += 1; script = antes[i]
    elif a == "--python-expr":
        i += 1; expr = antes[i]
    elif a in ("-E", "--engine", "-t", "--threads", "-o", "--render-output", "-F", "--render-format", "-f", "--render-frame",
               "-s", "--frame-start", "-e", "--frame-end", "-a", "--render-anim"):
        print(f"(blender_shim: la opción {a} no se usa aquí; la hace el script)", file=sys.stderr)
        if a not in ("-a", "--render-anim"): i += 1
    elif a.lower().endswith(".blend"):
        blend = a
    i += 1

import bpy  # noqa: E402

if blend:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
elif fabrica:
    bpy.ops.wm.read_factory_settings(use_empty=False)

sys.argv = ["blender"] + args          # los scripts leen sys.argv[sys.argv.index("--") + 1:]
try:
    if expr:
        exec(compile(expr, "<python-expr>", "exec"), {"__name__": "__main__", "bpy": bpy})
    if script:
        runpy.run_path(os.path.abspath(script), run_name="__main__")
except SystemExit:
    raise
except Exception:
    traceback.print_exc()
    sys.exit(codigo_error)
