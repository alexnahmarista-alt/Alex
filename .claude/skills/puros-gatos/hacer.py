#!/usr/bin/env python3
"""Puros Gatos.
  hacer.py capN prueba 40 120 300 …   hoja con esos cuadros (rápido, para revisar)
  hacer.py capN video SALIDA.mp4      dibuja todo, pone el sonido y mide el resultado
CAPITULO se busca en capitulos/ o en la carpeta actual."""
import json,os,re,shutil,subprocess as sp,sys,tempfile
from pathlib import Path
AQUI=Path(__file__).resolve().parent; sys.path[:0]=[str(AQUI/'motor'),str(AQUI/'capitulos'),os.getcwd()]
W,H=1080,1920
def cuadro_a(m,f):
    import numpy as np,skia
    a=np.zeros((H,W,4),np.uint8); a[...,3]=255; m.cuadro(skia.Surface(a,colorType=skia.kRGBA_8888_ColorType).getCanvas(),f); return a
def carga(n): import importlib; return importlib.import_module(n)
def prueba(n,fs,sale='prueba.jpg'):
    import cv2,numpy as np
    m=carga(n); I=[cv2.putText(cv2.resize(cv2.cvtColor(cuadro_a(m,int(x)),cv2.COLOR_RGBA2BGR),(290,516),interpolation=cv2.INTER_AREA),str(x),(5,18),0,.5,(0,0,255),2) for x in fs]
    while len(I)%8: I.append(I[0]*0)
    cv2.imwrite(sale,np.vstack([np.hstack(I[i:i+8]) for i in range(0,len(I),8)])); print(Path(sale).resolve())
def trozo(n,i,k,sale):
    m=carga(n); p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r','30','-i','-','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p',sale],stdin=sp.PIPE)
    for f in range(m.NF*i//k,m.NF*(i+1)//k): p.stdin.write(cuadro_a(m,f).tobytes())
    p.stdin.close(); assert p.wait()==0
def lufs(x):
    r=sp.run(['ffmpeg','-hide_banner','-i',str(x),'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; r=r[r.rindex('Summary'):]
    return float(re.search(r'I:\s+(-?[\d.]+)',r)[1]),float(re.search(r'Peak:\s+(-?[\d.]+)',r)[1])
def video(n,sale):
    m=carga(n); k=max(1,min(4,os.cpu_count() or 1)); t=Path(tempfile.mkdtemp()); env=dict(os.environ,CAPITULO=n,PYTHONPATH=os.pathsep.join(sys.path[:3]))
    ps=[sp.Popen([sys.executable,__file__,n,'_trozo',str(i),str(k),str(t/f'{i}.mp4')]) for i in range(k)]
    sp.run([sys.executable,'-c',f"import runpy,importlib; importlib.import_module('{n}_sonido'); import sonidos; sonidos.mezclar({str(t/'s.wav')!r})"],check=True,env=env)
    assert all(p.wait()==0 for p in ps),'falló un trozo'
    (t/'l.txt').write_text(''.join(f"file '{t/f'{i}.mp4'}'\n" for i in range(k))); g=-14-lufs(t/'s.wav')[0]; Path(sale).parent.mkdir(parents=True,exist_ok=True)
    sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(t/'l.txt'),'-i',str(t/'s.wav'),'-map','0:v','-map','1:a','-c:v','copy','-af',f'volume={g}dB,aresample=192000,alimiter=limit=0.8:level=false:attack=2:release=60,aresample=48000','-ac','2','-c:a','aac','-b:a','224k','-t',str(m.NF/30),'-movflags','+faststart',sale],check=True)
    d=json.loads(sp.run(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets,width,height:format=duration','-of','json',sale],capture_output=True,text=True).stdout); v=d['streams'][0]; I,P=lufs(sale); shutil.rmtree(t)
    ok=int(v['nb_read_packets'])==m.NF and (v['width'],v['height'])==(W,H) and abs(I+14)<.6 and P<=-1
    print(f"{'BIEN' if ok else 'REVISAR'} · {d['format']['duration']} s · {v['nb_read_packets']} cuadros · {I} LUFS · pico {P} dB"); sys.exit(0 if ok else 1)
if __name__=='__main__':
    n,q,*r=sys.argv[1:]
    if q=='prueba': prueba(n,r)
    elif q=='_trozo': trozo(n,int(r[0]),int(r[1]),r[2])
    elif q=='video': video(n,r[0])
