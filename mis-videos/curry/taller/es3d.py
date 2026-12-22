

# ============================================================ muestras de estilos 3D
EST = OPT["estilo"]; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
F0 = 345 if EST == "facetas" else 127
update(F0); up()
def fondo_(c, z=0.0, piso=True):
    """Ciclorama de estudio."""
    me = bpy.data.meshes.new("cic"); bm = bmesh.new(); P = [(-9, z)] + [(4 + 3 * math.sin(a), z + 3 - 3 * math.cos(a)) for a in [i * math.pi / 2 / 10 for i in range(11)]] + [(7, z + 14)]; V = [[bm.verts.new((x, y, zz)) for y, zz in P] for x in (-14, 14)]
    for i in range(len(P) - 1): bm.faces.new((V[0][i], V[1][i], V[1][i + 1], V[0][i + 1]))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = obj("cic", me, low("cic" + c, c)); o.rotation_euler = (0, 0, 0); return o
def solo(*pref):
    for o in sc.objects:
        if o.type in ('MESH', 'CURVE', 'FONT'): ver(o, o.name.startswith(pref) and not o.hide_render)
def ref(m):
    d = next((n for n in m.node_tree.nodes if n.type in ('BSDF_DIFFUSE', 'EMISSION')), None); return tuple(d.inputs[0].default_value) if d else (.5, .5, .5, 1)
def mat_bump(nm, col, esc, fuerza, rug, dist=.02):
    m = bpy.data.materials.new(nm); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rug
    tc = nt.nodes.new("ShaderNodeTexCoord"); ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = esc; ns.inputs["Detail"].default_value = 5; bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = fuerza; bu.inputs["Distance"].default_value = dist
    ge = nt.nodes.new("ShaderNodeNewGeometry"); nt.links.new(ge.outputs["Position"], ns.inputs["Vector"]); nt.links.new(ns.outputs[0], bu.inputs["Height"]); nt.links.new(bu.outputs[0], b.inputs["Normal"]); return m
def base_redonda(c1, c2, r=1.15):
    y = CU["root"].location.y; a = loft("peana", [(0, y, -.34, r * .96, r * .96), (0, y, -.3, r, r), (0, y, -.02, r, r), (0, y, 0, r * .97, r * .97)], low("pe" + c1, c1), 40, 0); b_ = cinta("peana_l", [(0 + r * .8 * math.cos(t * math.pi / 30), y + r * .8 * math.sin(t * math.pi / 30)) for t in range(61)], .05, .004, low("pl" + c2, c2)); return [a, b_]
def estudio(cielo_, desde=(-.7, -.9, 1.2), e=2.6, amb=.75):
    luz(0, desde, e, amb, col="#FFF4E4", cielo_=cielo_, tamb="#C9D2E8"); SOL.angle = math.radians(12)
