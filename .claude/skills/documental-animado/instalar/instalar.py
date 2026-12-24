#!/usr/bin/env python3
"""Instalador automático de la skill (Mac, Windows y Linux/la nube). Lo lanza instalar.sh (en Windows, desde Git Bash).
Es texto legible: sin contraseñas ni permisos de administrador, todo queda dentro de tu usuario y cada descarga sale de su
sitio oficial (uv y Blender, con su huella SHA-256 comprobada). Detalle y cómo desinstalar: SEGURIDAD.md.

Qué hace, sin preguntar nada:
  1. copia la skill a ~/.claude/skills/<skill>
  2. crea su Python con las librerías (con uv: sin contraseña ni administrador)
  3. instala Blender si el formato lo usa (descarga oficial de blender.org, en una carpeta propia)
  4. baja el modelo de Whisper (verifica la voz y marca cada palabra)
  5. deja perfil.json con valores por defecto
  6. hace una prueba sin voz (no gasta nada)

Se puede correr las veces que haga falta: cada paso se salta si ya quedó hecho.
La salida es corta; el detalle completo va al registro (~/.club-videos/registro/instalar-<skill>.log).
"""
import json, os, platform, re, shutil, subprocess, sys, tempfile, time, zipfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace"); sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

AQUI = Path(__file__).resolve().parent
ORIGEN = AQUI.parent
KIT = json.loads((AQUI / "kit.json").read_text(encoding="utf-8"))
SLUG = KIT["slug"]
WIN = os.name == "nt"
MAC = sys.platform == "darwin"
LINUX = not (WIN or MAC)          # la nube (Claude Code en la web) o cualquier Linux
HOME = Path.home()
BASE = HOME / ".club-videos"
LOG = BASE / "registro" / f"instalar-{SLUG}.log"
DESTINO = HOME / ".claude" / "skills" / SLUG
VENV = HOME / ".venvs" / SLUG
VPY = VENV / ("Scripts/python.exe" if WIN else "bin/python")
def _busca_uv():
    "uv: el que dejó instalar.sh; si no, el que lanzó este script (uv pone UV), el del PATH o el que instala winget."
    for c in (os.environ.get("UV_EXE"), os.environ.get("UV"), shutil.which("uv"),
              str(Path.home() / ".club-videos" / "bin" / ("uv.exe" if os.name == "nt" else "uv")),
              os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Links", "uv.exe")):
        if c and Path(c).is_file(): return c
    return ""


UV = _busca_uv()
PY_REQ = os.environ.get("PY_REQ") or KIT.get("python", "3.12")
if WIN and not PY_REQ.startswith("cpython") and ("ARM" in os.environ.get("PROCESSOR_IDENTIFIER", "").upper()
        or "ARM64" in (os.environ.get("PROCESSOR_ARCHITECTURE", "") + os.environ.get("PROCESSOR_ARCHITEW6432", "")).upper()):
    PY_REQ = f"cpython-{PY_REQ}-windows-x86_64-none"        # PC ARM (Snapdragon): Python x64, OpenCV no tiene versión ARM64 para Windows
PASOS = 6
ENV = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", HF_HUB_DISABLE_SYMLINKS_WARNING="1",
           UV_PYTHON_PREFERENCE="only-managed", PIP_DISABLE_PIP_VERSION_CHECK="1")


class Falla(Exception):
    pass


def log(txt):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(txt if txt.endswith("\n") else txt + "\n")


def di(txt):
    print(txt, flush=True); log(txt)


def corre(cmd, check=True, cwd=None, timeout=None):
    """Corre un comando; su salida va al registro (no a la pantalla)."""
    cmd = [str(c) for c in cmd]
    log("$ " + " ".join(cmd))
    try:
        r = subprocess.run(cmd, cwd=cwd, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout,
                           text=True, encoding="utf-8", errors="replace")
    except FileNotFoundError as e:
        raise Falla(f"no existe el programa {cmd[0]} ({e})")
    except subprocess.TimeoutExpired:
        raise Falla(f"tardó demasiado: {' '.join(cmd[:3])}")
    log(r.stdout or "")
    if check and r.returncode:
        raise Falla(f"el comando terminó con error ({r.returncode}): {' '.join(cmd[:4])}")
    return r


