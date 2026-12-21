"""Escena «cerdo»: cuatro bloques de terreno flotante (uno por idea), cerdos facetados sin contorno, cámara por tomas con corte seco.
D0 la granja (gancho, «sucio», checklist, cierre) · D1 el videojuego con palanca · D2 el compañero encerrado (atardecer) ·
D3 el campo con comida enterrada que se ve en el corte del terreno. Todo se ancla a guion.json → eventos."""
import math, random, sys, zlib
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Euler

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from toon3d import Kit, clamp, seno, cub, back, rampa, lerp, pop, lin   # noqa: E402
from linea import Linea  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PROY, SAL = Path(argv[0]), Path(argv[1])
OPT = {argv[i][2:]: argv[i + 1] for i in range(2, len(argv) - 1, 2) if argv[i].startswith("--")}
REQ = ['sucio0', 'tonto0', 'egoista0', 'tragon0', 'casi', 'sucio', 'espacio', 'bano', 'duerme', 'lodo', 'suda', 'refresca', 'tonto', 'cuatro',
       'palanca', 'juego', 'pruebas', 'egoista', 'encerraron', 'companeros', 'abrieron', 'libre', 'dato85', 'tragon', 'campo', 'encuentra', 'triple', 'cierre', 'asi', 'amigo']
LN = Linea(PROY); E = LN.eventos(REQ); NF = LN.nf
k = Kit(OPT, cielo="#9CCBEA", sol_dir=(-.5, -.75, 1.0))
sc = k.sc; sc.render.use_freestyle = False
sc.eevee.taa_render_samples = int(OPT.get("samples", 12))
SOL = bpy.data.lights["sol"]; SOL.energy = 2.3; SOL.angle = math.radians(2.5)
WORLD = sc.world.node_tree.nodes["Background"]; WORLD.inputs[1].default_value = .95
R = random.Random(23)
OX0, OX1, OX2, OX3 = 0.0, 220.0, 440.0, 660.0


def semilla(nombre):
    """Igual en todos los procesos (hash() de Python cambia en cada arranque y la malla brincaba entre bloques de cuadros)."""
    return zlib.crc32(nombre.encode()) & 0xffff


# ------------------------------------------------------------ material facetado (difuso real: las facetas dan el look)
def low(nombre, hexc):
    if nombre in k.MATS: return k.MATS[nombre]
    from toon3d import lin
    m = bpy.data.materials.new(nombre); m.use_nodes = True; n = m.node_tree.nodes; n.clear()
    out = n.new("ShaderNodeOutputMaterial"); dif = n.new("ShaderNodeBsdfDiffuse"); dif.inputs[0].default_value = (*lin(hexc), 1)
    m.node_tree.links.new(dif.outputs[0], out.inputs[0]); m.diffuse_color = (*lin(hexc), 1); k.MATS[nombre] = m; return m


def obj(nombre, me, mat):
    o = bpy.data.objects.new(nombre, me); sc.collection.objects.link(o)
    if mat: o.data.materials.append(mat)
    return o


def loft(nombre, anillos, mat, lados=8, jit=.02, parent=None):
    """anillos = [(x, y, z, ry, rz)]: secciones elípticas a lo largo de un camino. Sin suavizado: caras planas."""
    me = bpy.data.meshes.new(nombre); bm = bmesh.new(); filas = []; pts = [Vector(a[:3]) for a in anillos]; rj = random.Random(semilla(nombre))
    for i, a in enumerate(anillos):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); u = Vector((0, 1, 0)) if abs(t.y) < .9 else Vector((1, 0, 0))
        v = t.cross(u).normalized(); u = v.cross(t).normalized(); ry, rz = a[3], a[4]; fila = []
        for j in range(lados):
            an = 2 * math.pi * (j + .5 * (i % 2)) / lados; jj = 1 + rj.uniform(-jit, jit) * (0 < i < len(anillos) - 1)
            fila.append(bm.verts.new(pts[i] + u * (ry * jj * math.cos(an)) + v * (rz * jj * math.sin(an))))
        filas.append(fila)
    for A, B in zip(filas, filas[1:]):
        for j in range(lados):
            j2 = (j + 1) % lados
            try: bm.faces.new((A[j], A[j2], B[j2], B[j]))
            except ValueError: pass
    bm.faces.new(list(reversed(filas[0]))); bm.faces.new(filas[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = obj(nombre, me, mat); o.parent = parent; return o


def bola(nombre, r, mat, esc=(1, 1, 1), sub=1, loc=(0, 0, 0), parent=None, jit=.08):
    me = bpy.data.meshes.new(nombre); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); rj = random.Random(semilla(nombre))
    for v in bm.verts: v.co *= 1 + rj.uniform(-jit, jit)
    bm.to_mesh(me); bm.free(); o = obj(nombre, me, mat); o.scale = esc; o.location = loc; o.parent = parent; return o


def cono(nombre, r1, r2, h, lados, mat, loc=(0, 0, 0)):
    """Base en z=0 del objeto."""
    me = bpy.data.meshes.new(nombre); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=lados, radius1=r1, radius2=r2, depth=h)
    bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts); bm.to_mesh(me); bm.free(); o = obj(nombre, me, mat); o.location = loc; return o


def caja(nombre, x0, y0, z0, x1, y1, z1, mat, bisel=True):
    return k.caja(nombre, x0, y0, z0, x1, y1, z1, mat, linea=True, bisel=bisel)


