# -*- coding: utf-8 -*-
"""Kitty, Pancho, Moni y Kibi en 3D. Mismo estilo que gato.py, con el pelaje, el tamaño y los gestos de cada uno.

construir('K'|'P'|'M'|'B', lugar=(x,y,z), giro=rad) -> partes
posar(partes, f, fps, T, gestos) -> pone la pose del cuadro f. gestos(t) devuelve un dict con lo que haga falta:
  parpado 0–1 (0 abierto, .5 a medias, 1 cerrado) · hab 0–1 (boca) · mira (x,y) −1…1 · ladeo rad · orejas 0–1 (caídas)
  amasa 0–1 · cola 0–1 (qué tanto la mueve) · pata (izq, der) 0–1 (la levanta) · agacha 0–1
"""
import bpy, math
from comun3d import (mate, pelaje, con_pelo, esfera, cilindro, cono, vacio, hex_rgb, sk)

GATOS = {
    'K': dict(nombre='KITTY', base='#3E414C', oscuro='#33353F', claro='#5E6170', oreja='#3B3D48', dentro='#8E7480', iris='#E3C93C', nariz='#1B1A21',
              bigote='#E9E9F0', tam=1.0, ancho=1.0, orejas=1.0, cola=1.0, largo=.034, rayas=0.0),
    'P': dict(nombre='PANCHO', base='#EFEAE0', oscuro='#17151B', claro='#EFEAE0', oreja='#1B191F', dentro='#EDB2BE', iris='#B9C24A', nariz='#EE8F9C',
              bigote='#FFFFFF', tam=.97, ancho=1.0, orejas=1.0, cola=1.55, largo=.052, rayas=0.0),
    'M': dict(nombre='MONI', base='#83705B', oscuro='#2F2620', claro='#C9B08D', oreja='#6E5C4A', dentro='#D9A08E', iris='#93C07A', nariz='#A9584A',
              bigote='#FFFFFF', tam=.90, ancho=.82, orejas=1.22, cola=.85, largo=.036, rayas=.85),
    'B': dict(nombre='KIBI', base='#17151C', oscuro='#17151C', claro='#201D27', oreja='#1A1820', dentro='#7E5B62', iris='#DDCB44', nariz='#4A424F',
              bigote='#B9B4C6', tam=.74, ancho=.82, orejas=1.32, cola=.85, largo=.034, rayas=0.0),
}