def descarga(url, destino):
    """Con curl (viene en Mac y en Windows 10/11): usa los certificados del sistema y aguanta cortes."""
    destino = Path(destino); destino.parent.mkdir(parents=True, exist_ok=True)
    tmp = destino.with_name(destino.name + ".parcial")
    curl = "curl.exe" if WIN else "curl"
    for intento in range(3):
        r = corre([curl, "-fL", "--retry", "3", "--retry-delay", "5", "-sS", "-C", "-", "-o", tmp, url], check=False)
        if r.returncode == 0 and tmp.exists() and tmp.stat().st_size > 0:
            os.replace(tmp, destino); return destino
        time.sleep(5)
    raise Falla(f"no se pudo descargar {url} (revisa el internet y vuelve a correr el instalador)")


def texto_url(url):
    r = corre(["curl.exe" if WIN else "curl", "-fsSL", "--retry", "2", url], check=False)
    return r.stdout if r.returncode == 0 else ""


def ruta(p):
    return str(p).replace("\\", "/")


# ── 1 · la skill en su lugar ────────────────────────────────────────────────────────────────
def paso_skill():
    if ORIGEN.resolve() == DESTINO.resolve():
        return "ya estaba en su lugar"
    DESTINO.mkdir(parents=True, exist_ok=True)
    if (DESTINO / "SKILL.md").exists() and (ORIGEN / "SKILL.md").read_bytes() != (DESTINO / "SKILL.md").read_bytes():
        shutil.copy2(DESTINO / "SKILL.md", DESTINO / "SKILL.anterior.md")       # por si tenía reglas suyas en la sección 7
    ignora = shutil.ignore_patterns("__pycache__", ".DS_Store", "._*", "perfil.json", ".env")
    shutil.copytree(ORIGEN, DESTINO, dirs_exist_ok=True, ignore=ignora)         # perfil.json y .env del usuario no se tocan
    return ruta(DESTINO)


# ── 2 · Python y librerías ──────────────────────────────────────────────────────────────────
def _version_ok(py):
    want = re.search(r"(\d+)\.(\d+)", PY_REQ)
    r = subprocess.run([str(py), "-c", "import sys;print('%d.%d'%sys.version_info[:2])"], capture_output=True, text=True)
    if r.returncode: return False
    return not want or r.stdout.strip() == f"{want[1]}.{want[2]}"


def paso_python():
    if not UV:
        raise Falla("falta uv (lo baja instalar.sh; en Windows sin bash, «Windows sin bash» de SEGURIDAD.md)")
    if not (VPY.exists() and _version_ok(VPY)):
        if VENV.exists(): shutil.rmtree(VENV, ignore_errors=True)
        corre([UV, "venv", "--seed", "--python", PY_REQ, VENV])
    _libs_linux()                                                    # Linux/nube: librerías de sistema que piden skia, mediapipe y Blender
    req = DESTINO / "requirements.txt"
    di("   instalando librerías (la primera vez tarda varios minutos)…")
    corre([UV, "pip", "install", "--python", VPY, "-r", req])
    if KIT.get("playwright"):
        di("   instalando el navegador sin ventana…")
        try:
            corre([VPY, "-m", "playwright", "install", "chromium"])
        except Falla:                                                # la nube no deja bajar su navegador: otro camino
            _chromium_alterno()
    v = subprocess.run([str(VPY), "-c", "import sys;print(sys.version.split()[0])"], capture_output=True, text=True).stdout.strip()
    return f"Python {v} · {ruta(VPY)}"


