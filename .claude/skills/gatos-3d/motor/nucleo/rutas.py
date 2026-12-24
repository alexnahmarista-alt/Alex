"""Rutas del kit: nada fijo. Todo sale de dónde está instalada la skill, de perfil.json y de variables de entorno.

  SKILL   = carpeta de la skill (la que tiene SKILL.md y perfil.json)
  MOTOR   = SKILL/motor
  FF      = ffmpeg: variable FFMPEG, el del sistema (PATH) o el que trae el paquete imageio-ffmpeg
  perfil  = SKILL/perfil.json (lo crea Claude la primera vez; ver SKILL.md § 0)
  clave   = ELEVENLABS_API_KEY de una variable de entorno o de un archivo .env (SKILL/.env o la carpeta del proyecto). Jamás se imprime.
"""
import json, os, shutil
from pathlib import Path

MOTOR = Path(__file__).resolve().parents[1]
SKILL = MOTOR.parent
HERRAMIENTAS = MOTOR / "herramientas"


def _ffmpeg():
    if os.environ.get("FFMPEG"): return os.environ["FFMPEG"]
    for n in ("ffmpeg", "ffmpeg.exe"):
        p = shutil.which(n)
        if p: return p
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        raise SystemExit("No encuentro ffmpeg. Instálalo (ver INSTALAR.md) o `pip install imageio-ffmpeg`.")


FF = _ffmpeg()


def perfil():
    p = SKILL / "perfil.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def clave_eleven(proy=None):
    """Lee la clave sin imprimirla. Orden: variable de entorno, <proyecto>/.env, <skill>/.env."""
    if os.environ.get("ELEVENLABS_API_KEY"): return os.environ["ELEVENLABS_API_KEY"].strip()
    _c = os.path.join(os.path.expanduser("~"), ".club-videos", "elevenlabs.env")   # la llave vive aquí, fuera de la skill
    if os.path.exists(_c):
        for _ln in open(_c, encoding="utf-8").read().splitlines():
            if _ln.strip().startswith("ELEVENLABS_API_KEY=") and _ln.split("=", 1)[1].strip(): return _ln.split("=", 1)[1].strip().strip('"').strip("'")
    for d in ([Path(proy)] if proy else []) + [Path.cwd(), SKILL]:
        f = Path(d) / ".env"
        if f.exists():
            for ln in f.read_text(encoding="utf-8").splitlines():
                if ln.strip().startswith("ELEVENLABS_API_KEY="):
                    return ln.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("Falta la llave de ElevenLabs: se configura con instalar/voz_ia.py --pedir (ver SKILL.md § 0).")


def salida_dir(proy):
    """Dónde queda el video terminado: variable NUCLEO_EXPORTS o <proyecto>/final."""
    d = Path(os.environ["NUCLEO_EXPORTS"]) if os.environ.get("NUCLEO_EXPORTS") else Path(proy) / "final"
    d.mkdir(parents=True, exist_ok=True); return d
