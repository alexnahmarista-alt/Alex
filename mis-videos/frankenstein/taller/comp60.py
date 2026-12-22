import sys,cv2,skia,numpy as np,subprocess,re
from pathlib import Path
S=Path('/tmp/claude-0/s/686452549472/scratchpad'); M=str(Path.home()/'.claude/skills/diorama-animal/motor'); sys.path.insert(0,M)
from nucleo.rutas import FF
from nucleo import render as R
W,H=1080,1920; cv2.setNumThreads(1)
tf=lambda n,w:skia.Typeface.MakeFromFile(str(next(S.glob(f'font/fontsource-{n}-*/package/files/{n}-latin-{w}-normal.woff'))))
EB,CZ=tf('eb-garamond',600),tf('cinzel',600)
EDL=[(1000,1120),(0,150),(1120,1228),(150,450),(1228,1330),(450,516),(1330,1444),(516,570),(1444,1558),(570,630),(1558,1678),(630,702),(1678,1792),(1792,1900),(702,900)]
MAPA=[f for a,b in EDL for f in range(a,b)]; assert len(MAPA)==1800
SUB=[]
for b in Path('/home/user/Alex/mis-videos/frankenstein/subtitulos-1min.srt').read_text().strip().split('\n\n'):
    l=b.split('\n'); a,c=[int(x[6:8])+int(x[9:12])/1000 for x in l[1].split(' --> ')]; SUB.append((round(a*30),round(c*30),l[2:]))
yy,xx=np.mgrid[0:H,0:W]; VIN=(1-.42*np.clip((((xx-540)/760)**2+((yy-960)/1180)**2)-.25,0,1))[...,None].astype(np.float32)
def lee(f):
    p=S/'fin'/f'f{f:05d}.png'; return cv2.resize(cv2.imread(str(p)),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)[...,::-1]/255
def base(f):
    if 888<=f<1000: return np.zeros((H,W,3),np.float32)
    a=lee(f)
    for c0,c1 in ((1444,569),(570,1557),(1792,1791),(702,1899)):               # fundidos suaves
        if c0<=f<c0+8: k=(f-c0+1)/9; a=a*k+lee(c1)*(1-k)
    a=np.clip(a,0,1)**.82*1.08                                   # más luz en sombras
    lum=a.mean(2,keepdims=True); a=lum+(a-lum)*.94
    s=cv2.resize(np.clip(a-.72,0,1),(135,240),interpolation=cv2.INTER_AREA); s=cv2.GaussianBlur(s,(0,0),7)+.6*cv2.GaussianBlur(s,(0,0),2.2); a=a+.85*cv2.resize(s,(W,H))   # resplandor
    if 450<=f<516:                                              # 4A: la puerta se cierra
        q=np.clip((f-456)/40,0,1); q=q*q*(3-2*q); an=640*(1-q); m=np.clip((an-np.abs(np.arange(W)-555))/(18+an*.08),0,1); a*=(.018+.982*m)[None,:,None]
    if f in(778,779,780,781): a=a*(1-[.35,.8,.7,.3][f-778])+np.array([.86,.93,1.])*[.35,.8,.7,.3][f-778]
    if f<1008 and f>=1000: a*=(f-1000)/8
    if 1228<=f<1236: a*=(f-1227)/9
    if 1322<=f<1330: a*=(1330-f)/9
    a*=VIN; g=np.random.default_rng(f).normal(0,.016,(H//2,W//2)).astype(np.float32); return np.clip(a+cv2.resize(g,(W,H))[...,None],0,1)
def linea(c,s,y,tfc,px,al,esp=0,som=True):
    f=skia.Font(tfc,px); f.setSubpixel(True); an=[f.measureText(ch) for ch in s] if esp else None; w=sum(an)+esp*(len(s)-1) if esp else f.measureText(s); x=540-w/2
    assert w<930,(s,w)
    for paso in ((1,0) if som else (0,)):
        p=skia.Paint(AntiAlias=True,Color=skia.Color(0,0,0,int(235*al)) if paso else skia.Color(243,238,226,int(255*al)))
        if paso: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,9))
        for _ in range(2 if paso else 1):
            if esp:
                xx_=x
                for ch,q in zip(s,an): c.drawString(ch,xx_,y+(3 if paso else 0),f,p); xx_+=q+esp
            else: c.drawString(s,x,y+(3 if paso else 0),f,p)
def cuadro(n):
    f=MAPA[n]
    a=np.dstack([(base(f)*255+.5).astype(np.uint8),np.full((H,W),255,np.uint8)]).copy(); c=skia.Surface(a,colorType=skia.kRGBA_8888_ColorType).getCanvas()
    cl=lambda x:max(0.,min(1.,x))
    for a0,a1,L in SUB:
        if a0<=n<=a1:
            al=cl((n-a0+1)/4)*cl((a1-n+1)/4)
            for j,s in enumerate(L): linea(c,s,1340+(j-(len(L)-1)/2)*76,EB,64,al)
    if 816<=f<1000: q=cl((f-816)/14); linea(c,'FRANKENSTEIN',470,CZ,88,q,esp=6+5*q)
    if 843<=f<1000: q=cl((f-843)/9); linea(c,'El verdadero monstruo…',580,EB,62,q); q=cl((f-852)/9); linea(c,'¿quién lo creó?',660,EB,62,q)
    return a
if __name__=='__main__':
    if sys.argv[1]=='t':
        i,n=int(sys.argv[2]),int(sys.argv[3]); p=R.abrir_ffmpeg(S/f'gz{i}.mp4')
        for f in range(1800*i//n,1800*(i+1)//n): p.stdin.write(cuadro(f).tobytes())
        p.stdin.close(); assert p.wait()==0
    else:
        I=[cv2.resize(cuadro(int(x))[...,[2,1,0]],(400,711),interpolation=cv2.INTER_AREA) for x in sys.argv[2:]]; cv2.imwrite(str(S/'cp.jpg'),np.hstack(I))
