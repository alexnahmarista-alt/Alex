# Seguridad · Documental animado

Este kit es una **skill de Claude**: instrucciones en texto (`SKILL.md`) y scripts de Python que puedes abrir y leer.
**No trae programas** (.exe, .app, .dmg, .msi), ni archivos ocultos, ni código cifrado o comprimido dentro de otro código.

## Qué instala y de dónde
Todo sale de su sitio oficial, sin contraseñas ni permisos de administrador:
- **uv 0.11.32** (el instalador de Python de Astral, código abierto): de `github.com/astral-sh/uv/releases`, versión fija. `instalar.sh` trae escrita la huella SHA-256 oficial de cada sistema y **se detiene sin correr nada** si no coincide.
- **Python 3.12**: lo baja uv de su repositorio oficial (`github.com/astral-sh/python-build-standalone`).
- **Librerías de Python** (`requirements.txt` de la skill): de `pypi.org`, en un entorno aparte solo para esta skill.
- **Navegador sin ventana de Playwright** (Chromium): de los servidores oficiales de Playwright (Microsoft). En la nube, si están bloqueados, usa el Chrome de esa máquina o el Chromium del paquete `@sparticuz/chromium` de `npmjs.com`.
- **Modelo de transcripción Whisper** (faster-whisper large-v3-turbo, licencia MIT): de `huggingface.co`; si Hugging Face no responde (pasa en la nube), de la copia pública en `github.com/club-de-monetizacion/kits/tree/main/modelos`.
- **Voz con IA (opcional)**: solo si tú lo eliges. Tu llave de ElevenLabs se guarda en tu computadora (`~/.club-videos/elevenlabs.env`) y solo se usa para hablar con `api.elevenlabs.io`.
- **Solo en la nube de Claude (Linux):** las librerías de sistema que piden Blender y OpenCV, con `apt-get`, cuando esa máquina lo permite.

## Dónde escribe
- `~/.claude/skills/documental-animado` — la skill (la lee Claude).
- `~/.venvs/documental-animado` — su Python con sus librerías.
- `~/.club-videos/` — uv, Blender y el registro de la instalación (`registro/instalar-documental-animado.log`).
- El modelo de Whisper, en la caché de Hugging Face (`~/.cache/huggingface`) o, si vino de la copia pública, en `~/.club-videos/modelos`.
- Windows: Blender en `C:\Blender` si se puede escribir ahí (si no, en `~/.club-videos/blender`). Si tu usuario de Windows
  tiene acentos o ñ, el modelo se guarda en `C:\hf` y se crea la variable de usuario `HF_HOME=C:\hf` (Whisper no abre rutas con acentos).

## Qué NO hace
- No pide tu contraseña ni permisos de administrador, y no cambia ajustes del sistema.
- No desactiva el antivirus, Windows Defender, SmartScreen ni Gatekeeper, y no le quita la «cuarentena» a ningún archivo.
- No cambia la política de ejecución de PowerShell (ya no usa PowerShell para instalar).
- No se queda corriendo, no arranca con la computadora y no programa tareas.
- No manda tus videos ni tus datos a ningún servidor del Club.

## Cómo se instala
- **Mac, Linux, la nube y Windows con Git Bash** (la terminal que usa Claude Code en Windows):
  `bash "<carpeta documental-animado>/instalar/instalar.sh"`
- **Windows sin bash** (dos comandos en PowerShell; sin scripts de PowerShell ni cambios de política):
  1. `winget install --id astral-sh.uv -e --accept-package-agreements --accept-source-agreements` (uv desde el catálogo oficial de Microsoft)
  2. En una terminal nueva: `uv run --no-project --python 3.12 "<carpeta documental-animado>\instalar\instalar.py"`

## Comprobar que tu zip es el original
La huella SHA-256 de cada kit está en `SHA256SUMS.txt` de `github.com/club-de-monetizacion/kits`.
- Mac / Linux: `shasum -a 256 kit-documental-animado.zip`
- Windows (PowerShell): `Get-FileHash kit-documental-animado.zip`

Si tu antivirus marca algo, **no lo desactives**: escríbenos en soporte y lo revisamos.

## Desinstalar
Borra `~/.claude/skills/documental-animado` y `~/.venvs/documental-animado`. `~/.club-videos` lo comparten los kits de video: bórralo cuando ya no uses ninguno.