CY = CU["root"].location.y; ZP = min((o.matrix_world @ v.co).z for o in CU["todo"] if "suela" in o.name for v in o.data.vertices)
MIRA = (0.02, CY, 1.42); JUG = ("Cur", "bal")
ver(DIE, False)
for o in [o for o in CU["todo"] if o.name.startswith("Cur_cint")]: CU["todo"].remove(o); bpy.data.objects.remove(o)
if EST == "facetas": pass
elif EST == "plastilina":
    solo(*JUG); PE = base_redonda("#E9A25C", "#FFF3DC"); fondo_("#F2C9B0", -.34); MM = {}
    CH = ("ojo", "iris", "ceja", "bigo", "ojera", "balc", "peana", "boca", "suela", "shb", "tir", "cuel", "patilla"); GR = {}
    for o in [o for o in sc.objects if o.type == 'MESH' and o.name.startswith(("Cur", "bal", "peana")) and not o.hide_render]:
        n = o.material_slots[0].material.name
        if n not in MM: MM[n] = mat_bump("pl_" + n, ref(o.material_slots[0].material), 15, .6, .5, .035)
        for s_ in o.material_slots: s_.material = MM[n]
        if any(x in o.name for x in CH):
            if not o.name.startswith("peana"): q = o.modifiers.new("s", 'SUBSURF'); q.levels = q.render_levels = 1
            for p in o.data.polygons: p.use_smooth = True
        else: GR.setdefault(n, []).append(o); 
    for n, L in GR.items():                                             # une las piezas del mismo color y las redondea como masa
        bm = bmesh.new()
        for o in L: me = o.data.copy(); me.transform(o.matrix_world); bm.from_mesh(me); ver(o, False)
        me = bpy.data.meshes.new("masa"); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(MM[n])
        for p in me.polygons: p.material_index = 0
        m_ = bpy.data.objects.new("masa_" + n, me); sc.collection.objects.link(m_); q = m_.modifiers.new("r", 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = .009; q.use_smooth_shade = True; q = m_.modifiers.new("s", 'SMOOTH'); q.factor = .5; q.iterations = 9
        tx = bpy.data.textures.new("d", 'CLOUDS'); tx.noise_scale = .08; d = m_.modifiers.new("d", 'DISPLACE'); d.texture = tx; d.strength = .013; d.texture_coords = 'GLOBAL'
    estudio("#F2C9B0"); cam((.0, CY, 1.52), 158, 4, 3.55, 60)
elif EST == "bloques":
    from mathutils.bvhtree import BVHTree
    S_ = .043; G = {}; dg = bpy.context.evaluated_depsgraph_get(); L = [o for o in sc.objects if o.type == 'MESH' and (o.name.startswith("Cur_") or o.name == "bal") and not o.hide_render]
    orden = lambda n: 0 if any(x in n for x in ("cara", "torso", "mus", "pan", "cuello")) else 1
    for o in sorted(L, key=lambda o: orden(o.name)):
        if any(x in o.name for x in ("ojo", "iris", "boca", "ceja", "bigo", "ojera", "dientes")): continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bv = BVHTree.FromBMesh(bm); pts = [v.co for v in bm.verts]; col = tuple(round(c, 3) for c in ref(o.material_slots[0].material)); lo = [int(math.floor(min(p[i] for p in pts) / S_)) for i in range(3)]; hi = [int(math.ceil(max(p[i] for p in pts) / S_)) for i in range(3)]
        for i in range(lo[0], hi[0] + 1):
            for j in range(lo[1], hi[1] + 1):
                for q in range(lo[2], hi[2] + 1):
                    c = Vector(((i + .5) * S_, (j + .5) * S_, (q + .5) * S_)); dd = Vector((.0123, .0231, 1)).normalized(); o_ = c.copy(); cr = 0
                    
                    while cr < 40:
                        h_ = bv.ray_cast(o_, dd)
                        if h_[0] is None: break
                        cr += 1; o_ = h_[0] + dd * 1e-5
                    if cr % 2 or (any(x in o.name for x in ('palma', '_mun', '_de')) and bv.find_nearest(c)[3] < S_ * .5): G[(i, j, q)] = col
        bm.free()
    solo("bla_"); B = {}
    for (i, j, q), c in G.items():
        if all((i + a, j + b_, q + d) in G for a, b_, d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))): continue
        bm = B.setdefault(c, bmesh.new()); x, y, z = i * S_, j * S_, q * S_; e = .0016; V = [bm.verts.new((x + a, y + b_, z + d)) for d in (e, S_ - e) for a, b_ in ((e, e), (S_ - e, e), (S_ - e, S_ - e), (e, S_ - e))]
        for f_ in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([V[t] for t in f_])
        if (i, j, q + 1) not in G:                                       # botoncito de arriba
            A = [[bm.verts.new((x + S_ / 2 + .0135 * math.cos(t * math.pi / 5), y + S_ / 2 + .0135 * math.sin(t * math.pi / 5), zz)) for t in range(10)] for zz in (z + S_ - e, z + S_ + .011)]; bm.faces.new(A[1])
            for t in range(10): bm.faces.new((A[0][t], A[0][(t + 1) % 10], A[1][(t + 1) % 10], A[1][t]))
    for n, (c, bm) in enumerate(B.items()):
        me = bpy.data.meshes.new("vox"); bm.to_mesh(me); bm.free(); m = bpy.data.materials.new("vox"); m.use_nodes = True; b_ = m.node_tree.nodes["Principled BSDF"]; b_.inputs["Base Color"].default_value = (*c[:3], 1); b_.inputs["Roughness"].default_value = .28; obj(f"vox{n}", me, m)
    cz = CU["cz"].matrix_world                                          # ojos y boca como piezas planas
    for sg in (1, -1): p = cz @ Vector((.094, sg * .038, .148)); caja(f"vo{sg}", p.x - .014, p.y - .0, p.z - .018, p.x + .014, p.y + .03, p.z + .018, low("negro_v", "#15120F"), False)
    CB = [("#E0A05A", "#D2904B")[(i + j) % 2] for i in range(1) for j in range(2)]
    for i in range(-5, 5):
        for j in range(-5, 5): cj(f"bb{i}_{j}", i * .25 + .003, CY + j * .25 + .003, -.12, i * .25 + .247, CY + j * .25 + .247, 0, CB[(i + j) % 2]); [cono(f"bs{i}{j}{a}{b_}", .045, .045, .022, 12, low("c" + CB[(i + j) % 2], CB[(i + j) % 2]), (i * .25 + a, CY + j * .25 + b_, 0)) for a in (.0625, .1875) for b_ in (.0625, .1875)]
    fondo_("#9CC7E8", -.12); estudio("#9CC7E8"); cam((.0, CY, 1.52), 156, 5, 3.6, 60)
