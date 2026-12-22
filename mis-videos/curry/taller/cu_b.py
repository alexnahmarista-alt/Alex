# ============================================================ CANCHA · aro en y = 7, el jugador en y = -2.6 (9.6 m: lejísimos)
AY, AZ = 7.0, 3.05; JY = -2.6; SUELTA, ENTRA = 128, 262
T5 = dict(b=66, c=146, d=226, e=300, fin=390)
ORO, AZUL = "#F2B632", "#1F4699"
losa("cancha", 0, 6.4, 0.01, (("#000000", -9, -9.01),)) if False else None
for i, (c, z1, z0) in enumerate((("#8A5A35", 0, -.25), ("#2A3350", -.25, -.9), ("#1C2238", -.9, -1.7))): cj(f"sl_c{i}", -6.4, -6.6, z0, 6.4, 8.6, z1, c)
for j in range(60): x, y = rp.uniform(-5.8, 5.8), rp.uniform(-6, 8); h = 1.9 * (1 - max(abs(x) / 6.4, abs(y - 1) / 7.6) * .7) * rp.uniform(.6, 1.3); cono(f"sb_{j}", .04, rp.uniform(.7, 1.2), h, 6, low("roca_b", "#232A42"), (x, y, -1.65 - h))
for i in range(16):
    y = -6.6
    for j in range(8): L = rp.uniform(1.4, 2.4); y2 = min(8.6, y + L); (y2 > y) and cj(f"tab{i}_{j}", -6.4 + i * .8 + .006, y + .006, 0, -5.6 + i * .8 - .006, y2 - .006, .02, ("#C98B52", "#BF8049", "#D19660", "#C4864F")[rp.randrange(4)]); y = y2
LIN = k.plano("linea", "#F4F1E8", .85)
def cinta(nm, pts, w=.05, z=.024, mat=None):
    me = bpy.data.meshes.new(nm); bm = bmesh.new(); V = []
    for i, p in enumerate(pts):
        a, b = Vector(pts[max(i - 1, 0)]), Vector(pts[min(i + 1, len(pts) - 1)]); n = (b - a).normalized(); n = Vector((-n.y, n.x)) * w / 2; q = Vector(p); V.append((bm.verts.new((q.x + n.x, q.y + n.y, z)), bm.verts.new((q.x - n.x, q.y - n.y, z))))
    for A, B in zip(V, V[1:]): bm.faces.new((A[0], A[1], B[1], B[0]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = obj(nm, me, mat or LIN); o.visible_shadow = False; return o
TR = 6.05; cinta("l_tri", [(-TR, 8.5), (-TR, 7.6)] + [(TR * math.cos(a), AY + .1 + TR * math.sin(a)) for a in [math.pi + math.pi * i / 40 for i in range(41)]] + [(TR, 8.5)], .06)
cinta("l_zona", [(-2.0, 8.5), (-2.0, 3.0), (2.0, 3.0), (2.0, 8.5)], .06); cinta("l_circ", [(1.5 * math.cos(a), 3.0 + 1.5 * math.sin(a)) for a in [2 * math.pi * i / 36 for i in range(37)]], .06)
pz = bpy.data.meshes.new("pintura"); bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((-1.97, 3.03, .022), (1.97, 3.03, .022), (1.97, 8.55, .022), (-1.97, 8.55, .022))]); bm.to_mesh(pz); bm.free(); obj("pintura", pz, low("cz", AZUL))
cinta("l_mitad", [(-6.35, -5.6), (6.35, -5.6)], .06)
# ---- canasta
cj("can_b", -.45, 8.0, .02, .45, 8.55, .45, "#232A42"); loft("can_p", [(0, 8.3, .4, .12, .12), (0, 8.3, 2.9, .1, .1), (0, 7.55, 3.45, .07, .07)], low("czp", "#2B3454"), 7, 0)
cj("can_t", -.92, 7.46, 2.88, .92, 7.5, 4.0, k.plano("tablero", "#DDE8F5", .55)); 
for a in ((-.95, 2.85, .95, 2.91), (-.95, 3.97, .95, 4.03), (-.95, 2.85, -.89, 4.03), (.89, 2.85, .95, 4.03)): cj(f"can_m{a}", a[0], 7.44, a[1], a[2], 7.52, a[3], "#F4F1E8")
for a in ((-.3, 3.1, .3, 3.14), (-.3, 3.5, .3, 3.54), (-.3, 3.1, -.26, 3.54), (.26, 3.1, .3, 3.54)): cj(f"can_c{a}", a[0], 7.43, a[1], a[2], 7.45, a[3], "#E2602B")
bpy.ops.mesh.primitive_torus_add(major_radius=.235, minor_radius=.02, major_segments=20, minor_segments=6, location=(0, AY, AZ)); ARO = bpy.context.object; ARO.data.materials.append(k.plano("aro", "#F0622A", 1.0)); cj("can_a", -.05, 7.22, 3.02, .05, 7.47, 3.08, "#E2602B")
RED = []; MR = k.plano("red", "#F4F1E8", .85)
RA = [(0, .23), (-.12, .19), (-.25, .155), (-.38, .135), (-.48, .145)]
me = bpy.data.meshes.new("red"); bm = bmesh.new()
def hilo_(bm, p, q, r=.006):
    d = (q - p).normalized(); u = d.cross(Vector((0, 0, 1))).normalized(); v = d.cross(u); A = [bm.verts.new(c + (u * math.cos(a) + v * math.sin(a)) * r) for c in (p, q) for a in (0, 2.09, 4.19)]
    for i in range(3): j = (i + 1) % 3; bm.faces.new((A[i], A[j], A[j + 3], A[i + 3]))
