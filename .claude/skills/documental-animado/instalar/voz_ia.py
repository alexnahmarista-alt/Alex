#!/usr/bin/env python3
"""Voz con IA (ElevenLabs) para TODAS las skills de video del Club de esta computadora. Lo corre Claude, no el usuario.

  PY voz_ia.py --pedir               abre en SU navegador una página de su compu para pegar la llave (Claude no la ve);
                                     la valida, la guarda, elige la voz y dice el saldo. Termina solo cuando la guarda.
  PY voz_ia.py --puede               dice si esta máquina llega a ElevenLabs (en la nube casi nunca)
  PY voz_ia.py --clave -             lo mismo que --pedir pero leyendo la llave de la entrada (solo si no hay navegador)
  PY voz_ia.py --voz "<nombre o ID>" cambia la voz (una de su cuenta de ElevenLabs)
  PY voz_ia.py --voces               lista las voces de su cuenta
  PY voz_ia.py --estado              dice si hay voz con IA y cuál (nunca muestra la clave)
  PY voz_ia.py --sin-ia              el usuario no quiere voz con IA: sus videos van con su voz grabada (voz_propia.py)

La clave se guarda SOLO en ~/.club-videos/elevenlabs.env (permisos 600, fuera de las skills). JAMÁS se imprime.
La voz elegida: la suya (una que él creó: clon profesional o instantáneo) si tiene; si no, una voz de la biblioteca de ElevenLabs.
Las voces que solo AGREGÓ desde la biblioteca también salen como «professional», pero no son suyas (is_owner = false): esas no.
"""
import json, os, sys, urllib.error, urllib.request
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = Path.home() / ".club-videos"
SKILLS = Path.home() / ".claude" / "skills"
CLAVE_F = BASE / "elevenlabs.env"
VOZ_F = BASE / "voz.json"
SIN_F = BASE / "sin-voz-ia"
API = "https://api.elevenlabs.io"
PREFERIDAS = ["Sarah", "Brian", "Laura", "George", "Jessica", "Adam", "Rachel", "Daniel"]


