# Instalar «gatos-3d» (Mac y Windows)

> **Ya no hace falta seguir esto a mano.** Un solo comando instala todo en Mac, Windows (Git Bash), Linux o la nube:
> `bash instalar/instalar.sh` (desde la carpeta de la skill; qué baja y de dónde: `SEGURIDAD.md`). Esta guía queda
> por si algo falla y hay que arreglarlo a mano.

Todo se dibuja en tu computadora. Lo único de pago es la voz (ElevenLabs). Whisper (para verificar la voz) corre local y gratis:
la primera vez baja su modelo (~1.6 GB) y después funciona sin internet.

Requisitos: **Python 3.11 o 3.12**, **ffmpeg**, ~5 GB libres. Recomendado: 16 GB de RAM.

## Mac (chip Apple M1–M4 o Intel)
1. Python: `brew install python@3.12` (o el instalador de <https://www.python.org/downloads/macos/>). Sin Homebrew: <https://brew.sh>.
2. ffmpeg: `brew install ffmpeg` (si no se puede, el kit usa el de `imageio-ffmpeg`, que se instala en el paso 4).
3. Entorno virtual en el disco interno (en discos externos exFAT `pip` falla):
   ```bash
   python3.12 -m venv ~/.venvs/gatos-3d
   ~/.venvs/gatos-3d/bin/python -m pip install --upgrade pip
   ```
4. Paquetes (desde la carpeta de la skill): `~/.venvs/gatos-3d/bin/python -m pip install -r requirements.txt`
   En chip Apple se instala `mlx-whisper` (Whisper en la GPU). En Intel, `faster-whisper` (CPU).
5. Prueba: `~/.venvs/gatos-3d/bin/python motor/variantes/diorama/motor.py <copia de ejemplos/diorama> prueba 1 5`

## Windows 10/11
1. Python: `winget install Python.Python.3.12` (o el instalador de python.org marcando «Add python.exe to PATH»).
2. ffmpeg: `winget install Gyan.FFmpeg` y cierra y abre la terminal. (Si no se puede, el kit usa el de `imageio-ffmpeg`.)
3. Entorno virtual (PowerShell):
   ```powershell
   py -3.12 -m venv $HOME\.venvs\gatos-3d
   & $HOME\.venvs\gatos-3d\Scripts\python.exe -m pip install --upgrade pip
   ```
4. Paquetes: `& $HOME\.venvs\gatos-3d\Scripts\python.exe -m pip install -r requirements.txt`
   Whisper corre con `faster-whisper` en la CPU (o en la tarjeta NVIDIA si tienes CUDA 12 + cuDNN 9). Si `pip` pide «Microsoft Visual C++
   Redistributable»: `winget install Microsoft.VCRedist.2015+.x64`.
5. Prueba: igual que en Mac, con `python.exe` del entorno.

**Estado de Windows: NO probado todavía.** El código no usa rutas de Mac (ffmpeg y carpetas se buscan solos) y las librerías tienen versión
para Windows, pero nadie lo ha corrido ahí. Si algo falla, Claude debe leer el error y arreglarlo.

## Blender (este formato lo necesita)
- **Mac:** `brew install --cask blender` (o descarga de <https://www.blender.org/download/>). Queda en `/Applications/Blender.app`.
- **Windows:** `winget install BlenderFoundation.Blender` (o el instalador de blender.org). Queda en `C:\Program Files\Blender Foundation\Blender 4.x\`.
- Si está en otro lugar, escribe la ruta del ejecutable en `perfil.json → "blender"` (o en la variable `BLENDER`).
- **Un solo Blender a la vez** (el motor espera si ya hay uno abierto) y no más del 80 % de la RAM: con 16 GB, cierra otras apps pesadas.
- Para que la Mac no se duerma durante un render largo: `caffeinate -dims <comando>`. En Windows, desactiva la suspensión mientras renderiza.

## Clave de ElevenLabs
Copia `env.ejemplo` como `.env` dentro de la carpeta de la skill y pega tu clave después del `=`. Nunca la pegues en el chat.
