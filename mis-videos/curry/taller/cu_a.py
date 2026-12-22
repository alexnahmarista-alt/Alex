# ============================================================ FRANKENSTEIN · 900 cuadros, 30 fps
NF = 390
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