def pide(ruta, clave):
    req = urllib.request.Request(API + ruta, headers={"xi-api-key": clave, "User-Agent": "club-videos/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def lee_clave():
    if CLAVE_F.exists():
        for ln in CLAVE_F.read_text(encoding="utf-8").splitlines():
            if ln.startswith("ELEVENLABS_API_KEY="): return ln.split("=", 1)[1].strip()
    return ""


def skills_con_voz():
    """Skills de video instaladas que usan ElevenLabs (traen env.ejemplo o su kit.json dice voz=eleven)."""
    out = []
    for d in sorted(SKILLS.glob("*")) if SKILLS.exists() else []:
        k = d / "instalar" / "kit.json"
        try:
            usa = json.loads(k.read_text(encoding="utf-8")).get("voz") == "eleven" if k.exists() else (d / "env.ejemplo").exists()
        except ValueError:
            usa = False
        if usa: out.append(d)
    return out


def _voces_kit(d):
    try: return int(json.loads((d / "instalar" / "kit.json").read_text(encoding="utf-8")).get("voces", 1))
    except Exception: return 1


def pon_perfil(d, voz_id, forzar):
    p = d / "perfil.json"
    try: pf = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    except ValueError: pf = {}
    actual = str(pf.get("voz_id", ""))
    if forzar or not actual or "ID_DE_TU" in actual:
        pf["voz_id"] = voz_id
        p.write_text(json.dumps(pf, ensure_ascii=False, indent=1), encoding="utf-8")


def voces(clave):
    try:
        return pide("/v1/voices", clave).get("voices", [])
    except urllib.error.HTTPError as e:
        cuerpo = e.read().decode("utf-8", "replace")
        if "missing_permissions" in cuerpo: return None              # clave restringida sin permiso de leer voces
        if e.code in (400, 401, 403) or "invalid_api_key" in cuerpo:
            sys.exit("Esa clave no funciona (ElevenLabs la rechaza). Pídele que la copie completa de elevenlabs.io → Developers → API Keys.")
        sys.exit(f"ElevenLabs no contestó bien ({e.code}). Vuelve a intentarlo en un momento.")
    except urllib.error.URLError as e:
        sys.exit(f"No hay conexión con ElevenLabs ({e.reason}). Revisa el internet y vuelve a intentarlo.")


def es_propia(v):
    """La creó el usuario (su clon). Las copiadas de la biblioteca de ElevenLabs dicen «professional» pero NO son suyas."""
    if "is_owner" in v: return bool(v.get("is_owner"))
    s = v.get("sharing") or {}
    return v.get("category") in ("professional", "cloned") and not (s.get("original_voice_id") or s.get("public_owner_id"))


def nombre_cuenta(clave):
    try: return (pide("/v1/user", clave).get("first_name") or "").strip().lower()
    except Exception: return ""


def propias_en_orden(lista, nombre=""):
    """Sus voces, la más probable primero: clon profesional (ElevenLabs verifica que es su voz) → la que lleva su nombre → la más antigua."""
    pr = [v for v in lista if es_propia(v)]
    pal = [p for p in (nombre or "").split() if len(p) >= 3]          # «laura gómez» → laura, gómez
    return sorted(pr, key=lambda v: (v.get("category") != "professional",
                                     not any(p in v.get("name", "").lower() for p in pal),
                                     v.get("created_at_unix") or 0))


def elige(lista, pedida=None, nombre=""):
    if pedida:
        for v in lista:
            if pedida in (v.get("voice_id"), v.get("name")) or v.get("name", "").lower().startswith(pedida.lower()): return v
        sys.exit(f"No encuentro la voz «{pedida}» en su cuenta. Usa --voces para ver cuáles tiene.")
    propias = propias_en_orden(lista, nombre)
    if propias: return propias[0]
    for n in PREFERIDAS:
        for v in lista:
            if v.get("name", "").split()[0] == n: return v
    return lista[0] if lista else None


def saldo(clave):
    try:
        s = pide("/v1/user/subscription", clave)
        return int(s.get("character_limit", 0)) - int(s.get("character_count", 0)), s.get("tier", "")
    except Exception:
        return None, ""


def segunda(lista, v):
    """Para los formatos de dos personajes: otra voz (otra suya si tiene; si no, una de ElevenLabs de otro género)."""
    if not lista or not v: return None
    otras = [x for x in lista if x.get("voice_id") != v.get("voice_id")]
    propias = [x for x in otras if es_propia(x)]
    if propias: return propias[0]
    g = (v.get("labels") or {}).get("gender")
    distinto = [x for x in otras if (x.get("labels") or {}).get("gender") not in (None, g)]
    return (distinto or otras or [None])[0]


def guarda(clave, v, forzar, v2=None):
    BASE.mkdir(parents=True, exist_ok=True)
    CLAVE_F.write_text(f"ELEVENLABS_API_KEY={clave}\n", encoding="utf-8")
    try: os.chmod(CLAVE_F, 0o600)
    except OSError: pass
    if v: VOZ_F.write_text(json.dumps({"voz_id": v["voice_id"], "voz_nombre": v.get("name", ""), "categoria": v.get("category", "")},
                                      ensure_ascii=False, indent=1), encoding="utf-8")
    if SIN_F.exists(): SIN_F.unlink()
    n = 0
    for d in skills_con_voz():
        quita_llave(d / ".env")                                     # versiones viejas la dejaban dentro de la skill
        if v: pon_perfil(d, v["voice_id"], forzar)
        if v2 and _voces_kit(d) == 2:
            p = d / "perfil.json"
            try: pf = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
            except ValueError: pf = {}
            if forzar or not pf.get("voz_id_2"):
                pf["voz_id_2"] = v2["voice_id"]; p.write_text(json.dumps(pf, ensure_ascii=False, indent=1), encoding="utf-8")
        n += 1
    return n


# ── La llave se pega en una página de SU compu, no en el chat ─────────────────────────────────────────
PAGINA = r"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tu llave de ElevenLabs</title>
<style>
*{box-sizing:border-box}body{margin:0;font:18px/1.5 -apple-system,"Segoe UI",Roboto,sans-serif;background:#0f1424;color:#eef1f8;
display:flex;min-height:100vh;align-items:center;justify-content:center;padding:24px}
.c{max-width:560px;width:100%;background:#182038;border:1px solid #2b3760;border-radius:20px;padding:28px 26px}
h1{font-size:24px;margin:0 0 6px}p{margin:8px 0;color:#c9d1e6}.paso{display:flex;gap:14px;margin:18px 0;align-items:flex-start}
.n{flex:0 0 34px;height:34px;border-radius:50%;background:#3b5bff;color:#fff;font-weight:700;display:flex;align-items:center;justify-content:center}
a.b,button{display:inline-block;background:#3b5bff;color:#fff;border:0;border-radius:12px;padding:12px 18px;font:inherit;font-weight:600;
cursor:pointer;text-decoration:none;margin-top:8px}button:disabled{opacity:.5;cursor:default}
input{width:100%;padding:14px;border-radius:12px;border:1px solid #2b3760;background:#0f1424;color:#fff;font:inherit;margin-top:8px}
.ok{background:#12351f;border:1px solid #2d7a4a;border-radius:14px;padding:16px;margin-top:16px;display:none}
.mal{color:#ff8f8f;margin-top:10px;min-height:1.5em}small{color:#8e9abb}
</style>
<div class="c" id="caja">
<h1>Tu llave de ElevenLabs</h1>
<p>Con esta llave tus videos tienen voz. La guardo solo en tu compu y nadie más la ve.</p>
<div class="paso"><div class="n">1</div><div>Abre ElevenLabs y entra a tu cuenta. Si no tienes, créala ahí con tu correo (se puede empezar gratis).
Tu contraseña la escribes tú en su página: nunca me la des.<br>
<a class="b" href="https://elevenlabs.io/app/developers/api-keys" target="_blank" rel="noopener">Abrir ElevenLabs</a></div></div>
<div class="paso"><div class="n">2</div><div>Dale clic al botón <b>«Create API Key»</b> (crear llave). Ponle cualquier nombre, por ejemplo «videos», y dale <b>«Create»</b>.<br>
<small>Si no ves el botón: en el menú de la izquierda busca «Developers» y luego «API Keys».</small></div></div>
<div class="paso"><div class="n">3</div><div>Copia la llave con el botón de copiar y pégala aquí:
<input id="k" type="password" autocomplete="off" placeholder="Pega aquí tu llave">
<button id="g">Guardar mi llave</button><div class="mal" id="m"></div></div></div>
<div class="ok" id="ok"><b>¡Listo!</b> Tu llave quedó guardada en tu compu. Ya puedes cerrar esta ventana y volver con Claude.</div>
</div>
<script>
const g=document.getElementById("g"),k=document.getElementById("k"),m=document.getElementById("m");
g.onclick=async()=>{const v=k.value.trim();if(v.length<20){m.textContent="Esa llave está incompleta. Cópiala otra vez con el botón de copiar.";return}
g.disabled=true;m.textContent="Revisando tu llave…";
try{const r=await fetch(location.pathname+"/guardar",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({clave:v})});
const d=await r.json();if(d.ok){document.getElementById("ok").style.display="block";m.textContent="";k.value="";k.disabled=true}
else{m.textContent=d.msg||"No funcionó. Cópiala otra vez completa.";g.disabled=false}}catch(e){m.textContent="No pude revisarla. Inténtalo otra vez.";g.disabled=false}};
k.addEventListener("keydown",e=>{if(e.key==="Enter")g.click()});
</script></html>"""


def quita_llave(env):
    """Quita SOLO la línea de ElevenLabs de un .env viejo dentro de una skill (las demás llaves se quedan)."""
    if not env.exists(): return
    ls = [l for l in env.read_text(encoding="utf-8", errors="replace").splitlines() if not l.strip().startswith("ELEVENLABS_API_KEY=")]
    if any(l.strip() for l in ls): env.write_text("\n".join(ls) + "\n", encoding="utf-8")
    else: env.unlink()


def configura(clave):
    """Valida la llave, la guarda (solo en esta compu, fuera de las skills) y elige la voz. Devuelve el resumen (nunca la llave)."""
    clave = clave.strip().strip('"').strip("'")
    if clave.startswith("ELEVENLABS_API_KEY="): clave = clave.split("=", 1)[1].strip()
    if len(clave) < 20: raise SystemExit("Eso no parece una llave de ElevenLabs (es más larga). Que la copie completa con el botón de copiar.")
    lista = voces(clave)
    nombre = nombre_cuenta(clave) if lista else ""
    v = elige(lista, nombre=nombre) if lista else None
    if lista is None:                                              # llave sin permiso de leer voces: se valida con el saldo
        if saldo(clave)[0] is None: raise SystemExit("Esa llave no tiene permisos suficientes. Que cree otra sin restringir permisos.")
        v = {"voice_id": "EXAVITQu4vr4xnAvoVFk", "name": "Sarah", "category": "premade"}     # voz pública de la biblioteca
    guarda(clave, v, forzar=False, v2=segunda(lista, v))
    s, plan = saldo(clave)
    suya = bool(v and lista and es_propia(v))
    quien = ("su voz «%s»" if suya else "voz «%s» de ElevenLabs") % (v or {}).get("name", "?")
    out = [f"Voz con IA lista · {quien} · " + (f"saldo: {s:,} caracteres{' (plan ' + plan + ')' if plan else ''}" if s is not None else "saldo: no disponible")]
    otras = [x.get("name", "?") for x in propias_en_orden(lista or [], nombre)[1:]]
    if otras: out.append("(También tiene estas voces suyas: " + ", ".join(f"«{o}»" for o in otras) + ". Se cambia con --voz \"<nombre>\".)")
    if not lista and lista is not None: out.append("Su cuenta no tiene voces: se usa una de la biblioteca de ElevenLabs.")
    return "\n".join(out)


def puede():
    """¿Esta máquina llega a ElevenLabs? (en la nube casi siempre está bloqueado)."""
    try:
        urllib.request.urlopen(urllib.request.Request(API + "/v1/models", headers={"User-Agent": "club-videos/1.0"}), timeout=12)
        return True
    except urllib.error.HTTPError:
        return True                                                # contestó (401 sin llave): sí llega
    except Exception:
        return False


def pedir(minutos=20):
    """Abre en el navegador de la persona una página LOCAL (127.0.0.1) para pegar su llave. Claude nunca la ve."""
    import http.server, secrets, threading, webbrowser
    if not puede():
        print("ELEVEN_BLOQUEADO · Esta máquina no llega a ElevenLabs (pasa en la nube). Usa su voz grabada (voz_propia.py) "
              "o la voz de la compu (voz_compu.py). No le pidas la llave."); return 3
    ficha = secrets.token_urlsafe(18)
    hecho = {}

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def _manda(self, cuerpo, tipo):
            b = cuerpo.encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", tipo); self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b)

        def do_GET(self):
            if self.path.split("?")[0] != "/" + ficha: self.send_error(404); return
            self._manda(PAGINA, "text/html; charset=utf-8")

        def do_POST(self):
            if self.path != "/" + ficha + "/guardar": self.send_error(404); return
            try:
                datos = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0) or 0)) or b"{}")
                resumen = configura(str(datos.get("clave", "")))
                hecho["resumen"] = resumen
                self._manda(json.dumps({"ok": True}), "application/json")
                fin = threading.Timer(1.5, srv.shutdown); fin.daemon = True; fin.start()
            except SystemExit as e:
                self._manda(json.dumps({"ok": False, "msg": str(e) or "No funcionó. Cópiala otra vez completa."}), "application/json")

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    url = f"http://127.0.0.1:{srv.server_address[1]}/{ficha}"
    abre = False
    try:
        abre = webbrowser.open(url, new=1)
    except Exception:
        pass
    print(("PAGINA_ABIERTA" if abre else "SIN_NAVEGADOR") + " · la página para pegar la llave está en su navegador "
          "(Claude no ve la llave). Espera aquí: este comando termina solo cuando la guarde.", flush=True)
    if not abre:
        print("Si no se abrió sola, ábrele esta dirección en su navegador: " + url, flush=True)
    reloj = threading.Timer(minutos * 60, srv.shutdown); reloj.daemon = True; reloj.start()
    srv.serve_forever()
    if hecho.get("resumen"):
        print("LLAVE_GUARDADA · " + hecho["resumen"]); return 0
    print(f"SIN_RESPUESTA · pasaron {minutos} minutos sin que la pegara. Pregúntale si quiere seguir o usar su voz grabada."); return 4


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"): print(__doc__); return
    if a[0] == "--sin-ia":
        BASE.mkdir(parents=True, exist_ok=True); SIN_F.write_text("eligió su voz grabada\n", encoding="utf-8")
        print("Listo: sus videos van con su voz grabada (instalar/voz_propia.py). Si luego quiere voz con IA: --pedir."); return
    if a[0] == "--pedir": sys.exit(pedir())
    if a[0] == "--puede":
        print("ELEVEN_OK" if puede() else "ELEVEN_BLOQUEADO"); return
    if a[0] == "--clave":
        print(configura(a[1] if len(a) > 1 and a[1] != "-" else sys.stdin.read())); return
    clave = lee_clave()
    if a[0] == "--estado":
        if SIN_F.exists() and not clave: print("Sin voz con IA: usa su voz grabada."); return
        if not clave: print("Voz con IA: sin configurar (falta preguntarle)."); return
        vj = json.loads(VOZ_F.read_text(encoding="utf-8")) if VOZ_F.exists() else {}
        s, _ = saldo(clave)
        print(f"Voz con IA: configurada · voz «{vj.get('voz_nombre', '?')}» · " + (f"saldo {s:,} caracteres" if s is not None else "saldo no disponible")); return
    if not clave: sys.exit("Primero: --pedir.")
    if a[0] == "--voces":
        for v in voces(clave) or []: print(f"{v.get('name')} · {v.get('category')} · {v.get('voice_id')}")
        return
    if a[0] == "--voz" and len(a) > 1:
        v = elige(voces(clave) or [], a[1]); n = guarda(clave, v, forzar=True)
        print(f"Voz cambiada a «{v.get('name')}» en {n} skill(s)."); return
    print(__doc__)


if __name__ == "__main__":
    main()
