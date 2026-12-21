#!/usr/bin/env python3
"""Voz gratis de la computadora (sin cuenta, sin llave, sin grabar). Lo corre Claude, no la persona.

  PY voz_compu.py <proyecto>        lee el guion.json del proyecto con la voz en español de la compu y deja
                                    voz.wav + palabras.json igual que voz_propia.py (no gasta nada)
  PY voz_compu.py --prueba          dice qué voz usaría en esta compu

Es la última opción: primero la voz con IA (voz_ia.py) o la voz grabada de la persona (voz_propia.py).
  · Mac: la voz del sistema en español (Paulina, Mónica… con el comando «say»).
  · Windows: la voz del sistema en español (Sabina, Helena… de Windows).
  · Linux / la nube: espeak-ng (se instala solo si falta y se puede). Suena más robótica.
"""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

AQUI = Path(__file__).resolve().parent
SKILL = AQUI.parent
WIN = os.name == "nt"
MAC = sys.platform == "darwin"


def _corre(cmd, **kw):
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)


def voz_mac():
    r = _corre(["say", "-v", "?"])
    voces = [ln.split()[0] for ln in (r.stdout or "").splitlines() if " es_" in ln or " es-" in ln]
    for pref in ("Paulina", "Mónica", "Monica", "Juan", "Jorge"):
        for v in voces:
            if v.lower().startswith(pref.lower()): return v
    return voces[0] if voces else None


def habla_mac(texto, salida):
    v = voz_mac()
    aiff = Path(tempfile.mkdtemp()) / "voz.aiff"
    cmd = ["say"] + (["-v", v] if v else []) + ["-r", "185", "-o", aiff, texto]
    r = _corre(cmd)
    if r.returncode or not aiff.exists(): raise RuntimeError("say falló: " + (r.stderr or "")[-300:])
    return aiff, f"voz de la Mac «{v or 'por defecto'}»"


PS = r'''
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$v = $s.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -like "es-*" } | Select-Object -First 1
if ($v) { $s.SelectVoice($v.VoiceInfo.Name); Write-Output ("VOZ=" + $v.VoiceInfo.Name) } else { Write-Output "VOZ=por defecto" }
$s.Rate = 0
$s.SetOutputToWaveFile($env:VOZ_SALIDA)
$s.Speak([IO.File]::ReadAllText($env:VOZ_TEXTO, [Text.Encoding]::UTF8))
$s.Dispose()
'''