# ── 3 · Blender ─────────────────────────────────────────────────────────────────────────────
def _ver_blender(exe):
    try:
        r = subprocess.run([str(exe), "--version"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    except Exception:
        return None
    m = re.search(r"Blender (\d+)\.(\d+)(?:\.(\d+))?", r.stdout or "")
    return (int(m[1]), int(m[2]), int(m[3] or 0)) if m else None


def _candidatos():
    c = [os.environ.get("BLENDER"), _perfil().get("blender"), shutil.which("blender")]
    if MAC:
        c += ["/Applications/Blender.app/Contents/MacOS/Blender", HOME / "Applications/Blender.app/Contents/MacOS/Blender",
              BASE / "blender/Blender.app/Contents/MacOS/Blender"]
    if WIN:
        pf = [Path(d) for d in dict.fromkeys(os.environ.get(v) for v in ("ProgramFiles", "ProgramW6432", "ProgramFiles(x86)")) if d]
        for d in pf + [Path("C:/Program Files")]:
            c += list((d / "Blender Foundation").glob("Blender*/blender.exe"))
            c.append(d / "Steam/steamapps/common/Blender/blender.exe")
        for raiz in (Path("C:/Blender"), BASE / "blender"):
            c += list(raiz.glob("blender.exe")) + list(raiz.glob("*/blender.exe"))
    if LINUX:
        c += list((BASE / "blender").glob("*/blender"))
    salen = []
    for p in c:
        if not p: continue
        q = Path(os.path.expanduser(str(p).strip().strip('"').strip("'")))
        if q.is_dir():
            q = next((x for x in (q / "blender.exe", q / "Contents/MacOS/Blender", q / "blender") if x.is_file()), q)
        if q.name.lower() == "blender-launcher.exe": q = q.with_name("blender.exe")
        if q.is_file() and q not in salen: salen.append(q)
    return salen


def _url_blender():
    if MAC:
        serie, suf = ("5.2", "macos-arm64.dmg") if platform.machine() == "arm64" else ("4.2", "macos-x64.dmg")
    elif LINUX:
        if platform.machine().lower() in ("aarch64", "arm64"):
            raise Falla("Blender no publica versión para Linux ARM: usa una máquina x86_64 o tu compu")
        serie, suf = "5.2", "linux-x64.tar.xz"
    else:
        arm = "ARM" in os.environ.get("PROCESSOR_IDENTIFIER", "").upper() or os.environ.get("PROCESSOR_ARCHITECTURE") == "ARM64" \
            or os.environ.get("PROCESSOR_ARCHITEW6432") == "ARM64"
        serie, suf = "5.2", ("windows-arm64.zip" if arm else "windows-x64.zip")
    base = f"https://download.blender.org/release/Blender{serie}/"
    vers = re.findall(rf"blender-({re.escape(serie)}\.\d+)-{re.escape(suf)}", texto_url(base))
    v = max(vers, key=lambda s: tuple(map(int, s.split(".")))) if vers else {"5.2": "5.2.5", "4.2": "4.2.23"}[serie]
    return base + f"blender-{v}-{suf}", v


def _comprueba_blender(url, v, arch):
    """Huella SHA-256 del archivo bajado contra la que publica blender.org (blender-<versión>.sha256). Si no coincide, se borra sin usarlo."""
    import hashlib
    lista = texto_url(url.rsplit("/", 1)[0] + f"/blender-{v}.sha256")
    esperada = next((l.split()[0].lower() for l in lista.splitlines() if l.strip().endswith(arch.name)), None)
    if not esperada:
        raise Falla(f"no pude leer en blender.org la huella oficial de Blender {v} (revisa el internet y vuelve a correr el instalador)")
    h = hashlib.sha256()
    with open(arch, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    if h.hexdigest() != esperada:
        arch.unlink()
        raise Falla(f"la huella SHA-256 de {arch.name} no coincide con la oficial de blender.org: se borró sin usarlo (vuelve a correr el instalador)")
    log(f"Blender {v}: huella SHA-256 correcta ({esperada})")


def _instala_blender():
    url, v = _url_blender()
    nombre = url.rsplit("/", 1)[1]
    di(f"   descargando Blender {v} de blender.org (unos 400 MB)…")
    arch = descarga(url, BASE / "descargas" / nombre)
    _comprueba_blender(url, v, arch)
    if MAC:
        mnt = Path(tempfile.mkdtemp(prefix="blender-"))
        corre(["hdiutil", "attach", "-nobrowse", "-readonly", "-noautoopen", "-mountpoint", mnt, arch])
        try:
            app = next(mnt.glob("*.app"))
            dest = BASE / "blender" / "Blender.app"
            if dest.exists(): shutil.rmtree(dest)
            dest.parent.mkdir(parents=True, exist_ok=True)
            di("   copiando Blender…")
            corre(["ditto", app, dest])
        finally:
            corre(["hdiutil", "detach", mnt, "-quiet"], check=False)
        exe = dest / "Contents/MacOS/Blender"
    elif LINUX:
        raiz = BASE / "blender"; raiz.mkdir(parents=True, exist_ok=True)
        di(f"   descomprimiendo Blender en {raiz}…")
        corre(["tar", "-xf", arch, "-C", raiz])
        exe = next(raiz.glob(f"blender-{v}*/blender"), None) or next(raiz.glob("*/blender"))
    else:
        raiz = Path("C:/Blender")
        try:
            raiz.mkdir(exist_ok=True); (raiz / ".prueba").write_text("ok"); (raiz / ".prueba").unlink()
        except OSError:
            raiz = BASE / "blender"; raiz.mkdir(parents=True, exist_ok=True)
        di(f"   descomprimiendo Blender en {raiz}…")
        with zipfile.ZipFile(arch) as z:
            z.extractall("\\\\?\\" + str(raiz.resolve()))          # \\?\ = rutas largas (Blender trae carpetas muy hondas)
        exe = next(raiz.glob(f"blender-{v}*/blender.exe"), None) or next(raiz.glob("*/blender.exe"))
    try: arch.unlink()
    except OSError: pass
    return exe


def _sudo():
    if hasattr(os, "geteuid") and os.geteuid() == 0: return []
    return ["sudo", "-n"] if shutil.which("sudo") and subprocess.run(["sudo", "-n", "true"], capture_output=True).returncode == 0 else None


_LIBS_HECHAS = False
LIBS_LINUX = ["libx11-6", "libxrender1", "libxxf86vm1", "libxfixes3", "libxi6", "libxkbcommon0", "libsm6", "libice6",
              "libgl1", "libegl1", "libegl-mesa0", "libgl1-mesa-dri", "libgomp1", "libxext6", "libfontconfig1",
              "fontconfig", "fonts-dejavu-core", "libnss3", "libnspr4",
              "libglib2.0-0t64", "libglib2.0-0"]                       # mediapipe pide libgthread (el nombre cambia según Ubuntu)


def _libs_linux():
    """Librerías de sistema que Blender, skia y mediapipe necesitan en un Linux mínimo (la nube). Sin tarjeta de video dibuja con la CPU."""
    global _LIBS_HECHAS
    if _LIBS_HECHAS or not LINUX or not shutil.which("apt-get"): return
    _LIBS_HECHAS = True
    pre = _sudo()
    if pre is None:
        log("sin permiso para instalar librerías de sistema (sudo): se sigue igual"); return
    env = dict(ENV, DEBIAN_FRONTEND="noninteractive")
    def inst(paqs):
        return subprocess.run(pre + ["apt-get", "install", "-y", "-q", "--no-install-recommends"] + paqs, env=env,
                              capture_output=True, text=True).returncode == 0
    if inst(LIBS_LINUX): return
    di("   preparando librerías del sistema…")
    def actualiza():                                                 # apt-get update da 0 aunque falle: se cuentan los errores
        r = subprocess.run(pre + ["apt-get", "update", "-q"], env=env, capture_output=True, text=True)
        return r.returncode == 0 and not re.search(r"^(Err|E):|Failed to fetch", (r.stdout or "") + (r.stderr or ""), re.M)
    if not actualiza():                                              # algunas nubes solo dejan https
        for f in list(Path("/etc/apt").glob("sources.list.d/*")) + [Path("/etc/apt/sources.list")]:
            if f.is_file():
                subprocess.run(pre + ["sed", "-i", "s#http://\\([a-z0-9.-]*\\)ubuntu.com#https://\\1ubuntu.com#g", str(f)], capture_output=True)
        actualiza()
    if not inst(LIBS_LINUX):
        for q in LIBS_LINUX: inst([q])                               # los nombres cambian entre versiones de Ubuntu: una por una


def _alcanza(url):
    return corre(["curl.exe" if WIN else "curl", "-sfIL", "-m", "20", url], check=False).returncode == 0


def _blender_pypi():
    """La nube o un Linux sin acceso a blender.org: Blender oficial como módulo de Python (PyPI) + el lanzador «blender»."""
    raiz = BASE / "blender-py"; venv = raiz / "venv"; py = venv / "bin" / "python"
    di("   blender.org no responde aquí: instalando Blender desde PyPI (unos 400 MB)…")
    if not py.exists(): corre([UV, "venv", "--python", "3.11", venv])
    corre([UV, "pip", "install", "--python", py, "bpy"], timeout=3600)
    shutil.copy2(AQUI / "blender_shim.py", raiz / "blender_shim.py")
    exe = raiz / "blender"
    exe.write_text(f'#!/bin/sh\nexec "{py}" "{raiz / "blender_shim.py"}" "$@"\n', encoding="utf-8"); exe.chmod(0o755)
    return exe


def _chromium_alterno():
    "Sin el navegador de Playwright (la nube lo bloquea): el Chrome de la máquina o un Chromium que llega por npm."
    ch = next((c for c in (os.environ.get("CLUB_CHROME"), shutil.which("google-chrome"), shutil.which("google-chrome-stable"),
                           shutil.which("chromium"), shutil.which("chromium-browser"), "/opt/google/chrome/chrome") if c and Path(c).exists()), None)
    if not ch and LINUX and shutil.which("npm") and shutil.which("node"):
        _libs_linux()
        d = BASE / "chromium"; d.mkdir(parents=True, exist_ok=True)
        if not (d / "chromium").exists():
            di("   bajando un navegador sin ventana por otro camino (unos 70 MB)…")
            corre(["npm", "pack", "@sparticuz/chromium", "--silent"], cwd=d)
            tgz = next(d.glob("sparticuz-chromium-*.tgz"))
            corre(["tar", "-xzf", tgz.name], cwd=d); tgz.unlink()
            corre(["node", "-e", "const fs=require('fs'),z=require('zlib');"
                   "for (const f of ['chromium','swiftshader.tar']) fs.writeFileSync(f, z.brotliDecompressSync(fs.readFileSync('package/bin/'+f+'.br')));"
                   "fs.chmodSync('chromium',0o755)"], cwd=d)
            corre(["tar", "-xf", "swiftshader.tar"], cwd=d); (d / "swiftshader.tar").unlink()
        ch = str(d / "chromium")
    if not ch: raise Falla("no se pudo bajar el navegador sin ventana y esta máquina no trae Chrome")
    BASE.mkdir(parents=True, exist_ok=True); (BASE / "chrome.txt").write_text(ch, encoding="utf-8")
    prueba = ("import sys,json; sys.path.insert(0, r'" + str(DESTINO) + "'); from playwright.sync_api import sync_playwright; "
              "from pathlib import Path; f=Path.home()/'.club-videos'/'chrome.txt'; ch=f.read_text().strip(); "
              "a=['--no-sandbox','--no-zygote','--in-process-gpu','--ignore-gpu-blocklist','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage'] if '/.club-videos/chromium/' in ch else []; "
              "p=sync_playwright().start(); b=p.chromium.launch(headless=True, executable_path=ch, args=a); pg=b.new_page(); pg.set_content('<p>ok</p>'); print('NAVEGADOR_OK', b.version); b.close(); p.stop()")
    r = subprocess.run([VPY, "-c", prueba], capture_output=True, text=True, env=ENV)
    log(r.stdout + r.stderr)
    if "NAVEGADOR_OK" not in (r.stdout or ""): raise Falla("el navegador sin ventana no arranca en esta máquina")
    di(f"   navegador sin ventana listo ({ch})")

def paso_blender():
    if not KIT.get("blender"):
        return None
    _libs_linux()
    mejor = None
    for q in ([] if os.environ.get("CLUB_FORZAR_BLENDER") else _candidatos()):      # CLUB_FORZAR_BLENDER: solo para probar la descarga
        v = _ver_blender(q)
        log(f"Blender candidato {q}: {v}")
        if v and v >= (4, 2, 0) and (not mejor or v > mejor[1]): mejor = (q, v)
    if not mejor:
        try:
            if LINUX and not _alcanza("https://download.blender.org/release/"): raise Falla("blender.org bloqueado")
            exe = _instala_blender()
        except Falla as e:
            if not LINUX: raise
            log(f"blender.org no disponible ({e}): Blender de PyPI")
            exe = _blender_pypi()
        v = _ver_blender(exe)
        if not v: raise Falla(f"Blender quedó en {exe} pero no arranca")
        mejor = (exe, v)
    exe, v = mejor
    r = corre([exe, "-b", "--factory-startup", "--python-expr", "import bpy;print('BLENDER_OK', bpy.app.version_string)"], check=False, timeout=600)
    if "BLENDER_OK" not in (r.stdout or ""):
        raise Falla("Blender no arranca sin ventana (revisa los drivers de la tarjeta gráfica; en Linux, las librerías de sistema)")
    _guarda_perfil({"blender": ruta(exe)})
    return f"Blender {'.'.join(map(str, v))} · {ruta(exe)}"


# ── 4 · Whisper ─────────────────────────────────────────────────────────────────────────────
WHISPER = r'''
try:
    import mlx_whisper  # Mac con chip Apple
    from huggingface_hub import snapshot_download
    snapshot_download("mlx-community/whisper-large-v3-turbo"); print("WHISPER_OK mlx")
except ImportError:
    from faster_whisper.utils import download_model
    download_model("large-v3-turbo"); print("WHISPER_OK faster")
'''


WHISPER_ESPEJO = os.environ.get("CLUB_WHISPER_ESPEJO") or "https://github.com/club-de-monetizacion/kits/raw/main/modelos/"
WHISPER_DIR = BASE / "modelos" / "faster-whisper-large-v3-turbo"


def _whisper_espejo():
    """Hugging Face bloqueado (pasa en la nube): el mismo modelo desde la copia pública en GitHub."""
    if not (WHISPER_DIR / "model.bin").exists():
        di("   Hugging Face no responde aquí: bajando el modelo de la copia pública…")
        arch = BASE / "descargas" / "faster-whisper-large-v3-turbo.tar"
        if WHISPER_ESPEJO.endswith(".tar"):
            arch = descarga(WHISPER_ESPEJO, arch)
        else:
            lista = descarga(WHISPER_ESPEJO + "faster-whisper-large-v3-turbo.partes", BASE / "descargas" / "whisper.partes")
            partes = [x for x in lista.read_text(encoding="utf-8").split() if x]
            with open(arch, "wb") as junto:
                for i, n in enumerate(partes, 1):
                    di(f"   parte {i} de {len(partes)}…")
                    pp = descarga(WHISPER_ESPEJO + n, BASE / "descargas" / n)
                    with open(pp, "rb") as f: shutil.copyfileobj(f, junto)
                    pp.unlink()
        WHISPER_DIR.parent.mkdir(parents=True, exist_ok=True)
        corre(["tar", "-xf", arch, "-C", WHISPER_DIR.parent])
        try: arch.unlink()
        except OSError: pass
    r = corre([VPY, "-c", "from faster_whisper import WhisperModel; WhisperModel(r'%s', device='cpu', compute_type='int8'); "
                    "print('WHISPER_OK local')" % WHISPER_DIR], check=False)
    return "WHISPER_OK" in (r.stdout or "")


def paso_whisper():
    if not KIT.get("whisper", True):
        return None
    if WIN and not str(HOME).isascii() and not os.environ.get("HF_HOME"):
        ENV["HF_HOME"] = "C:\\hf"                                    # usuario con acentos o ñ: Whisper no abre el modelo
        corre(["setx", "HF_HOME", "C:\\hf"], check=False)
    di("   bajando el modelo de Whisper (≈1.6 GB, solo la primera vez)…")
    r = corre([VPY, "-c", WHISPER], check=False)
    if "WHISPER_OK" not in (r.stdout or ""):
        if not _whisper_espejo():
            raise Falla("no se pudo bajar el modelo de Whisper (ni de Hugging Face ni de la copia pública)")
        return "modelo large-v3-turbo (copia pública)"
    return "modelo large-v3-turbo"


# ── 5 · perfil.json ─────────────────────────────────────────────────────────────────────────
MARCADORES = ("tu_cuenta", "Tu Nombre", "/ruta/", "ID_DE_TU", "TU_VOZ")


def _perfil():
    p = DESTINO / "perfil.json"
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    except ValueError:
        return {}


def _guarda_perfil(cambios):
    p = DESTINO / "perfil.json"; d = _perfil(); d.update(cambios)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def paso_perfil():
    d = _perfil(); ej = DESTINO / "perfil.ejemplo.json"
    base = json.loads(ej.read_text(encoding="utf-8")) if ej.exists() else {}
    for k, v in base.items():
        if k in d: continue
        if isinstance(v, str) and (any(m in v for m in MARCADORES) or (k in ("avatar", "foto") and not (DESTINO / v).exists())):
            v = ""
        d[k] = v
    d["python"] = ruta(VPY)
    voz = BASE / "voz.json"                                          # voz con IA ya configurada en otra skill del Club
    if KIT.get("voz") == "eleven" and voz.exists():
        try:
            vj = json.loads(voz.read_text(encoding="utf-8"))
            if vj.get("voz_id") and not d.get("voz_id"): d["voz_id"] = vj["voz_id"]
        except ValueError:
            pass
    clave = BASE / "elevenlabs.env"                                  # la llave vive SOLO aquí (permisos 600), nunca en la skill
    viejo = DESTINO / ".env"
    if viejo.exists():                                               # versiones anteriores la copiaban a la skill: se mueve
        ls = viejo.read_text(encoding="utf-8", errors="replace").splitlines()
        ll = [l for l in ls if l.strip().startswith("ELEVENLABS_API_KEY=")]
        if ll and not clave.exists():
            BASE.mkdir(parents=True, exist_ok=True); clave.write_text(ll[-1].strip() + "\n", encoding="utf-8")
            try: os.chmod(clave, 0o600)
            except OSError: pass
        resto = [l for l in ls if l not in ll]
        if any(l.strip() for l in resto): viejo.write_text("\n".join(resto) + "\n", encoding="utf-8")
        elif ll: viejo.unlink()
    (DESTINO / "perfil.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return "valores por defecto (sin firma, sin avatar, sin música)"


# ── 6 · prueba ──────────────────────────────────────────────────────────────────────────────
def paso_prueba():
    pr = KIT.get("prueba") or {}
    P = BASE / "pruebas" / SLUG
    if P.exists(): shutil.rmtree(P, ignore_errors=True)
    P.parent.mkdir(parents=True, exist_ok=True)
    if pr.get("copia"):
        shutil.copytree(DESTINO / pr["copia"], P)
    else:
        P.mkdir(parents=True, exist_ok=True)
    for c in pr.get("comandos", []):
        cmd = [str(x).replace("{P}", str(P)).replace("{SKILL}", str(DESTINO)) for x in c]
        corre([VPY] + cmd, cwd=DESTINO, timeout=3600)
    sale = pr.get("sale")
    if sale:
        f = P / sale
        if not f.exists() or (f.is_dir() and not any(f.iterdir())):
            raise Falla(f"la prueba no dejó {ruta(f)}")
        return ruta(f)
    return "ok"


def estado_voz():
    if KIT.get("voz") != "eleven":
        return None
    vj = BASE / "voz.json"
    if (BASE / "elevenlabs.env").exists() and vj.exists():
        try: return "con IA (voz «%s»)" % json.loads(vj.read_text(encoding="utf-8")).get("voz_nombre", "?")
        except ValueError: pass
    if (BASE / "sin-voz-ia").exists():
        return "su voz grabada (eligió no usar voz con IA)"
    return "falta preguntarle si quiere voz con IA"


def main():
    LOG.parent.mkdir(parents=True, exist_ok=True)
    log(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} · {SLUG} · {platform.platform()} · Python {sys.version.split()[0]}")
    di(f"Instalando «{KIT.get('nombre', SLUG)}»…")
    pasos = [("La skill en su carpeta", paso_skill), ("Python y librerías", paso_python), ("Blender", paso_blender),
             ("Modelo de Whisper", paso_whisper), ("Perfil", paso_perfil), ("Prueba sin voz", paso_prueba)]
    hechos = {}
    for n, (nom, f) in enumerate(pasos, 1):
        di(f"[{n}/{PASOS}] {nom}…")
        try:
            r = f()
        except Falla as e:
            fin = (LOG.read_text(encoding="utf-8", errors="replace").splitlines() if LOG.exists() else [])[-25:]
            print("\n".join(fin))
            di(f"\nFALLÓ en el paso {n} ({nom}): {e}\nRegistro completo: {ruta(LOG)}\n"
               "Arregla la causa y vuelve a correr el instalador: sigue donde se quedó.")
            sys.exit(1)
        except Exception as e:
            log(repr(e)); di(f"\nFALLÓ en el paso {n} ({nom}): {e!r}\nRegistro completo: {ruta(LOG)}"); raise
        hechos[nom] = r
        di(f"      {'listo' if r is None or r == 'ok' else r}" if r is not None else "      no hace falta")
    (DESTINO / "instalado.json").write_text(json.dumps(dict(fecha=time.strftime("%Y-%m-%d %H:%M"), python=ruta(VPY),
        blender=_perfil().get("blender"), kit=KIT.get("version")), ensure_ascii=False, indent=1), encoding="utf-8")
    PYq = f'"{ruta(VPY)}"'
    print()
    di(f"LISTO · «{KIT.get('nombre', SLUG)}» quedó instalado y probado.")
    di(f"PY = {PYq}")
    di(f"Skill: {ruta(DESTINO)}")
    if hechos.get("Prueba sin voz") not in (None, "ok"): di(f"Prueba: {hechos['Prueba sin voz']}")
    ev = estado_voz()
    if ev:
        di(f"Voz: {ev}")
        di(f"  · con IA:   {PYq} \"{ruta(DESTINO / 'instalar/voz_ia.py')}\" --pedir   (página en su compu para pegar su llave; --sin-ia si no quiere)")
        di(f"  · grabada:  {PYq} \"{ruta(DESTINO / 'instalar/voz_propia.py')}\" <proyecto> <archivo de audio>")
        di(f"  · gratis:   {PYq} \"{ruta(DESTINO / 'instalar/voz_compu.py')}\" <proyecto>   (voz de la computadora)")


if __name__ == "__main__":
    main()
