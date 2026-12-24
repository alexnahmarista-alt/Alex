# -*- coding: utf-8 -*-
"""Utilidades 3D compartidas (Blender): materiales mate pastel, formas redondeadas y el «pelo» por instancias.

Se corre DENTRO de Blender (bpy). Nada de rutas fijas: todo sale de parámetros.
"""
import bpy, math


def hex_rgb(h, a=1.0):
    h = h.lstrip('#')
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b), a)


def sk(nodo, nombre, tipo='RGBA', salida=False):
    """Socket por nombre Y tipo: el nodo Mix trae 'A', 'B' y 'Result' repetidos para float/vector/color."""
    lista = nodo.outputs if salida else nodo.inputs
    for s in lista:
        if s.name == nombre and s.type == tipo:
            return s
    return lista[nombre]


def _nodos(nombre):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
    return m, nt, bs


def mate(nombre, color, rough=0.75, spec=0.25, emision=0.0):
    """Material mate tipo arcilla / plástico suave."""
    m, nt, bs = _nodos(nombre)
    bs.inputs['Base Color'].default_value = hex_rgb(color)
    bs.inputs['Roughness'].default_value = rough
    for k in ('Specular IOR Level', 'Specular'):
        if k in bs.inputs:
            bs.inputs[k].default_value = spec
            break
    if emision:
        bs.inputs['Emission Color'].default_value = hex_rgb(color)
        bs.inputs['Emission Strength'].default_value = emision
    return m


