"""Escena «Frankenstein» (corto de 30 s): laboratorio, castillo, aldea, páramo, hielo y acantilado en bloques flotantes."""
import math, random, sys, zlib
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Euler

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from toon3d import Kit, clamp, seno, cub, back, rampa, lerp, pop, lin   # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PROY, SAL = Path(argv[0]), Path(argv[1])
OPT = {argv[i][2:]: argv[i + 1] for i in range(2, len(argv) - 1, 2) if argv[i].startswith("--")}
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


# ============================================================ FRANKENSTEIN · 900 cuadros, 30 fps
NF = 900
T = dict(a1=0, b1=60, a2=150, b2=216, c2=258, a3=300, b3=372, a4=450, b4=516, c4=570, a5=630, b5=702, a6=780, fin=900)
RAYO2A, RAYO6 = 196, 882
rp = random.Random(5)
O0, O1, O2, O3, O4, O5 = 0.0, 200.0, 400.0, 600.0, 800.0, 1000.0
BLOQUE = {}
def cj(n, x0, y0, z0, x1, y1, z1, c, parent=None):
    o = k.caja(n, x0, y0, z0, x1, y1, z1, low("c" + c, c) if isinstance(c, str) else c, bisel=False)
    if parent is not None: o.parent = parent
    return o


# ------------------------------------------------------------ persona por partes (+X = frente)
def persona(nm, piel, pelo, torso, manga, pant, alto=1.75, ancho=1.0, abrigo=None, criatura=False):
    e = alto / 1.79; root = vacio(nm); root.scale = (e, e, e); A = ancho
    mp, mh, mt, mm, mn = low("piel" + piel, piel), low("pelo" + pelo, pelo), low("ropa" + torso, torso), low("ropa" + manga, manga), low("ropa" + pant, pant); mb = low("bota", "#17141A")
    tr = vacio(nm + "_tr", (0, 0, .92), root)
    loft(nm + "_torso", [(0, 0, -.06, .16 * A, .11), (0, 0, .08, .155 * A, .11), (.01, 0, .3, .205 * A, .135), (0, 0, .47, .215 * A, .12), (-.01, 0, .55, .1 * A, .075)], mt, 9, .02, tr)
    if not criatura:
        loft(nm + "_pech", [(.118, 0, .22, .035, .02), (.13, 0, .38, .06, .02), (.09, 0, .5, .05, .02)], low("camisa", "#D9D6CB"), 5, 0, tr)
        loft(nm + "_corb", [(.1, 0, .5, .055, .035), (.135, 0, .44, .03, .02), (.145, 0, .33, .018, .012)], low("negro", "#1A191F"), 5, .02, tr)
    if abrigo:
        ma = low("ropa" + abrigo, abrigo)
        loft(nm + "_falda", [(0, 0, .1, .17 * A, .125), (-.02, 0, -.15, .215 * A, .17), (-.05, 0, -.5, .27 * A, .22), (-.07, 0, -.66, .29 * A, .24)], ma, 10, .07, tr)
        loft(nm + "_cuellab", [(-.03, 0, .46, .16 * A, .12), (-.045, 0, .6, .145 * A, .115)], ma, 8, .03, tr)
    cn = vacio(nm + "_cn", (0, 0, .53), tr); loft(nm + "_cuello", [(-.01, 0, -.03, .058 * A, .062), (.01, 0, .1, .052 * A, .058)], mp, 7, .01, cn)
    cz = vacio(nm + "_cz", (.012, 0, .06), cn)
    loft(nm + "_cara", [(.045, 0, -.005, .035, .035), (.03, 0, .04, .068, .076), (.018, 0, .1, .08, .092), (.012, 0, .15, .083, .095), (.0, 0, .21, .08, .095), (-.01, 0, .262, .045, .06)], mp, 9, .015, cz)
    loft(nm + "_nariz", [(.098, 0, .155, .011, .012), (.128, 0, .105, .018, .02), (.108, 0, .088, .013, .01)], mp, 5, 0, cz)
    neg = low("ojo", "#141210"); ojos = []; cejas = []
    for sg in (1, -1):
        o = bola(f"{nm}_ojo{sg}", .0185, low("blanco_ojo", "#E8E6DC") if not criatura else k.plano("ojo_c", "#F3DFA0", 1.15), (.7, 1.15, .85), 2, (.096, sg * .035, .146), cz, 0); ojos.append(o)
        i = bola(f"{nm}_iris{sg}", .0115, low("iris", "#3C4B57") if not criatura else low("iris_c", "#5A3A12"), (.7, 1, 1), 1, (.1085, sg * .035, .146), cz, 0); ojos.append(i)
        loft(f"{nm}_ojera{sg}", [(.088, sg * .02, .128, .004, .006), (.088, sg * .05, .13, .004, .006)], low("ojera" + piel, "#A98F86" if not criatura else "#8D8A5C"), 4, 0, cz)
        q = vacio(f"{nm}_ce{sg}", (.108, sg * .037, .175), cz); loft(f"{nm}_ceja{sg}", [(0, -.021, 0, .006, .006), (.002, 0, .002, .007, .007), (-.008, .021, 0, .004, .004)], mh, 5, 0, q); cejas.append((q, sg))
    boca = bola(nm + "_boca", .02, low("labio", "#6E3B3A" if not criatura else "#2E2226"), (.35, 1.1, .22), 2, (.103, 0, .056), cz, 0)
    # pelo
    loft(nm + "_pelo0", [(-.035, 0, .1, .087, .075), (-.03, 0, .17, .096, .098), (-.018, 0, .24, .09, .102), (-.01, 0, .292, .048, .06)], mh, 9, .05, cz)
    loft(nm + "_flec", [(.07, .062, .2, .02, .03), (.07, 0, .247, .028, .025), (.062, -.065, .205, .02, .03)], mh, 6, .06, cz)
    if criatura:
        for j, (x, y, l) in enumerate(((-.08, 0, .26), (-.06, .06, .3), (-.06, -.06, .28), (-.01, .088, .24), (-.01, -.088, .26), (.04, .086, .15))):
            loft(f"{nm}_mech{j}", [(x, y, .2, .03, .03), (x - .015, y * 1.12, .06, .034, .03), (x - .01, y * 1.2, .2 - l, .008, .008)], mh, 5, .06, cz)
        ms = low("hilo", "#2A1A1C")                                    # sutura: sien → mandíbula
        P_ = [(.075, .066, .205), (.082, .07, .16), (.084, .068, .11), (.079, .06, .065), (.068, .046, .025)]
        loft(nm + "_sut", [(*p, .0035, .0035) for p in P_], ms, 4, 0, cz)
        for j in range(7):
            u = j / 6 * 3.99; a = int(u); p = Vector(P_[a]).lerp(Vector(P_[a + 1]), u - a); loft(f"{nm}_pt{j}", [(p.x + .009, p.y - .012, p.z + .003, .003, .003), (p.x - .006, p.y + .012, p.z - .003, .003, .003)], ms, 4, 0, cz)
        for j in range(10): a = j / 10 * 6.28; bola(f"{nm}_ptc{j}", .009, ms, (.6, .6, 1.6), 0, (.06 * math.cos(a), .058 * math.sin(a), .035), cn, 0)
    else:
        loft(nm + "_coleta", [(-.1, 0, .13, .03, .03), (-.13, 0, .06, .034, .03), (-.12, 0, -.04, .01, .01)], mh, 6, .06, cz)
        for sg in (1, -1): loft(f"{nm}_mechv{sg}", [(.05, sg * .078, .2, .018, .02), (.052, sg * .088, .13, .015, .016), (.06, sg * .082, .07, .003, .003)], mh, 5, .05, cz)
    br = {}
    for sg, lado in ((1, "i"), (-1, "d")):
        sh = vacio(f"{nm}_sh{lado}", (0, sg * .225 * A, .46), tr); loft(f"{nm}_brz{lado}", [(0, 0, .035, .05 * A, .055), (0, 0, -.06, .062 * A, .065), (0, 0, -.29, .048 * A, .05)], mm, 7, .03, sh)
        el = vacio(f"{nm}_el{lado}", (0, 0, -.29), sh); loft(f"{nm}_ant{lado}", [(0, 0, .02, .05 * A, .052), (0, 0, -.2, .046 * A, .046)], mm, 7, .03, el); loft(f"{nm}_mun{lado}", [(0, 0, -.18, .03, .032), (0, 0, -.265, .028, .03)], mp, 6, .01, el)
        ma_ = vacio(f"{nm}_ma{lado}", (0, 0, -.26), el); loft(f"{nm}_palma{lado}", [(0, 0, .01, .02, .03), (0, 0, -.05, .021, .046), (0, 0, -.09, .017, .043)], mp, 6, .01, ma_)
        ded = []
        for j in range(4):
            d = vacio(f"{nm}_d{lado}{j}", (.033 - j * .022, 0, -.088), ma_); L_ = (.062, .07, .066, .05)[j]
            loft(f"{nm}_de{lado}{j}", [(0, 0, .005, .0105, .0105), (0, 0, -L_ * .5, .01, .01)], mp, 5, 0, d); d2 = vacio(f"{nm}_e{lado}{j}", (0, 0, -L_ * .5), d); loft(f"{nm}_df{lado}{j}", [(0, 0, .003, .0098, .0098), (0, 0, -L_ * .6, .006, .006)], mp, 5, 0, d2); ded.append((d, d2))
        pu = vacio(f"{nm}_pu{lado}", (.038, 0, -.03), ma_); pu.rotation_euler = (0, -.6, 0); loft(f"{nm}_pul{lado}", [(0, 0, 0, .012, .012), (0, 0, -.06, .008, .008)], mp, 5, 0, pu)
        br[lado] = (sh, el, ma_, ded, sg)
    pi = {}
    for sg, lado in ((1, "i"), (-1, "d")):
        hp = vacio(f"{nm}_hp{lado}", (0, sg * .09 * A, .9), root); loft(f"{nm}_mus{lado}", [(0, 0, .04, .085 * A, .09), (0, 0, -.42, .058 * A, .062)], mn, 7, .02, hp)
        kn = vacio(f"{nm}_kn{lado}", (0, 0, -.42), hp); loft(f"{nm}_pan{lado}", [(0, 0, .02, .06 * A, .062), (0, 0, -.2, .052 * A, .056)], mn, 7, .02, kn)
        loft(f"{nm}_bo{lado}", [(0, 0, -.14, .062 * A, .066), (.0, 0, -.4, .052 * A, .06), (.01, 0, -.47, .056 * A, .075)], mb, 7, .02, kn); loft(f"{nm}_pie{lado}", [(-.05, 0, -.44, .045 * A, .035), (.1, 0, -.445, .05 * A, .03), (.19, 0, -.455, .03 * A, .018)], mb, 7, .01, kn); pi[lado] = (hp, kn)
    todo = [o for o in root.children_recursive if o.type == 'MESH']
    return dict(nm=nm, root=root, tr=tr, cn=cn, cz=cz, ojos=ojos, cejas=cejas, boca=boca, br=br, pi=pi, e=e, todo=todo, vis=True, falda=[o for o in todo if o.name.endswith("_falda")])


def ver(o, v):
    if o.hide_render == v: o.hide_render = not v; o.hide_viewport = not v


