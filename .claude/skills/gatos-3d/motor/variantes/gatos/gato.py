# -*- coding: utf-8 -*-
"""El gatito 3D caricatura (Blender): cabeza grande, ojos enormes, pelo esponjoso por mechones, rig simple por objetos.

construir(paleta) -> dict de partes.   animar(partes, f, fps, guion) -> pone la pose del cuadro f (función pura del cuadro).
Mira hacia -Y (hacia la cámara). Se sienta en el piso (z = 0).
"""
import bpy, math
from comun3d import (mate, pelaje, con_pelo, esfera, cilindro, cono, vacio)

PALETAS = {
    'cafe': dict(base='#8A5A33', oscuro='#3E2616', crema='#F1E3C8', oreja='#7A4E2C'),
    'gris': dict(base='#B9BCC2', oscuro='#4A4D55', crema='#F3F1EC', oreja='#8E9199'),
    'naranja': dict(base='#E8913A', oscuro='#A85A1E', crema='#F7E6CC', oreja='#C9762E'),
}

PELO = dict(largo=0.045, grosor=0.016, densidad=9000.0)


def construir(paleta='cafe', pelo=True, pelo_factor=1.0):
    P = PALETAS[paleta]
    m_cuerpo = pelaje('g_cuerpo', P['base'], P['oscuro'], P['crema'], zona='frente', rayas_eje='Z', rayas_escala=0.26, rayas_fuerza=0.5)
    m_cabeza = pelaje('g_cabeza', P['base'], P['oscuro'], P['crema'], zona='hocico', rayas_eje='X', rayas_escala=0.34, rayas_fuerza=0.55)
    m_pata = pelaje('g_pata', P['base'], P['oscuro'], P['crema'], zona='abajo', rayas_eje='Z', rayas_escala=0.3, rayas_fuerza=0.6)
    m_anca = pelaje('g_anca', P['base'], P['oscuro'], P['crema'], zona='ninguna', rayas_eje='X', rayas_escala=0.28)
    m_crema = pelaje('g_crema', P['crema'], P['crema'], P['crema'], zona='todo', rayas_fuerza=0.0)
    m_cola = pelaje('g_cola', P['base'], P['oscuro'], P['crema'], zona='ninguna', rayas_eje='X', rayas_escala=0.3, rayas_fuerza=0.95)
    m_oreja = mate('g_oreja', P['oreja'], rough=0.8)
    m_rosa = mate('g_rosa', '#F4B6C2', rough=0.7)
    m_nariz = mate('g_nariz', '#E8968F', rough=0.45)
    m_iris = mate('g_iris', '#F2C230', rough=0.3, spec=0.5)
    m_pupila = mate('g_pupila', '#0B0B10', rough=0.06, spec=0.9)
    m_brillo = mate('g_brillo', '#FFFFFF', rough=0.3, emision=3.0)
    m_bigote = mate('g_bigote', '#FFFFFF', rough=0.4, emision=0.6)

    fur = (lambda o, k=1.0: con_pelo(o, factor=k * pelo_factor, **PELO)) if pelo else (lambda o, k=1.0: o)
    p = {}
    raiz = vacio('gato', (0, 0, 0)); p['raiz'] = raiz
    p['cuerpo'] = fur(esfera('cuerpo', (0, 0.02, 0.60), (0.46, 0.40, 0.58), m_cuerpo, padre=raiz))
    p['pecho'] = fur(esfera('pecho', (0, -0.22, 0.80), (0.24, 0.18, 0.30), m_crema, padre=raiz))
    for s, n in ((1, 'd'), (-1, 'i')):
        fur(esfera('anca_' + n, (s * 0.27, 0.10, 0.24), (0.21, 0.30, 0.22), m_anca, padre=raiz))
        fur(esfera('pata_' + n, (s * 0.15, -0.24, 0.32), (0.11, 0.11, 0.31), m_pata, padre=raiz))
        fur(esfera('mano_' + n, (s * 0.15, -0.31, 0.065), (0.12, 0.145, 0.075), m_crema, padre=raiz))
        fur(esfera('pie_' + n, (s * 0.35, -0.12, 0.055), (0.11, 0.16, 0.065), m_crema, padre=raiz))
    # cabeza (pivote en el cuello)
    cuello = vacio('cuello', (0, -0.04, 1.02), padre=raiz); p['cuello'] = cuello
    p['cabeza'] = fur(esfera('cabeza', (0, -0.04, 0.42), (0.57, 0.50, 0.48), m_cabeza, padre=cuello))
    for s, n in ((1, 'd'), (-1, 'i')):
        fur(esfera('hocico_' + n, (s * 0.075, -0.45, 0.29), (0.10, 0.075, 0.075), m_crema, padre=cuello), 0.7)
        # ojo: iris amarillo + pupila negra brillante + 2 brillos; el vacío 'ojo' sirve para parpadear
        ojo = vacio('ojo_' + n, (s * 0.21, -0.50, 0.445), padre=cuello); p['ojo_' + n] = ojo
        esfera('iris_' + n, (0, 0, 0.0), (0.20, 0.10, 0.205), m_iris, padre=ojo)
        esfera('pupila_' + n, (0, -0.022, 0.004), (0.162, 0.095, 0.166), m_pupila, padre=ojo)
        esfera('brillo1_' + n, (-0.045, -0.115, 0.06), (0.038, 0.02, 0.038), m_brillo, padre=ojo, seg=16)
        esfera('brillo2_' + n, (0.05, -0.112, -0.045), (0.02, 0.012, 0.02), m_brillo, padre=ojo, seg=16)
        # oreja con interior rosa (pivote en la base para moverla)
        oreja = vacio('oreja_' + n, (s * 0.31, -0.03, 0.72), padre=cuello); p['oreja_' + n] = oreja
        o1 = cono('oreja_ext_' + n, (0, 0, 0.21), 0.22, 0.5, m_oreja, esc=(1, 0.42, 1), padre=oreja)
        o2 = cono('oreja_int_' + n, (0, -0.05, 0.18), 0.16, 0.37, m_rosa, esc=(1, 0.25, 1), padre=oreja)
        oreja.rotation_euler = (0.12, -s * 0.30, 0)
        # bigotes largos (3 por lado) y 2 de ceja
        for k, ang in enumerate((-0.22, -0.05, 0.12)):
            L = 0.62
            dx, dz = math.cos(ang) * s, math.sin(ang)
            ox, oy, oz = s * 0.13, -0.50, 0.30 + 0.02 * k
            cilindro('bigote_%s%d' % (n, k), (ox + dx * L / 2, oy - 0.03, oz + dz * L / 2), 0.0065, L, m_bigote,
                     rot=(0, math.atan2(dx, dz), 0), padre=cuello, vert=8)
        for k, ang in enumerate((1.05, 1.25)):
            L = 0.30
            dx, dz = math.cos(ang) * s, math.sin(ang)
            ox, oy, oz = s * (0.13 + 0.06 * k), -0.40, 0.66
            cilindro('ceja_%s%d' % (n, k), (ox + dx * L / 2, oy, oz + dz * L / 2), 0.006, L, m_bigote,
                     rot=(0, math.atan2(dx, dz), 0), padre=cuello, vert=8)
    # nariz rosa triangular (punta hacia abajo)
    cono('nariz', (0, -0.575, 0.36), 0.075, 0.065, m_nariz, rot=(math.pi, 0, math.pi / 2), esc=(1, 0.75, 1), padre=cuello, vert=3)
    # cola: cadena de esferas con pelo (se acomoda en animar)
    p['cola'] = []
    n_seg = 10
    for i in range(n_seg):
        u = i / (n_seg - 1)
        r = 0.085 * (1 - 0.3 * u)
        o = fur(esfera('cola_%d' % i, (0, 0, 0), (r, r, r), m_cola, padre=raiz, seg=24), 0.9)
        p['cola'].append(o)
    return p


