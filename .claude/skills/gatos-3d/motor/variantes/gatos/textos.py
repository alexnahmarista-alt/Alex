# -*- coding: utf-8 -*-
"""Capas de texto del formato «Gatos 3D» (skia), encima del render 3D.

- píldora roja del tema (y≈213), Space Mono Bold en MAYÚSCULAS con espaciado amplio
- subtítulo blanco Nunito Black con contorno fino y SOMBRA DURA gris desplazada hacia abajo, palabra por palabra
- UNA palabra clave en caja redondeada de borde azul #3B8BEB 4 px y relleno azul claro translúcido
- tarjetita blanca con ícono y etiqueta gris, signo «?» flotante, corazones rosas que suben, destellos

Todo es función pura del tiempo t (segundos). Fuentes en motor/nucleo/fuentes/ (rutas relativas a este archivo).
"""
import os, math
import numpy as np
import skia

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.normpath(os.path.join(AQUI, '..', '..', 'nucleo', 'fuentes'))
W, H = 1080, 1920
_WGHT = 2003265652  # etiqueta 'wght' del eje de peso
_VIVOS = []         # mantiene vivos los argumentos de variación (skia los necesita)
_CACHE = {}


def tf_nunito(peso=900):
    k = ('nunito', peso)
    if k not in _CACHE:
        tf = skia.Typeface.MakeFromFile(os.path.join(FUENTES, 'Nunito', 'Nunito[wght].ttf'))
        co = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(_WGHT, float(peso))])
        pos = skia.FontArguments.VariationPosition(co)
        arg = skia.FontArguments(); arg.setVariationDesignPosition(pos)
        _VIVOS.append((co, pos, arg))
        _CACHE[k] = tf.makeClone(arg)
    return _CACHE[k]


def tf_mono():
    if 'mono' not in _CACHE:
        _CACHE['mono'] = skia.Typeface.MakeFromFile(os.path.join(FUENTES, 'SpaceMono', 'SpaceMono-Bold.ttf'))
    return _CACHE['mono']


def col(h, a=1.0):
    h = h.lstrip('#')
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(max(0, min(1, a)) * 255))


def ss(a, b, x):
    if b <= a:
        return 1.0 if x >= b else 0.0
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def pop(t0, t, dur=0.28):
    """Escala con rebote (entra con «pop»)."""
    u = (t - t0) / dur
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    return 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2  # easeOutBack


# ---------------------------------------------------------------- píldora
def pildora(c, texto, t, t0, t1, y=213, fija=False):
    a = 1.0 if fija else ss(t0, t0 + 0.12, t) * (1 - ss(t1 - 0.2, t1, t))
    if a <= 0:
        return
    s = 1.0 if fija else 0.85 + 0.15 * pop(t0, t, 0.25)
    f = skia.Font(tf_mono(), 28)
    esp = 3.5
    txt = texto.upper()
    anchos = [f.measureText(ch) for ch in txt]
    w = sum(anchos) + esp * (len(txt) - 1)
    pw, ph = w + 46, 52
    c.save(); c.translate(W / 2, y); c.scale(s, s)
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-pw / 2, -ph / 2, pw, ph), 8, 8)
    sh = skia.Paint(AntiAlias=True, Color=col('#5A1E1E', 0.28 * a), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6))
    c.save(); c.translate(0, 4); c.drawRRect(r, sh); c.restore()
    c.drawRRect(r, skia.Paint(AntiAlias=True, Color=col('#D84848', a)))
    p = skia.Paint(AntiAlias=True, Color=col('#FFFFFF', a))
    x = -w / 2
    for ch, aw in zip(txt, anchos):
        c.drawString(ch, x, 10, f, p)
        x += aw + esp
    c.restore()