for i in range(len(RA) - 1):
    for j in range(12):
        for s_ in (1, -1): a, b = (j + .5 * (i % 2)) * math.pi / 6, (j + .5 * (i % 2) + .5 * s_) * math.pi / 6; (z0, r0), (z1, r1) = RA[i], RA[i + 1]; hilo_(bm, Vector((r0 * math.cos(a), r0 * math.sin(a), z0)), Vector((r1 * math.cos(b), r1 * math.sin(b), z1)))
bm.to_mesh(me); bm.free(); REDO = obj("red", me, MR); REDO.location = (0, AY, AZ)
# ---- gradas con público (dos lados y fondo) y luces
PUB = []; CP = ("#33406B", "#8C6A2C", "#5B3340", "#39505E", "#46406B", "#74613B", "#2C3A5C"); PIELP = ("#7A5238", "#A87A58", "#C79C7C", "#5C3D2B")
def fila(nm, x0, y0, x1, y1, z, n, rum):
    for j in range(n):
        u_ = (j + .5) / n; x, y = lerp(x0, x1, u_) + rp.uniform(-.07, .07), lerp(y0, y1, u_) + rp.uniform(-.07, .07); e = vacio(f"pu_{nm}{j}", (x, y, z)); e.rotation_euler = (0, 0, rum); c = CP[rp.randrange(7)]; pc = PIELP[rp.randrange(4)]
        loft(f"pub_{nm}{j}t", [(0, 0, 0, .2, .15), (0, 0, .32, .23, .15), (0, 0, .52, .09, .08)], low("pt" + c, c), 6, .04, e); bola(f"pub_{nm}{j}c", .135, low("pc" + pc, pc), (1, .95, 1.15), 1, (0, 0, .68), e, .04); bola(f"pub_{nm}{j}p", .14, low("pp", "#1B1722"), (1, 1, .8), 1, (-.025, 0, .75), e, .05)
        for sg in (1, -1):
            b_ = vacio(f"pub_{nm}{j}b{sg}", (0, sg * .23, .43), e); loft(f"pub_{nm}{j}a{sg}", [(0, 0, 0, .05, .05), (0, 0, .42, .035, .035)], low("pt" + c, c), 5, 0, b_); bola(f"pub_{nm}{j}m{sg}", .05, low("pc" + pc, pc), (1, 1, 1), 1, (0, 0, .46), b_, 0); PUB.append((b_, sg, e, z, j))
