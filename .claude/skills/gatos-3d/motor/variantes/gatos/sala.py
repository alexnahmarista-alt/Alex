# -*- coding: utf-8 -*-
"""Set «sala» pastel tipo juguete (Blender): sofá verde lima redondeado con cojines blanco y amarillo, tapete de rayas
crema/rosa pálido, pared blanca, cortinas amarillas, vaso de madera. Materiales mate, sin contornos."""
import bpy, math
from comun3d import mate, rayas, caja_redonda, cilindro, hex_rgb


def sala():
    verde = mate('s_sofa', '#A8C06C', rough=0.85, spec=0.15)
    blanco = mate('s_cojin_b', '#F4F2EC', rough=0.9)
    amarillo = mate('s_cojin_a', '#F2D978', rough=0.9)
    pared = mate('s_pared', '#F6F3EC', rough=0.95)
    piso = mate('s_piso', '#F1ECE4', rough=0.9)
    madera = mate('s_madera', '#8B5A3C', rough=0.7)
    tapete = rayas('s_tapete', '#F7EEE2', '#F6DCD6', eje='Y', escala=1.6)

    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    o = bpy.context.active_object; o.name = 'piso'; o.data.materials.append(piso)
    caja_redonda('tapete', (0, -1.2, 0.012), (7.5, 6.0, 0.024), tapete, radio=0.01, seg=2)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 4.6, 10), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.active_object; o.name = 'pared'; o.data.materials.append(pared)
    # sofá (grande y cerca, como en el formato: llena la mitad de arriba del cuadro)
    X, W = -0.35, 3.6
    caja_redonda('sofa_asiento', (X, 2.25, 0.8), (W, 2.1, 1.5), verde, radio=0.55, seg=7)
    caja_redonda('sofa_respaldo', (X, 3.45, 2.3), (W + 0.4, 1.0, 3.6), verde, radio=0.5, seg=7)
    for s in (-1, 1):
        caja_redonda('sofa_brazo_%d' % s, (X + s * (W / 2 + 0.55), 2.15, 1.25), (1.1, 2.6, 2.5), verde, radio=0.52, seg=7)
    caja_redonda('cojin_blanco', (X - 0.55, 2.8, 2.35), (1.9, 0.5, 1.75), blanco, radio=0.4, seg=6, rot=(-0.2, 0, 0.1))
    caja_redonda('cojin_amarillo', (X + 1.05, 2.8, 2.4), (1.7, 0.5, 1.85), amarillo, radio=0.4, seg=6, rot=(-0.18, 0, -0.14))
    # cortinas y ventana
    for k, x in enumerate((1.75, 2.75)):
        caja_redonda('cortina_%d' % k, (x, 4.35, 5.0), (0.85, 0.25, 6.0), amarillo, radio=0.12, seg=4)
    ventana = mate('s_ventana', '#E8F1F4', rough=0.6, emision=0.4)
    caja_redonda('ventana', (2.25, 4.55, 5.2), (1.5, 0.05, 3.0), ventana, radio=0.02, seg=2)
    # vaso de madera
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.15, radius2=0.19, depth=0.42, location=(1.55, -0.55, 0.21))
    o = bpy.context.active_object; o.name = 'vaso'; bpy.ops.object.shade_smooth(); o.data.materials.append(madera)
    return True


def luz_de_dia():
    sc = bpy.context.scene
    w = bpy.data.worlds.new('mundo') if sc.world is None else sc.world
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = hex_rgb('#FFFDF8')
    bg.inputs[1].default_value = 0.55
    # sol suave desde el frente-izquierda
    sol = bpy.data.lights.new('sol', 'SUN')
    sol.energy = 2.2
    sol.angle = math.radians(18)
    sol.color = (1.0, 0.97, 0.92)
    o = bpy.data.objects.new('sol', sol); sc.collection.objects.link(o)
    o.rotation_euler = (math.radians(52), 0, math.radians(-28))
    # relleno frontal
    ar = bpy.data.lights.new('relleno', 'AREA')
    ar.energy = 120; ar.size = 5.0; ar.color = (1.0, 0.98, 0.95)
    o = bpy.data.objects.new('relleno', ar); sc.collection.objects.link(o)
    o.location = (-1.5, -6.0, 3.2)
    o.rotation_euler = (math.radians(70), 0, math.radians(-15))
