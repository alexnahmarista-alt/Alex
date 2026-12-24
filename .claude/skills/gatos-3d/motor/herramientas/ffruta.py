"""ffmpeg sin rutas fijas: variable FFMPEG, el del sistema o el de imageio-ffmpeg."""
import os, shutil


def ffmpeg():
    if os.environ.get("FFMPEG"): return os.environ["FFMPEG"]
    for n in ("ffmpeg", "ffmpeg.exe"):
        p = shutil.which(n)
        if p: return p
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()