for i in range(4):
    z = .5 + i * .62; y = 10.0 + i * .95; cj(f"gra_f{i}", -7.5, y - .45, z - 1.1, 7.5, y + .5, z - .02, ("#222B49", "#1C2440")[i % 2]); fila(f"f{i}", -7.2, y, 7.2, y, z, 19, -math.pi / 2)
    for sg in (1, -1): x = sg * (8.0 + i * .95); cj(f"gra_l{i}{sg}", min(x - .47 * sg, x + .47 * sg), -6.4, z - 1.1, max(x - .47 * sg, x + .47 * sg), 8.6, z - .02, ("#222B49", "#1C2440")[i % 2]); fila(f"l{i}{sg}", x, -6.0, x, 8.2, z, 17, math.pi if sg > 0 else 0)
    y = -9.2 - i * .95; cj(f"gra_t{i}", -7.5, y - .5, z - 1.1, 7.5, y + .45, z - .02, ("#222B49", "#1C2440")[i % 2]); fila(f"t{i}", -7.2, y, 7.2, y, z, 19, math.pi / 2)
ML = k.plano("foco", "#FFF3D6", 2.6)
for j, (x, y) in enumerate([(x, y) for y in (16.5, -16) for x in (-6, -2, 2, 6)]): cj(f"foc{j}", x - 1.1, y, 9.4, x + 1.1, y + .1, 10.1, ML); cj(f"focb{j}", x - 1.25, y + (.12 if y > 0 else -.2), 9.2, x + 1.25, y + (.3 if y > 0 else -.02), 10.3, "#10162A")
FLA = [bola(f"fls{j}", .1, k.plano("flash", "#FFFFFF", 5.0), (1, 1, 1), 1, (rp.choice((-1, 1)) * rp.uniform(0, 7), 10 + rp.randrange(4) * .95 - .3, 0), None, 0) for j in range(14)]
for o in FLA: o.location.z = .5 + round((o.location.y - 9.7) / .95) * .62 + .62; o.visible_shadow = False
CON = []; rc = random.Random(4)
for j in range(150): o = cj(f"conf{j}", -.045, -.03, -.003, .045, .03, .003, k.plano(("conf_a", "conf_b", "conf_c")[j % 3], (ORO, "#5C86E0", "#F4F1E8")[j % 3], .95)); o.visible_shadow = False; CON.append((o, rc.uniform(-3.4, 3.4), rc.uniform(-6.5, 2.5), rc.uniform(3.6, 7.6), rc.uniform(.8, 1.5), rc.uniform(0, 6)))

# ------------------------------------------------------------ jugador
PIEL, PELO, BAR = "#C08A64", "#1D1513", "#2A1C17"
CU = persona("Cur", PIEL, PELO, AZUL, PIEL, PIEL, 1.88, 1.0)
def borra(*suf):
    for o in list(CU["todo"]):
        if any(o.name[4:].startswith(s) for s in suf): CU["todo"].remove(o); bpy.data.objects.remove(o)