# ---------------------------------------------------------------- subtítulo
def subtitulo(c, renglones, tiempos, clave, t, t_fin, tam=92, y0=352, interl=104, ancho_max=900):
    """renglones: lista de listas de palabras; tiempos: una marca por palabra (en orden);
    clave: índices (globales) de las palabras que van juntas en la caja azul (una sola caja por bloque)."""
    sal = 1 - ss(t_fin - 0.25, t_fin, t)
    if sal <= 0:
        return
    f = skia.Font(tf_nunito(900), tam)
    esp = f.measureText(' ')
    mayor = max(sum(f.measureText(p) for p in r) + esp * (len(r) - 1) for r in renglones)
    if mayor > ancho_max:                      # nunca se sale de los márgenes
        tam = tam * ancho_max / mayor
        f = skia.Font(tf_nunito(900), tam)
        esp = f.measureText(' ')
    f.setEdging(skia.Font.Edging.kAntiAlias)
    clave = set(clave or [])
    # posiciones de cada palabra
    pals = []
    k = 0
    for i, ren in enumerate(renglones):
        anchos = [f.measureText(p) for p in ren]
        total = sum(anchos) + esp * (len(ren) - 1)
        x = W / 2 - total / 2
        yb = y0 + i * interl
        for pal, aw in zip(ren, anchos):
            pals.append((k, pal, x, yb, aw, tiempos[k]))
            x += aw + esp
            k += 1
    # caja azul de la palabra clave (detrás del texto), aparece con la primera palabra de la clave
    caja = [q for q in pals if q[0] in clave]
    if caja:
        t0 = max(q[5] for q in caja)   # la caja entra cuando ya salió la última palabra de la clave
        ab = ss(t0 + 0.02, t0 + 0.17, t) * sal
        if ab > 0:
            x0 = min(q[2] for q in caja); x1 = max(q[2] + q[4] for q in caja); yb = caja[0][3]
            rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 - 12, yb - tam * 0.80, x1 + 12, yb + tam * 0.25), 10, 10)
            c.drawRRect(rr, skia.Paint(AntiAlias=True, Color=col('#CFE4FA', 0.45 * ab)))
            c.drawRRect(rr, skia.Paint(AntiAlias=True, Color=col('#3B8BEB', ab), Style=skia.Paint.kStroke_Style, StrokeWidth=4))
    for (k, pal, x, yb, aw, t0) in pals:
        a = ss(t0, t0 + 0.13, t) * sal
        if a <= 0:
            continue
        dy = 10 * (1 - ss(t0, t0 + 0.18, t))
        blob = skia.TextBlob.MakeFromString(pal, f)
        # sombra dura gris oscuro desplazada hacia abajo (efecto 3D)
        c.drawTextBlob(blob, x, yb + dy + 5, skia.Paint(AntiAlias=True, Color=col('#4A4A4A', 0.92 * a)))
        c.drawTextBlob(blob, x, yb + dy + 5, skia.Paint(AntiAlias=True, Color=col('#4A4A4A', 0.92 * a), Style=skia.Paint.kStroke_Style, StrokeWidth=4, StrokeJoin=skia.Paint.kRound_Join))
        # contorno oscuro fino + relleno blanco
        c.drawTextBlob(blob, x, yb + dy, skia.Paint(AntiAlias=True, Color=col('#3C3C3C', 0.85 * a), Style=skia.Paint.kStroke_Style, StrokeWidth=3, StrokeJoin=skia.Paint.kRound_Join))
        c.drawTextBlob(blob, x, yb + dy, skia.Paint(AntiAlias=True, Color=col('#FFFFFF', a)))


# ---------------------------------------------------------------- tarjetita con ícono
def _biberon(c, a):
    """Ícono de biberón en tonos pastel (centrado en 0,0, ≈ 90 px de alto)."""
    P = lambda h, al=1.0: skia.Paint(AntiAlias=True, Color=col(h, a * al))
    L = lambda h, w=3: skia.Paint(AntiAlias=True, Color=col(h, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
    # tetina
    tet = skia.Path(); tet.moveTo(-10, -28); tet.cubicTo(-10, -48, -6, -52, 0, -52); tet.cubicTo(6, -52, 10, -48, 10, -28); tet.close()
    c.drawPath(tet, P('#F7D9A8')); c.drawPath(tet, L('#D9B57E', 2.5))
    # rosca
    ro = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-19, -31, 19, -17), 5, 5)
    c.drawRRect(ro, P('#F4B6C2')); c.drawRRect(ro, L('#D98C9C', 2.5))
    # cuerpo
    cu = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-21, -17, 21, 42), 12, 12)
    c.drawRRect(cu, P('#EEF5FC')); c.drawRRect(cu, L('#9DB8D6', 3))
    # leche
    le = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-18, 12, 18, 39), 9, 9)
    c.drawRRect(le, P('#FFFFFF'));
    for yy in (-4, 6, 16):
        c.drawLine(-14, yy, -4, yy, L('#9DB8D6', 2.5))