def rayas(nombre, a, b, eje='X', escala=6.0):
    """Material de rayas (tapete): bandas duras entre dos colores a lo largo de un eje del objeto."""
    m, nt, bs = _nodos(nombre)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = escala
    nt.links.new(sep.outputs[eje], mul.inputs[0])
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'
    nt.links.new(mul.outputs[0], fr.inputs[0])
    st = nt.nodes.new('ShaderNodeMath'); st.operation = 'GREATER_THAN'; st.inputs[1].default_value = 0.5
    nt.links.new(fr.outputs[0], st.inputs[0])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    nt.links.new(st.outputs[0], mix.inputs['Factor'])
    sk(mix, 'A').default_value = hex_rgb(a)
    sk(mix, 'B').default_value = hex_rgb(b)
    nt.links.new(sk(mix, 'Result', salida=True), bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = 0.9
    return m


def pelaje(nombre, base, oscuro, crema, zona='ninguna', rayas_eje='Z', rayas_escala=2.2, rayas_fuerza=0.85):
    """Material del pelaje atigrado. Funciona igual en la piel y en los mechones (mismas coordenadas de objeto).

    zona: dónde va el crema — 'frente' (pecho), 'abajo' (patitas), 'hocico', 'todo', 'ninguna'.
    """
    m, nt, bs = _nodos(nombre)
    N = nt.nodes.new
    L = nt.links.new
    tc = N('ShaderNodeTexCoord')
    sep = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sep.inputs[0])
    # rayas: textura de onda con distorsión (bandas irregulares tipo atigrado)
    wv = N('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = rayas_eje
    wv.inputs['Scale'].default_value = rayas_escala
    wv.inputs['Distortion'].default_value = 3.0
    wv.inputs['Detail'].default_value = 1.5
    L(tc.outputs['Object'], wv.inputs['Vector'])
    cr = N('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.62; cr.color_ramp.elements[0].color = (0, 0, 0, 1)
    cr.color_ramp.elements[1].position = 0.80; cr.color_ramp.elements[1].color = (1, 1, 1, 1)
    L(wv.outputs['Fac'], cr.inputs['Fac'])
    fz = N('ShaderNodeMath'); fz.operation = 'MULTIPLY'; fz.inputs[1].default_value = rayas_fuerza
    L(cr.outputs['Color'], fz.inputs[0])
    mx1 = N('ShaderNodeMix'); mx1.data_type = 'RGBA'
    sk(mx1, 'A').default_value = hex_rgb(base); sk(mx1, 'B').default_value = hex_rgb(oscuro)
    L(fz.outputs[0], mx1.inputs['Factor'])
    col = sk(mx1, 'Result', salida=True)
    # máscara de crema
    if zona != 'ninguna':
        if zona == 'todo':
            mask_out = None
        else:
            mr = N('ShaderNodeMapRange')
            if zona == 'frente':
                L(sep.outputs['Y'], mr.inputs['Value']); mr.inputs['From Min'].default_value = -0.62; mr.inputs['From Max'].default_value = -0.86
            elif zona == 'abajo':
                L(sep.outputs['Z'], mr.inputs['Value']); mr.inputs['From Min'].default_value = -0.35; mr.inputs['From Max'].default_value = -0.65
            elif zona == 'hocico':
                # parte baja y de frente de la cara
                a1 = N('ShaderNodeMapRange'); L(sep.outputs['Y'], a1.inputs['Value'])
                a1.inputs['From Min'].default_value = -0.80; a1.inputs['From Max'].default_value = -0.95
                a2 = N('ShaderNodeMapRange'); L(sep.outputs['Z'], a2.inputs['Value'])
                a2.inputs['From Min'].default_value = -0.16; a2.inputs['From Max'].default_value = -0.42
                mm = N('ShaderNodeMath'); mm.operation = 'MULTIPLY'
                L(a1.outputs[0], mm.inputs[0]); L(a2.outputs[0], mm.inputs[1])
                L(mm.outputs[0], mr.inputs['Value']); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.35
            mask_out = mr.outputs['Result']
        mx2 = N('ShaderNodeMix'); mx2.data_type = 'RGBA'
        L(col, sk(mx2, 'A')); sk(mx2, 'B').default_value = hex_rgb(crema)
        if mask_out is None:
            mx2.inputs['Factor'].default_value = 1.0
        else:
            L(mask_out, mx2.inputs['Factor'])
        col = sk(mx2, 'Result', salida=True)
    # variación por mechón (cada mechón es una isla): claro/oscuro aleatorio = textura de pelo
    geo = N('ShaderNodeObjectInfo')  # respaldo si no hay islas
    try:
        isl = N('ShaderNodeGeometry')
        rnd = isl.outputs['Random Per Island']
    except Exception:
        rnd = geo.outputs['Random']
    mr2 = N('ShaderNodeMapRange'); L(rnd, mr2.inputs['Value'])
    mr2.inputs['To Min'].default_value = 0.95; mr2.inputs['To Max'].default_value = 1.6
    hsv = N('ShaderNodeHueSaturation')
    L(col, hsv.inputs['Color']); L(mr2.outputs['Result'], hsv.inputs['Value'])
    L(hsv.outputs['Color'], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = 0.85
    for k in ('Specular IOR Level', 'Specular'):
        if k in bs.inputs:
            bs.inputs[k].default_value = 0.2
            break
    return m


_GRUPO_PELO = {}


def _vis(s):
    return getattr(s, 'enabled', True) and getattr(s, 'is_available', True) if hasattr(s, 'is_available') else getattr(s, 'enabled', True)


def _rv(nodo, tipo, mn, mx):
    """Pone Min/Max del Random Value del tipo activo (los índices cambian entre versiones de Blender)."""
    ss = [s for s in nodo.inputs if s.type == tipo and _vis(s) and s.name in ('Min', 'Max')]
    ss[0].default_value = mn
    ss[1].default_value = mx


def _out(nodo, tipo):
    return [s for s in nodo.outputs if s.type == tipo and _vis(s)][0]


def grupo_pelo(largo=0.075, grosor=0.012, densidad=2600.0, material=None):
    """Nodo de geometría: reparte mechones (conos finos) sobre la superficie, orientados a la normal con
    inclinación aleatoria, y los vuelve geometría real (así toman el mismo material y coordenadas que la piel)."""
    clave = (round(largo, 4), round(grosor, 4), round(densidad, 1), material.name if material else '')
    if clave in _GRUPO_PELO:
        return _GRUPO_PELO[clave]
    ng = bpy.data.node_groups.new('pelo_%d' % len(_GRUPO_PELO), 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes.new
    L = ng.links.new
    gi = N('NodeGroupInput'); go = N('NodeGroupOutput')
    dist = N('GeometryNodeDistributePointsOnFaces'); dist.distribute_method = 'RANDOM'
    dist.inputs['Density'].default_value = densidad
    dist.inputs['Seed'].default_value = 7
    L(gi.outputs[0], dist.inputs['Mesh'])
    cono = N('GeometryNodeMeshCone')
    cono.inputs['Vertices'].default_value = 5
    cono.inputs['Radius Top'].default_value = 0.0
    cono.inputs['Radius Bottom'].default_value = grosor
    cono.inputs['Depth'].default_value = largo
    # inclinación aleatoria del mechón
    rnd = N('FunctionNodeRandomValue'); rnd.data_type = 'FLOAT_VECTOR'
    _rv(rnd, 'VECTOR', (-0.55, -0.55, -3.14), (0.55, 0.55, 3.14))
    e2r = N('FunctionNodeEulerToRotation'); L(_out(rnd, 'VECTOR'), e2r.inputs[0])
    rr = N('FunctionNodeRotateRotation')
    try:
        rr.rotation_space = 'LOCAL'
    except Exception:
        pass
    L(dist.outputs['Rotation'], rr.inputs[0]); L(e2r.outputs[0], rr.inputs[1])
    esc = N('FunctionNodeRandomValue'); esc.data_type = 'FLOAT'
    _rv(esc, 'VALUE', 0.65, 1.35)
    iop = N('GeometryNodeInstanceOnPoints')
    L(dist.outputs['Points'], iop.inputs['Points'])
    L(cono.outputs['Mesh'], iop.inputs['Instance'])
    L(rr.outputs[0], iop.inputs['Rotation'])
    L(_out(esc, 'VALUE'), iop.inputs['Scale'])
    real = N('GeometryNodeRealizeInstances'); L(iop.outputs[0], real.inputs[0])
    sm = N('GeometryNodeSetMaterial'); L(real.outputs[0], sm.inputs['Geometry']); sm.inputs['Material'].default_value = material
    sh = N('GeometryNodeSetShadeSmooth'); L(sm.outputs[0], sh.inputs[0])
    try:
        sh.inputs['Shade Smooth'].default_value = False
    except Exception:
        pass
    j = N('GeometryNodeJoinGeometry')
    L(gi.outputs[0], j.inputs[0]); L(sh.outputs[0], j.inputs[0])
    L(j.outputs[0], go.inputs[0])
    _GRUPO_PELO[clave] = ng
    return ng


def con_pelo(obj, largo=0.07, grosor=0.011, densidad=4000.0, factor=1.0):
    """Pone pelo al objeto. Medidas en unidades del MUNDO: se convierten a las locales según la escala del objeto."""
    s = (abs(obj.scale[0]) + abs(obj.scale[1]) + abs(obj.scale[2])) / 3.0
    mod = obj.modifiers.new('pelo', 'NODES')
    # los mechones llevan el mismo material que la piel (un grupo por material)
    mod.node_group = grupo_pelo(largo=largo / s, grosor=grosor / s, densidad=densidad * factor * s * s,
                                material=obj.active_material)
    return obj


def esfera(nombre, loc, esc, mat, seg=48, padre=None, subdiv=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1.0, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = nombre
    o.scale = esc
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    if padre is not None:
        o.parent = padre
    o.location = loc
    return o


def caja_redonda(nombre, loc, dim, mat, radio=0.25, seg=6, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = nombre
    o.scale = dim
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bv = o.modifiers.new('bisel', 'BEVEL')
    bv.width = radio; bv.segments = seg; bv.limit_method = 'NONE'
    try:
        bv.harden_normals = False
    except Exception:
        pass
    sd = o.modifiers.new('suave', 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    return o


def cilindro(nombre, loc, radio, alto, mat, rot=(0, 0, 0), padre=None, vert=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vert, radius=radio, depth=alto, location=(0, 0, 0), rotation=rot)
    o = bpy.context.active_object
    o.name = nombre
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    if padre is not None:
        o.parent = padre
    o.location = loc
    return o


def cono(nombre, loc, r1, alto, mat, rot=(0, 0, 0), esc=(1, 1, 1), padre=None, vert=24):
    bpy.ops.mesh.primitive_cone_add(vertices=vert, radius1=r1, radius2=0.0, depth=alto, location=(0, 0, 0), rotation=rot)
    o = bpy.context.active_object
    o.name = nombre
    o.scale = esc
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    if padre is not None:
        o.parent = padre
    o.location = loc
    return o


def vacio(nombre, loc, padre=None):
    o = bpy.data.objects.new(nombre, None)
    bpy.context.scene.collection.objects.link(o)
    if padre is not None:
        o.parent = padre
    o.location = loc
    return o
