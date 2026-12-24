# -*- coding: utf-8 -*-
"""Escena de la DEMO (se corre dentro de Blender):
    blender -b --factory-startup -P escena_demo.py -- --salida CARPETA [--escala 1] [--samples 16] [--frames 0-239] [--sin-pelo]

Arma la sala + el gatito, anima 8 s (240 cuadros, loop) y renderiza PNG por cuadro en CARPETA/f_0000.png.
"""
import bpy, sys, os, math, argparse

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import comun3d, gato, sala  # noqa: E402

FPS, T = 30, 8.0
N = int(FPS * T)


def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--salida', required=True)
    ap.add_argument('--escala', type=float, default=1.0)
    ap.add_argument('--samples', type=int, default=16)
    ap.add_argument('--frames', default='0-%d' % (N - 1))
    ap.add_argument('--paso', type=int, default=1)
    ap.add_argument('--sin-pelo', action='store_true')
    return ap.parse_args(a)


def ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def camara_en(t):
    """Empuje lento hacia la cara (0.3→5.6 s) y regreso al encuadre inicial (5.6→7.95 s) para el loop."""
    k = ss(0.3, 5.6, t) * (1 - ss(5.6, 7.95, t))
    d = 8.0 + (4.9 - 8.0) * k            # distancia
    zc = 1.30 + (1.52 - 1.30) * k        # altura de cámara (baja, a la altura del gato)
    zo = 2.05 + (1.98 - 2.05) * k        # a dónde mira
    return (0.0, -d, zc), (0.0, 0.0, zo)


def main():
    o = args()
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    sc = bpy.context.scene
    for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try:
            sc.render.engine = eng
            break
        except Exception:
            pass
    try:
        sc.eevee.taa_render_samples = o.samples
    except Exception:
        pass
    for k, v in (('use_shadows', True), ('use_raytracing', False), ('shadow_ray_count', 2), ('shadow_step_count', 4)):
        try:
            setattr(sc.eevee, k, v)
        except Exception:
            pass
    sc.render.resolution_x = int(1080 * o.escala)
    sc.render.resolution_y = int(1920 * o.escala)
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.compression = 15
    sc.view_settings.view_transform = 'Standard'
    try:
        sc.view_settings.look = 'None'
    except Exception:
        pass
    sc.render.film_transparent = False

    sala.sala()
    sala.luz_de_dia()
    p = gato.construir('cafe', pelo=not o.sin_pelo)

    cam_d = bpy.data.cameras.new('cam')
    cam_d.lens = 50
    cam_d.sensor_fit = 'VERTICAL'
    cam_d.sensor_height = 36
    cam_d.dof.use_dof = True
    cam_d.dof.aperture_fstop = 3.2
    cam = bpy.data.objects.new('cam', cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    obj_mira = comun3d.vacio('mira', (0, 0, 1.9))
    tr = cam.constraints.new('TRACK_TO')
    tr.target = obj_mira
    tr.track_axis = 'TRACK_NEGATIVE_Z'
    tr.up_axis = 'UP_Y'
    foco = comun3d.vacio('foco', (0, -0.45, 1.45))
    cam_d.dof.focus_object = foco

    a, b = (int(x) for x in o.frames.split('-'))
    for f in range(0, N):
        t = f / FPS
        pos, mira = camara_en(t)
        cam.location = pos; cam.keyframe_insert('location', frame=f)
        obj_mira.location = mira; obj_mira.keyframe_insert('location', frame=f)
        gato.animar(p, f, FPS, T)
    sc.frame_start, sc.frame_end, sc.frame_step = a, b, o.paso
    os.makedirs(o.salida, exist_ok=True)
    sc.render.filepath = os.path.join(o.salida, 'f_')
    sc.render.use_file_extension = True
    bpy.ops.render.render(animation=True)


main()
