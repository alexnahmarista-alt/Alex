

up = lambda: bpy.context.view_layer.update()
mano = lambda la, d=(0, 0, -.07): CU["br"][la][2].matrix_world @ Vector(d)
s01 = lambda f, a, d: seno(rampa(f, a, d))
def al_suelo(z0=.024):
    up(); m = min((o.matrix_world @ v.co).z for o in CU["todo"] if "suela" in o.name for v in o.data.vertices); CU["root"].location.z += z0 - m
def piernas(fl_, ab=0, paso=0):
    """Rodillas dobladas (fl_ 0..1) y pies separados."""
    for la, sg in (("d", -1), ("i", 1)): hp, kn = CU["pi"][la]; hp.rotation_euler = (sg * ab, -(.62 * fl_ + sg * paso), 0); kn.rotation_euler = (0, 1.05 * fl_ + max(0, -sg * paso) * .5, 0)
_yo = Vector((0, JY, 0)); _sol = [None]; _tm = [None]; GRA = [o for o in sc.objects if o.name.startswith(('pub_', 'gra_')) and o.type == 'MESH']
def vuelo(f):
    """Balón: del soltar al aro, parábola altísima; luego cae por la red."""
    p0, p1 = _sol[0], Vector((0, AY, AZ + .02)); u = clamp((f - SUELTA) / (ENTRA - SUELTA)); u = u ** 1.0
    if f <= ENTRA: q = p0.lerp(p1, u); q.z += 4 * 3.3 * u * (1 - u); return q
    t = f - ENTRA; z = AZ - .035 * t - .0022 * t * t; r = .13
    if z < r: t2 = t - 28; z = r + abs(math.sin(clamp(t2 / 24, 0, 3) * math.pi)) * 1.0 * math.exp(-t2 / 26)
    return Vector((0, AY - .01 * max(0, t - 28), max(z, r)))


def tiro(f):
    """Postura del bote → paso atrás → salto → soltar."""
    ba = s01(f, 88, 14); su = s01(f, 104, 22); sa = clamp((f - 114) / 34); jz = .5 * 4 * sa * (1 - sa) if 0 < sa < 1 else 0; mu = s01(f, 126, 6); at = s01(f, 72, 14); fl_ = lerp(.62, .95, s01(f, 90, 12)) * (1 - s01(f, 106, 10)) + .5 * s01(f, 142, 6)
    bot = f * 2 * math.pi / 15; w = .5 + .5 * math.cos(bot); lb = 1 - ba
    bd = (lerp(lerp(.42 + .22 * w, 1.0, ba), 2.55, su), lerp(.28 * lb, 0, su), lerp(lerp(.75 + .35 * w, 1.6, ba), .42 - .3 * mu, su)); bi = (lerp(lerp(.35, 1.0, ba), 2.3, su) - .35 * mu, lerp(.2, -.12, ba) + .25 * mu, lerp(lerp(.9, 1.6, ba), .75, su))
    posa(CU, 0, lerp(JY + .75, JY, at), math.pi / 2, torso=lerp(.42 * lb + .16, -.03, su), cab=(-.25 * lb - .25 * su, .12 * math.sin(f * .09) * lb, 0), bd=bd, bi=bi, dd=.18, di=.2, ceja=.22, boca=.18, ojo=1.05)
    piernas(fl_, .12, .2 * lb * (1 - at) + .16 * math.sin(math.pi * at) * lb); al_suelo(); CU["root"].location.z += jz
    CU["br"]["d"][2].rotation_euler = (0, lerp(-.2 - .3 * w * lb, -1.25, su) + 2.0 * mu, 0); ver(DIE, False)
    return bot, w, ba


def balon_mano(f, bot, w, ba):
    up(); m = mano("d", (.07, 0, -.06)); 
    if f < 88: h = mano("d", (.05, 0, -.17)); u = (f % 15) / 15; z = .145 + (h.z - .145) * abs(math.cos(u * math.pi)) ** 1.0; return Vector((h.x + .02, h.y, min(z, h.z)))
    pre = mano("d", (.05, 0, -.17)); med = (mano("d", (.0, 0, -.04)) + mano("i", (.0, 0, -.04))) / 2 + Vector((0, .09, .04)); arr = mano("d", (.13, 0, -.07))
    q = s01(f, 88, 8); q2 = s01(f, 104, 12); return pre.lerp(med, q).lerp(arr, q2)