def tarjeta(c, t, t0, t1, cx, cy, etiqueta='Bebé', icono='biberon', lado=196):
    s = pop(t0, t, 0.32)
    a = ss(t0, t0 + 0.1, t) * (1 - ss(t1 - 0.2, t1, t))
    if a <= 0 or s <= 0:
        return
    s *= 1 - 0.15 * ss(t1 - 0.2, t1, t)
    fl = 5 * math.sin((t - t0) * 2.2)
    c.save(); c.translate(cx, cy + fl); c.scale(s, s)
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-lado / 2, -lado / 2, lado, lado), 24, 24)
    c.save(); c.translate(0, 6)
    c.drawRRect(r, skia.Paint(AntiAlias=True, Color=col('#6B5A3A', 0.22 * a), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))
    c.restore()
    c.drawRRect(r, skia.Paint(AntiAlias=True, Color=col('#FFFFFF', 0.97 * a)))
    c.drawRRect(r, skia.Paint(AntiAlias=True, Color=col('#F2DDB0', a), Style=skia.Paint.kStroke_Style, StrokeWidth=4))
    c.save(); c.translate(0, -18)
    if icono == 'biberon':
        _biberon(c, a)
    elif icono == 'corazon':
        _corazon(c, 0, 2, 92, a)
    c.restore()
    f = skia.Font(tf_nunito(700), 27)
    w = f.measureText(etiqueta)
    c.drawString(etiqueta, -w / 2, lado / 2 - 22, f, skia.Paint(AntiAlias=True, Color=col('#8C8C8C', a)))
    c.restore()


# ---------------------------------------------------------------- signo «?» flotante
def pregunta(c, t, t0, t1, cx, cy, tam=130):
    s = pop(t0, t, 0.35)
    a = ss(t0, t0 + 0.08, t) * (1 - ss(t1 - 0.25, t1, t))
    if a <= 0 or s <= 0:
        return
    f = skia.Font(tf_nunito(900), tam)
    w = f.measureText('?')
    yb = cy + 8 * math.sin((t - t0) * 3.0)
    ang = 8 * math.sin((t - t0) * 2.0) - 8
    c.save(); c.translate(cx, yb); c.rotate(ang); c.scale(s, s)
    blob = skia.TextBlob.MakeFromString('?', f)
    c.drawTextBlob(blob, -w / 2, tam * 0.36, skia.Paint(AntiAlias=True, Color=col('#6E6E6E', a), Style=skia.Paint.kStroke_Style, StrokeWidth=9, StrokeJoin=skia.Paint.kRound_Join))
    c.drawTextBlob(blob, -w / 2, tam * 0.36, skia.Paint(AntiAlias=True, Color=col('#FFFFFF', a)))
    c.restore()


# ---------------------------------------------------------------- corazones y destellos
def _corazon(c, cx, cy, tam, a, ang=0):
    c.save(); c.translate(cx, cy); c.rotate(ang); c.scale(tam / 100.0, tam / 100.0)
    p = skia.Path()
    p.moveTo(0, 35); p.cubicTo(-60, -5, -45, -60, 0, -28); p.cubicTo(45, -60, 60, -5, 0, 35); p.close()
    c.save(); c.translate(0, 5)
    c.drawPath(p, skia.Paint(AntiAlias=True, Color=col('#B0476F', 0.25 * a), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5)))
    c.restore()
    c.drawPath(p, skia.Paint(AntiAlias=True, Color=col('#F48FB1', a)))
    c.drawCircle(-20, -22, 8, skia.Paint(AntiAlias=True, Color=col('#FFFFFF', 0.75 * a)))
    c.restore()