def pelaje_manchas(nombre, blanco, negro, modo, bolas=()):
    """Blanco con manchas negras. modo 'cara' = antifaz con franja blanca; 'bolas' = manchas redondas [(x,y,z,radio)] en la esfera unitaria."""
    m = pelaje(nombre, blanco, blanco, blanco, zona='ninguna', rayas_fuerza=0.0)
    nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    hsv = next(n for n in nt.nodes if n.type == 'HUE_SAT')
    tc = N('ShaderNodeTexCoord')

    def op(o, a, b=None):
        n = N('ShaderNodeMath'); n.operation = o
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    if modo == 'cara':
        s = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], s.inputs[0]); x, y, z = s.outputs
        w = op('ADD', .10, op('MULTIPLY', .42, op('MAXIMUM', 0.0, op('SUBTRACT', .42, z))))
        lado = op('MULTIPLY', op('SUBTRACT', op('ABSOLUTE', x), w), 22.0)
        alto = op('MULTIPLY', op('ADD', z, op('ADD', .30, op('MULTIPLY', op('MAXIMUM', 0.0, y), .8))), 16.0)
        f = op('MINIMUM', op('MAXIMUM', op('MINIMUM', lado, alto), op('MULTIPLY', op('SUBTRACT', y, .15), 16.0)), 1.0)
        f = op('MAXIMUM', f, 0.0)
    else:
        f = 0.0
        for (a, b, c, r) in bolas:
            d = N('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; L(tc.outputs['Object'], d.inputs[0]); d.inputs[1].default_value = (a, b, c)
            f = op('MAXIMUM', f, op('MULTIPLY', op('SUBTRACT', r, d.outputs['Value']), 14.0))
        f = op('MINIMUM', f, 1.0)
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'
    sk(mx, 'A').default_value = hex_rgb(blanco); sk(mx, 'B').default_value = hex_rgb(negro); L(f, mx.inputs['Factor'])
    L(sk(mx, 'Result', salida=True), hsv.inputs['Color'])
    return m


def _parpado(nombre, mat, padre, linea, pelo=None):
    """Media esfera que gira: 0° escondida atrás, 90° tapa la mitad de arriba, hacia adelante, ojo cerrado. El borde lleva la línea de las pestañas."""
    g = vacio(nombre + '_g', (0, 0, 0), padre=padre); g.scale = (.216, .150, .221)
    o = esfera(nombre, (0, 0, 0), (1, 1, 1), mat, padre=g, seg=32)
    me = o.data; import bmesh
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z < -1e-4], context='VERTS'); b.to_mesh(me); b.free()
    s = o.modifiers.new('grosor', 'SOLIDIFY'); s.thickness = .05; s.offset = -1
    if pelo: con_pelo(o, largo=.020 / .2, grosor=.010 / .2, densidad=9000 * .04)
    if linea is None: return o
    c = bpy.data.curves.new(nombre + '_borde', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .062; c.bevel_resolution = 2; sp = c.splines.new('POLY'); k = 24; sp.points.add(k)
    for i, q in enumerate(sp.points): an = math.pi * (1.14 + .72 * i / k); h = .40 * math.sin(math.pi * i / k); R = math.sqrt(1.10 ** 2 - h * h); q.co = (R * math.cos(an), R * math.sin(an), -h, 1); q.radius = .35 + .65 * math.sin(math.pi * i / k)
    c.materials.append(linea); bo = bpy.data.objects.new(nombre + '_borde', c); bpy.context.scene.collection.objects.link(bo); bo.parent = o
    return o


def _boca(nombre, mat, padre):
    c = bpy.data.curves.new(nombre, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .0085; c.bevel_resolution = 3
    for s in (-1, 1):
        sp = c.splines.new('BEZIER'); pts = [(0, -.610, .300), (s * .045, -.612, .250), (s * .115, -.585, .272)]
        sp.bezier_points.add(2)
        for q, co in zip(sp.bezier_points, pts): q.co = co; q.handle_left_type = q.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(nombre, c); bpy.context.scene.collection.objects.link(o); c.materials.append(mat); o.parent = padre
    return o


def construir(g, lugar=(0, 0, 0), giro=0.0, pelo=True, detalle=1.0):
    D = GATOS[g]; n_ = lambda s: g + '_' + s
    base, osc, cla = D['base'], D['oscuro'], D['claro']; ry = D['rayas']; A = D['ancho']
    liso = lambda s, c: pelaje(n_(s), c, c, c, zona='ninguna', rayas_fuerza=0.0)
    m_claro = liso('claro', cla)
    if g == 'P':
        m_cuerpo = pelaje_manchas(n_('cuerpo'), base, osc, 'bolas', [(.95, -.10, .45, .62), (-.95, .10, -.25, .50), (0, 1.0, .1, .8)])
        m_cabeza = pelaje_manchas(n_('cabeza'), base, osc, 'cara')
        m_anca = pelaje_manchas(n_('anca'), base, osc, 'bolas', [(-1.0, .5, .3, .75)])
        m_pata = m_mano = m_claro; m_cola = liso('cola', osc); m_lid = liso('lid', osc)
    else:
        m_cuerpo = pelaje(n_('cuerpo'), base, osc, cla, zona='ninguna', rayas_eje='Z', rayas_escala=.55, rayas_fuerza=ry * .8)
        m_cabeza = pelaje(n_('cabeza'), base, osc, cla, zona='hocico', rayas_eje='X', rayas_escala=.62, rayas_fuerza=ry * .75)
        m_pata = m_anca = pelaje(n_('pata'), base, osc, cla, zona='ninguna', rayas_eje='Z', rayas_escala=.75, rayas_fuerza=ry)
        m_mano = liso('mano', base); m_cola = liso('cola', base); m_lid = liso('lid', base)
    m_osc = liso('osc', '#1C1714')
    m_oreja = mate(n_('oreja'), D['oreja'], rough=.85); m_dentro = mate(n_('dentro'), D['dentro'], rough=.75); m_nariz = mate(n_('nariz'), D['nariz'], rough=.4)
    m_iris = mate(n_('iris'), D['iris'], rough=.25, spec=.5, emision=.12); m_pup = mate(n_('pup'), '#08080C', rough=.05, spec=.9)
    m_br = mate(n_('br'), '#FFFFFF', rough=.3, emision=3.0); m_big = mate(n_('big'), D['bigote'], rough=.4, emision=.35)
    m_linea = mate(n_('linea'), '#2A1A1E' if g != 'B' else '#6A5F78', rough=.7); m_boca = mate(n_('boca'), '#6E1F33', rough=.6); m_len = mate(n_('len'), '#F0788C', rough=.5)
    m_pest = mate(n_('pest'), dict(K='#A9ACBC', P='#8A8098', M='#1C1512', B='#7A7088')[g], rough=.8)
    PELO = dict(largo=D['largo'], grosor=.014 / detalle ** .5, densidad=9000.0 * detalle)
    fur = (lambda o, k=1.0: con_pelo(o, factor=k, **PELO)) if pelo else (lambda o, k=1.0: o)
    p = dict(g=g, base={}); raiz = vacio(n_('raiz'), lugar); raiz.rotation_euler = (0, 0, giro); raiz.scale = (D['tam'],) * 3; p['raiz'] = raiz

    def pieza(clave, nom, loc, esc, mat, padre=raiz, k=1.0, seg=48):
        o = fur(esfera(n_(nom), loc, esc, mat, padre=padre, seg=seg), k); p[clave] = o; p['base'][clave] = (loc, esc); return o
    pieza('cuerpo', 'cuerpo', (0, .02, .60), (.46 * A, .40 * A, .58), m_cuerpo)
    pieza('pecho', 'pecho', (0, -.22 * A, .80), (.24 * A, .18, .30), m_claro if g == 'P' else m_cuerpo)
    for s, n in ((1, 'd'), (-1, 'i')):
        pieza('anca_' + n, 'anca_' + n, (s * .27 * A, .10, .24), (.21 * A, .30, .22), m_anca)
        pieza('pata_' + n, 'pata_' + n, (s * .15 * A, -.26, .32), (.105 * (.5 + .5 * A), .105, .31), m_pata)
        pieza('mano_' + n, 'mano_' + n, (s * .15 * A, -.33, .070), (.115 * (.5 + .5 * A), .145, .075), m_mano)
        pieza('pie_' + n, 'pie_' + n, (s * .35 * A, -.12, .055), (.11, .16, .065), m_mano)
    cu = vacio(n_('cuello'), (0, -.04, 1.02), padre=raiz); p['cuello'] = cu
    pieza('cabeza', 'cabeza', (0, -.04, .42), (.55, .49, .46), m_cabeza, padre=cu)
    H = D['orejas']
    for s, n in ((1, 'd'), (-1, 'i')):
        fur(esfera(n_('hocico_' + n), (s * .080, -.455, .285), (.105, .080, .078), m_claro, padre=cu), .7)
        ojo = vacio(n_('ojo_' + n), (s * .215, -.475, .445), padre=cu); p['ojo_' + n] = ojo
        esfera(n_('iris_' + n), (0, 0, 0), (.190, .105, .195), m_iris, padre=ojo)
        mir = vacio(n_('mir_' + n), (0, 0, 0), padre=ojo); p['mir_' + n] = mir
        esfera(n_('pupila_' + n), (0, -.026, 0), (.112, .092, .150), m_pup, padre=mir)
        esfera(n_('br1_' + n), (-.045, -.112, .062), (.034, .018, .034), m_br, padre=mir, seg=16)
        esfera(n_('br2_' + n), (.042, -.112, -.050), (.017, .010, .017), m_br, padre=mir, seg=16)
        p['lid_' + n] = _parpado(n_('lid_' + n), m_lid, ojo, m_pest, pelo); p['lab_' + n] = _parpado(n_('lab_' + n), m_lid, ojo, None, pelo)
        ore = vacio(n_('oreja_' + n), (s * .315, -.02, .70), padre=cu); p['oreja_' + n] = ore
        e1 = cono(n_('ore_e' + n), (0, 0, .23 * H), .225, .56 * H, m_oreja, esc=(1, .42, 1), padre=ore, vert=48)
        e2 = cono(n_('ore_d' + n), (0, -.060, .20 * H), .160, .42 * H, m_dentro, esc=(1, .25, 1), padre=ore, vert=48)
        if pelo: con_pelo(e1, largo=.022, grosor=.010, densidad=7000 * detalle)
        for k, ang in enumerate((-.24, -.06, .12)):
            L = .56; dx, dz = math.cos(ang) * s, math.sin(ang); ox, oz = s * .15, .285 + .022 * k
            cilindro(n_('big_%s%d' % (n, k)), (ox + dx * L / 2, -.535, oz + dz * L / 2), .0052, L, m_big, rot=(0, math.atan2(dx, dz), 0), padre=cu, vert=8)
    cono(n_('nariz'), (0, -.622, .352), .082, .070, m_nariz, rot=(math.pi, 0, math.pi / 2), esc=(1, .75, 1), padre=cu, vert=3).modifiers.new('b', 'BEVEL').width = .012
    if g == 'P': esfera(n_('lunar'), (-.018, -.655, .335), (.024, .012, .019), mate(n_('lunar'), '#141218', rough=.5), padre=cu, seg=16)
    p['linea'] = _boca(n_('linea'), m_linea, cu)
    b = vacio(n_('bocav'), (0, -.565, .222), padre=cu); p['boca'] = b
    esfera(n_('boca'), (0, 0, 0), (.072, .045, .078), m_boca, padre=b, seg=24); esfera(n_('len'), (0, -.018, -.034), (.046, .034, .034), m_len, padre=b, seg=24)
    p['cola'] = []; ns = 14
    for i in range(ns):
        u = i / (ns - 1); r = .078 * D['cola'] * ((1 - .28 * u) if g != 'P' else (.72 + .42 * math.sin(math.pi * min(1, u * 1.05))))
        mt = m_osc if (g == 'M' and (i >= ns - 3 or i % 3 == 2)) else m_cola
        p['cola'].append(fur(esfera(n_('cola_%d' % i), (0, 0, 0), (r, r, r), mt, padre=raiz, seg=24), .9))
    return p


def _k(o, prop, v, f):
    setattr(o, prop, v); o.keyframe_insert(prop, frame=f)


def posar(p, f, fps=30, T=8.0, gestos=None):
    t = f / fps; w = 2 * math.pi / T; q = dict(parpado=0, hab=0, mira=(0, 0), ladeo=0, orejas=0, amasa=0, cola=1, pata=(0, 0), agacha=0)
    q.update(gestos(t) if gestos else {}); B = p['base']; fa = dict(K=0, P=1.7, M=3.1, B=4.4)[p['g']]; r = math.sin(3 * w * t + fa); ag = q['agacha']
    (l, e) = B['cuerpo']; _k(p['cuerpo'], 'scale', (e[0] * (1 + .022 * r + .08 * ag), e[1] * (1 + .022 * r), e[2] * (1 + .012 * r - .14 * ag)), f); _k(p['cuerpo'], 'location', (l[0], l[1], l[2] - .08 * ag), f)
    (l, e) = B['pecho']; _k(p['pecho'], 'scale', (e[0] * (1 + .03 * r), e[1] * (1 + .04 * r), e[2]), f); _k(p['pecho'], 'location', (l[0], l[1], l[2] - .14 * ag), f)
    mx, my = q['mira']
    _k(p['cuello'], 'rotation_euler', (.03 * math.sin(3 * w * t + 1.2 + fa) - .16 * my, q['ladeo'] + .02 * math.sin(2 * w * t + fa), .05 * math.sin(2 * w * t + .6 + fa) + .42 * mx), f)
    _k(p['cuello'], 'location', (0, -.04, 1.02 + .012 * r - .17 * ag), f)
    pa = min(1, max(0, q['parpado']))
    for n, s in (('d', 1), ('i', -1)):
        _k(p['lid_' + n], 'rotation_euler', (math.radians(-90 + 104 * pa), 0, 0), f); _k(p['lab_' + n], 'rotation_euler', (math.radians(-90 - 76 * max(0, pa - .5) * 2), 0, 0), f)
        _k(p['mir_' + n], 'location', (.045 * mx, .010 * abs(mx), .035 * my), f)
        tw = max(0, math.sin(2 * w * t + fa + s)) ** 24
        _k(p['oreja_' + n], 'rotation_euler', (.10 - .22 * tw + .35 * q['orejas'], s * (.24 + .14 * tw + .75 * q['orejas']), 0), f)
        am = q['amasa'] * max(0, math.sin(2 * math.pi * 1.25 * t + (0 if s > 0 else math.pi))); al = q['pata'][0 if s < 0 else 1]
        for c, kz, ky in (('pata', .10, -.02), ('mano', .16, -.05)):
            (l, e) = B[c + '_' + n]; sube = am * kz + al * (.34 if c == 'pata' else .72)
            _k(p[c + '_' + n], 'location', (l[0] + s * .05 * al, l[1] + ky * am - (.10 if c == 'pata' else .24) * al, l[2] + sube), f)
        _k(p['pata_' + n], 'rotation_euler', (-.55 * al, 0, 0), f)
    h = q['hab']; _k(p['boca'], 'scale', (.001 + min(1, h * 1.6), .001 + min(1, h * 2), .001 + h), f)
    ns = len(p['cola']); am = .10 * q['cola']; A = GATOS[p['g']]['ancho']
    for i, o in enumerate(p['cola']):
        u = i / (ns - 1); fz = 2 * w * t + fa
        _k(o, 'location', (.26 * A + .66 * u - .34 * u * u + am * u * math.sin(fz - 2.4 * u), .32 - .30 * u, .10 + 1.02 * u * u * (1 - .25 * u) + am * u * math.sin(fz - 3 * u + 1)), f)