def habla_win(texto, salida):
    d = Path(tempfile.mkdtemp()); t = d / "texto.txt"; t.write_text(texto, encoding="utf-8"); w = d / "voz.wav"
    env = dict(os.environ, VOZ_SALIDA=str(w), VOZ_TEXTO=str(t))
    r = _corre(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", PS], env=env)
    if r.returncode or not w.exists(): raise RuntimeError("la voz de Windows falló: " + (r.stderr or r.stdout or "")[-300:])
    nombre = next((ln[4:] for ln in (r.stdout or "").splitlines() if ln.startswith("VOZ=")), "por defecto")
    return w, f"voz de Windows «{nombre}»"


def _espeak():
    for n in ("espeak-ng", "espeak"):
        if shutil.which(n): return shutil.which(n)
    if shutil.which("apt-get"):                                    # la nube (Ubuntu): se instala solo si hay permiso
        pre = [] if hasattr(os, "geteuid") and os.geteuid() == 0 else (["sudo", "-n"] if shutil.which("sudo") else None)
        if pre is not None:
            env = dict(os.environ, DEBIAN_FRONTEND="noninteractive")
            if _corre(pre + ["apt-get", "install", "-y", "-q", "espeak-ng"], env=env).returncode:
                _corre(pre + ["apt-get", "update", "-q"], env=env)
                _corre(pre + ["apt-get", "install", "-y", "-q", "espeak-ng"], env=env)
    return shutil.which("espeak-ng") or shutil.which("espeak")


def habla_linux(texto, salida):
    e = _espeak()
    if not e: raise RuntimeError("no hay voz de computadora en esta máquina (no se pudo instalar espeak-ng)")
    w = Path(tempfile.mkdtemp()) / "voz.wav"
    voz = "es-419" if "419" in (_corre([e, "--voices=es"]).stdout or "") else "es"
    r = _corre([e, "-v", voz, "-s", "160", "-w", w, texto])
    if r.returncode or not w.exists(): raise RuntimeError("espeak falló: " + (r.stderr or "")[-300:])
    return w, f"voz de la computadora ({Path(e).name})"


def finales_suaves(audio):
    """La voz de la compu termina cada frase de golpe (el sonido cae a cero en milésimas) y la revisión de «palabras completas»
    lo marca como corte. Aquí cada final brusco se apaga poco a poco en sus últimos 90 ms, como cuando una persona termina de
    hablar. No alarga ninguna palabra (la revisión del guion sigue igual) y si algo falla la voz va tal cual."""
    try:
        import wave
        import numpy as np
        sys.path.insert(0, str(SKILL / "motor" / "nucleo"))
        from rutas import FF
        sr = 48000; ven = 48
        r = subprocess.run([FF, "-v", "error", "-i", str(audio), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True)
        x = np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768
        if r.returncode or len(x) < sr // 2: return audio
        n = len(x) // ven; E = 10 * np.log10((x[:n * ven].reshape(n, ven) ** 2).mean(1) + 1e-12); pk = E.max()
        g = np.zeros(n)                                            # ganancia en dB por milisegundo
        hechos = 0; i = 0; R = 90; P = 45
        while i < n - 120:
            if E[i] > pk - 40 and E[i] - E[i + 15] > 18:              # aquí empieza una caída brusca…
                d = i + int(np.argmax(E[i:i + 15] - E[i + 5:i + 20]))  # (el milisegundo donde se desploma)
                if E[d + 15:d + 115].max() >= E[d] - 15: i += 1; continue   # …solo si detrás viene una pausa (fin de frase, no una «t»)
                a0 = max(d - R, 0); g[a0:d] = np.minimum(g[a0:d], -np.linspace(0, P, d - a0))
                s = min(20, n - d); g[d:d + s] = np.minimum(g[d:d + s], -np.linspace(P, 0, s))
                hechos += 1; i = d + 1
                continue
            i += 1
        if hechos:
            gm = np.repeat(10 ** (g / 20), ven); gm = np.concatenate([gm, np.ones(len(x) - len(gm))])
            k = np.ones(ven) / ven; gm = np.convolve(gm, k, "same")    # sin escalones dentro de cada milisegundo
            x = (x * gm).astype(np.float32)
        if not hechos: return audio
        sal = Path(tempfile.mkdtemp()) / "voz-suave.wav"
        with wave.open(str(sal), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
        return sal
    except Exception as e:
        print(f"(finales tal cual: {e})", flush=True)
        return audio


def colas_donde_corta(proy):
    """Si aun así la revisión del video marca un final de frase como corte, ahí (y solo ahí) se le pone una cola cortita que se
    apaga sola y se repite la revisión del guion sobre esa voz (la que trae el kit). Si la revisión del guion empeora, se deja
    la voz como estaba."""
    try:
        import wave
        import numpy as np
        mot = SKILL / "motor"; sys.path.insert(0, str(mot))
        from nucleo import qa
        voz = proy / "voz.wav"; fv = proy / "voz-verificacion.json"
        pal = json.loads((proy / "palabras.json").read_text(encoding="utf-8")); pal = pal if isinstance(pal, list) else pal.get("palabras")
        r = qa.palabras_completas(str(voz), pal)
        if r["ok"]: return
        antes, ver = voz.read_bytes(), fv.read_bytes()
        with wave.open(str(voz), "rb") as w:
            ch, sw, sr, nf = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes(); raw = w.readframes(nf)
        if ch != 1 or sw not in (2, 3): return
        if sw == 3:
            b = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32)
            x = ((b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)) << 8 >> 8).astype(np.float64) / 8388608
        else:
            x = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
        n = int(.08 * sr); tt = np.arange(n) / sr
        ir = np.random.default_rng(7).standard_normal(n) * np.exp(-tt / .007); ir /= np.sqrt((ir ** 2).sum())
        m = 1 << int(np.ceil(np.log2(len(x) + n)))
        for mezcla in (.5, .8, 1.2):
            wet = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[:len(x)]; win = np.zeros(len(x)); e = int(.003 * sr)
            for mal in r["malas"]:
                a0 = max(int((mal["t"] - .005) * sr), 0); a1 = min(int((mal["t"] + .06) * sr), len(x)); win[a0:a1] = 1
            win = np.convolve(win, np.ones(e) / e, "same")
            x = np.clip(x + mezcla * wet * win, -1, 1)
            q = np.round(x * (8388607 if sw == 3 else 32767)).astype(np.int32)
            out = np.stack([q & 255, (q >> 8) & 255, (q >> 16) & 255], 1).astype(np.uint8).tobytes() if sw == 3 else q.astype(np.int16).tobytes()
            with wave.open(str(voz), "wb") as w:
                w.setnchannels(1); w.setsampwidth(sw); w.setframerate(sr); w.writeframes(out)
            r = qa.palabras_completas(str(voz), pal)
            if r["ok"]: break
        subprocess.run([sys.executable, str(mot / "nucleo" / "voz.py"), str(proy), "verificar"], capture_output=True, cwd=str(mot))
        if not json.loads(fv.read_text(encoding="utf-8")).get("ok"):
            voz.write_bytes(antes); fv.write_bytes(ver)
    except Exception as e:
        print(f"(colas tal cual: {e})", flush=True)


def habla(texto, salida=None):
    if MAC: return habla_mac(texto, salida)
    if WIN: return habla_win(texto, salida)
    return habla_linux(texto, salida)


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"): print(__doc__); return
    if a[0] == "--prueba":
        try:
            _, quien = habla("Hola, esta es la voz de tu computadora.")
            print(f"VOZ_COMPU_OK · {quien}")
        except Exception as e:
            print(f"SIN_VOZ_COMPU · {e}")
        return
    proy = Path(a[0]).expanduser().resolve()
    g = json.loads((proy / "guion.json").read_text(encoding="utf-8"))
    lineas = [ln.get("texto", "") for ln in g.get("lineas", [])]
    texto = ".\n".join(x.strip().rstrip(".") for x in lineas if x.strip()) + "."
    try:
        audio, quien = habla(texto)
    except Exception as e:
        sys.exit(f"SIN_VOZ_COMPU · {e}")
    print(f"Leyendo el guion con la {quien}…", flush=True)
    audio = finales_suaves(audio)
    r = subprocess.run([sys.executable, str(AQUI / "voz_propia.py"), str(proy), str(audio)])
    if r.returncode == 0: colas_donde_corta(proy)
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