def update(f):
    ver(BRI, False); r = max([0] + [math.exp(-(f - c) / 2.5) for c in ((SUELTA + 1), ENTRA + 2, ENTRA + 9, 318, 341) if 0 <= f - c < 10])
    if _sol[0] is None: _sol[0] = balon_mano(SUELTA, *tiro(SUELTA)).copy()
    tm = "a" if f < T5["b"] else "b" if f < T5["c"] else "c" if f < T5["d"] else "d"
    if tm != _tm[0]:
        _tm[0] = tm
        for o in GRA: ver(o, {"a": o.name[4] in "tl", "b": o.name[4] in "fl", "c": o.name[4] == "f", "d": o.name[4] in "fl"}[tm])
    luz(f, (-.6, .75, .95) if tm == "a" else (-.45, -.8, 1.2), 2.6, .66, col="#FFF1DC", cielo_="#0D1428", tamb="#8EA0CE", rel=0); 
    # público
    gr = s01(f, ENTRA - 2, 12); te = s01(f, SUELTA, 20) * (1 - gr)
    for b_, sg, e, z, j in PUB: s_ = math.sin(f * .42 + j * 1.7); b_.rotation_euler = (-sg * lerp(2.55 - .2 * te, .28 + .22 * s_, gr), 0, 0); e.location.z = z + gr * (.12 + .16 * abs(math.sin(f * .21 + j * 2.1)))
    for j, o in enumerate(FLA): ver(o, (f * 7 + j * 31) % 97 < (9 if f > ENTRA or SUELTA - 4 < f < SUELTA + 40 else 2))
    for o, x, y, z, v, fa in CON:
        t = f - ENTRA - 6 - fa * 3; ver(o, t > 0)
        if t > 0: o.location = (x + .25 * math.sin(t * .06 + fa), y, max(.03, z - t * .022 * v)); o.rotation_euler = (t * .13 * v + fa, t * .09 + fa, fa)
    # la red se mueve cuando pasa el balón
    tt = f - ENTRA; k_ = math.exp(-max(tt, 0) / 13) * (tt >= 0); REDO.scale = (1 + .28 * k_ * math.sin(tt * .7 + .6), 1 + .28 * k_ * math.sin(tt * .7 + .6), 1 + .32 * k_ * math.cos(tt * .62)); BAL.rotation_euler = (-f * .23, .3, 0)
    if f < T5["c"]:
        L = tiro(f); BAL.location = balon_mano(f, *L) if f < SUELTA else vuelo(f); up(); cz = CU["cz"].matrix_world @ Vector((0, 0, .1)); py = CU["root"].location.y
        if f < T5["b"]:                                                 # A · bota y mide el aro
            q = s01(f, 0, 66); cam((.0, py + .1, lerp(.62, 1.25, q)), lerp(152, 172, q), lerp(4, 6, q), lerp(1.75, 2.45, q), 50)
        else:                                                           # B · paso atrás y tira
            q = s01(f, 66, 76); cam((.1, lerp(JY + .62, JY + .42, q), lerp(1.35, 1.75, q)), lerp(-62, -40, q), lerp(7, 1, q), lerp(3.3, 3.6, q), 50)
    elif f < T5["d"]:                                                   # C · el vuelo
        posa(CU, 0, JY, math.pi / 2, cab=(-.3, 0, 0), bd=(2.4, 0, .1), bi=(1.2, .1, .6)); piernas(.1, .1); al_suelo(); ver(DIE, False)
        # tiempo: el balón cubre 128→~236 durante la toma y llega casi al aro
        g = lerp(SUELTA + 16, ENTRA - 9, rampa(f, T5["c"], T5["d"] - T5["c"])); b = vuelo(g); BAL.location = b; BAL.rotation_euler = (-f * .12, .3, 0); q = s01(f, T5["c"], 80); cam(b + Vector((0, .25, lerp(.1, -.12, q))), lerp(-16, 14, q), lerp(-8, 21, q), lerp(1.25, 1.75, q), 42)
    elif f < T5["e"]:                                                   # D · no voltea; el balón entra atrás
        an = rampa(f, T5["d"], 74); posa(CU, .0, JY - .2 - 1.5 * an, -math.pi / 2, fase=f * .19, amp=.32, torso=.02, cab=(.02, .05 * math.sin(f * .07), .03), bd=(.0, .08, .45), bi=(.0, .08, .45), dd=.6, di=.6, ceja=.05, boca=lerp(.2, .42, s01(f, 262, 12)), ojo=1.0); al_suelo(); DIE.scale.z = .28 * s01(f, 264, 10); ver(DIE, f > 264)
        g = f if f >= ENTRA - 24 else ENTRA - 24; BAL.location = vuelo(max(f, ENTRA - 36)); up(); y = CU["root"].location.y; cam((.27, y, 1.88), 6, -5.5, lerp(2.55, 2.4, an), 40)
    else:                                                               # E · señala al cielo
        q = s01(f, 300, 84); su = s01(f, 304, 16); posa(CU, 0, JY - 1.7, -math.pi / 2, torso=-.05 * su + .012 * math.sin(f * .16), cab=(-.42 * su, 0, 0), bd=(3.0 * su, .02, .12 + .5 * (1 - su)), bi=(2.95 * su, .02, .12 + .5 * (1 - su)), dd=[.05, 1.35, 1.35, 1.35], di=[.05, 1.35, 1.35, 1.35], boca=.45, ceja=-.12, ojo=.95)
        piernas(.04, .13); al_suelo(); DIE.scale.z = .3; ver(DIE, True); BAL.location = vuelo(f); cam((0, JY - 1.7, lerp(1.75, 1.55, q)), lerp(-10, 6, q), lerp(-5, 3, q), lerp(2.9, 3.75, q), 34)


if OPT.get("chequeo") == "1":
    cosas = ("sl_", "tab", "can_", "pub_", "gra_", "conf"); pers = {"Cur": lambda o: o.name.startswith("Cur_"), "cosas": lambda o: o.name.startswith(cosas), "bal": lambda o: o.name == "bal"}
    k.chequeo(NF, update, pers, [("Cur", "cosas"), ("bal", "cosas")], int(OPT.get("muestras", 40)), PROY / "choques.json", [])
else:
    k.render(NF, SAL, update)
