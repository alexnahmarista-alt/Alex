SOL.use_shadow_jitter = False; SOL.angle = math.radians(2)
_nt = sc.world.node_tree; LUZ = _nt.nodes.new("ShaderNodeBackground"); _mx = _nt.nodes.new("ShaderNodeMixShader"); _lp = _nt.nodes.new("ShaderNodeLightPath"); _so = next(n for n in _nt.nodes if n.type == 'OUTPUT_WORLD')
_nt.links.new(_lp.outputs["Is Camera Ray"], _mx.inputs[0]); _nt.links.new(LUZ.outputs[0], _mx.inputs[1]); _nt.links.new(WORLD.outputs[0], _mx.inputs[2]); _nt.links.new(_mx.outputs[0], _so.inputs[0]); WORLD.inputs[1].default_value = 1
SOLO = bpy.data.objects["sol"]


def luz(f, desde, e, amb=.32, col="#B4CAEC", cielo_="#0F1A2C", tamb="#7D90B2", rel=0.0, vela=None, ve=0, vid=.75):
    """desde = de dónde viene la luna; rel = destello de relámpago 0..1."""
    SOLO.rotation_euler = (-Vector(desde).normalized()).to_track_quat('-Z', 'Y').to_euler(); c = lin(col); SOL.color = tuple(lerp(a, 1, rel * .8) for a in c); SOL.energy = e + 7 * rel
    WORLD.inputs[0].default_value = (*[lerp(a, b, rel * .5) for a, b in zip(lin(cielo_), lin("#B9D2F2"))], 1); LUZ.inputs[0].default_value = (*lin(tamb), 1); LUZ.inputs[1].default_value = amb + .8 * rel
    if vela: VELO.location = vela; VELA.energy = ve * (1 + .1 * math.sin(f * .9) + .07 * math.sin(f * 2.3))
    else: VELA.energy = 0


def cam(mira, az, el, d30, lente=60):
    m = Vector(mira); d = d30 * lente / 30; a, e = math.radians(az), math.radians(el); k.cam.location = m + d * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    k.cam.rotation_euler = (m - k.cam.location).to_track_quat('-Z', 'Y').to_euler(); k.cam_d.lens = lente


def fl(f, *cs):
    """Relámpagos: sube en un cuadro y se apaga en ~9."""
    return max([0] + [math.exp(-(f - c) / 3.2) for c in cs if 0 <= f - c < 14])