elif EST == "papel3d":
    solo(*JUG); PE = base_redonda("#F2EBDD", "#D8C9AC"); fondo_("#DDE6EC", -.34); MM = {}; DC = {}
    LB = [o for o in sc.objects if o.type == 'MESH' and not o.hide_render and o.name.startswith(("Cur", "bal"))]; mw = low("doblez", "#E9EDF2")
    for o in LB:
        if o.name == "bal": q = o.modifiers.new("d", 'DECIMATE'); q.ratio = .16
        for s_ in o.material_slots:
            n = s_.material.name
            if n not in MM: c = ref(s_.material); MM[n] = mat_bump("pa_" + n, (*[x ** .8 * .86 + .1 for x in c[:3]], 1), 160, .22, .95, .004)
            s_.material = MM[n]
        for p in o.data.polygons: p.use_smooth = False
        if o.name.startswith("balc") or max(o.dimensions) < .09: ver(o, not o.name.startswith("balc")); continue
        w = o.copy(); w.data = o.data.copy(); sc.collection.objects.link(w); w.name = "zz" + o.name; w.data.materials.clear(); w.data.materials.append(mw); q = w.modifiers.new("w", 'WIREFRAME'); q.thickness = .0045; q.use_replace = True; q.offset = 0
    estudio("#DDE6EC", (-.9, -.7, .9), 2.7, .62); cam((.0, CY, 1.52), 158, 4, 3.55, 60)
elif EST == "maqueta":
    for o in GRA: ver(o, o.name[4] in "fl")
    m = mat_bump("mesa", (.2, .085, .035, 1), 3, .1, .45); o = caja("mesa", -60, -60, -2.4, 60, 60, -2.25, m, False)
    for o in sc.objects:
        if o.name.startswith(("sb_", "foc")): ver(o, False)
    cj("marco_m", -11.6, -7.0, -2.25, 11.6, 13.6, -1.72, "#2B1A12"); estudio("#1B1410", (-.8, -.5, 1.1), 3.0, .5); cam((-.35, CY + 4.6, 1.5), -21, 27, 17, 60); k.cam_d.dof.use_dof = True; k.cam_d.dof.focus_distance = (Vector((0, CY, 1.2)) - k.cam.location).length; k.cam_d.dof.aperture_fstop = .085
sc.eevee.taa_render_samples = 48; sc.render.filepath = str(SAL) + f"/{EST}.png"; bpy.ops.render.render(write_still=True); print("LISTO", EST)