def _ss(a, b, x):
    if b == a:
        return 1.0 if x >= b else 0.0
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def _pulso(t, a, b, c, d):
    """0 → sube de a a b → se queda → baja de c a d → 0 (curva suave)."""
    return _ss(a, b, t) * (1.0 - _ss(c, d, t))


def poner(o, prop, valor, f):
    setattr(o, prop, valor)
    o.keyframe_insert(prop, frame=f)


def animar(p, f, fps=30, T=8.0, guion=None):
    """Pose del cuadro f. Todo es periódico en T (loop limpio). guion: dict con tiempos de gestos."""
    g = guion or {}
    t = f / fps
    w = 2 * math.pi / T
    # respira (3 respiraciones por loop)
    r = math.sin(3 * w * t)
    c = p['cuerpo']
    poner(c, 'scale', (0.46 * (1 + 0.022 * r), 0.40 * (1 + 0.022 * r), 0.58 * (1 + 0.012 * r)), f)
    pe = p['pecho']
    poner(pe, 'scale', (0.24 * (1 + 0.03 * r), 0.18 * (1 + 0.04 * r), 0.30), f)
    # cabeza: ladea (pregunta), mira a cámara, pequeño vaivén vivo
    lad = g.get('ladeo', (1.0, 1.5, 3.2, 3.8))
    roll = 0.30 * _pulso(t, *lad)
    yaw = 0.05 * math.sin(2 * w * t + 0.6)
    pitch = 0.035 * math.sin(3 * w * t + 1.2) - 0.06 * _pulso(t, *g.get('tierno', (4.4, 5.0, 6.2, 7.0)))
    cu = p['cuello']
    poner(cu, 'rotation_euler', (pitch, roll, yaw), f)
    poner(cu, 'location', (0, -0.04, 1.02 + 0.012 * r), f)
    # parpadeos: uno rápido y uno LENTO (gesto de cariño)
    cierre = 0.0
    for (a, b) in g.get('parpadeos', [(2.45, 2.62)]):
        m = (a + b) / 2
        cierre = max(cierre, _pulso(t, a, m, m, b))
    la, lb, lc, ld = g.get('parpadeo_lento', (4.75, 5.15, 5.45, 5.95))
    cierre = max(cierre, _pulso(t, la, lb, lc, ld))
    sz = 1.0 - 0.9 * cierre
    for n in ('d', 'i'):
        poner(p['ojo_' + n], 'scale', (1.0, 1.0, sz), f)
    # orejas: movimiento de atención
    for n, s in (('d', 1), ('i', -1)):
        tw = 0.0
        for (a, b) in g.get('orejas', [(2.9, 3.15), (6.5, 6.75)]):
            m = (a + b) / 2
            tw = max(tw, _pulso(t, a, m, m, b))
        poner(p['oreja_' + n], 'rotation_euler', (0.12 - 0.25 * tw, -s * (0.30 + 0.18 * tw), s * 0.1 * tw), f)
    # cola en S (periodo T/2)
    fase = 2 * w * t
    n_seg = len(p['cola'])
    for i, o in enumerate(p['cola']):
        u = i / (n_seg - 1)
        x = -(0.30 + 0.62 * u) + 0.10 * u * math.sin(fase - 2.4 * u)
        y = 0.30 - 0.38 * u
        z = 0.10 + 0.42 * u * u + 0.10 * u * math.sin(fase * 1.0 - 3.0 * u + 1.0)
        poner(o, 'location', (x, y, z), f)
