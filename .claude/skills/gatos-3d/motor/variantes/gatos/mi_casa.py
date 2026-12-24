# -*- coding: utf-8 -*-
"""La sala de casa en 3D: pared de piedritas café/crema/gris y la torre gris con cueva, poste de cuerda y bolita."""
import bpy, math, random
from comun3d import mate, pelaje, con_pelo, rayas, caja_redonda, cilindro, esfera, vacio


def pared(y=2.6, semilla=4):
    r = random.Random(semilla); cols = ('#E4D3B8', '#DCC7A5', '#D2B68F', '#EADFCB', '#B88D64', '#A06D4B', '#A39A94', '#DDCBAE'); ms = [mate('piedra_%d' % i, c, rough=.95, spec=.1) for i, c in enumerate(cols)]
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, y + .12, 8), rotation=(math.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(mate('junta', '#EFE6D8', rough=.95))
    bpy.ops.mesh.primitive_cube_add(size=1); molde = bpy.context.active_object; malla = {}
    for i, m in enumerate(ms):
        d = molde.data.copy(); d.materials.clear(); d.materials.append(m); malla[i] = d
    bpy.data.objects.remove(molde); z = .30
    while z < 8.6:
        h = r.choice((.15, .19, .25)); x = -4.4 - r.random()
        while x < 4.4:
            a = r.uniform(.5, 1.7); i = r.choices(range(8), (5, 5, 4, 5, 2, 1, 2, 4))[0]; o = bpy.data.objects.new('piedra', malla[i]); bpy.context.scene.collection.objects.link(o)
            g = r.uniform(.10, .20); o.scale = (a - .02, g, h - .02); o.location = (x + a / 2, y + .1 - g / 2, z + h / 2); b = o.modifiers.new('b', 'BEVEL'); b.width = .02; b.segments = 2; x += a
        z += h
    caja_redonda('zoclo', (0, y - .06, .15), (12, .12, .30), mate('zoclo', '#FBF6EC'), radio=.03, seg=2)


def piso():
    r = random.Random(2); ms = [mate('tabla_%d' % i, c, rough=.6) for i, c in enumerate(('#C58B5E', '#BC8154', '#CD9468'))]
    for i in range(12):
        caja_redonda('tabla', (0, 2.4 - i * .8, -.05), (14, .78, .1), r.choice(ms), radio=.012, seg=2)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1, depth=.03, location=(0, -.55, .02)); o = bpy.context.active_object; o.scale = (2.55, 1.35, 1); o.data.materials.append(mate('tapete', '#E8748A', rough=.95))
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1, depth=.034, location=(0, -.55, .022)); o = bpy.context.active_object; o.scale = (2.2, 1.10, 1); o.data.materials.append(mate('tapete2', '#F6A9B5', rough=.95))


def torre(x=0, y=1.35):
    """Devuelve la altura de la cama de arriba."""
    gris = pelaje('torre', '#8F8A9C', '#8F8A9C', '#8F8A9C', rayas_fuerza=0); claro = pelaje('torre2', '#ABA6B8', '#ABA6B8', '#ABA6B8', rayas_fuerza=0); negro = mate('hueco', '#211D29', rough=1); cuerda = rayas('cuerda', '#2A2630', '#4A4453', eje='Z', escala=16)
    c = caja_redonda('cueva', (x, y, .62), (1.95, 1.30, 1.22), gris, radio=.12, seg=4); bpy.ops.object.select_all(action='DESELECT'); con_pelo(c, largo=.035, grosor=.013, densidad=5000)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.46, depth=.06, location=(x, y - .70, .55), rotation=(math.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(negro)
    t = caja_redonda('repisa', (x, y, 1.27), (2.15, 1.45, .14), claro, radio=.05, seg=3); con_pelo(t, largo=.035, grosor=.013, densidad=5000)
    con_pelo(cilindro('poste', (x - .62, y, 1.80), .13, 1.0, gris), largo=.03, grosor=.013, densidad=5000); cilindro('poste2', (x + .62, y, 1.80), .13, 1.0, cuerda)
    cama = caja_redonda('cama', (x, y, 2.36), (2.0, 1.30, .20), claro, radio=.09, seg=4); con_pelo(cama, largo=.05, grosor=.015, densidad=6000)
    cilindro('hilo', (x + .1, y - .55, 2.12), .01, .4, negro); b = esfera('bolita', (x + .1, y - .55, 1.86), (.12, .12, .12), claro); con_pelo(b, largo=.05, grosor=.014, densidad=7000)
    return 2.47