def corazones(c, t, lista):
    """lista de (t0, dur, x0, y0, x1, y1, tam)."""
    for (t0, dur, x0, y0, x1, y1, tam) in lista:
        u = (t - t0) / dur
        if u <= 0 or u >= 1:
            continue
        e = 1 - (1 - u) ** 2
        x = x0 + (x1 - x0) * e + 14 * math.sin(u * 7)
        y = y0 + (y1 - y0) * e
        a = ss(0, 0.12, u) * (1 - ss(0.7, 1.0, u))
        s = pop(t0, t, 0.3)
        _corazon(c, x, y, tam * s, a, 10 * math.sin(u * 5))


def destellos(c, t, T=8.0):
    """Estrellitas que titilan en el fondo (periódicas en T, loop limpio)."""
    pts = [(170, 520, 0.0, 13), (905, 610, 0.35, 15), (640, 860, 0.6, 10), (240, 1180, 0.15, 11), (860, 1010, 0.8, 12)]
    for (x, y, fase, tam) in pts:
        a = 0.5 + 0.5 * math.sin(2 * math.pi * (t / T * 4 + fase))
        a = a ** 2 * 0.85
        p = skia.Path()
        for i in range(8):
            r = tam if i % 2 == 0 else tam * 0.35
            ang = math.pi / 4 * i - math.pi / 2
            (p.moveTo if i == 0 else p.lineTo)(x + r * math.cos(ang), y + r * math.sin(ang))
        p.close()
        c.drawPath(p, skia.Paint(AntiAlias=True, Color=col('#FFF7CF', a)))


# ---------------------------------------------------------------- composición
def componer(fondo_rgb, t, guion):
    """fondo_rgb: ndarray HxWx3 uint8 (render 3D). Devuelve ndarray HxWx4 RGBA con las capas encima."""
    h, w = fondo_rgb.shape[:2]
    rgba = np.empty((h, w, 4), np.uint8)
    rgba[..., :3] = fondo_rgb
    rgba[..., 3] = 255
    surf = skia.Surface(rgba, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
    with surf as c:
        if w != W:
            c.scale(w / W, w / W)
        destellos(c, t, guion.get('T', 8.0))
        for (txt, t0, t1, fija) in guion.get('pildoras', []):
            if t0 - 0.01 <= t < t1 + 0.01:
                pildora(c, txt, t, t0, t1, fija=fija)
        for b in guion['bloques']:
            if b['t0'] - 0.01 <= t < b['t1'] + 0.01:
                subtitulo(c, b['renglones'], b['tiempos'], b['clave'], t, b['t1'])
        for q in guion.get('preguntas', []):
            pregunta(c, t, *q)
        for k in guion.get('tarjetas', []):
            tarjeta(c, t, **k)
        corazones(c, t, guion.get('corazones', []))
    return rgba


# Guion de la demo (8 s, loop): solo marca tiempos, sin voz.
# «Si tu gato parpadea lento, te está diciendo que te quiere.» (el parpadeo lento es señal de confianza y afecto,
# estudiado en gatos domésticos: Humphrey et al., Scientific Reports, 2020).
GUION_DEMO = {
    'T': 8.0,
    'pildoras': [('¿Te quiere?', 0.0, 8.0, True)],
    'bloques': [
        dict(t0=0.0, t1=4.0, renglones=[['Si', 'tu', 'gato'], ['parpadea', 'lento…']],
             tiempos=[0.12, 0.32, 0.52, 0.85, 1.25], clave=[4]),
        dict(t0=4.0, t1=8.0, renglones=[['…te', 'está', 'diciendo'], ['que', 'te', 'quiere']],
             tiempos=[4.1, 4.3, 4.55, 4.95, 5.15, 5.35], clave=[4, 5]),
    ],
    'preguntas': [(1.25, 3.95, 300, 760, 130)],
    'tarjetas': [dict(t0=5.25, t1=7.8, cx=800, cy=700, etiqueta='Te quiero', icono='corazon')],
    'corazones': [(5.35, 2.3, 420, 1060, 320, 620, 92), (5.8, 2.05, 600, 1040, 560, 690, 72)],
}