def vacio(nombre, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(nombre, None); sc.collection.objects.link(e); e.location = loc; e.parent = parent; e.rotation_mode = 'XYZ'; return e


# ------------------------------------------------------------ cerdo por partes (+X = frente)
PIEL = dict(rosa=("#EE9F98", "#EBA79E", "#D97F7C"), claro=("#F7BFAE", "#F3B3A4", "#E0948D"), gris=("#5E5558", "#857A7C", "#A98A88"), durazno=("#E8A884", "#E3AE8E", "#C97F69"))


def cerdo(nm, piel="rosa", s=1.2):
    c, b, h = PIEL[piel]; mc, mb, mh = low(f"p_{piel}_c", c), low(f"p_{piel}_b", b), low(f"p_{piel}_h", h); mo = low("pezuna", "#6B463C"); neg = low("ojo", "#141210")
    root = vacio(nm); root.scale = (s, s, s)
    loft(f"{nm}_tronco", [(-.88, 0, .8, .1, .12), (-.74, 0, .78, .33, .33), (-.36, 0, .74, .43, .41), (.12, 0, .74, .43, .41), (.5, 0, .79, .37, .37), (.74, 0, .85, .24, .27)], mc, 10, .025, root)
    loft(f"{nm}_panza", [(-.6, 0, .47, .1, .05), (-.35, 0, .4, .27, .09), (.2, 0, .4, .27, .09), (.5, 0, .5, .1, .05)], mb, 8, .02, root)
    cn = vacio(f"{nm}_cn", (.62, 0, .88), root)
    loft(f"{nm}_cuello", [(-.1, 0, -.02, .3, .31), (.12, 0, .04, .28, .29), (.26, 0, .08, .25, .26)], mc, 9, .02, cn)
    cz = vacio(f"{nm}_cz", (.22, 0, .1), cn)
    loft(f"{nm}_cabeza", [(-.12, 0, .02, .2, .22), (.04, 0, .02, .28, .28), (.2, 0, -.02, .24, .24), (.34, 0, -.07, .165, .16), (.42, 0, -.09, .135, .13)], mc, 9, .02, cz)
    loft(f"{nm}_papada", [(.02, 0, -.18, .17, .08), (.24, 0, -.21, .13, .07), (.4, 0, -.2, .09, .045)], mb, 7, .02, cz)
    loft(f"{nm}_trompa", [(.38, 0, -.09, .13, .12), (.54, 0, -.1, .125, .115)], mc, 9, .01, cz)
    loft(f"{nm}_disco", [(.53, 0, -.1, .145, .13), (.585, 0, -.1, .15, .135), (.6, 0, -.1, .125, .11)], mh, 10, 0, cz)
    for sg in (1, -1):
        bola(f"{nm}_nariz{sg}", .032, neg, (.5, .8, 1.25), 1, (.6, sg * .052, -.095), cz, 0)
        bola(f"{nm}_ojo{sg}", .05, neg, (.75, .75, 1.1), 2, (.235, sg * .183, .085), cz, 0)
        bola(f"{nm}_brillo{sg}", .015, k.plano("brillo", "#FFFFFF", 1.0), (1, 1, 1), 1, (.268, sg * .203, .115), cz, 0)
        p = vacio(f"{nm}_or{sg}", (.0, sg * .16, .2), cz); q = vacio(f"{nm}_oq{sg}", (0, 0, 0), p); q.rotation_euler = (-sg * .45, .35, 0)
        loft(f"{nm}_oreja{sg}", [(0, 0, -.02, .1, .035), (.02, 0, .14, .125, .035), (.1, 0, .27, .07, .022), (.19, 0, .33, .008, .006)], mc, 6, .01, q)
        loft(f"{nm}_orin{sg}", [(.036, 0, .03, .055, .01), (.055, 0, .14, .078, .012), (.118, 0, .25, .035, .008)], mh, 5, 0, q)
    PT = {}; hp = .46
    for nx, x, y in (("fd", .44, -.22), ("fi", .44, .22), ("td", -.56, -.22), ("ti", -.56, .22)):
        hip = vacio(f"{nm}_p{nx}", (x, y, hp), root); ls = hp / 2
        loft(f"{nm}_su{nx}", [(0, 0, .12, .16, .17), (0, 0, -.06, .125, .13), (0, 0, -ls, .09, .095)], mc, 7, .02, hip); kn = vacio(f"{nm}_k{nx}", (0, 0, -ls), hip)
        loft(f"{nm}_in{nx}", [(0, 0, .03, .088, .09), (0, 0, -ls + .08, .075, .078)], mc, 7, .02, kn)
        loft(f"{nm}_ca{nx}", [(0, 0, -ls + .09, .08, .085), (.012, 0, -ls + .012, .092, .095)], mo, 6, .01, kn); PT[nx] = (hip, kn)
    cl = vacio(f"{nm}_cl", (-.86, 0, .86), root)
    t = k.tubo(f"{nm}_cola", [(-.03 - .19 * u, .07 * math.sin(u * 10.5) * min(1, u * 3), .03 + .09 * u + .075 * (1 - math.cos(u * 10.5)) * min(1, u * 3)) for u in [i / 22 for i in range(23)]], .022, mh, True, 1); t.parent = cl
    # lodo encima (solo cuando toca): manchas pegadas al cuerpo
    lodo = []
    ml = low("lodo_piel", "#5F412B")
    lodo.append(loft(f"{nm}_lodo0", [(-.8, 0, .66, .2, .18), (-.5, 0, .6, .4, .28), (0, 0, .62, .45, .31), (.45, 0, .64, .37, .26), (.68, 0, .72, .2, .18)], ml, 11, .05, root))
    for j, (x, y, z, r) in enumerate(((-.3, -.36, .98, .11), (.18, -.37, .96, .09), (-.55, -.22, 1.02, .1), (.3, .33, 1.0, .1), (-.1, .36, .98, .12))): lodo.append(bola(f"{nm}_lodo{j + 1}", r, ml, (1.2, .6, .8), 1, (x, y, z), root, .12))
    lodo.append(bola(f"{nm}_lodoc", .07, ml, (.8, .7, 1), 1, (.16, -.225, -.06), cz, .1))
    A = dict(root=root, nm=nm, cn=cn, cz=cz, pt=PT, cl=cl, or1=bpy.data.objects[f"{nm}_or1"], or2=bpy.data.objects[f"{nm}_or-1"], s=s, lodo=lodo)
    return A


def ocultar(A, v):
    for o in [A["root"]] + list(A["root"].children_recursive): o.hide_render = v; o.hide_viewport = v


def ruta(pts, f0, f1, f):
    """Camina por una polilínea entre f0 y f1. → (x, y, rumbo, u_camina)."""
    u = seno(rampa(f, f0, f1 - f0)); L = [(Vector(a) - Vector(b)).length for a, b in zip(pts[1:], pts)]; tot = sum(L); d = u * tot; ac = 0; i = 0
    while i < len(L) - 1 and ac + L[i] < d: ac += L[i]; i += 1
    a, b = Vector(pts[i]), Vector(pts[i + 1]); t = (d - ac) / L[i] if L[i] else 0; p = a.lerp(b, t); r = math.atan2(b.y - a.y, b.x - a.x); return p.x, p.y, r, (f0 <= f < f1)


# ------------------------------------------------------------ escenario: terreno, pasto, dunas
def excluir(x, y, zonas):
    for z in zonas:
        if not isinstance(z[0], tuple):
            if (x - z[0]) ** 2 + (y - z[1]) ** 2 < z[2] ** 2: return True
        else:
            a, b, r = Vector(z[0]), Vector(z[1]), z[2]; p = Vector((x, y)); ab = b - a; t = clamp((p - a).dot(ab) / max(ab.length_squared, 1e-6)); c = a + ab * t
            if (p - c).length < r: return True
    return False



def pose(A, x, y, rumbo, fase=0, amp=0, cuello=0, yaw=0, cz=0, oreja=0, oreja2=None, echado=False, z=0, lodo=False, ladeo=0, brinco=0):
    ocultar(A, False)
    s = A["s"]; reb = abs(math.sin(fase)) * .05 * amp
    A["root"].location = (x, y, z + (reb + brinco) * s); A["root"].rotation_euler = (0, 0, rumbo)
    A["cn"].rotation_euler = (0, cuello, yaw); A["cz"].rotation_euler = (ladeo, cz, 0)
    A["or1"].rotation_euler = (-oreja, 0, 0); A["or2"].rotation_euler = (oreja if oreja2 is None else oreja2, 0, 0)
    for j, (nx, (hip, kn)) in enumerate(A["pt"].items()):
        ph = fase + (0, math.pi, math.pi, 0)[j]; hip.rotation_euler = (0, -amp * math.sin(ph), 0); kn.rotation_euler = (0, max(0, amp * 1.1 * math.sin(ph + 1.3)), 0)
        if echado:
            for ch in hip.children_recursive: ch.hide_render = True; ch.hide_viewport = True
    if echado: A["root"].location.z = z - .31 * s + .015
    A["cl"].rotation_euler = (.35 * math.sin(fase * 2 if amp else x + y), 0, .25 * math.sin(fase * 2 + 1) if amp else 0)
    for o in A["lodo"]: o.hide_render = not lodo; o.hide_viewport = not lodo


def cola(A, f): A["cl"].rotation_euler = (.5 * math.sin(f * .5), 0, .35 * math.sin(f * .5 + 1))


# ------------------------------------------------------------ escenario
TIERRA = (("#93B455", 0, -.22), ("#B98A55", -.22, -.8), ("#8E6A45", -.8, -1.35), ("#6E6256", -1.35, -1.9))
def terreno(nm, ox, zonas, n=900, S=7.0):
    for i, (c, z1, z0) in enumerate(TIERRA): caja(f"sl_{nm}{i}", ox - S, -S, z0, ox + S, S, z1, low(f"tierra{i}", c), bisel=False)
    r_ = random.Random(semilla(nm))                                   # piedritas en el corte: que el estrato no sea liso
    for j in range(26): bola(f"piedra_{nm}{j}", r_.uniform(.07, .17), low("piedra", "#A79A8A") if j % 2 else low("piedra2", "#5B5048"), (1.3, .5, .8), 1, (ox + r_.uniform(-S + .4, S - .4), -S, r_.uniform(-1.75, -.95)), None, .15)
    for col, nmc, cuantos in (("#7FA243", "c", n), ("#B5C264", "o", n // 2)):
        me = bpy.data.meshes.new(f"pasto_{nm}{nmc}"); bm = bmesh.new(); hechos = 0; tries = 0
        while hechos < cuantos and tries < cuantos * 30:
            tries += 1; x, y = R.uniform(-S + .2, S - .2), R.uniform(-S + .2, S - .2)
            if excluir(x, y, zonas): continue
            r = R.uniform(.05, .1); h = R.uniform(.16, .38); g = bmesh.ops.create_cone(bm, cap_ends=False, segments=4, radius1=r, radius2=.002, depth=h)["verts"]
            bmesh.ops.translate(bm, vec=(ox + x, y, h / 2 + .002), verts=g); hechos += 1
        bm.to_mesh(me); bm.free(); obj(f"pasto_{nm}{nmc}", me, low(f"pasto{nmc}", col))


def lomas(nm, ox):
    mat = low("loma", "#8FB06A"); mat2 = low("loma2", "#A9C47C"); r_ = random.Random(semilla(nm))
    for j in range(26):
        a = 2 * math.pi * j / 26 + r_.uniform(-.1, .1); d = r_.uniform(78, 110); zz = r_.uniform(13, 17)
        bola(f"duna_{nm}{j}", 1, mat if j % 2 else mat2, (r_.uniform(22, 36), r_.uniform(10, 18), zz), 2, (ox + d * math.sin(a), d * math.cos(a), r_.uniform(-5.5, -2.5) - zz), None, .05)
    mn = low("nube_b", "#FFFFFF")
    for j, (dx, z, s) in enumerate(((-18, 21, 1), (14, 26, .8), (34, 18, 1.2), (-44, 26, .9))):
        for q, (u, v, r) in enumerate(((0, 0, 4), (4, .6, 3), (-3.6, .4, 2.6))): bola(f"nube_{nm}{j}{q}", r * s, mn, (1, .6, .55), 1, (ox + dx + u * s, 74, z + v * s), None, .05)


def cerca(ox, x0, y0, x1, y1, nm, n=5, alto=1.1):
    ma, mb = low("cerca", "#8A6039"), low("cerca2", "#A3754A"); a, b = Vector((ox + x0, y0)), Vector((ox + x1, y1))
    for i in range(n + 1):
        c = a.lerp(b, i / n); k.caja(f"pr_{nm}_p{i}", c.x - .08, c.y - .08, 0, c.x + .08, c.y + .08, alto, ma)
    d = (b - a); L = d.length; mid = (a + b) / 2; an = math.atan2(d.y, d.x)
    for z in (alto * .42, alto * .8):
        o = k.caja(f"pr_{nm}_r{z:.2f}", -L / 2 - .02, -.04, -.06, L / 2 + .02, .04, .06, mb); o.location = (mid.x, mid.y, z); o.rotation_euler = (0, 0, an)


def arbol(ox, x, y, nm, s=1.0):
    mt, mc, mc2 = low("tronco", "#6B4A2E"), low("copa", "#5F9A48"), low("copa2", "#4B843C")
    loft(f"pr_arbol_{nm}t", [(ox + x, y, 0, .22 * s, .22 * s), (ox + x + .05, y, 1.2 * s, .15 * s, .15 * s), (ox + x + .1, y, 2.2 * s, .12 * s, .12 * s)], mt, 7, .02)
    for j, (dx, dy, dz, r) in enumerate(((.1, 0, 2.9, 1.05), (.75, .1, 2.6, .72), (-.6, .1, 2.65, .75), (.1, -.25, 3.6, .7))): bola(f"pr_arbol_{nm}c{j}", r * s, mc if j % 2 == 0 else mc2, (1, 1, .85), 2, (ox + x + dx * s, y + dy * s, dz * s), None, .07)


def cobertizo(ox, x, y, w=3.4):
    ma, mt, mt2 = low("cerca", "#8A6039"), low("techo", "#C4553F"), low("techo2", "#A8442F"); x += ox
    for sx in (-1, 1):
        for sy, hz in ((-1, 2.3), (1, 1.95)): k.caja(f"pr_cob_p{sx}{sy}", x + sx * w / 2 - .09, y + sy * w / 2 - .09, 0, x + sx * w / 2 + .09, y + sy * w / 2 + .09, hz, ma)
    for j in range(7):
        o = k.caja(f"pr_cob_t{j}", -w / 14 * 1.12 + .02, -w / 2 - .3, -.06, w / 14 * 1.12 - .02, w / 2 + .3, .06, mt if j % 2 else mt2); o.location = (x - w * .48 + j * w * .16, y, 2.32); o.rotation_euler = (-.105, 0, 0)
    k.caja("pr_cob_f", x - w / 2 + .1, y + w / 2 - .06, .1, x + w / 2 - .1, y + w / 2 + .04, 1.5, low("cerca2", "#A3754A"))


def mancha(nm, ox, x, y, r, h, mat, seed=3, lados=18, esc=(1, .8)):
    """Charco: prisma irregular bajito."""
    rj = random.Random(seed); me = bpy.data.meshes.new(nm); bm = bmesh.new(); rr = [r * rj.uniform(.86, 1.08) for _ in range(lados)]; P = lambda j, q, z: bm.verts.new((rr[j] * q * esc[0] * math.cos(2 * math.pi * j / lados), rr[j] * q * esc[1] * math.sin(2 * math.pi * j / lados), z))
    a = [P(j, 1.05, 0) for j in range(lados)]; b = [P(j, .95, h) for j in range(lados)]
    for j in range(lados): bm.faces.new((a[j], a[(j + 1) % lados], b[(j + 1) % lados], b[j]))
    bm.faces.new(b); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = obj(nm, me, mat); o.location = (ox + x, y, .003); return o


def manzana(nm, x, y, z, r=.13):
    o = bola(nm, r, low("manzana", "#D8392F"), (1, 1, .92), 1, (x, y, z), None, .04); k.caja(nm + "_r", x - .012, y - .012, z + r * .75, x + .012, y + .012, z + r * 1.45, low("tronco", "#6B4A2E"), bisel=False); return o


def zanahoria(nm, x, y, z, s=1.0):
    """Punta abajo, corona en z. Vacío para poder moverla."""
    e = vacio(nm, (x, y, z)); e.scale = (s, s, s)
    loft(nm + "_z", [(0, 0, .03, .07, .07), (0, 0, -.06, .125, .125), (.01, 0, -.3, .085, .085), (0, 0, -.55, .015, .015)], low("zana", "#F07F22"), 8, .03, e)
    for j in range(5):
        a = j * 1.257; loft(f"{nm}_h{j}", [(.02 * math.cos(a), .02 * math.sin(a), .02, .02, .02), (.07 * math.cos(a), .07 * math.sin(a), .16, .035, .035), (.14 * math.cos(a), .14 * math.sin(a), .3, .006, .006)], low("hoja", "#3F8B3A"), 4, .02, e)
    return e


# ------------------------------------------------------------ construir
S0 = 1.2
CH = (2.9, -1.4)                                                     # charco
COB = (-3.0, 3.7); BAN = (4.4, 4.5)                                 # cama · rincón del baño
Z0 = [(0, -.2, 2.1), (*CH, 2.7), (*COB, 2.9), (*BAN, 1.6), ((-3, 2.0), (3.6, 3.6), 1.15), (-3.6, -2.4, 2.2), (-1.6, -2.4, 1.2), (.9, -3.2, 1.7), (-5.6, .4, .9), ((-.9, 6.3), (6.3, 6.3), .35), ((6.3, 6.3), (6.3, 1.2), .35), (0, -1.9, 1.7), (2.2, .4, 1.2), (-2.2, .4, 1.3)]
terreno("D0", OX0, Z0); lomas("D0", OX0)
cobertizo(OX0, *COB); cerca(OX0, -.9, 6.3, 6.3, 6.3, "c0"); cerca(OX0, 6.3, 6.3, 6.3, 1.2, "c1", 4); arbol(OX0, -5.6, .4, "a0", .95)
CHB = mancha("lodo_ch1", OX0, *CH, 2.15, .07, low("lodo2", "#7A5638"), 3); CHA = mancha("lodo_ch0", OX0, *CH, 1.85, .16, low("lodo", "#5F412B"), 5)
k.caja("pr_cama", OX0 + COB[0] - 1.35, COB[1] - 1.0, 0, OX0 + COB[0] + 1.35, COB[1] + 1.1, .12, low("paja", "#EBCB5E"))
rp = random.Random(9)
for j in range(34):                                                  # paja suelta alrededor de la cama
    a = rp.uniform(0, 6.28); o = k.caja(f"paja_{j}", -.2, -.018, 0, .2, .018, .03, low("paja2", "#D2AC3F") if j % 2 else low("paja", "#EBCB5E"), bisel=False); lado = j % 2 * 2 - 1
    o.location = (OX0 + COB[0] + rp.uniform(-1.3, 1.3), COB[1] - rp.uniform(1.2, 1.55), .02 + j * .0005); o.rotation_euler = (0, 0, a)
def popo(nm, x, y, s):
    e = vacio(nm, (OX0 + x, y, 0)); m = low("popo", "#5A3A22")
    for j, (r, z) in enumerate(((.2, .09), (.145, .22), (.085, .33))): bola(f"{nm}_{j}", r * s, m, (1, 1, .55), 1, (0, 0, z * s), e, .06)
    return e
POPO = [popo("popo_a", 4.9, 5.2, 1.0), popo("popo_b", 5.5, 4.6, .8)]; POPO_N = popo("popo_n", 3.3, 4.35, 1.6)
# comedero
TX, TY = -2.35, -2.4
for nmv, a in (("a", (-.5, -.62, 0, .5, .62, .1)), ("b", (-.5, -.62, .1, -.42, .62, .36)), ("c", (.42, -.62, .1, .5, .62, .36)), ("d", (-.42, -.62, .1, .42, -.54, .36)), ("e", (-.42, .54, .1, .42, .62, .36))):
    k.caja(f"pr_com_{nmv}", OX0 + TX + a[0], TY + a[1], a[2], OX0 + TX + a[3], TY + a[4], a[5], low("cerca2", "#A3754A"))
k.caja("maiz_base", OX0 + TX - .41, TY - .53, .1, OX0 + TX + .41, TY + .53, .22, low("maiz", "#F2C230"), bisel=False)
for j in range(26): bola(f"maiz_{j}", .05, low("maiz", "#F2C230") if j % 3 else low("maiz2", "#DDA31F"), (1, 1, 1), 1, (OX0 + TX + rp.uniform(-.33, .33), TY + rp.uniform(-.44, .44), .21), None, .1)
# manzanas del «egoísta»
MANZ = [manzana(f"manz_{j}", OX0 + x, -2.05 + y, z) for j, (x, y, z) in enumerate(((-.28, 0, .125), (0, .02, .125), (.28, 0, .125), (-.14, -.24, .125), (.14, -.24, .125), (-.14, -.08, .345), (.14, -.08, .345), (0, -.1, .56)))]
C0 = cerdo("C0", "rosa", S0); A0 = cerdo("A0", "claro", S0 * .82); G0 = cerdo("G0", "gris", S0 * .78); D0_ = cerdo("K0", "durazno", S0 * .86)
GOTAS = [bola(f"salpica_{j}", rp.uniform(.05, .1), low("lodo", "#5F412B"), (1, 1, 1), 1, (0, 0, -9), None, .1) for j in range(18)]
ZZ = []

# D1 · el videojuego
Z1 = [(0, 0, 4.4), ((-3.6, -4.2), (3.6, -4.2), 1.7), ((-6.4, 5.6), (6.4, 5.6), .35), (5.4, -2.0, 1.0), (-5.4, 3.6, 1.1)]
terreno("D1", OX1, Z1, 700); lomas("D1", OX1); cerca(OX1, -6.4, 5.6, 6.4, 5.6, "c3", 7); arbol(OX1, -5.4, 3.6, "a1", .8)
for j in range(9): k.caja(f"pr_piso{j}", OX1 - 3.3 + j * .74, -2.2, 0, OX1 - 3.3 + j * .74 + .7, 2.9, .06, low("cerca2", "#A3754A") if j % 2 else low("piso", "#B98A5C"))
C1 = cerdo("C1", "rosa", 1.2); PX1 = -1.36
JB = vacio("joy", (OX1 + .62, 0, .06)); JX = .62
k.caja("pr_joy_b", OX1 + JX - .3, -.32, .06, OX1 + JX + .3, .32, .42, low("caja_j", "#34507A")); k.caja("pr_joy_p", OX1 + JX - .2, -.22, .42, OX1 + JX + .2, .22, .46, low("caja_j2", "#223552"))
JOY = vacio("joy_piv", (OX1 + JX, 0, .46)); loft("joy_palo", [(0, 0, .0, .04, .04), (0, 0, .34, .032, .032)], low("palo", "#C9CED6"), 6, 0, JOY); bola("joy_bola", .11, low("bola_r", "#E23B33"), (1, 1, 1), 2, (0, 0, .4), JOY, .02)
SCR = vacio("scr", (OX1 + 1.75, 1.75, 0)); SCR.rotation_euler = (0, 0, math.radians(-24))
def ps(o): o.parent = SCR; return o
ps(caja("pr_tv_pie", -.12, .1, .06, .12, .3, 1.0, low("tv", "#2B2F3A"))); ps(caja("pr_tv_base", -.6, -.15, .06, .6, .5, .14, low("tv", "#2B2F3A")))
ps(caja("pr_tv_marco", -1.55, .02, .95, 1.55, .32, 3.15, low("tv", "#2B2F3A"))); ps(caja("pr_tv_atras", -1.1, .32, 1.2, 1.1, .7, 2.9, low("tv2", "#3B4150")))
ps(caja("tv_pant", -1.4, -.0, 1.1, 1.4, .015, 3.0, k.plano("pantalla", "#0E1730", 1.0), bisel=False))
MUROS = [ps(caja(f"tv_muro{j}", *a, k.plano("muro", "#4FC3FF", 1.0), bisel=False)) for j, a in enumerate(((.95, -.03, 1.35, 1.12, -.005, 2.75), (-1.12, -.03, 1.35, -.95, -.005, 2.75)))]
OKF = ps(caja("tv_ok", -1.4, -.02, 1.1, 1.4, -.004, 3.0, k.plano("ok", "#2FBF62", 1.0), bisel=False))
CUR = ps(k.cil("tv_cursor", 0, -.045, 0, .13, .03, k.plano("cursor", "#FFD21F", 1.0), seg=20, eje="y"))
CUATRO = [cerdo("Q0", "rosa", 1.0), cerdo("Q1", "gris", .8), cerdo("Q2", "durazno", .8), cerdo("Q3", "claro", 1.0)]

# D2 · el compañero encerrado
Z2 = [(2.4, .4, 3.3), ((-3.8, 0), (1, 0), 2.0), (-3.6, -2.0, 1.4), (-3.3, 2.7, 1.5), (-5.6, 5.2, 1.0), ((-3, 6), (6, 6), .3), (-1.2, 1.4, 1.6)]
terreno("D2", OX2, Z2, 800); lomas("D2", OX2); arbol(OX2, -5.6, 5.2, "a3", .9); cerca(OX2, -3, 6, 6, 6, "c4", 6)
XA, XB, YA, YB, HP = .9, 4.4, -1.5, 2.7, .82; m1, m2 = low("cerca2", "#A3754A"), low("cerca", "#8A6039")
def pared(nm, x0, y0, x1, y1, h=HP):
    dx, dy = (x1 - x0), (y1 - y0); n = max(1, round(max(abs(dx), abs(dy)) / .42))
    for j in range(n):
        a, b = j / n, (j + 1) / n; g = .012
        if abs(dx) > abs(dy): k.caja(f"pr_{nm}{j}", OX2 + x0 + dx * a + g, y0 - .05, 0, OX2 + x0 + dx * b - g, y0 + .05, h, m1 if j % 2 else m2)
        else: k.caja(f"pr_{nm}{j}", OX2 + x0 - .05, y0 + dy * a + g, 0, OX2 + x0 + .05, y0 + dy * b - g, h, m1 if j % 2 else m2)
pared("wf", XA + .06, YA, XB, YA, .5); pared("wb", XA + .06, YB, XB, YB); pared("wr", XB + .06, YA, XB + .06, YB); pared("w1", XA, YA + .06, XA, -.8); pared("w2", XA, .8, XA, YB - .06)
DOOR = vacio("puerta", (OX2 + XA - .13, 0, 0)); DW = .83
for j in range(4): (lambda o: setattr(o, "parent", DOOR))(caja(f"pta_{j}", -.045, -DW + j * DW / 2 + .008, .04, .045, -DW + (j + 1) * DW / 2 - .008, .98, low("puerta1", "#E2574C") if j % 2 else low("puerta2", "#CF453B")))
(lambda o: setattr(o, "parent", DOOR))(caja("pta_z", -.075, -DW + .03, .44, -.047, DW - .03, .56, low("puerta3", "#F6E7D0")))
C2 = cerdo("C2", "rosa", 1.15); T2 = cerdo("T2", "claro", 1.0); U2 = cerdo("U2", "gris", .85); V2 = cerdo("V2", "durazno", .95)
CORA = []
def corazon(nm, r):
    me = bpy.data.meshes.new(nm); bm = bmesh.new(); pts = []
    for j in range(16):
        t = 2 * math.pi * j / 16; pts.append((r * 16 * math.sin(t) ** 3 / 16, r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16))
    a = [bm.verts.new((x, -.09, z)) for x, z in pts]; b = [bm.verts.new((x, .09, z)) for x, z in pts]; fr = bm.verts.new((0, -.17, 0)); at = bm.verts.new((0, .17, 0))
    for j in range(16): q = (j + 1) % 16; bm.faces.new((a[j], b[j], b[q], a[q])); bm.faces.new((a[j], a[q], fr)); bm.faces.new((b[q], b[j], at))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return obj(nm, me, low("cora", "#F0405A"))
CORA = corazon("cora", .34)

# D3 · el campo: la comida enterrada se ve en el corte
Z3 = [((-6, -5.6), (6, -5.6), 1.75), (-4.8, 1.8, 1.2), (4.6, 3.4, 1.3), (0, 0, .6)]
terreno("D3", OX3, Z3, 1000); lomas("D3", OX3); arbol(OX3, -4.8, 1.8, "a4", 1.0); arbol(OX3, 4.6, 3.4, "a5", 1.2)
C3 = cerdo("C3", "rosa", 1.2); YP = -5.75
ZAN = [zanahoria(f"zan_{j}", OX3 + x, -7.02, z, s) for j, (x, z, s) in enumerate(((-4.6, -.42, 1.1), (-2.2, -.5, 1.2), (.35, -.45, 1.45), (3.1, -.4, 1.2), (5.2, -.5, 1.1)))]
ZAN_F = zanahoria("zanf", OX3 + .35, -6.35, 0, 1.25)
OLOR = [bola(f"olor_{j}", .05, k.plano("olor", "#FFE066", 1.3), (1, 1, 1), 1, (0, 0, -9), None, 0) for j in range(9)]
TERR = [bola(f"terron_{j}", rp.uniform(.05, .1), low("tierra1", "#B98A55") if j % 2 else low("tierra2", "#8E6A45"), (1, 1, .8), 1, (0, 0, -9), None, .15) for j in range(14)]
MONT = [bola(f"monton_{j}", r, low("tierra1", "#B98A55"), (1.2, 1, .5), 1, (OX3 + x, y, 0.0), None, .12) for j, (x, y, r) in enumerate(((.95, -5.75, .2), (.78, -5.35, .15), (.8, -6.15, .14)))]


# ------------------------------------------------------------ cámara por tomas
def W(n): return E[n]
TOMAS = []
def toma(f0, f1, mira, az, el, d30, lente=60, mira2=None, az2=None, el2=None, d2=None): TOMAS.append(dict(f0=int(f0), f1=int(f1), m=Vector(mira), az=az, el=el, d=d30, l=lente, m2=Vector(mira2 or mira), az2=az if az2 is None else az2, el2=el if el2 is None else el2, d2=d30 if d2 is None else d2))

H = (OX0, -1.25, 1.12)
toma(0, W("sucio0"), (OX0 + .1, -.35, .95), -28, 12, 7.6, d2=6.6)
toma(W("sucio0"), W("tonto0"), (OX0 + CH[0] - .2, CH[1] - .2, .75), -14, 20, 7.0, d2=6.3)
toma(W("tonto0"), W("egoista0"), H, 6, 6, 3.4, d2=3.1)
toma(W("egoista0"), W("tragon0"), (OX0 + 1.0, -1.4, .75), -10, 18, 9.8, d2=9.2)
toma(W("tragon0"), W("casi"), (OX0 - 3.3, TY, .8), 14, 14, 7.8, d2=7.2)
toma(W("casi"), W("sucio"), (OX0, 0, .4), 26, 24, 26, az2=32, d2=24)
toma(W("sucio"), W("espacio"), (OX0 - .12, -1.15, 1.1), -20, 8, 4.8, d2=4.2)
toma(W("espacio"), W("bano"), (OX0 + .5, 3.6, .7), -4, 24, 22, az2=0, d2=20.5)
toma(W("bano"), W("duerme"), (OX0 + 4.6, 4.3, .75), -16, 18, 10.0, d2=9.2)
toma(W("duerme"), W("lodo"), (OX0 + COB[0] + .15, COB[1] - .3, .75), 12, 13, 7.8, d2=7.0)
toma(W("lodo"), W("suda"), (OX0 + 2.6, -1.5, .7), -16, 20, 10.4, mira2=(OX0 + 3.15, -1.6, .7), d2=9.0)
toma(W("suda"), W("refresca"), (OX0 + 3.1, -1.65, .8), -30, 12, 7.9, d2=7.3)
toma(W("refresca"), W("tonto"), (OX0 + 3.15, -1.6, 1.3), -10, 16, 8.4, d2=7.8)
toma(W("tonto"), W("cuatro"), (OX1 + .05, .5, 1.35), -14, 14, 16, d2=14.8)
toma(W("cuatro"), W("palanca"), (OX1, -4.2, .85), 0, 12, 15, d2=14)
toma(W("palanca"), W("juego"), (OX1 + .0, 0, .8), 14, 14, 6.0, d2=5.4)
toma(W("juego"), W("pruebas"), (OX1 + .75, .9, 1.65), -20, 9, 11.4, d2=10.4)
toma(W("pruebas"), W("egoista"), (OX1 + .25, .7, 2.7), -24, 14, 13.6, az2=-18, d2=12.8)
toma(W("egoista"), W("encerraron"), (OX2 - 1.1, -.7, 1.1), -18, 8, 5.2, d2=4.6)
toma(W("encerraron"), W("companeros"), (OX2 + 2.55, .3, .55), 10, 38, 12, d2=11)
toma(W("companeros"), W("abrieron"), (OX2 + .1, .3, .6), -8, 34, 19.5, d2=18.5)
toma(W("abrieron"), W("libre"), (OX2 + .6, .5, .6), -20, 32, 15, d2=14)
toma(W("libre"), W("tragon"), (OX2 - 1.7, .0, 1.9), -8, 18, 13.0, d2=11.8)
toma(W("tragon"), W("campo"), (OX3 - 1.0, YP, 1.0), 18, 8, 7.0, d2=6.2)
toma(W("campo"), W("encuentra"), (OX3 - 3.1, YP, 1.0), -10, 15, 12.5, mira2=(OX3 - .9, YP, 1.0), d2=11.5)
toma(W("encuentra"), W("triple"), (OX3 - .85, YP - .6, .15), 4, 6, 9.4, d2=8.4)
toma(W("triple"), W("cierre"), (OX3 - .95, YP, 1.7), 24, 10, 7.6, d2=6.9)
toma(W("cierre"), W("asi"), (OX0, -.6, 1.6), -8, 12, 14.5, az2=-3, d2=13.6)
toma(W("asi"), W("amigo"), H, -10, 7, 4.2, d2=3.6)
toma(W("amigo"), NF + 1, (OX0, -.7, 1.0), 0, 9, 10.2, d2=9.4)


def camara(f):
    t = next((q for q in TOMAS if q["f0"] <= f < q["f1"]), TOMAS[-1]); u = seno(rampa(f, t["f0"], t["f1"] - t["f0"]))
    m = t["m"].lerp(t["m2"], u); az = lerp(t["az"], t["az2"], u); el = lerp(t["el"], t["el2"], u); d = lerp(t["d"], t["d2"], u) * t["l"] / 30; a, e = math.radians(az), math.radians(el)
    k.cam.location = m + d * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    k.cam.rotation_euler = (m - k.cam.location).to_track_quat('-Z', 'Y').to_euler(); k.cam_d.lens = t["l"]


# ------------------------------------------------------------ actualizar
_nt = sc.world.node_tree; LUZ = _nt.nodes.new("ShaderNodeBackground"); _mx = _nt.nodes.new("ShaderNodeMixShader"); _lp = _nt.nodes.new("ShaderNodeLightPath")
_so = next(n for n in _nt.nodes if n.type == 'OUTPUT_WORLD'); _nt.links.new(_lp.outputs["Is Camera Ray"], _mx.inputs[0]); _nt.links.new(LUZ.outputs[0], _mx.inputs[1]); _nt.links.new(WORLD.outputs[0], _mx.inputs[2]); _nt.links.new(_mx.outputs[0], _so.inputs[0])


def cielo(col, amb, e, sol=(1, 1, 1), luz="#D6DCDD"):
    WORLD.inputs[0].default_value = (*lin(col), 1); WORLD.inputs[1].default_value = 1.0; LUZ.inputs[0].default_value = (*lin(luz), 1); LUZ.inputs[1].default_value = amb; SOL.energy = e; SOL.color = sol


def ver(o, v): o.hide_render = not v; o.hide_viewport = not v
def ver_t(e, v):
    for o in e.children_recursive: ver(o, v)


def balistica(objs, f, f0, x, y, z, vel=.09, dur=20, cada=0, abre=1.0, z_min=-.2, signo=None):
    """Terrones o gotas que saltan: función pura del cuadro. cada > 0 = chorro repetido."""
    for j, o in enumerate(objs):
        r_ = random.Random(j * 7 + 1); a = r_.uniform(0, 6.28) if signo is None else signo + r_.uniform(-.7, .7); v = r_.uniform(.5, 1) * vel * abre; vz = r_.uniform(.8, 1.25) * vel
        t = f - f0 - j * cada
        if cada: t = t % (cada * len(objs)) if t >= 0 else -1
        zz = z + vz * t - .5 * .0095 * t * t; v_ = 0 <= t < dur and zz > z_min; ver(o, v_)
        if v_: o.location = (x + math.cos(a) * v * t, y + math.sin(a) * v * t, zz)


FR = lambda f: f * .45
N2 = -math.pi / 2
TODOS = [C0, A0, G0, D0_, C1, *CUATRO, C2, T2, U2, V2, C3]


for _o in sc.objects:                                                 # lo lejano no proyecta sombra sobre sí mismo (manchas en las lomas)
    if _o.name.startswith(("duna", "nube")): _o.visible_shadow = False
SOL.use_shadow_jitter = False


def update(f):
    camara(f)
    for a in TODOS: ocultar(a, True)
    for o in GOTAS + OLOR + TERR + MONT + MANZ + [CORA]: ver(o, False)
    for o in MANZ: ver(bpy.data.objects[o.name + "_r"], False)
    ver_t(POPO_N, False); ver_t(ZAN_F, False)
    vivo = .06 * math.sin(f * .17); resp = .025 * math.sin(f * .13)
    en = lambda a, b: W(a) <= f < W(b)
    if en("egoista", "tragon"): cielo("#F6BC92", .8, 2.4, (1, .86, .7), "#DDD3D6")
    else: cielo("#9CCBEA", .8, 2.3, (1, .985, .95))

    # ---- D0
    if f < W("sucio0"):
        pose(C0, OX0, 0, N2 + .35, cuello=resp, oreja=vivo, yaw=-.25 * seno(rampa(f, 6, 14))); cola(C0, f)
    elif en("sucio0", "tonto0"):
        pose(C0, OX0 + CH[0], CH[1], -2.35, echado=True, z=.0, cuello=.05 + resp, oreja=.1 + vivo, lodo=True, yaw=.2 * math.sin(f * .2)); balistica(GOTAS, f, W("sucio0"), OX0 + CH[0], CH[1], .2, .13, 28, 0, .9)
    elif en("tonto0", "egoista0"):
        pose(C0, OX0, 0, N2, cuello=.02, ladeo=.42 * seno(rampa(f, W("tonto0"), 8)), oreja=.35, oreja2=-.1 + vivo)
    elif en("egoista0", "tragon0"):
        for o in MANZ: ver(o, True); ver(bpy.data.objects[o.name + "_r"], True)
        g = seno(rampa(f, W("egoista0") + 3, 9)); pose(C0, OX0, .0, N2, cuello=.12, yaw=.1, cz=.05, oreja=-.25)
        C0["cn"].rotation_euler = (0, .12, lerp(.0, .55, g)); pose(A0, OX0 + 2.0, -1.75, math.pi - .1, cuello=.18, oreja=.3)
    elif en("tragon0", "casi"):
        c_ = math.sin(f * .7); pose(C0, OX0 + TX - 1.42, TY, 0, cuello=.64 + .05 * c_, cz=.4 + .05 * c_, oreja=.1 * c_); cola(C0, f)
    elif en("casi", "sucio"): pose(C0, OX0, 0, N2 + .2, cuello=resp, oreja=vivo)
    elif en("sucio", "espacio"):
        u = seno(rampa(f, W("sucio"), 10)); pose(C0, OX0, 0, N2, cuello=.03, yaw=-.3 * u, ladeo=-.22 * u, oreja=.2 * u + vivo)
    elif en("espacio", "bano"):
        x, y, r, c = ruta([(-.6, 2.4), (1.6, 3.0), (3.2, 4.2)], W("espacio") - 12, W("bano") + 6, f); pose(C0, OX0 + x, y, r, FR(f), .55 if c else 0, cuello=.05)
        pose(A0, OX0 + COB[0], COB[1], -.3, echado=True, z=.125, cuello=.25, cz=.15 + resp)
    elif en("bano", "duerme"):
        g = rampa(f, W("bano") + 8, 9); pose(C0, OX0 + 4.75, 4.05, -.5, cuello=.02, yaw=-.45, ladeo=.1, oreja=.25, brinco=.04 * math.sin(math.pi * g)); cola(C0, f)
        ver_t(POPO_N, f >= W("bano") + 10); p = pop(f, W("bano") + 10, 10); POPO_N.scale = (max(p, .01),) * 3
    elif en("duerme", "lodo"):
        pose(A0, OX0 + COB[0], COB[1], -.45, echado=True, z=.125, cuello=.24 + resp, cz=.16, oreja=.1 + .5 * resp)
    elif en("lodo", "tonto"):
        fl = W("lodo") + 26
        x, y, r, c = ruta([(.0, -.9), (CH[0], CH[1])], W("lodo") - 4, fl, f)
        if f < fl:
            u = rampa(f, fl - 8, 8); pose(C0, OX0 + x, y, r, FR(f) * 1.4, .6, cuello=0, z=.17 * seno(rampa(f, W("lodo") + 8, 8)) + .2 * math.sin(math.pi * u))
        else:
            g = seno(rampa(f, fl, 5)); feliz = .1 * math.sin(f * .22); r2 = lerp(r, -2.3 if False else -.9, seno(rampa(f, fl + 6, 16)))
            pose(C0, OX0 + CH[0], CH[1], r2, echado=True, z=lerp(.2, 0, g), cuello=-.05 + .5 * feliz, yaw=feliz, oreja=.2 + feliz, lodo=True); balistica(GOTAS, f, fl, OX0 + CH[0], CH[1], .2, .15, 34, 0, .85)
    elif en("cierre", "asi"):
        for a, x, y, r, d in ((C0, 0, 0, N2, 0), (A0, -2.2, .2, N2 + .25, 2), (D0_, 2.2, .3, N2 - .25, 4)): pose(a, OX0 + x, y, r, cuello=resp, oreja=vivo + .02 * d); cola(a, f + d)
    elif f >= W("asi"):
        fe = .5 + .5 * math.sin(f * .3)
        pose(C0, OX0, 0, N2, cuello=-.04 - .03 * fe, ladeo=.1 * math.sin(f * .15), oreja=.12 * fe)
        if f >= W("amigo"):
            for a, sx, d in ((A0, -1, 0), (D0_, 1, 5)):
                u = seno(rampa(f, W("amigo") - 1, 12)); pose(a, OX0 + sx * lerp(2.6, 1.35, u), -.15, N2 - sx * -.3, FR(f), .5 if u < 1 else 0, cuello=.0, yaw=-sx * .25 * u, oreja=vivo); cola(a, f + d)

    # ---- D1: palanca y videojuego
    if en("tonto", "egoista"):
        vis4 = en("cuatro", "palanca")
        # trayectoria del cursor en la pantalla: tres viajes a los muros
        f0 = W("tonto") if f < W("juego") else W("juego") if f < W("pruebas") else W("pruebas"); per = 34
        q = (f - f0) / per; n = int(q); u = q - n; lado = 1 if n % 2 == 0 else -1; mv = seno(clamp(u / .72)); dirx = lado * math.sin(math.pi * clamp(u / .72)); hit = u > .72
        CUR.location = (lado * .82 * mv, -.045, 2.05 + .32 * math.sin(math.pi * mv) * (1 if n % 3 else -1)); ver(OKF, hit and f >= W("juego"))
        for j, m in enumerate(MUROS): ver(m, (j == 0) == (lado == 1))
        if vis4:
            for j, (a, x) in enumerate(zip(CUATRO, (-2.45, -.85, .75, 2.4))):
                p = back(rampa(f, W("cuatro") - 3 + j * 4, 10)); pose(a, OX1 + x, -4.2, N2, cuello=resp, oreja=.1 * math.sin(f * .2 + j), brinco=.35 * math.sin(math.pi * rampa(f, W("cuatro") - 3 + j * 4, 11)))
                a["root"].scale = (a["s"] * max(p, .01),) * 3
        JOY.rotation_euler = (-.38 * dirx, 0, 0)
        if not vis4: pose(C1, OX1 + PX1, 0, 0, cuello=.3, cz=-.02 + .02 * math.sin(f * .3), yaw=.13 * dirx, oreja=.12 * math.sin(f * .2), z=.06, brinco=.0)

    # ---- D2: el compañero encerrado
    if en("egoista", "tragon"):
        ab = seno(rampa(f, W("abrieron") + 2, 22)); DOOR.location.y = 1.62 * ab
        x2 = -1.02
        if f < W("encerraron"):
            u = seno(rampa(f, W("egoista"), 10)); pose(C2, OX2 - 1.0, .4, N2, cuello=.03, ladeo=.25 * u, oreja=.25 * u + vivo)
        elif f < W("abrieron"):
            x, y, r, c = ruta([(-3.0, .4), (x2 - .1, -.05)], W("companeros"), W("abrieron") - 2, f); pose(C2, OX2 + x, y, r if c else 0, FR(f), .5 if c else 0, cuello=.18)
        else:
            y = -.05 + 1.62 * ab; q = seno(rampa(f, W("libre") + 6, 14)); pose(C2, OX2 + x2 - .1, y, -.4 * q, FR(f), .35 if 0 < ab < 1 or 0 < q < 1 else 0, cuello=lerp(.22, .0, q), yaw=.2 * (1 - ab) if ab < 1 else -.2 * q, oreja=vivo); cola(C2, f)
        if f >= W("libre"): pose(C2, OX2 - 3.45, 0, 0, cuello=.0 + .04 * math.sin(f * .25 + 1), oreja=vivo); cola(C2, f)
        # el encerrado
        fs = W("abrieron") + 26
        if f < fs:
            nerv = math.sin(f * .35); pose(T2, OX2 + 2.75, .0, math.pi + .12 * math.sin(f * .11), cuello=-.12 + .05 * nerv, yaw=.25 * math.sin(f * .16), oreja=.2 * nerv)
        else:
            f1_ = max(fs + 24, W("libre") + 14); x, y, r, c = ruta([(2.75, 0), (-.02, 0)], fs, f1_, f); g = seno(rampa(f, f1_, 14)); pose(T2, OX2 + x, y, r + 2 * math.pi if False else math.pi, FR(f) * 1.3, .6 if c else 0, cuello=-.05 + .05 * g * math.sin(f * .25), oreja=vivo); cola(T2, f)
        if W("libre") + 14 <= f < W("dato85"):
            p = pop(f, W("libre") + 14, 12); ver(CORA, True); CORA.location = (OX2 - 1.65, 0, 2.35 + .06 * math.sin(f * .15)); CORA.scale = (max(p, .01) * 1.3,) * 3; CORA.rotation_euler = (0, 0, .25 * math.sin(f * .1))
        if en("companeros", "libre") or f < W("encerraron"):
            pose(U2, OX2 - 3.7, -2.0, .7, cuello=.02, oreja=vivo); pose(V2, OX2 - 3.7, 2.6, -.5, cuello=.02, oreja=-vivo)

    # ---- D3: el campo
    if en("tragon", "cierre"):
        XF = -1.3                                                     # donde escarba
        if f < W("campo"):
            u = seno(rampa(f, W("tragon"), 10)); m = math.sin(f * .8); pose(C3, OX3 + XF, YP, -.6, cuello=.08 + .02 * m, cz=.05 + .04 * m, ladeo=.12 * u, oreja=.2 * u)
            ver_t(ZAN_F, False)
        elif f < W("encuentra"):
            x, y, r, c = ruta([(-3.6, YP), (XF, YP)], W("campo") - 4, W("encuentra"), f); oz = .06 * math.sin(f * .55); pose(C3, OX3 + x, y, 0, FR(f) * .8, .3 if c else 0, cuello=.7 + oz, cz=.42 + oz, oreja=oz); cola(C3, f)
            balistica(TERR, f, W("campo"), OX3 + x + 1.35, YP, .08, .07, 16, 2, .6, 0, math.pi)
        elif f < W("triple"):
            oz = .06 * math.sin(f * .6); pose(C3, OX3 + XF, YP, 0, cuello=.7 + oz, cz=.42 + oz, yaw=-.12, oreja=oz); cola(C3, f)
            balistica(TERR, f, W("encuentra"), OX3 + .15, YP, .08, .08, 18, 2, .6, 0)
            for j, o in enumerate(OLOR):                             # rastro de olor: de la zanahoria enterrada a la nariz
                t = ((f - W("encuentra")) * .022 + j / len(OLOR)) % 1; v = f >= W("encuentra") + j; ver(o, v); o.location = (OX3 + lerp(.35, .12, t) + .08 * math.sin(t * 9 + f * .1), lerp(-7.32, -7.1, t), lerp(-.5, .3, t)); s = 1.1 * math.sin(math.pi * clamp(t * .9 + .1)) + .2; o.scale = (s, s, s)
        else:
            p = pop(f, W("triple") - 0, 10); sn = math.sin(f * .9); pose(C3, OX3 + XF, YP, -.55, cuello=-.02 + .03 * sn, cz=-.04 + .04 * sn, oreja=.12 + vivo); cola(C3, f)


# ============================================================ chequeo / camcheck / render
if OPT.get("chequeo") == "1":
    aa = lambda *p: (lambda o: o.name.startswith(p)); an = [a["nm"] for a in TODOS]
    grupos = {n: aa(n + "_") for n in an}; grupos.update(pr=aa("pr_"), sl=aa("sl_"), pasto=aa("pasto_"), cosas=aa("manz_", "popo_", "joy_", "tv_", "pta_", "maiz_"))
    pares = [(a, b) for a in an for b in ("pr", "sl", "pasto", "cosas")] + [(a, b) for i, a in enumerate(an) for b in an[i + 1:]] + [("pr", "pasto"), ("cosas", "pasto")]
    k.chequeo(NF, update, grupos, pares, int(OPT.get("muestras", 60)), PROY / "choques.json", [])
elif OPT.get("camcheck"):
    malos = {}
    for f in range(0, NF, 2):
        sc.frame_set(f); update(f); bpy.context.view_layer.update(); c = k.cam.matrix_world.translation
        for o in sc.objects:
            if o.type in ('MESH', 'CURVE') and not o.hide_render and not o.name.startswith(("duna", "nube", "pasto")):
                bb = [o.matrix_world @ Vector(v) for v in o.bound_box]
                if all(min(v[i] for v in bb) - .15 <= c[i] <= max(v[i] for v in bb) + .15 for i in range(3)): malos.setdefault(o.name, []).append(f)
    print("CAMARA DENTRO:", len(malos)); [print(" ", n, v[:8]) for n, v in malos.items()]
else:
    k.render(NF, SAL, update)