def posa(P, x, y, rumbo, z=0, fase=0, amp=0, torso=0, giro=0, cab=(0, 0, 0), bd=(0, 0, .15), bi=(0, 0, .15), dd=.25, di=.25, ceja=0, boca=.22, ojo=1.0, rod=None, acostado=False, sentado=False):
    """b* = (levanta adelante, abre al lado, dobla codo) · cab = (inclina, gira, ladea) · rod = de rodillas (0..1)."""
    if not P["vis"]:
        for o in P["todo"]: ver(o, True)
        P["vis"] = True
    e = P["e"]; r = P["root"]; r.location = (x, y, z); r.rotation_euler = (0, 0, rumbo)
    P["tr"].rotation_euler = (0, torso, giro); P["cn"].rotation_euler = (cab[2] * .4, cab[0] * .4, cab[1] * .4); P["cz"].rotation_euler = (cab[2] * .6, cab[0] * .6, cab[1] * .6)
    for lado, b, cu in (("d", bd, dd), ("i", bi, di)):
        sh, el, ma, ded, sg = P["br"][lado]; os_ = amp * .7 * math.sin(fase + (0 if lado == "d" else math.pi)); sh.rotation_euler = (sg * (b[1] + .06), -(b[0] + os_), 0); el.rotation_euler = (0, -b[2], 0)
        for j, (d, d2) in enumerate(ded): c_ = cu[j] if isinstance(cu, (list, tuple)) else cu; d.rotation_euler = (-sg * c_, 0, 0); d2.rotation_euler = (-sg * c_ * 1.3, 0, 0)
    for lado, ph in (("d", math.pi), ("i", 0)):
        hp, kn = P["pi"][lado]; s = math.sin(fase + ph); hp.rotation_euler = (0, -amp * s, 0); kn.rotation_euler = (0, max(0, amp * 1.3 * math.sin(fase + ph - 1.2)), 0)
        if sentado: hp.rotation_euler = (0, -math.pi / 2, 0); kn.rotation_euler = (0, .04, 0)
        if rod is not None: hp.rotation_euler = (0, -.12 * rod, 0); kn.rotation_euler = (0, 1.66 * rod, 0)
    if rod is not None: r.location.z = z - .4 * e * rod
    elif amp: r.location.z = z + .018 * abs(math.sin(fase)) * e
    if sentado: r.location.z = z - .82 * e
    if acostado: r.rotation_euler = (0, -math.pi / 2, 0)
    for o in P["ojos"]: o.scale.z = max(.05, ojo * .74) * (.95 if "ojo" in o.name.split("_")[1] else 1)
    for q, sg in P["cejas"]: q.rotation_euler = (sg * ceja, 0, 0)
    P["boca"].scale.z = boca


BRI = bola("brillo", .0036, k.plano("brillo", "#FFFFFF", 3.0), (1, 1, 1), 1, (0, 0, -9), None, 0)
def quita(P):
    if P["vis"]:
        for o in P["todo"]: ver(o, False)
        P["vis"] = False


# ------------------------------------------------------------ bloques, nieve, lluvia, rayos
def pone(b, antes):
    """Todo lo creado desde `antes` pertenece al bloque b (se dibuja solo en sus tomas)."""
    BLOQUE.setdefault(b, []).extend(o for o in sc.objects if o.name not in antes and o.type in ('MESH', 'CURVE'))
def nombres(): return set(o.name for o in sc.objects)


def losa(nm, ox, sx, sy, capas, jit=.0):
    """Bloque flotante con corte de estratos; abajo termina en roca quebrada."""
    for i, (c, z1, z0) in enumerate(capas): cj(f"sl_{nm}{i}", ox - sx, -sy, z0, ox + sx, sy, z1, c)
    zb = capas[-1][2]; mr = low("roca_b", "#2E323C")
    for j in range(int(sx * sy / 2.2)):
        x, y = rp.uniform(-sx * .9, sx * .9), rp.uniform(-sy * .9, sy * .9); h = 1.6 * (1 - max(abs(x) / sx, abs(y) / sy) * .7) * rp.uniform(.6, 1.3)
        o = cono(f"sb_{nm}{j}", .04, rp.uniform(.7, 1.2), h, 6, mr, (ox + x, y, zb - h + .05))


def malla_puntos(nm, n, caja3, fn, mat):
    me = bpy.data.meshes.new(nm); bm = bmesh.new(); a, b, h = caja3
    for _ in range(n):
        x, y, z = rp.uniform(-a, a), rp.uniform(-b, b), rp.uniform(0, h)
        for dz in (0, h): fn(bm, x, y, z + dz)                          # dos copias: al moverla en ciclo no se nota
    bm.to_mesh(me); bm.free(); o = obj(nm, me, mat); o.visible_shadow = False; return o
def gota(bm, x, y, z):
    w, L = .006, .42; v = [bm.verts.new(p) for p in ((x - w, y, z), (x + w, y, z), (x + w + .05, y, z + L), (x - w + .05, y, z + L))]; bm.faces.new(v)
def copo(bm, x, y, z):
    r = rp.uniform(.014, .034); v = [bm.verts.new(p) for p in ((x - r, y, z), (x, y - r, z), (x + r, y, z), (x, y, z + r * 1.3), (x, y, z - r * 1.3))]
    for f_ in ((0, 1, 3), (1, 2, 3), (1, 0, 4), (2, 1, 4)): bm.faces.new([v[q] for q in f_])
def cae(o, f, ox, vz, h, viento=0, y=0):
    d = (f * vz) % h; o.location = (ox + (math.sin(f * .02) * viento), y, -d - 1.5)


def rayo(nm, p0, p1, semi, g=.09, ramas=3):
    r_ = random.Random(semi); a, b = Vector(p0), Vector(p1); n = 11; P = []
    for i in range(n + 1): u = i / n; q = a.lerp(b, u); w = math.sin(math.pi * u) * (b - a).length * .055 + .02; P.append(q + Vector((r_.uniform(-w, w), r_.uniform(-w, w) * .3, 0)) * (0 < i < n))
    m = k.plano("rayo", "#EAF4FF", 6.0); os_ = [loft(nm, [(*q, g * (1 - .5 * i / n), g * (1 - .5 * i / n)) for i, q in enumerate(P)], m, 5, 0)]
    for j in range(ramas):
        i = r_.randint(2, n - 3); d = Vector((r_.choice((-1, 1)) * r_.uniform(.8, 1.8), 0, -r_.uniform(.8, 1.7))) * (b - a).length * .09; q = P[i]; os_.append(loft(f"{nm}r{j}", [(*q, g * .55, g * .55), (*(q + d * .5 + Vector((.12, 0, .1))), g * .4, g * .4), (*(q + d), .008, .008)], m, 4, 0))
    for o in os_: o.visible_shadow = False; ver(o, False)
    return os_


