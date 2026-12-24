# -*- coding: utf-8 -*-
"""Motor del formato «Gatos 3D»: render 3D del gato y la sala en Blender (Eevee) + capas de texto (skia) + video (ffmpeg).

Uso (desde cualquier carpeta; las rutas internas son relativas a este archivo):
    python motor.py demo  [--salida demo-gatos-3d.mp4] [--escala 1] [--samples 16] [--solo-componer]
    python motor.py prueba 1.5 5.2 7.0 [--escala .5]     # cuadros de control (JPG) sin hacer el video completo

Blender: variable de entorno BLENDER, o `blender` en el PATH, o /Applications/Blender.app/Contents/MacOS/Blender.
ffmpeg:  variable de entorno FFMPEG, o `ffmpeg` en el PATH, o ~/.local/bin/ffmpeg, o el de imageio-ffmpeg.
"""
import os, sys, shutil, subprocess, argparse, time, glob
from pathlib import Path

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
FPS, T = 30, 8.0
N = int(FPS * T)



def _blender_instalado():
    """El Blender que dejó el instalador del kit (perfil.json de la skill): puede no estar en Aplicaciones ni en el PATH."""
    import json as _j
    for k in range(2, 6):
        f = Path(__file__).resolve().parents[k] / "perfil.json"
        if f.exists():
            try: return _j.loads(f.read_text(encoding="utf-8")).get("blender")
            except Exception: return None
    return None

def blender():
    for c in (os.environ.get('BLENDER'), _blender_instalado(), shutil.which('blender'), '/Applications/Blender.app/Contents/MacOS/Blender'):
        if c and os.path.exists(c):
            return c
    sys.exit('No encuentro Blender: instálalo (4.2+) o pon su ruta en la variable BLENDER.')


def ffmpeg():
    for c in (os.environ.get('FFMPEG'), shutil.which('ffmpeg'), os.path.expanduser('~/.local/bin/ffmpeg')):
        if c and os.path.exists(c):
            return c
    try:  # el que trae imageio-ffmpeg (está en requirements.txt)
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        pass
    sys.exit('No encuentro ffmpeg: instálalo o pon su ruta en la variable FFMPEG.')


def render_3d(carpeta, escala, samples, frames=None, paso=1):
    cmd = [blender(), '-b', '--factory-startup', '-P', os.path.join(AQUI, 'escena_demo.py'), '--',
           '--salida', carpeta, '--escala', str(escala), '--samples', str(samples), '--paso', str(paso)]
    if frames:
        cmd += ['--frames', frames]
    t0 = time.time()
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode != 0 or 'Traceback' in r.stdout:
        print(r.stdout[-3000:])
        sys.exit('Falló el render de Blender.')
    print('render 3D: %.0f s' % (time.time() - t0))


def leer(png):
    import cv2
    im = cv2.imread(png, cv2.IMREAD_COLOR)
    return cv2.cvtColor(im, cv2.COLOR_BGR2RGB)


def demo(a):
    import textos
    salida = os.path.abspath(a.salida)
    carpeta = os.path.join(os.path.dirname(salida), '_cuadros_gatos3d')
    t_ini = time.time()
    if not a.solo_componer:
        shutil.rmtree(carpeta, ignore_errors=True)
        render_3d(carpeta, a.escala, a.samples)
    cuadros = sorted(glob.glob(os.path.join(carpeta, 'f_*.png')))
    if len(cuadros) < N:
        sys.exit('Faltan cuadros del render (%d de %d).' % (len(cuadros), N))
    im0 = leer(cuadros[0])
    h, w = im0.shape[:2]
    cmd = [ffmpeg(), '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (w, h), '-r', str(FPS),
           '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
           '-movflags', '+faststart', salida]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i, png in enumerate(cuadros[:N]):
        rgba = textos.componer(leer(png), i / FPS, textos.GUION_DEMO)
        p.stdin.write(rgba.tobytes())
    p.stdin.close()
    p.wait()
    if not a.conservar:
        shutil.rmtree(carpeta, ignore_errors=True)
    print('listo: %s  (%.0f s en total)' % (salida, time.time() - t_ini))


def prueba(a):
    import cv2, numpy as np, textos
    carpeta = os.path.join(os.path.abspath('.'), '_prueba_gatos3d')
    shutil.rmtree(carpeta, ignore_errors=True)
    out = []
    for s in a.tiempos:
        f = min(N - 1, int(round(float(s) * FPS)))
        render_3d(carpeta, a.escala, a.samples, frames='%d-%d' % (f, f))
        rgba = textos.componer(leer(os.path.join(carpeta, 'f_%04d.png' % f)), f / FPS, textos.GUION_DEMO)
        out.append(cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGR))
    cv2.imwrite('prueba-gatos3d.jpg', np.hstack(out), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print('listo: prueba-gatos3d.jpg')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    d = sub.add_parser('demo')
    d.add_argument('--salida', default='demo-gatos-3d.mp4')
    d.add_argument('--escala', type=float, default=1.0)
    d.add_argument('--samples', type=int, default=16)
    d.add_argument('--solo-componer', action='store_true', help='reusar los cuadros 3D ya renderizados')
    d.add_argument('--conservar', action='store_true', help='no borrar los cuadros 3D al terminar')
    pr = sub.add_parser('prueba')
    pr.add_argument('tiempos', nargs='+')
    pr.add_argument('--escala', type=float, default=0.5)
    pr.add_argument('--samples', type=int, default=8)
    a = ap.parse_args()
    {'demo': demo, 'prueba': prueba}[a.cmd](a)


if __name__ == '__main__':
    main()
