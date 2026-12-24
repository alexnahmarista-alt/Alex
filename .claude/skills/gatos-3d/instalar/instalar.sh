#!/usr/bin/env bash
# Instalador de la skill · Mac, Linux (la nube de Claude) y Windows (la terminal Git Bash que usa Claude Code).
#
# Qué hace, sin contraseñas ni permisos de administrador y solo dentro de tu usuario:
#   1. Baja «uv» (el instalador de Python de Astral, código abierto) de su página oficial en GitHub, versión fija,
#      y comprueba su huella SHA-256 antes de usarlo. Si la huella no coincide, se detiene sin correr nada.
#   2. Con uv corre instalar.py (en esta misma carpeta, texto legible): Python, librerías, Blender si el formato lo usa
#      y el modelo de transcripción, todo de sus páginas oficiales.
# No cambia ajustes del sistema, no desactiva protecciones, no se queda corriendo y no instala nada al arrancar la compu.
# Detalle completo y cómo desinstalarlo: SEGURIDAD.md en la carpeta del kit.
# Se puede correr las veces que haga falta: sigue donde se quedó.
set -euo pipefail
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
UV_VER="0.11.32"
WIN=0; case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) WIN=1 ;; esac

# Huellas SHA-256 oficiales de uv 0.11.32 (publicadas junto a cada archivo en github.com/astral-sh/uv/releases)
huella_oficial() {
  case "$1" in
    uv-aarch64-apple-darwin.tar.gz)     echo ed336d0ba49db8ef89b2b41fffa372ce63bd032f22a56f001c265891aec32829 ;;
    uv-x86_64-apple-darwin.tar.gz)      echo 77f5ca26c0de20e992a3677a174fe1121ee25c36f9b1434a863f75bf077a05eb ;;
    uv-x86_64-unknown-linux-gnu.tar.gz) echo aab924fd522efd06f1c5f3b93a243864fc453132c94b2dc49f1371b528a4b967 ;;
    uv-aarch64-unknown-linux-gnu.tar.gz) echo 4d4fa08d95b06642e5800df6a22bd71455f23f988269e18da2847971d8c0bf31 ;;
    uv-x86_64-pc-windows-msvc.zip)      echo acfde570451cfdb8689fa159a138ee805ba4e241c466432750302c86254b0984 ;;
    uv-aarch64-pc-windows-msvc.zip)     echo a7427ea0440bb826b6716d1837ff3d173b8e7d496cb09ee8f456b4e023a2fdcd ;;
    *) echo "" ;;
  esac
}
huella() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | cut -d' ' -f1; else shasum -a 256 "$1" | cut -d' ' -f1; fi; }

ARM=0
if [ "$WIN" = 1 ]; then
  case "${PROCESSOR_ARCHITEW6432:-${PROCESSOR_ARCHITECTURE:-}}" in ARM64|arm64) ARM=1 ;; esac
else
  case "$(uname -m)" in arm64|aarch64) ARM=1 ;; esac
fi
if [ "$ARM" = 1 ]; then A=aarch64; else A=x86_64; fi
if [ "$WIN" = 1 ]; then ARCH="uv-$A-pc-windows-msvc.zip"; EXE=uv.exe
elif [ "$(uname -s)" = Darwin ]; then ARCH="uv-$A-apple-darwin.tar.gz"; EXE=uv
else ARCH="uv-$A-unknown-linux-gnu.tar.gz"; EXE=uv; fi

HERR="$HOME/.club-videos/bin"; mkdir -p "$HERR"
UV="$HERR/$EXE"
if ! [ -x "$UV" ]; then
  echo "Bajando uv $UV_VER de github.com/astral-sh/uv (instala Python sin contraseña)…"
  T="$(mktemp -d)"
  curl -fsSL --retry 3 -o "$T/$ARCH" "https://github.com/astral-sh/uv/releases/download/$UV_VER/$ARCH"
  ESPERADA="$(huella_oficial "$ARCH")"
  if [ -z "$ESPERADA" ] || [ "$(huella "$T/$ARCH")" != "$ESPERADA" ]; then
    rm -rf "$T"; echo "ALTO: la huella SHA-256 de $ARCH no coincide con la oficial. No se instaló nada." >&2; exit 1
  fi
  case "$ARCH" in
    *.tar.gz) tar -xzf "$T/$ARCH" -C "$T" ;;
    *.zip)
      if command -v unzip >/dev/null 2>&1; then unzip -q -o "$T/$ARCH" -d "$T"
      else "$(cygpath -u "${SYSTEMROOT:-C:\\Windows}")/System32/tar.exe" -xf "$(cygpath -w "$T/$ARCH")" -C "$(cygpath -w "$T")"; fi ;;
  esac
  cp "$(find "$T" -name "$EXE" -type f | head -1)" "$UV"; chmod +x "$UV"; rm -rf "$T"
fi

PYV="$(sed -n 's/.*"python" *: *"\([0-9.]*\)".*/\1/p' "$AQUI/kit.json" | head -1)"; PYV="${PYV:-3.12}"
# PC con procesador ARM (Snapdragon): Python x64, porque OpenCV no tiene versión ARM64 para Windows.
if [ "$WIN" = 1 ] && [ "$ARM" = 1 ]; then PYV="cpython-$PYV-windows-x86_64-none"; fi
PY_SCRIPT="$AQUI/instalar.py"
if [ "$WIN" = 1 ]; then UV_RUTA="$(cygpath -w "$UV")"; PY_SCRIPT="$(cygpath -w "$PY_SCRIPT")"; else UV_RUTA="$UV"; fi
export UV_EXE="$UV_RUTA" PY_REQ="$PYV" UV_PYTHON_PREFERENCE=only-managed PYTHONUTF8=1
exec "$UV" run --quiet --no-project --python "$PYV" "$PY_SCRIPT" "$@"