def ojiva(nm, x, y, z0, w, h, mat, prof=.04):
    """Ventana gótica en punta mirando a −y."""
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h * .62), (w * .4, h * .78), (w * .2, h * .92), (0, h), (-w * .2, h * .92), (-w * .4, h * .78), (-w / 2, h * .62)]
    me = bpy.data.meshes.new(nm); bm = bmesh.new(); A = [bm.verts.new((px, -prof, pz)) for px, pz in pts]; B_ = [bm.verts.new((px, prof, pz)) for px, pz in pts]; bm.faces.new(A); bm.faces.new(list(reversed(B_)))
    for j in range(9): q = (j + 1) % 9; bm.faces.new((A[j], B_[j], B_[q], A[q]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = obj(nm, me, mat); o.location = (x, y, z0); return o


def nubes_t(nm, ox, n, y0, z0, z1, esc=1.0, ab=40):
    m1, m2 = low("nubeA", "#3A465A"), low("nubeB", "#2B3546")
    for j in range(n):
        x = -ab + 2 * ab * (j + .5) / n + rp.uniform(-3, 3); y = y0 + rp.uniform(-4, 6); z = rp.uniform(z0, z1)
        for q in range(3): bola(f"nub_{nm}{j}{q}", rp.uniform(2.6, 5) * esc, m1 if (j + q) % 2 else m2, (1.7, .8, .55), 1, (ox + x + rp.uniform(-5, 5) * esc, y, z + rp.uniform(-1.4, 1.4)), None, .1).visible_shadow = False
def picos(nm, ox, n, y0, h, c="#2A3445", nieve=None, ab=60):
    for j in range(n):
        x = -ab + 2 * ab * j / (n - 1) + rp.uniform(-4, 4); hh = h * rp.uniform(.6, 1.25); w = hh * rp.uniform(.75, 1.0); y = y0 + rp.uniform(0, 12); o = cono(f"pic_{nm}{j}", w, .05, hh, 6, low("pico" + c, c), (ox + x, y, -6)); o.rotation_euler = (0, 0, j); o.visible_shadow = False
        if nieve: o = cono(f"pin_{nm}{j}", w * .37, .04, hh * .37, 6, low("nieve_p", nieve), (ox + x, y, -6 + hh * .635)); o.rotation_euler = (0, 0, j); o.visible_shadow = False


# ------------------------------------------------------------ 0 · laboratorio
b0 = nombres(); PIE1, PIE2, PIE3 = "#4A5262", "#3F4655", "#565F70"
losa("lab", O0, 4.6, 3.9, (("#363C49", 0, -.35), ("#5A4A3F", -.35, -.9), ("#3E3A40", -.9, -1.5)))
for i in range(9):
    for j in range(7): cj(f"piso{i}{j}", -4.5 + i * 1.0 + .015, -3.8 + j * 1.08 + .015, 0, -4.5 + (i + 1) * 1.0 - .015, -3.8 + (j + 1) * 1.08 - .015, .03 + .008 * ((i * 7 + j * 3) % 3), (PIE1, PIE2, PIE3)[(i * 5 + j * 2) % 3])
def muro(nm, eje, fijo, a0, a1, alto, sentido):
    z = 0; fila = 0
    while z < alto - .01:
        a = a0 - (.45 if fila % 2 else 0)
        while a < a1:
            p, q = max(a, a0) + .012, min(a + .9, a1) - .012; g = rp.uniform(0, .05); c = (PIE1, PIE2, PIE3)[rp.randrange(3)]
            if q > p:
                if eje == "x": cj(f"mu_{nm}{fila}_{a:.1f}", p, fijo - g, z + .012, q, fijo + .4, z + .5 - .012, c)
                else: cj(f"mu_{nm}{fila}_{a:.1f}", fijo - g, p, z + .012, fijo + .4, q, z + .5 - .012, c)
            a += .9
        z += .5; fila += 1
muro("f", "x", 3.45, -4.6, 4.6, 6.0, 1); muro("r", "y", 4.2, -3.9, 3.4, 5.0, 1)
VID = k.plano("vidrio_luna", "#5E86B8", 1.0)
ojiva("vent_m", 0, 3.42, 1.55, 2.05, 4.15, low("marco", "#2A2F3A"), .1); ojiva("vent_v", 0, 3.3, 1.7, 1.72, 3.8, VID, .02)
for x in (-.3, .3): cj(f"vent_b{x}", x - .025, 3.23, 1.7, x + .025, 3.27, 5.05, "#1E222B")
for z in (2.4, 3.1, 3.8, 4.5): cj(f"vent_h{z}", -.84, 3.22, z - .025, .84, 3.26, z + .025, "#1E222B")
# escritorio, libros, vela
MAD, MAD2 = "#5B3B28", "#45291C"
cj("esc_t", -1.15, .75, .78, 1.0, 1.6, .86, MAD)
for x in (-1.08, .85):
    for y in (.8, 1.47): cj(f"esc_p{x}{y}", x, y, .03, x + .09, y + .09, .78, MAD2)
COL = ("#6E2B2B", "#2F4A52", "#7A5B2E", "#3E3550", "#4C5A35", "#8A7C62")
def libros(nm, x, y, z, n):
    for j in range(n): w, d, h = rp.uniform(.26, .36), rp.uniform(.19, .25), rp.uniform(.045, .08); o = cj(f"{nm}{j}", -w / 2, -d / 2, 0, w / 2, d / 2, h, COL[rp.randrange(6)]); o.location = (x, y, z + h / 2); o.rotation_euler = (0, 0, rp.uniform(-.3, .3)); z += h
libros("lib_a", -.88, 1.15, .86, 5); libros("lib_b", .76, 1.3, .86, 3); libros("lib_c", -1.6, 1.3, .04, 6); libros("lib_d", 1.5, 1.2, .04, 4)
cj("papel", -.28, .84, .862, .2, 1.16, .868, "#D8CBA6"); cj("papel2", -.5, .95, .861, -.2, 1.3, .865, "#C9BA92")
VX, VY = .5, 1.0; loft("vela", [(VX, VY, .86, .035, .035), (VX, VY, 1.04, .03, .03)], low("cera", "#E8DCC0"), 7, .03); loft("vela_p", [(VX, VY, .86, .09, .09), (VX, VY, .885, .08, .08)], low("laton", "#A5803C"), 9, 0)
FLAMA = loft("flama", [(0, 0, 0, .004, .004), (0, 0, .03, .017, .017), (0, 0, .085, .002, .002)], k.plano("flama", "#FFC768", 4.0), 6, 0); FLAMA.location = (VX, VY, 1.045)
# mesa del experimento (a lo largo de x) y aparatos
MX, MY = .15, -1.15; MZ = .92
cj("mes_t", MX - 1.65, MY - .52, MZ - .1, MX + 1.55, MY + .52, MZ, MAD)
for x in (MX - 1.5, MX + 1.3):
    for y in (MY - .45, MY + .33): cj(f"mes_p{x:.1f}{y:.1f}", x, y, .03, x + .12, y + .12, MZ - .1, MAD2)
for sg, (x, y) in ((1, (-2.3, .5)), (2, (2.6, 1.9))):                    # bobinas de cobre
    cj(f"bob_b{sg}", x - .32, y - .32, .03, x + .32, y + .32, .4, "#33261F"); loft(f"bob_c{sg}", [(x, y, .4, .1, .1), (x, y, 1.75, .1, .1)], low("ceram", "#C9C2B2"), 8, 0)
    for j in range(9): loft(f"bob_a{sg}{j}", [(x, y, .5 + j * .125, .185, .185), (x, y, .56 + j * .125, .185, .185)], low("cobre", "#B8693A"), 10, 0)
    bola(f"bob_e{sg}", .2, low("laton", "#A5803C"), (1, 1, 1), 2, (x, y, 1.92), None, 0)
CH1 = rayo("chis1", (-2.1, .5, 1.95), (-.95, -.8, 1.35), 4, .018, 2); CH2 = rayo("chis2", (2.4, 1.9, 1.95), (.9, -.8, 1.4), 8, .018, 2)
# frascos
def frasco(nm, x, y, z, s, c): loft(nm, [(x, y, z, .075 * s, .075 * s), (x, y, z + .13 * s, .08 * s, .08 * s), (x, y, z + .19 * s, .03 * s, .03 * s), (x, y, z + .27 * s, .035 * s, .035 * s)], k.plano("liq" + c, c, .75), 9, 0)
for j, (x, y, z, s, c) in enumerate(((-.72, .9, .86, .8, "#4FB3A6"), (.32, 1.42, .86, .9, "#7FA8D8"), (4.02, -.2, 1.76, 1.1, "#4FB3A6"), (4.02, .3, 1.76, 1.4, "#7FA8D8"), (4.02, .8, 1.76, 1.0, "#A7B858"), (4.02, -.9, 2.56, 1.2, "#7FA8D8"), (4.02, 1.1, 2.56, 1.1, "#4FB3A6"))): frasco(f"fra{j}", x, y, z, s, c)
for z in (.95, 1.7, 2.5): cj(f"est{z}", 3.85, -1.9, z, 4.2, 1.9, z + .06, MAD)
for z in (1.01, 1.76, 2.56):
    y = -1.85
    while y < -1.05 if z != 1.01 else y < 1.7: g = rp.uniform(.05, .1); cj(f"lbe{z}{y:.2f}", 3.92, y, z, 4.17, y + g - .006, z + rp.uniform(.28, .4), COL[rp.randrange(6)]); y += g
FRC = loft("fr_cae", [(0, 0, 0, .08, .08), (0, 0, .14, .085, .085), (0, 0, .2, .03, .03), (0, 0, .28, .036, .036)], k.plano("liq#7FA8D8", "#7FA8D8", .75), 9, 0)
VIDR = [bola(f"vidr{j}", .035, k.plano("liq#7FA8D8", "#7FA8D8", .75), (1, .4, 1), 0, (0, 0, -9), None, .2) for j in range(10)]
for j, (x, z, w, h) in enumerate(((-1.95, 2.3, .8, 1.1), (-2.95, 2.0, .6, .8), (1.9, 2.4, .7, .95))):   # láminas de anatomía
    cj(f"lam{j}", x - w / 2, 3.36, z, x + w / 2, 3.39, z + h, "#C9BA92"); c = z + h * .5
    bola(f"lam_c{j}", .08 * h, low("tinta", "#4A2E22"), (1, .12, 1.2), 1, (x, 3.35, c + h * .33), None, 0); loft(f"lam_t{j}", [(x, 3.35, c - h * .1, .09 * h, .008), (x, 3.35, c + h * .22, .13 * h, .008)], low("tinta", "#4A2E22"), 6, 0)
    for sg in (1, -1): loft(f"lam_b{j}{sg}", [(x + sg * .13 * h, 3.35, c + h * .19, .02 * h, .008), (x + sg * .28 * h, 3.35, c - h * .02, .015 * h, .008)], low("tinta", "#4A2E22"), 4, 0); loft(f"lam_p{j}{sg}", [(x + sg * .05 * h, 3.35, c - h * .1, .025 * h, .008), (x + sg * .1 * h, 3.35, c - h * .42, .015 * h, .008)], low("tinta", "#4A2E22"), 4, 0)
# sábana
MS = low("sabana", "#C9CEd2".upper())
SAB1 = loft("sab1", [(MX - 1.5, MY, MZ + .1, .3, .1), (MX - 1.32, MY, MZ + .16, .36, .19), (MX - 1.12, MY, MZ + .13, .4, .14), (MX - .75, MY, MZ + .2, .56, .2), (MX - .1, MY, MZ + .17, .5, .16), (MX + .7, MY, MZ + .14, .42, .13), (MX + 1.1, MY, MZ + .2, .36, .2), (MX + 1.25, MY, MZ + .08, .3, .08)], MS, 12, .05)
SAB2 = loft("sab2", [(MX - .74, MY, MZ + .2, .37, .22), (MX - .6, MY, MZ + .23, .38, .25), (MX - .1, MY, MZ + .21, .36, .22), (MX + .7, MY, MZ + .14, .34, .13), (MX + 1.12, MY, MZ + .2, .32, .2), (MX + 1.25, MY, MZ + .08, .26, .08)], MS, 12, .05)
pone(0, b0)

# ------------------------------------------------------------ 1 · castillo
b1 = nombres(); losa("cas", O1, 7, 6, (("#3B4550", 0, -.5), ("#4A3F3C", -.5, -1.6), ("#2F2C33", -1.6, -3)))
def torre(nm, x, y, r, h, tejado, luces=()):
    c1, c2 = low("muroA", "#454E60"), low("muroB", "#3A4252"); z = 0; j = 0
    while z < h - .01: loft(f"tor_{nm}{j}", [(O1 + x, y, z, r * (1 + .02 * (j % 2)), r * (1 + .02 * (j % 2))), (O1 + x, y, min(z + .98, h), r * (1 + .02 * (j % 2)), r * (1 + .02 * (j % 2)))], c1 if j % 2 else c2, 10, .01); z += 1; j += 1
    loft(f"tor_{nm}a", [(O1 + x, y, h, r * 1.05, r * 1.05), (O1 + x, y, h + .35, r * 1.25, r * 1.25), (O1 + x, y, h + .7, r * 1.25, r * 1.25)], c2, 10, 0); cono(f"tor_{nm}t", r * 1.32, .03, tejado, 10, low("teja", "#232836"), (O1 + x, y, h + .7))
    for q, (dx, z) in enumerate(luces): ojiva(f"tor_{nm}l{q}", O1 + x + dx, y - r * 1.0, z, .5, 1.05, low("marco", "#2A2F3A"), .08); ojiva(f"tor_{nm}v{q}", O1 + x + dx, y - r * 1.0 - .07, z + .08, .36, .86, k.plano("luz_cas", "#FFB455", 1.5), .03)
torre("p", 0, 1.2, 1.7, 13, 4.2, ((0, 10.8), (-.5, 6.2), (.45, 3.2))); torre("i", -3.3, 2.2, 1.15, 7.5, 3.0, ((0, 5.6),)); torre("d", 3.4, 2.6, 1.3, 9.2, 3.3, ((.1, 7.0), (-.2, 3.0)))
for x0, x1, y, h in ((-2.4, -1.4, 1.9, 5), (1.4, 2.4, 2.0, 5.6)): cj(f"lien{x0}", O1 + x0 - .3, y, 0, O1 + x1 + .3, y + .8, h, "#3A4252")
loft("vara", [(O1, 1.2, 17.6, .045, .045), (O1, 1.2, 20.2, .02, .02)], low("cobre", "#B8693A"), 6, 0); bola("vara_b", .13, low("laton", "#A5803C"), (1, 1, 1), 1, (O1, 1.2, 18.8), None, 0)
for j in range(16): a = rp.uniform(0, 6.28); bola(f"rocc{j}", rp.uniform(.3, .75), low("roca", "#434B59"), (1.2, 1, .8), 1, (O1 + 5.6 * math.cos(a), 4.6 * math.sin(a), .1), None, .15)
RA2 = rayo("rayo2", (O1 + 2.5, 3, 34), (O1, 1.2, 20.2), 12, .13, 4); nubes_t("n1", O1, 7, 26, 15, 30, 1.2, 30); picos("p1", O1, 9, 45, 22)
LL1 = malla_puntos("lluv1", 420, (6, 5, 14), gota, k.plano("lluvia", "#8FA9C9", .55)); pone(1, b1)

# ------------------------------------------------------------ 2 · aldea nevada
b2 = nombres(); NIE = "#B9C8DA"; losa("ald", O2, 6.5, 6.5, ((NIE, 0, -.3), ("#6B5B52", -.3, -.9), ("#3E3A40", -.9, -1.6)))
def casa(nm, x, y, w, d, h, c):
    cj(f"cas_{nm}m", O2 + x - w / 2, y, 0, O2 + x + w / 2, y + d, h, c); mt, mn_ = low("vigas", "#33241C"), low("nieve_t", "#CBD8E6")
    for q in (-1, -.36, .36, 1): cj(f"cas_{nm}v{q}", O2 + x + q * (w / 2 - .06) - .06, y - .05, 0, O2 + x + q * (w / 2 - .06) + .06, y + .02, h, mt)
    cj(f"cas_{nm}vh", O2 + x - w / 2, y - .06, h - .14, O2 + x + w / 2, y + .02, h, mt); H_ = w * .62; me = bpy.data.meshes.new(nm)
    for q, (e1, mat, dz) in enumerate(((.35, mt, 0), (.42, mn_, .13))):
        me = bpy.data.meshes.new(f"tej{nm}{q}"); bm = bmesh.new(); W_ = w / 2 + e1; A = [bm.verts.new((O2 + x + a, yy, h + dz + b)) for yy in (y - .35, y + d + .35) for a, b in ((-W_, -.14), (0, H_), (W_, -.14), (W_, -.02), (0, H_ + .16), (-W_, -.02))]
        for s_ in range(6): t_ = (s_ + 1) % 6; bm.faces.new((A[s_], A[t_], A[t_ + 6], A[s_ + 6]))
        for L_ in ((0, 1, 4, 5), (1, 2, 3, 4)): bm.faces.new([A[i] for i in L_]); bm.faces.new([A[i + 6] for i in reversed(L_)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); obj(f"tej{nm}{q}", me, mat)
    me = bpy.data.meshes.new(f"hast{nm}"); bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((O2 + x - w / 2, y + .01, h), (O2 + x + w / 2, y + .01, h), (O2 + x, y + .01, h + H_ * .97))]); bm.to_mesh(me); bm.free(); obj(f"hast{nm}", me, low("c" + c, c))
    cj(f"chim{nm}", O2 + x + w * .22, y + d * .5, h, O2 + x + w * .22 + .5, y + d * .5 + .5, h + H_ + .5, "#4A4048")
casa("a", 0, 1.6, 4.0, 3.4, 2.9, "#8F8574"); casa("b", -5.0, 3.0, 2.6, 2.6, 2.4, "#7A7468"); casa("c", 5.0, 3.0, 2.6, 2.6, 2.5, "#857A6C")
LUZV = k.plano("luz_vent", "#FFB24D", 1.6); cj("ven_v", O2 - .52, 1.5, 1.35, O2 + .52, 1.56, 2.35, LUZV); cj("ven_x", O2 - .025, 1.47, 1.35, O2 + .025, 1.5, 2.35, "#33241C"); cj("ven_y", O2 - .52, 1.47, 1.83, O2 + .52, 1.5, 1.88, "#33241C")
for a in ((-.6, 1.27, .6, 1.35), (-.6, 2.35, .6, 2.43)): cj(f"ven_m{a[1]}", O2 + a[0], 1.45, a[1], O2 + a[2], 1.58, a[3], "#33241C")
ALD = [bola("ald_c", .13, low("sombra_a", "#3A2414"), (1, .15, 1.2), 1, (O2 + .2, 1.49, 1.83), None, .03), loft("ald_t", [(O2 + .2, 1.49, 1.36, .02, .23), (O2 + .2, 1.49, 1.6, .02, .2), (O2 + .2, 1.49, 1.7, .02, .06)], low("sombra_a", "#3A2414"), 7, 0)]
POS = []
for sg in (1, -1):
    h_ = vacio(f"post{sg}", (O2 + sg * .57, 1.43, 0)); POS.append((h_, sg))
    for j in range(3): o = cj(f"postg{sg}{j}", -.18 + j * .0, -.03, 0, 0, .0, 1.02, "#5A3B2B" if j % 2 else "#694632"); o.parent = h_; o.location = (-sg * (.095 + j * .185), -.015, 1.85)
def seco(nm, x, y, s):
    mt = low("tr_seco", "#2B2730"); loft(f"sec_{nm}", [(x, y, 0, .15 * s, .15 * s), (x + .08 * s, y, 1.1 * s, .1 * s, .1 * s), (x - .05 * s, y, 2.2 * s, .06 * s, .06 * s), (x + .1 * s, y, 3.2 * s, .012, .012)], mt, 6, .05)
    for j in range(6): a = j * 1.3 + rp.uniform(0, 1); z = (1.0 + j * .33) * s; L_ = (1.2 - j * .13) * s; loft(f"ser_{nm}{j}", [(x, y, z, .045 * s, .045 * s), (x + L_ * .55 * math.cos(a), y + L_ * .55 * math.sin(a), z + .35 * s, .03 * s, .03 * s), (x + L_ * math.cos(a + .3), y + L_ * math.sin(a + .3), z + .85 * s, .006, .006)], mt, 5, .05)
seco("v1", O2 - 2.7, 0, .9); seco("v2", O2 + 3.2, -.6, 1.0); nubes_t("n2", O2, 5, 40, 16, 26, 1.1); picos("p2", O2, 9, 45, 22, nieve="#8EA3BC")
NV2 = malla_puntos("niev2", 420, (6, 6, 9), copo, k.plano("copo", "#DCE8F5", .8)); pone(2, b2)

# ------------------------------------------------------------ 3 · páramo helado
b3 = nombres(); losa("par", O3, 9, 9, ((NIE, 0, -.4), ("#6B5B52", -.4, -1.2), ("#3E3A40", -1.2, -2.4)))
for j, (x, y, s) in enumerate(((-5.5, 2, 1.3), (4.8, 3.5, 1.5), (-3, 6, 1.1), (6.5, -3.5, 1.1), (-7, -4.5, 1.2), (2.5, 7, 1.2), (-6.8, 6.5, 1.0))): seco(f"p{j}", O3 + x, y, s)
for j in range(16): x, y = rp.uniform(-8, 8), rp.uniform(-8, 8); (abs(y) > 1.3) and bola(f"mon{j}", 1, low("c" + NIE, NIE), (rp.uniform(.8, 1.8), rp.uniform(.6, 1.2), .28), 2, (O3 + x, y, 0), None, .06)
HUE = [bola(f"hue{j}", .11, low("huella", "#8093AB"), (1.5, .8, .07), 1, (O3 - 6.6 + j * .42, -.14 if j % 2 else .14, .002), None, 0) for j in range(30)]
for j in range(9): bola(f"rocp{j}", rp.uniform(.25, .5), low("roca", "#434B59"), (1.2, 1, .8), 1, (O3 + rp.uniform(-8, 8), rp.choice((-1, 1)) * rp.uniform(2, 8), .05), None, .15)
nubes_t("n3", O3, 7, 50, 12, 24, 1.4, 50); picos("p3", O3, 11, 55, 24, nieve="#8EA3BC", ab=70); NV3 = malla_puntos("niev3", 420, (9, 9, 10), copo, k.plano("copo", "#DCE8F5", .8)); pone(3, b3)

# ------------------------------------------------------------ 4 · mar de hielo
b4 = nombres(); cj("sl_agua", O4 - 9, -6, -1.6, O4 + 9, 8, -.34, "#0E1B2C"); PLA = []
for sg in (1, -1):
    pl = vacio(f"placa{sg}", (O4, 0, 0)); PLA.append((pl, sg)); r_ = random.Random(3); ys = [-6 + 14 * i / 12 for i in range(13)]; xs = [.0 + r_.uniform(-.3, .3) for _ in ys]
    for nmq, z1, z0, c in (("a", 0, -.14, "#A9C0D6"), ("b", -.14, -.5, "#5E88AE")):
        me = bpy.data.meshes.new(f"hie{sg}{nmq}"); bm = bmesh.new(); pts = [(x, y) for x, y in zip(xs, ys)] + [(sg * 9, 8), (sg * 9, -6)]; A = [bm.verts.new((x, y, z1)) for x, y in pts]; B_ = [bm.verts.new((x, y, z0)) for x, y in pts]
        bm.faces.new(A); bm.faces.new(list(reversed(B_)))
        for s_ in range(len(pts)): t_ = (s_ + 1) % len(pts); bm.faces.new((A[s_], B_[s_], B_[t_], A[t_]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=[f_ for f_ in bm.faces if len(f_.verts) > 4]); bm.to_mesh(me); bm.free(); o = obj(f"hie{sg}{nmq}", me, low("c" + c, c)); o.parent = pl
    for j in range(9): x, y = sg * rp.uniform(3.4, 8), rp.uniform(2.2, 7.5); s = rp.uniform(.5, 1.5); o = cono(f"tem{sg}{j}", s * .55, .05, s * 1.5, 5, low("tempano", "#86A6C6"), (x, y, -.02)); o.rotation_euler = (rp.uniform(-.25, .25), rp.uniform(-.25, .25), j); o.parent = pl
nubes_t("n4", O4, 6, 40, 12, 24, 1.2); picos("p4", O4, 9, 45, 17, "#34465C", "#7F97B2"); RA5 = rayo("rayo5", (O4 + 3, 38, 34), (O4 - 1, 38, 3), 21, .2, 4); RA5b = rayo("rayo5b", (O4 - 7, 38, 34), (O4 - 5, 38, 3), 33, .2, 4)
NV4 = malla_puntos("niev4", 520, (6, 5, 8), copo, k.plano("copo", "#DCE8F5", .8))
LAG = [bola(f"lag{j}", .0075, k.plano("lagr", "#D9F0FF", 1.6), (1, 1, 1.7), 1, (0, 0, 0), None, 0) for j in range(4)]; pone(4, b4)

# ------------------------------------------------------------ 5 · acantilado final
b5 = nombres(); mr1, mr2 = low("roca", "#434B59"), low("roca2", "#353C49")
losa("aca", O5, 3.4, 4.2, (("#465060", 0, -.6), ("#3D3A42", -.6, -1.8), ("#2B2D36", -1.8, -3.6)))
for j in range(34):
    a = rp.uniform(0, 6.28); r = rp.uniform(.92, 1.05); x, y = 3.3 * r * math.cos(a), 4.0 * r * math.sin(a)
    if abs(x) < 1.2 and y > 0 or (y < -2.6 and abs(x) < 2.0): continue
    bola(f"roca5{j}", rp.uniform(.35, .85), mr1 if j % 2 else mr2, (1.1, 1, .8), 1, (O5 + x, y, -.05), None, .16)
for x, h in ((-6.6, 5), (-4.9, 8), (-3.3, 4.5)):                         # el castillo, lejos
    cono(f"lej{x}", 1.1, 1.0, h, 8, low("lejos", "#222C3E"), (O5 + x, 42, -2)); cono(f"lejt{x}", 1.5, .02, 3.4, 8, low("lejos", "#222C3E"), (O5 + x, 42, h - 2))
cj("lejm", O5 - 6.6, 42, -3, O5 - 3.3, 43, 2, "#222C3E"); ojiva("lejv", O5 - 4.9, 40.8, 3.6, .7, 1.3, k.plano("luz_cas", "#FFB455", 1.5), .03); bola("lejr", 7, low("lejos", "#222C3E"), (1.3, 1, .7), 1, (O5 - 5, 44, -6), None, .1)
nubes_t("n5", O5, 9, 48, 17, 30, 1.5, 34); picos("p5", O5, 10, 58, 9, ab=60); RA6 = rayo("rayo6", (O5 + 4.0, 44, 42), (O5 + .6, 44, -2), 41, .24, 6); RA6b = rayo("rayo6b", (O5 + 13, 46, 40), (O5 + 11, 46, 0), 17, .16, 4)
LL5 = malla_puntos("lluv5", 620, (5, 6, 10), gota, k.plano("lluvia", "#8FA9C9", .55)); pone(5, b5)

# ------------------------------------------------------------ reparto
VIC = persona("Vic", "#D9B9A4", "#2A1D1A", "#23222B", "#D9D6CB", "#2B2A33", 1.76, .95)
VI2 = persona("Vi2", "#CDB4A8", "#2A1D1A", "#23222B", "#1D1F29", "#23232B", 1.76, 1.0, abrigo="#1D1F29")
CR1 = persona("Cr1", "#DCC9A6", "#14131A", "#5A5650", "#DCC9A6", "#3A3634", 2.36, 1.3, criatura=True)
CR2 = persona("Cr2", "#DCC9A6", "#14131A", "#4A3527", "#4A3527", "#2C2726", 2.36, 1.3, abrigo="#4A3527", criatura=True)
VELA = bpy.data.lights.new("vela", 'POINT'); VELO = bpy.data.objects.new("vela", VELA); sc.collection.objects.link(VELO); VELA.color = (1, .62, .28); VELA.shadow_soft_size = .08
SOL.use_shadow_jitter = False; SOL.angle = math.radians(2)
_nt = sc.world.node_tree; LUZ = _nt.nodes.new("ShaderNodeBackground"); _mx = _nt.nodes.new("ShaderNodeMixShader"); _lp = _nt.nodes.new("ShaderNodeLightPath"); _so = next(n for n in _nt.nodes if n.type == 'OUTPUT_WORLD')
_nt.links.new(_lp.outputs["Is Camera Ray"], _mx.inputs[0]); _nt.links.new(LUZ.outputs[0], _mx.inputs[1]); _nt.links.new(WORLD.outputs[0], _mx.inputs[2]); _nt.links.new(_mx.outputs[0], _so.inputs[0]); WORLD.inputs[1].default_value = 1
SOLO = bpy.data.objects["sol"]


def luz(f, desde, e, amb=.32, col="#B4CAEC", cielo_="#0F1A2C", tamb="#7D90B2", rel=0.0, vela=None, ve=0, vid=.75):
    """desde = de dónde viene la luna; rel = destello de relámpago 0..1."""
    SOLO.rotation_euler = (-Vector(desde).normalized()).to_track_quat('-Z', 'Y').to_euler(); c = lin(col); SOL.color = tuple(lerp(a, 1, rel * .8) for a in c); SOL.energy = e + 7 * rel
    WORLD.inputs[0].default_value = (*[lerp(a, b, rel * .5) for a, b in zip(lin(cielo_), lin("#B9D2F2"))], 1); LUZ.inputs[0].default_value = (*lin(tamb), 1); LUZ.inputs[1].default_value = amb + .8 * rel
    VID.node_tree.nodes["Emission"].inputs[1].default_value = vid + 4 * rel
    if vela: VELO.location = vela; VELA.energy = ve * (1 + .1 * math.sin(f * .9) + .07 * math.sin(f * 2.3))
    else: VELA.energy = 0


def cam(mira, az, el, d30, lente=60):
    m = Vector(mira); d = d30 * lente / 30; a, e = math.radians(az), math.radians(el); k.cam.location = m + d * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    k.cam.rotation_euler = (m - k.cam.location).to_track_quat('-Z', 'Y').to_euler(); k.cam_d.lens = lente


def fl(f, *cs):
    """Relámpagos: sube en un cuadro y se apaga en ~9."""
    return max([0] + [math.exp(-(f - c) / 3.2) for c in cs if 0 <= f - c < 14])


_b = [None]
N2 = -math.pi / 2


def update(f):
    b = 0 if f < T["a2"] or T["b2"] <= f < T["b4"] else 1 if f < T["b2"] else 2 if f < T["c4"] else 3 if f < T["a5"] else 4 if f < T["a6"] else 5
    if b != _b[0]:
        _b[0] = b
        for q, L in BLOQUE.items():
            for o in L: ver(o, q == b)
    for P in (VIC, VI2, CR1, CR2): quita(P)
    for L in (CH1, CH2, RA2, RA5, RA5b, RA6, RA6b, VIDR, LAG): [ver(o, False) for o in L]
    ver(BRI, False)
    u = lambda a, c: seno(rampa(f, T[a], T[c] - T[a])); resp = .02 * math.sin(f * .16)
    if b == 0:
        ver(SAB1, f < T["b2"]); ver(SAB2, T["b2"] <= f < T["a4"]); ver(FRC, f < T["a4"]); FRC.location = (2.75, .95, .04); FLAMA.scale = (1, 1, 1 + .15 * math.sin(f * .9)); velapos = (VX, VY - .05, 1.16)
    if f < T["b1"]:                                                     # 1A · el ojo
        ch = fl(f, 14, 34, 41); q = u("a1", "b1"); posa(VIC, 0, 1.95, N2, torso=.14, cab=(.05 + .01 * math.sin(f * .3), 0, .03), bd=(.9, .1, .9), bi=(.7, .1, 1.0), ceja=.28, ojo=1.05 + .25 * ch, boca=.2)
        luz(f, (-.9, -1, .5), .55, .16, rel=.35 * ch, vela=(.55, 1.5, 1.45), ve=9); bpy.context.view_layer.update(); o = VIC["cz"].matrix_world @ Vector((.1, .02, .138)); cam(o, 8, 2, lerp(.42, .2, q), 60); BRI.location = VIC["cz"].matrix_world @ Vector((.1172, .031, .1505)); ver(BRI, True); s = .55 + 1.1 * ch; BRI.scale = (s, s, s)
    elif f < T["a2"]:                                                   # 1B · el laboratorio
        q = u("b1", "a2"); s_ = math.sin(f * 1.1); mira_ = seno(rampa(f, 112, 14)); posa(VIC, 0, 1.95, N2, torso=lerp(.3, .1, mira_), cab=(lerp(.55, .05, mira_), 0, 0), bd=(.95 + .03 * s_ * (1 - mira_), -.05 + .05 * s_ * (1 - mira_), .75), bi=(.75, .05, .95), dd=.8, ceja=.25, ojo=1.1)
        luz(f, (.35, .9, .9), 2.2, .4, rel=.3 * fl(f, 128), vela=velapos, ve=38); cam((0, lerp(1.6, .3, q), lerp(1.45, 1.55, q)), lerp(-4, -9, q), lerp(6, 13, q), lerp(2.6, 8.2, q))
        for L, a in ((CH1, 96), (CH1, 131), (CH2, 138)): [ver(o, True) for o in L if a <= f < a + 5]
    elif f < T["b2"]:                                                   # 2A · el rayo
        q = seno(rampa(f, 150, 44)); r = fl(f, RAYO2A, 160); luz(f, (-.5, -.5, .8), 1.5, .5, rel=r); cam((O1, 1.2, lerp(5.5, 16.8, q)), lerp(-26, -10, q), lerp(9, -4, q), lerp(36, 15, q)); cae(LL1, f, O1, .75, 14); LL1.location.z += lerp(0, 10, q)
        [ver(o, True) for o in RA2 if RAYO2A <= f < RAYO2A + 4 or RAYO2A + 6 <= f < RAYO2A + 9]
    elif f < T["a3"]:                                                   # 2B y 2C · despierta
        r = fl(f, 222, 246, 268); xr = MX + 1.2; tw = seno(rampa(f, 230, 4)) * (1 - seno(rampa(f, 236, 4))); pu = seno(rampa(f, 244, 12)); ab = seno(rampa(f, 269, 4)) if f >= 258 else 0
        asp = seno(rampa(f, 271, 6)) * (1 - .5 * seno(rampa(f, 285, 12)))
        posa(CR1, xr, MY, 0, z=MZ + .19, acostado=True, bd=(-.13, .28, .12), bi=(-.13, .28, .12), dd=[.12 + pu * 1.1 + (tw * .8 if j == 1 else 0) for j in range(4)], ojo=.04 + 1.25 * ab, boca=.18 + .55 * asp, ceja=-.3 * ab, torso=0, cab=(.0, 0, 0))
        if f < T["c2"]:
            posa(VIC, 1.1, 1.6, N2 - .3, torso=.1, cab=(.1, 0, 0), bi=(.4, 0, 1)); luz(f, (-.8, -.7, .8), 1.3, .3, rel=r, vela=velapos, ve=25); bpy.context.view_layer.update(); o = CR1["br"]["d"][2].matrix_world @ Vector((0, 0, -.06)); cam(o + Vector((.05, 0, .05)), 22, 17, 1.05)
        else:
            luz(f, (-.7, -.8, .9), 1.2, .28, rel=r); bpy.context.view_layer.update(); o = CR1["cz"].matrix_world @ Vector((.05, 0, .11)); q = seno(rampa(f, 269, 7)); cam(o, 90, 78, lerp(1.2, .92, q) - .05 * rampa(f, 276, 24))
    elif f < T["b3"]:                                                   # 3A · el horror
        q = u("a3", "b3"); m_ = seno(rampa(f, 318, 26)); posa(VIC, .9, .1, N2 - .15, cab=(.04 + .1 * (1 - m_), .1, -.04), torso=-.06 * m_, bd=(.7 * m_, .1, 1.3 * m_), bi=(.3 * m_, .1, .8 * m_), ceja=lerp(.12, -.5, m_), boca=lerp(.3, .62, m_), ojo=lerp(1, 1.45, m_))
        luz(f, (-1, -.55, .45), 2.3, .2, rel=.7 * fl(f, 312), vela=velapos, ve=20); bpy.context.view_layer.update(); o = VIC["cz"].matrix_world @ Vector((0, 0, .1)); cam(o + Vector((0, 0, -.05)), -6, 2, .88, lerp(42, 95, q))
    elif f < T["a4"]:                                                   # 3B · tiende la mano
        q = u("b3", "a4"); ext = seno(rampa(f, 380, 26)); atr = seno(rampa(f, 392, 34)); x = MX - .18
        posa(CR1, x, MY, 0, z=MZ + .06, sentado=True, torso=.1 + .1 * ext, bd=(1.35 * ext, .05, .35 - .2 * ext), bi=(.1, .1, .5), dd=.15, cab=(.05, .12, .12 * ext), ceja=-.35)
        posa(VIC, lerp(2.15, 2.72, atr), -.35 + .35 * atr, math.pi + .25, fase=f * .35, amp=.3 if 0 < atr < 1 else 0, torso=-.12, bd=(.95 * atr, .3, 1.1), bi=(1.1 * atr, .3, 1.1), cab=(-.12, 0, 0), ceja=-.5, boca=.6, ojo=1.3)
        t_ = f - 408; ver(FRC, t_ < 6); [ver(o, 6 <= t_) for o in VIDR]
        if t_ >= 0: FRC.rotation_euler = (0, 1.5 * clamp(t_ / 6), 0)
        for j, o in enumerate(VIDR): tt = clamp((t_ - 6) / 12); a = j * .628; o.location = (2.75 + .5 * math.cos(a) * cub(tt), .95 + .4 * math.sin(a) * cub(tt), .06 + .25 * math.sin(math.pi * tt))
        luz(f, (-.2, -.9, .8), 2.0, .5, rel=.5 * fl(f, 421), vela=(1.4, .3, 1.7), ve=40); cam((1.15, -.75, 1.45), lerp(-60, -52, q), 11, 5.0)
    elif f < T["b4"]:                                                   # 4A · la puerta se cierra
        q = u("a4", "b4"); tr_ = seno(rampa(f, 482, 22)); posa(CR2, 0, -.2, N2, cab=(.02 + .22 * tr_, 0, .05), ceja=-.45, ojo=lerp(1.1, .45, tr_), boca=.2); luz(f, (.25, -1, .35), .5, .1, vela=(.35, -2.1, 2.25), ve=60, vid=.1); bpy.context.view_layer.update(); o = CR2["cn"].matrix_world @ Vector((0, 0, .17)); cam(o, 0, 0, 1.2)
    elif f < T["c4"]:                                                   # 4B · la ventana
        q = u("b4", "c4"); y = lerp(-1.9, .55, seno(rampa(f, 508, 32))); cam_ = f < 540; al = seno(rampa(f, 532, 12)); cie = seno(rampa(f, 549, 5)); tr_ = seno(rampa(f, 555, 10))
        posa(CR2, O2 - .35, y, math.pi / 2, fase=f * .28, amp=.38 if cam_ else 0, bd=(1.35 * al * (1 - tr_), .1, .7), cab=(.05 + .3 * tr_, -.1, 0), torso=.06 + .08 * tr_)
        for h_, sg in POS: h_.rotation_euler = (0, 0, -sg * lerp(math.pi * .94, 0, cie) if sg > 0 else lerp(math.pi * .94, 0, cie))
        for o in ALD: ver(o, True); o.location.x += 0
        LUZV.node_tree.nodes["Emission"].inputs[1].default_value = 1.7; luz(f, (-.7, -.5, .9), 1.7, .5, vela=(O2 + .1, .95, 1.9), ve=60 * (1 - cie)); h = .03 * math.sin(f * .28); cam((O2 + .1 + h, .7, 1.75 + abs(h)), 16, 9, lerp(7.2, 6.2, q)); cae(NV2, f, O2, .045, 9, .5)
    elif f < T["a5"]:                                                   # 4C · solo
        q = seno(rampa(f, 570, 66)); x = lerp(-1.6, .6, rampa(f, 570, 60)); posa(CR2, O3 + x, 0, 0, fase=f * .2, amp=.36, torso=.16, cab=(.25, 0, 0), bd=(.1, 0, .3), bi=(.1, 0, .3)); [ver(o, o.location.x < O3 + x - .2) for o in HUE]
        luz(f, (-.8, .4, .75), 2.0, .62, cielo_="#24354C"); cam((O3 + x * .6, 0, lerp(1.6, .6, q)), lerp(-20, -34, q), lerp(11, 27, q), lerp(10, 33, q)); cae(NV3, f, O3, .05, 10, .8)
    elif f < T["b5"]:                                                   # 5A · frente a frente
        q = u("a5", "b5"); gr = .04 + .5 * cub(rampa(f, 646, 50))
        for pl, sg in PLA: pl.location.x = O4 + sg * gr / 2
        posa(VI2, O4 - 1.2 - gr / 2, 0, 0, torso=.08 + resp, cab=(-.22, 0, 0), bd=(.1, .1, .4), bi=(.1, .1, .4), dd=.9, di=.9, ceja=.4); posa(CR2, O4 + 1.15 + gr / 2, 0, math.pi, torso=.05 - resp, cab=(.28, 0, 0), bd=(.1, .12, .35), bi=(.1, .12, .35), dd=1.0, di=1.0, ceja=.45)
        r = fl(f, 660, 690); luz(f, (.2, .8, .7), 1.9, .5, rel=.55 * r); [ver(o, True) for o in RA5 if 660 <= f < 664]; [ver(o, True) for o in RA5b if 690 <= f < 694]; cam((O4 + lerp(-.25, .15, q), 0, 1.5), lerp(-7, 5, q), 7, lerp(8.8, 8.0, q)); cae(NV4, f, O4, .06, 8, 1.0)
    elif f < T["a6"]:                                                   # 5B · el puño baja
        q = u("b5", "a6"); kn = seno(rampa(f, 700, 14)); ba = seno(rampa(f, 730, 22)); X = O4 - 2.9
        for pl, sg in PLA: pl.location.x = O4 + sg * .27
        posa(VI2, X, 0, 0, rod=kn, torso=.2 * kn, cab=(lerp(-.3, .25, ba), 0, 0), bd=(.1, .1, .3), bi=(.1, .1, .3), ceja=-.4); posa(CR2, X + 1.35, 0, math.pi, torso=.1 + .1 * ba, cab=(.3 + .1 * ba, 0, .06 * ba), bd=(lerp(2.5, .15, ba), lerp(.25, .1, ba), lerp(1.2, .3, ba)), bi=(.15, .15, .5), dd=lerp(1.4, .3, ba), di=.9, ceja=lerp(.5, -.55, ba), boca=lerp(.7, .25, ba), ojo=lerp(1.1, .8, ba))
        r = fl(f, 752); luz(f, (-.7, -.7, .7), 1.9, .42, rel=.55 * r); [ver(o, True) for o in RA5b if 752 <= f < 756]; bpy.context.view_layer.update(); cz = CR2["cz"].matrix_world; ce = cz @ Vector((.03, 0, .08)); z2 = seno(rampa(f, 722, 50)); m0 = Vector((X + .6, 0, 1.5)); cam(m0.lerp(ce, z2), lerp(12, -52, z2), lerp(5, -4, z2), lerp(7.2, 1.7, z2)); cae(NV4, f, O4 - 2, .06, 8, 1.0)
        for j, o in enumerate(LAG):
            t_ = ((f - 744) * .03 - j * .37); ver(o, f >= 746 and 0 < t_ % 1.2 < 1 and t_ > 0); w = t_ % 1.2; o.location = cz @ Vector((.1 - .012 * w, (1 if j % 2 else -1) * (.037 + .012 * w), .128 - .1 * w))
    else:                                                               # 6A · el legado
        q = seno(rampa(f, 780, 118)); g = seno(rampa(f, 806, 34)); r = fl(f, 796, 842, RAYO6); posa(CR2, O5, .9, math.pi / 2, giro=-.95 * g, torso=.04 + resp, cab=(.06, -1.55 * g, 0), bd=(.05, .1, .25), bi=(.05, .1, .25), ceja=-.4, dd=.5, di=.5, ojo=1.1)
        CR2["falda"][0].rotation_euler = (.05 * math.sin(f * .5), .06 * math.sin(f * .37), 0); luz(f, (-.5, -.85, .55), 1.35, .42, rel=.6 * r if f < RAYO6 else .25 * r); [ver(o, True) for o in RA6b if 842 <= f < 846]; [ver(o, True) for o in RA6 if RAYO6 <= f < RAYO6 + 6]
        cam((O5, .9, lerp(3.3, 2.75, q)), lerp(-7, 0, q), 2.5, lerp(9.0, 6.0, q)); cae(LL5, f, O5, .75, 10)


# ============================================================ VERSIÓN DE 1 MINUTO · tomas nuevas (cuadros 1000–1899)
O6, O7, O8 = 1200.0, 1400.0, 1600.0
N = dict(n1=1000, n2=1120, n4=1228, n5=1330, n6=1444, n7=1558, n8=1678, n9=1792, fin=1900)
rp.seed(77)
# ------------------------------------------------------------ 6 · cementerio
b6 = nombres(); losa("cem", O6, 6.0, 6.5, ((NIE, 0, -.35), ("#5B4C45", -.35, -1.0), ("#3E3A40", -1.0, -1.8)))
def lapida(nm, x, y, w, h, c, giro_=0, cruz=False):
    m = low("lap" + c, c)
    if cruz:
        a = cj(f"lap_{nm}a", -.07, -.06, 0, .07, .06, h, c); b_ = cj(f"lap_{nm}b", -w / 2, -.06, h * .62, w / 2, .06, h * .62 + .14, c); L = [a, b_]
        for o in L: o.location = (o.location.x + x, o.location.y + y, o.location.z)
    else: o = ojiva(f"lap_{nm}", x, y, -.05, w, h, m, .09); L = [o]
    for o in L: o.rotation_euler = (rp.uniform(-.05, .05), giro_, 0)
    bola(f"lapn_{nm}", 1, low("c" + NIE, NIE), (w * .8, .34, .13), 2, (x, y, 0), None, .06)
lapida("m", O6 + .55, 1.0, .95, 1.35, "#7C8798")
for j, (x, y, w, h, cr) in enumerate(((-2.0, 1.9, .7, .95, 0), (2.7, 2.2, .75, 1.1, 0), (-3.7, .6, .7, 1.5, 1), (4.1, .2, .7, .9, 0), (-1.0, 4.2, .7, 1.6, 1), (1.6, 4.4, .7, 1.0, 0), (-3.4, 4.0, .7, .9, 0), (3.8, 4.6, .8, 1.6, 1), (-4.6, -2.4, .7, .9, 0))): lapida(f"{j}", O6 + x, y, w, h, ("#5D6778", "#677184", "#525C6D")[j % 3], rp.uniform(-.1, .1), cr)
cj("lap_nom", O6 + .3, .895, .72, O6 + .8, .912, .75, "#424B5A"); cj("lap_nom2", O6 + .36, .895, .6, O6 + .74, .912, .63, "#424B5A")
loft("velt", [(O6 + 1.2, .55, .0, .05, .05), (O6 + 1.2, .55, .2, .045, .045)], low("cera", "#E8DCC0"), 7, .03); FL6 = loft("flama6", [(0, 0, 0, .004, .004), (0, 0, .035, .02, .02), (0, 0, .1, .002, .002)], k.plano("flama", "#FFC768", 4.0), 6, 0); FL6.location = (O6 + 1.2, .55, .205)
def rosa(nm, x, y, z, a, c="#9E2B34"):
    d = Vector((math.cos(a), math.sin(a), 0)); loft(f"ros_{nm}t", [(x, y, z, .009, .009), (*(Vector((x, y, z + .02)) + d * .34), .009, .009)], low("tallo", "#38513A"), 5, 0); bola(f"ros_{nm}f", .062, low("ros" + c, c), (1, 1, .85), 1, tuple(Vector((x, y, z + .035)) + d * .38), None, .16)
for j, a in enumerate((2.6, 2.95, 3.35)): rosa(f"c{j}", O6 + .75, .55 + j * .05, .06, a)
seco("c1", O6 - 2.9, 2.6, 1.35); seco("c2", O6 + 3.4, 3.4, 1.5); seco("c3", O6 + 5.0, -1.8, 1.0)
cj("igl_n", O6 - 5, 30, -4, O6 + 3, 38, 5, "#222C3E"); cj("igl_t", O6 + 3, 29, -4, O6 + 6.4, 33, 9, "#222C3E"); cono("igl_p", 2.6, .03, 7, 4, low("lejos", "#222C3E"), (O6 + 4.7, 31, 9)).rotation_euler = (0, 0, math.pi / 4)
ojiva("igl_v", O6 + 4.7, 28.95, 5.6, .9, 2.0, k.plano("luz_cas", "#FFB455", 1.5), .03)
nubes_t("n6", O6, 7, 45, 16, 26, 1.2); picos("p6", O6, 9, 55, 18, nieve="#8EA3BC"); NV6 = malla_puntos("niev6", 420, (6, 6, 9), copo, k.plano("copo", "#DCE8F5", .8)); pone(6, b6)

# ------------------------------------------------------------ 7 · hielo sin fin
b7 = nombres(); losa("pol", O7, 7, 15, (("#A9C0D6", 0, -.3), ("#5E88AE", -.3, -1.3), ("#2F4E74", -1.3, -2.6)))
for j in range(20):
    x, y = rp.choice((-1, 1)) * rp.uniform(2.4, 6.4), rp.uniform(-9, 14); s = rp.uniform(.5, 1.7); o = cono(f"tem7{j}", s * .6, .05, s * 1.6, 5, low("tempano", "#86A6C6"), (O7 + x, y, -.03)); o.rotation_euler = (rp.uniform(-.2, .2), rp.uniform(-.2, .2), j)
for j in range(12): bola(f"mon7{j}", 1, low("c" + NIE, NIE), (rp.uniform(.6, 1.3), rp.uniform(.5, 1), .14), 2, (O7 + rp.choice((-1, 1)) * rp.uniform(1.9, 6), rp.uniform(-13, 13), 0), None, .06)
LUNA = bola("luna7", 9.5, k.plano("luna", "#C9DCF2", .85), (1, .05, 1), 3, (O7 + 5.0, 95, 14.0), None, 0); LUNA.visible_shadow = False
picos("p7", O7, 11, 70, 11, "#34465C", "#7F97B2", 70); NV7 = malla_puntos("niev7", 520, (6, 9, 8), copo, k.plano("copo", "#DCE8F5", .8))
HU7 = [bola(f"hu7{j}", .12, low("huella", "#8093AB"), (.8, 1.5, .07), 1, (O7 + 1.0 + (.15 if j % 2 else -.15), -4 + j * .5, .002), None, 0) for j in range(26)]; pone(7, b7)

# ------------------------------------------------------------ 8 · el espejo de agua (la criatura de abajo es su reflejo)
b8 = nombres(); SN8 = low("c" + NIE, NIE); me = bpy.data.meshes.new("orilla"); bm = bmesh.new(); r_ = random.Random(9); nn = 30
inn = [((2.0 + r_.uniform(-.16, .16)) * math.cos(2 * math.pi * j / nn), -2.25 + (1.95 + r_.uniform(-.12, .12)) * math.sin(2 * math.pi * j / nn)) for j in range(nn)]; ou = []
for j in range(nn): a = 2 * math.pi * j / nn; c_, s_ = math.cos(a), math.sin(a); q = 6.0 / max(abs(c_), abs(s_)); ou.append((c_ * q, -2.25 + s_ * q))
V = [[bm.verts.new((O8 + x, y, z)) for x, y in L] for L, z in ((inn, .03), (ou, .03), (inn, -.03), (ou, -.03))]
for j in range(nn):
    q = (j + 1) % nn; bm.faces.new((V[0][j], V[1][j], V[1][q], V[0][q])); bm.faces.new((V[2][j], V[2][q], V[3][q], V[3][j])); bm.faces.new((V[0][j], V[0][q], V[2][q], V[2][j])); bm.faces.new((V[1][j], V[3][j], V[3][q], V[1][q]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = obj("orilla", me, SN8); o.visible_shadow = False
AG = bpy.data.materials.new("agua8"); AG.use_nodes = True; AG.surface_render_method = 'BLENDED'; _n = AG.node_tree.nodes; _n.clear(); _o = _n.new("ShaderNodeOutputMaterial"); _m = _n.new("ShaderNodeMixShader"); _t = _n.new("ShaderNodeBsdfTransparent"); _e = _n.new("ShaderNodeEmission")
_t.inputs[0].default_value = (.62, .78, .95, 1); _e.inputs[0].default_value = (*lin("#17304A"), 1); _m.inputs[0].default_value = .3; AG.node_tree.links.new(_t.outputs[0], _m.inputs[1]); AG.node_tree.links.new(_e.outputs[0], _m.inputs[2]); AG.node_tree.links.new(_m.outputs[0], _o.inputs[0])
me = bpy.data.meshes.new("agua8"); bm = bmesh.new(); bm.faces.new([bm.verts.new((O8 + x * 1.12, -2.25 + (y + 2.25) * 1.12, 0)) for x, y in inn]); bm.to_mesh(me); bm.free(); o = obj("agua8", me, AG); o.visible_shadow = False
OND = []
for j in range(3):
    me = bpy.data.meshes.new(f"onda{j}"); bm = bmesh.new(); A = [bm.verts.new((r * math.cos(a * math.pi / 14), r * math.sin(a * math.pi / 14), 0)) for r in (1, .965) for a in range(28)]
    for a in range(28): bm.faces.new((A[a], A[(a + 1) % 28], A[28 + (a + 1) % 28], A[28 + a]))
    bm.to_mesh(me); bm.free(); o = obj(f"onda{j}", me, k.plano("onda", "#A9CDEB", .75)); o.visible_shadow = False; OND.append(o)
GOT = bola("gota8", .016, k.plano("lagr", "#D9F0FF", 1.6), (1, 1, 1.7), 1, (0, 0, -9), None, 0)
for j, (x, y, s) in enumerate(((-2.7, 1.2, .5), (2.6, .6, .42), (-2.9, -2.6, .38), (3.0, -1.6, .5), (1.7, 1.8, .55))): bola(f"rocl{j}", s, low("roca", "#434B59"), (1.2, 1, .75), 1, (O8 + x, y, .12), None, .15)
seco("l1", O8 - 2.4, 2.4, 1.1); seco("l2", O8 + 2.9, 2.9, 1.25); NV8 = malla_puntos("niev8", 300, (5, 3, 7), copo, k.plano("copo", "#DCE8F5", .8)); pone(8, b8)
picos("p8", O8, 9, 45, 16, nieve="#8EA3BC"); BLOQUE[8] += [o for o in sc.objects if o.name.startswith(("pic_p8", "pin_p8"))]
CR3 = persona("Cr3", "#DCC9A6", "#14131A", "#4A3527", "#4A3527", "#2C2726", 2.36, 1.3, abrigo="#4A3527", criatura=True); CR3["root"].scale.z *= -1

# ------------------------------------------------------------ añadidos al laboratorio y a la aldea
_ms = low("sil", "#070A10"); SIL = [bola("sil_c", .2, _ms, (.85, .02, 1.2), 2, (0, 3.2, 3.72), None, .02), loft("sil_t", [(0, 3.2, 1.72, .012, .6), (0, 3.2, 2.7, .012, .58), (0, 3.2, 3.12, .012, .5), (0, 3.2, 3.3, .012, .2), (0, 3.2, 3.6, .012, .1)], _ms, 9, 0), loft("sil_p", [(0, 3.2, 3.2, .012, .2), (0, 3.2, 3.45, .012, .25), (0, 3.2, 3.8, .012, .215), (0, 3.2, 3.94, .012, .15), (0, 3.2, 3.99, .012, .06)], _ms, 9, .03)]
for sg in (1, -1): SIL += [bola(f"sil_o{sg}", .03, k.plano("sil_ojo", "#F6DC8C", 2.6), (1.15, .3, .7), 1, (sg * .08, 3.165, 3.74), None, 0)]
_a = nombres(); rosa("lab1", MX - .35, MY - .05, MZ + .36, .3, "#D8D3CE"); rosa("lab2", MX - .3, MY - .16, MZ + .34, .1, "#9E2B34"); ROL = [o for o in sc.objects if o.name not in _a]
NIN = [bola("nin_c", .1, low("sombra_a", "#3A2414"), (1, .15, 1.15), 1, (O2 - .22, 1.488, 1.68), None, .03), loft("nin_t", [(O2 - .22, 1.488, 1.36, .015, .13), (O2 - .22, 1.488, 1.53, .015, .1), (O2 - .22, 1.488, 1.6, .015, .04)], low("sombra_a", "#3A2414"), 7, 0)]
EXTRA = SIL + ROL + NIN
for o in EXTRA: ver(o, False)
BN = (("n2", 6), ("n4", 0), ("n5", 0), ("n6", 2), ("n7", 8), ("n8", 4), ("n9", 0), ("fin", 7))


def apoya(P, z0=.006):
    """Sube o baja al personaje hasta que su punto más bajo toque el suelo."""
    bpy.context.view_layer.update(); P["root"].location.z += z0 - min((o.matrix_world @ v.co).z for o in P["todo"] if o.name[4:].startswith(("falda", "bo", "pie", "pan")) for v in o.data.vertices)


def nuevas(f):
    b = next(q for t, q in BN if f < N[t]); s01 = lambda a, d: seno(rampa(f, a, d)); up = bpy.context.view_layer.update
    if b != _b[0]:
        _b[0] = b
        for q, L in BLOQUE.items():
            for o in L: ver(o, q == b)
    for P in (VIC, VI2, CR1, CR2, CR3): quita(P)
    for L in (CH1, CH2, RA2, RA5, RA5b, RA6, RA6b, VIDR, LAG, EXTRA): [ver(o, False) for o in L]
    ver(BRI, False); resp = .02 * math.sin(f * .16)
    if b == 0:
        ver(SAB1, True); ver(SAB2, False); ver(FRC, True); FRC.location = (2.75, .95, .04); FRC.rotation_euler = (0, 0, 0); FLAMA.scale = (1, 1, 1 + .15 * math.sin(f * .9)); ver(FLAMA, True)
    if f < N["n2"]:                                                     # N1 · la tumba de su madre
        q = s01(1000, 118); al = s01(1066, 26); FL6.scale = (1, 1, 1 + .15 * math.sin(f * .9))
        posa(VI2, O6 - .3, .1, .95, torso=lerp(.16, .02, al) + resp * .5, cab=(lerp(.5, -.12, al), 0, 0), bd=(.35, .0, .9), bi=(.35, .0, .9), dd=lerp(.3, 1.35, al), di=lerp(.3, 1.35, al), ceja=lerp(-.4, .3, al), ojo=lerp(.5, 1.1, al)); apoya(VI2)
        luz(f, (-.75, -.7, .8), 1.7, .5, vela=(O6 + 1.05, .3, .55), ve=16); cam((O6 + lerp(.25, -.12, q), lerp(.5, .3, q), lerp(1.0, 1.42, q)), lerp(26, 60, q), lerp(13, 5, q), lerp(7.6, 3.1, q)); cae(NV6, f, O6, .045, 9, .5)
    elif f < N["n4"]:                                                   # N2 · casi dos años de trabajo (pasan los días)
        t_ = f - N["n2"]; d = min(3, t_ // 27); q = t_ / 108; s_ = math.sin(f * .55); X = (-.75, .35, -.25, .6)[d]
        posa(VIC, X, -.36, N2, torso=.42 + .02 * s_, cab=(.42, (.1, -.15, .1, 0)[d], .05), bd=(1.42 + .1 * s_, .05, .45 - .15 * s_), bi=(1.38, .1 + .05 * s_, .42), dd=.8, di=.6, ceja=.25, ojo=.95)
        L = (("#5E86B8", 1.9, "#B4CAEC", (.35, .9, .9)), ("#D9A46A", 2.2, "#F0C79A", (.8, .8, .5)), ("#40597F", 1.5, "#9DB6DE", (-.4, .9, .8)), ("#93A9C4", 2.3, "#CFDDF0", (0, .9, 1.0)))[d]
        luz(f, L[3], L[1], .42, col=L[2], vela=(VX, VY - .05, 1.16), ve=30 if d % 2 == 0 else 10); VID.node_tree.nodes["Emission"].inputs[0].default_value = (*lin(L[0]), 1); VELO.location = (X + .55, -1.75, 1.75); VELA.energy = 26 if d % 2 == 0 else 12
        cam((X * .35, -.7, 1.42), lerp(-24, 20, q), lerp(10, 6, q), lerp(4.6, 4.0, q))
    elif f < N["n5"]:                                                   # N4 · sola en la mesa
        q = s01(1228, 100); mi = s01(1236, 18); tr = s01(1286, 26); ver(FRC, False)
        for j, o in enumerate(VIDR): a = j * .628; ver(o, True); o.location = (2.75 + .5 * math.cos(a), .95 + .4 * math.sin(a), .06)
        g_ = .12 * math.sin(f * .16) * (1 - tr)
        posa(CR1, MX - .18, MY, 0, z=MZ + .06, sentado=True, torso=.12 + .2 * tr + resp * .5, bd=(lerp(.6, .72, mi), -.08, lerp(.95, 1.15, mi) + g_), bi=(lerp(.55, .66, mi), -.08, lerp(1.0, 1.2, mi) - g_), dd=.3 + .3 * math.sin(f * .16), di=.3 - .25 * math.sin(f * .16), cab=(.42 + .15 * tr, .12 * math.sin(f * .055), 0), ceja=-.5, boca=.2, ojo=lerp(1.0, .7, tr))
        for o in CR1['todo']: o.name.startswith(('Cr1_mus', 'Cr1_pan', 'Cr1_bo', 'Cr1_pie')) and o.name != 'Cr1_boca' and ver(o, False)   # las piernas van bajo la sábana
        VID.node_tree.nodes["Emission"].inputs[0].default_value = (*lin("#5E86B8"), 1); luz(f, (.55, -.8, .8), 1.5, .4, vela=(1.7, -.2, 1.9), ve=22); cam((MX + .2, MY + .1, lerp(1.35, 1.75, q)), lerp(60, 46, q), lerp(20, 6, q), lerp(2.75, 2.0, q), 38)
    elif f < N["n6"]:                                                   # N5 · aprende a hablar junto a la ventana
        q = s01(1330, 110); ha = clamp((f - 1372) / 6) * clamp((1436 - f) / 6); h1 = .5 + .5 * math.sin(f * .75) * math.sin(f * .31)
        for h_, sg in POS: h_.rotation_euler = (0, 0, -math.pi * .94 if sg > 0 else math.pi * .94)
        for o in ALD + NIN: ver(o, True)
        ALD[0].location.z = 1.83 + .012 * math.sin(f * .5); NIN[0].location.z = 1.68 + .012 * math.sin(f * .42 + 1)
        posa(CR2, O2 - 1.62, .72, .62, torso=.13 + resp * .4, cab=(.12, -.12, .1 + .05 * math.sin(f * .05)), bd=(.55, .0, 1.5), bi=(.3, .0, .6), dd=.4, ceja=-.42, boca=.2 + .6 * ha * h1, ojo=1.1)
        LUZV.node_tree.nodes["Emission"].inputs[1].default_value = 1.7; luz(f, (-.7, -.5, .9), 1.3, .42, vela=(O2 - .55, .75, 2.05), ve=46); cam((O2 + lerp(-.66, -.8, q), 1.0, lerp(1.6, 1.75, q)), lerp(14, 21, q), lerp(7, 3, q), lerp(6.2, 4.7, q)); cae(NV2, f, O2, .045, 9, .5)
    elif f < N["n7"]:                                                   # N6 · su reflejo
        q = s01(1444, 112); ba = s01(1452, 26); su = s01(1500, 7); to = s01(1522, 22); kw = dict(rod=1, torso=lerp(.12, .52, ba) - .4 * su, cab=(lerp(.1, .42, ba) - .12 * su, 0, 0), bd=(lerp(.2, .5, ba) + 1.05 * to, -.05 * to, .5 + 1.35 * to), bi=(lerp(.2, .5, ba) + .5 * su, .12, .5 + .5 * su), dd=.3, di=.3, ceja=lerp(-.1, -.55, su), boca=lerp(.2, .62, su) - .25 * to, ojo=lerp(.9, 1.4, su) - .3 * to)
        posa(CR2, O8, .12, N2, **kw); posa(CR3, O8, .12, N2, **kw); apoya(CR2, .036); z = CR2["root"].location.z; CR3["root"].location.z = -z
        luz(f, (.35, -.9, .55), 1.7, .75, cielo_="#1C2F4A"); cam((O8, -.35, lerp(.4, .2, q)), lerp(-13, 4, q), lerp(24, 19, q), lerp(6.6, 5.7, q)); cae(NV8, f, O8, .04, 7, .3)
        up(); g0 = f - 1484; p = CR2["cz"].matrix_world @ Vector((.13, .0, .06)); ver(GOT, 0 <= g0 < 9); GOT.location = (p.x, p.y, lerp(p.z, .02, clamp(g0 / 9) ** 2))
        for j, o in enumerate(OND): t_ = (f - 1493 - j * 9) / 34; ver(o, 0 < t_ < 1); r = .06 + .95 * max(t_, 0); o.location = (O8, -1.0, .012 + j * .002); o.scale = (r, r, 1)
    elif f < N["n8"]:                                                   # N7 · le pide una compañera
        q = s01(1558, 118); kn = s01(1560, 16); pi_ = s01(1572, 18); no = s01(1618, 20); an = rampa(f, 1636, 42); cae_ = s01(1640, 20)
        for pl, sg in PLA: pl.location.x = O4 + sg * .02
        posa(VI2, O4 - 1.15 - .75 * an, 0, math.pi * no, fase=(f - 1636) * .27, amp=.32 if an > 0 else 0, torso=.05 + resp, cab=(lerp(.12, .3, no), 0, 0), bd=(.1, .1, .4), bi=(.1, .1, .4), dd=.8, di=.8, ceja=.35)
        posa(CR2, O4 + .75, 0, math.pi, rod=kn, torso=.16 * kn + .12 * cae_, cab=(-.1 + .5 * cae_, 0, 0), bd=(1.3 * pi_ * (1 - cae_), .12, .3), bi=(1.2 * pi_ * (1 - cae_), .12, .35), dd=.15 + .3 * cae_, di=.15 + .3 * cae_, ceja=-.5, ojo=1.1 - .5 * cae_); apoya(CR2); apoya(VI2)
        luz(f, (.25, -.8, .8), 1.8, .5); cam((O4 - .12 + .3 * cae_, 0, lerp(1.3, 1.25, q)), lerp(-14, 10, q), lerp(9, 5, q), lerp(8.0, 6.4, q)); cae(NV4, f, O4, .06, 8, 1.0)
    elif f < N["n9"]:                                                   # N8 · le quitó a quien más amaba
        q = s01(1678, 112); ap = f >= 1712; r = fl(f, 1728, 1766); [ver(o, True) for o in ROL]; ver(FLAMA, not ap); sil = f >= 1728; so = math.sin(f * .5) * .02
        posa(VIC, MX - .75, -2.12, math.pi / 2, rod=1, torso=.34 + so, cab=(.5, 0, 0), bd=(2.0, .05, .15), bi=(2.05, .05, .1), dd=.15, di=.15); [setattr(kn_, 'rotation_euler', (0, 1.74, 0)) for _, kn_ in VIC['pi'].values()]; apoya(VIC, .045)
        [ver(o, sil) for o in SIL]; VID.node_tree.nodes["Emission"].inputs[0].default_value = (*lin("#5E86B8"), 1); luz(f, (.3, -.8, .9), 1.1 if not ap else .8, .3, rel=.4 * r, vela=(VX, VY - .05, 1.16), ve=0 if ap else 40, vid=.6); z2 = s01(1716, 66); cam((lerp(MX - .35, 0, z2), lerp(-1.1, 2.2, z2), lerp(1.5, 2.75, z2)), lerp(-10, 0, q), lerp(10, 2, z2), lerp(5.4, 4.7, z2))
    else:                                                               # N9 · hasta el fin del hielo
        t_ = f - N["n9"]; q = s01(1792, 106); yv = -4.6 + t_ * .0125; yc = 6.0 + t_ * .017; tz = .1 * math.sin(f * .1)
        posa(VI2, O7 - .25, yv, math.pi / 2, fase=f * .2, amp=.3, torso=.38 + .05 * math.sin(f * .2), cab=(-.1, 0, tz), bd=(.9, .1, .6), bi=(.15, .2, .5), dd=.9); apoya(VI2)
        gi = s01(1846, 22); posa(CR2, O7 + 1.0, yc if f < 1846 else 6.0 + 54 * .017, math.pi / 2, fase=f * .2, amp=.36 * (1 - gi), torso=.12, giro=-1.1 * gi, cab=(.1, -1.2 * gi, 0), bd=(.1, .1, .3), bi=(.1, .1, .3), ceja=-.2); apoya(CR2)
        [ver(o, o.location.y < CR2["root"].location.y - .2) for o in HU7]
        luz(f, (.3, .9, .5), 2.3, .62, cielo_="#1A2C45"); cam((O7 + .1, yv + 1.4, lerp(1.7, 2.1, q)), lerp(1, -3, q), lerp(8, 3.5, q), lerp(5.6, 6.6, q)); cae(NV7, f, O7, .06, 8, 1.2, yv + 2)


_viejo = update
def update(f):
    if f >= 1000: return nuevas(f)
    quita(CR3); [ver(o, False) for o in EXTRA]
    return _viejo(f)


if OPT.get("chequeo") == "1":
    pers = {P["nm"]: (lambda n: (lambda o: o.name.startswith(n + "_")))(P["nm"]) for P in (VIC, VI2, CR1, CR2, CR3)}; cosas = ("mes_", "esc_", "bob_", "mu_", "est", "lib_", "sl_", "hie", "tem", "roca5", "cas_", "postg", "sec_", "ser_", "vent_", "mon", "lap_", "tem7", "rocl")
    pers["cosas"] = lambda o: o.name.startswith(cosas); an = [P["nm"] for P in (VIC, VI2, CR1, CR2, CR3)]
    k.chequeo(1900, update, pers, [(a, "cosas") for a in an] + [(a, c) for i, a in enumerate(an) for c in an[i + 1:]], int(OPT.get("muestras", 60)), PROY / "choques.json", [])
else:
    k.render(1900, SAL, update)
