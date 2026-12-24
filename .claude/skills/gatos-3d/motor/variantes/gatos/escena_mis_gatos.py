# -*- coding: utf-8 -*-
"""Los cuatro en su sala. Dentro de Blender:  -P escena_mis_gatos.py -- --salida CARPETA [--escala .6] [--samples 8] [--frames 0-149] [--solo K]"""
import bpy, sys, os, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comun3d, mis_gatos as MG, mi_casa  # noqa: E402
FPS = 30; T = 6.0; N = 180


def ss(a, b, x): u = min(1.0, max(0.0, (x - a) / (b - a))); return u * u * (3 - 2 * u)
def pul(t, a, b, c, d): return ss(a, b, t) * (1 - ss(c, d, t))
def par(t, *cs): return max([0] + [pul(t, c - .09, c, c, c + .10) for c in cs])
def habla(t, a, b): return pul(t, a, a + .08, b - .12, b) * (.45 + .55 * abs(math.sin((t - a) * 11)))


GESTOS = {                                                    # Kitty dormita, Pancho pide jugar, Moni come y mira a todos, Kibi está feliz
    'K': lambda t: dict(parpado=max(.56, .56 + .44 * pul(t, .8, 1.5, 2.6, 2.9), par(t, 4.6)) - .40 * pul(t, 2.8, 3.0, 4.2, 4.9), mira=(-.5 * pul(t, 2.9, 3.2, 4.2, 4.8), -.7 * pul(t, 2.9, 3.2, 4.2, 4.8) - .25), cola=.8),
    'P': lambda t: dict(parpado=par(t, .7, 3.9), pata=(0, .75 * pul(t, 1.6, 1.9, 2.7, 3.0)), hab=habla(t, 1.7, 2.6), mira=(.45 * pul(t, 1.2, 1.5, 3.4, 3.8), .6 * pul(t, 1.2, 1.5, 3.4, 3.8)), cola=1.5),
    'M': lambda t: dict(parpado=par(t, 1.1, 2.2, 4.9), mira=(-.75 * pul(t, 2.0, 2.2, 3.2, 3.4) + .5 * pul(t, 4.0, 4.15, 4.5, 4.7), 0), orejas=.35 * pul(t, 2.1, 2.3, 3.2, 3.5), cola=1.8),
    'B': lambda t: dict(parpado=max(par(t, 1.9), pul(t, 3.7, 4.0, 4.6, 4.95)), ladeo=.24 * pul(t, .5, .9, 2.0, 2.5) - .20 * pul(t, 3.3, 3.8, 5.0, 5.5), amasa=pul(t, 2.4, 2.8, 5.2, 5.8), hab=habla(t, 4.95, 5.35)),
}


def preparar(escala, samples):
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
    sc = bpy.context.scene
    for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: sc.render.engine = e; break
        except Exception: pass
    for k, v in (('taa_render_samples', samples), ('use_shadows', True), ('use_raytracing', False), ('shadow_ray_count', 1), ('shadow_step_count', 4)):
        try: setattr(sc.eevee, k, v)
        except Exception: pass
    r = sc.render; r.resolution_x = int(1080 * escala) // 2 * 2; r.resolution_y = int(1920 * escala) // 2 * 2; r.resolution_percentage = 100; r.fps = FPS
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; sc.view_settings.view_transform = 'Standard'; return sc


def luz(sc):
    w = sc.world or bpy.data.worlds.new('mundo'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = comun3d.hex_rgb('#FFF6EA'); bg.inputs[1].default_value = .50
    def l(tipo, e, loc, rot, col, tam=4, ang=16):
        d = bpy.data.lights.new('luz', tipo); d.energy = e; d.color = col
        if tipo == 'SUN': d.angle = math.radians(ang)
        else: d.size = tam; d.use_shadow = False
        o = bpy.data.objects.new('luz', d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = [math.radians(x) for x in rot]
    l('SUN', 2.3, (0, 0, 5), (50, 0, -30), (1, .96, .90)); l('AREA', 170, (-2.0, -6.0, 3.0), (72, 0, -18), (1, .98, .95), 5); l('AREA', 170, (3.4, 1.2, 4.6), (-50, 40, 0), (.86, .92, 1), 2.5)


def fijar():
    """Vuelve malla real el pelo y junta lo que no se mueve: dibuja mucho más rápido."""
    for ng in bpy.data.node_groups:                                # mechones de 3 caras y sin tapa: se ven igual y pesan mucho menos
        for n in ng.nodes:
            if n.bl_idname == 'GeometryNodeMeshCone':
                n.inputs['Vertices'].default_value = 3
                try: n.fill_type = 'NONE'
                except Exception:
                    if 'Fill Type' in n.inputs: n.inputs['Fill Type'].default_value = 'None'
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); obs = [o for o in bpy.data.objects if o.type == 'MESH' and o.modifiers]
    nuevas = [(o, bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)) for o in obs]
    for o, m in nuevas: o.modifiers.clear(); o.data = m
    print('CARAS', sum(len(m.polygons) for _, m in nuevas), flush=True)
    q = [o for o in bpy.data.objects if o.name.startswith(('piedra', 'tabla'))]
    if q:
        bpy.ops.object.select_all(action='DESELECT')
        for o in q: o.select_set(True)
        bpy.context.view_layer.objects.active = q[0]; bpy.ops.object.join()


def main():
    a = sys.argv[sys.argv.index('--') + 1:]; ap = argparse.ArgumentParser(); ap.add_argument('--salida', required=True); ap.add_argument('--escala', type=float, default=.6); ap.add_argument('--samples', type=int, default=8)
    ap.add_argument('--frames', default='0-%d' % (N - 1)); ap.add_argument('--paso', type=int, default=1); ap.add_argument('--solo', default=''); o = ap.parse_args(a); sc = preparar(o.escala, o.samples)
    luz(sc); mi_casa.pared(); mi_casa.piso(); G = []
    if o.solo: G = [MG.construir(o.solo, (0, -.6, .03))]; mz, d = 1.12 * MG.GATOS[o.solo]['tam'] + .1, 5.4
    else:
        z = mi_casa.torre(); mz, d = 2.35, 10.6
        G = [MG.construir(g, l, a, detalle=.55) for g, l, a in (('K', (0, 1.30, z), 0), ('P', (-1.12, -.45, .035), .12), ('M', (1.12, -.45, .035), -.12), ('B', (0, -1.15, .035), 0))]
    fijar()
    cd = bpy.data.cameras.new('cam'); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.lens = 50; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    mira = comun3d.vacio('mira', (0, 0, mz)); tr = cam.constraints.new('TRACK_TO'); tr.target = mira; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
    x, y = map(int, o.frames.split('-'))
    for f in range(x, y + 1, o.paso):
        t = f / FPS; k = .5 - .5 * math.cos(2 * math.pi * t / T); cam.location = (.25 * math.sin(2 * math.pi * t / T), -(d - .7 * k * (not o.solo)), mz + .25); cam.keyframe_insert('location', frame=f)
        for p in G: MG.posar(p, f, FPS, T, GESTOS[p['g']])
    sc.frame_start, sc.frame_end, sc.frame_step = x, y, o.paso; os.makedirs(o.salida, exist_ok=True); sc.render.filepath = os.path.join(o.salida, 'f_'); bpy.ops.render.render(animation=True)


main()