borra("pech", "corb", "coleta", "mechv", "flec", "pelo0", "bo_", "boi", "bod", "pie")
low("iris", "#3C4B57").node_tree.nodes["Diffuse BSDF"].inputs[0].default_value = (*lin("#5E5A32"), 1)
E_ = {o.name: o for o in sc.objects}; cz, tr_ = CU["cz"], CU["tr"]; mpi, mhp, mba = low("piel" + PIEL, PIEL), low("pelo" + PELO, PELO), low("barba", BAR); mj, mo, mbl = low("ropa" + AZUL, AZUL), low("oro", ORO), low("blanco_t", "#EDEAE0")
def cu(o): CU["todo"].append(o); return o
cu(loft("Cur_pelo1", [(-.045, 0, .1, .07, .062), (-.034, 0, .16, .091, .083), (-.022, 0, .22, .09, .092), (-.014, 0, .268, .068, .076), (-.012, 0, .29, .03, .04)], mhp, 10, .035, cz))
cu(loft("Cur_pelof", [(.058, .05, .222, .02, .022), (.069, 0, .238, .028, .022), (.058, -.05, .222, .02, .022)], mhp, 6, .03, cz))
cu(loft("Cur_barba", [(.05, 0, -.018, .03, .03), (.046, 0, .008, .058, .062), (.03, 0, .042, .073, .078), (.016, 0, .066, .082, .086)], mba, 10, .02, cz))
cu(loft("Cur_bigo", [(.101, .03, .058, .006, .005), (.111, 0, .073, .008, .007), (.101, -.03, .058, .006, .005)], mba, 5, 0, cz))
for sg in (1, -1): cu(bola(f"Cur_oreja{sg}", .022, mpi, (.6, .45, 1.2), 1, (.0, sg * .085, .135), cz, 0)); cu(loft(f"Cur_patilla{sg}", [(.018, sg * .079, .05, .02, .008), (.012, sg * .083, .15, .016, .007)], mba, 5, 0, cz))
CU["boca"].data.materials.clear(); CU["boca"].data.materials.append(low("labio_c", "#8C4F42")); CU["boca"].location.x = .108
DIE = cu(bola("Cur_dientes", .017, k.plano("dientes", "#FFFFFF", .9), (.3, 1.15, .28), 2, (.1125, 0, .057), cz, 0))
for sg, la in ((1, "i"), (-1, "d")):                                    # tirantes dorados, short, calcetas y tenis
    hp, kn = CU["pi"][la]; cu(loft(f"Cur_short{la}", [(0, 0, .07, .098, .108), (0, 0, -.12, .118, .13), (.004, 0, -.36, .122, .135)], mj, 9, .035, hp)); cu(loft(f"Cur_shb{la}", [(.004, 0, -.345, .125, .138), (.004, 0, -.375, .125, .138)], mo, 9, 0, hp))
    cu(loft(f"Cur_calc{la}", [(0, 0, -.2, .053, .056), (0, 0, -.42, .043, .048)], mbl, 7, 0, kn)); cu(loft(f"Cur_tenis{la}", [(-.075, 0, -.42, .04, .045), (0, 0, -.4, .053, .062), (.1, 0, -.43, .054, .04), (.2, 0, -.445, .035, .024)], mbl, 8, 0, kn)); cu(loft(f"Cur_suela{la}", [(-.085, 0, -.47, .045, .014), (.05, 0, -.47, .058, .014), (.215, 0, -.468, .036, .012)], mo, 7, 0, kn))
cu(loft("Cur_cint", [(0, 0, -.075, .184, .137), (0, 0, -.02, .18, .133)], mo, 10, 0, tr_)); cu(loft("Cur_cuel", [(0, 0, .5, .115, .09), (0, 0, .53, .098, .076)], mo, 9, 0, tr_))
for sg, la in ((1, "i"), (-1, "d")): cu(loft(f"Cur_tir{la}", [(0, sg * .2, .4, .045, .1), (0, sg * .19, .5, .045, .075)], mo, 7, 0, tr_))
FNT = bpy.data.fonts.load(str(Path("/tmp/claude-0/s/686452549472/scratchpad/anton.ttf")))
for nm, x, rz, s_ in (("pe", .139, math.pi / 2, .2), ("es", -.139, -math.pi / 2, .25)):
    c_ = bpy.data.curves.new("num" + nm, 'FONT'); c_.body = "30"; c_.font = FNT; c_.size = s_; c_.extrude = .006; c_.align_x = 'CENTER'; c_.align_y = 'CENTER'; o = bpy.data.objects.new("Cur_num" + nm, c_); sc.collection.objects.link(o); o.data.materials.append(mo); o.parent = tr_; o.location = (x, 0, .27); o.rotation_euler = (math.pi / 2, 0, rz)
# ---- balón
BAL = bola("bal", .121, low("balon", "#D8692B"), (1, 1, 1), 3, (0, 0, 0), None, 0); 
for r_ in ((0, 0, 0), (math.pi / 2, 0, 0), (0, math.pi / 2, 0)): bpy.ops.mesh.primitive_torus_add(major_radius=.1205, minor_radius=.0042, major_segments=32, minor_segments=5, rotation=r_); o = bpy.context.object; o.data.materials.append(low("cost", "#2A1712")); o.parent = BAL; o.name = "balc"
bpy.data.objects["sol"]
VELA = bpy.data.lights.new("vela", 'POINT'); VELO = bpy.data.objects.new("vela", VELA); sc.collection.objects.link(VELO); VELA.color = (1, .85, .6); VELA.shadow_soft_size = .3
