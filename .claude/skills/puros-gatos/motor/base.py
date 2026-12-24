"""Piezas de dibujo: formas, texto, globos, tarjetas y cámara."""
import math,random
from pathlib import Path
import cv2,numpy as np,skia
AQUI=Path(__file__).resolve().parent
tf=lambda n,w:skia.Typeface.MakeFromFile(str(next(S.glob(f'font/fontsource-{n}-*/package/files/{n}-latin-{w}-normal.woff'))))
hx=lambda h,a=255:skia.Color(int(h[1:3],16),int(h[3:5],16),int(h[5:7],16),a)
def suave(P,cerr=True):
    """Curva que pasa cerca de los puntos (Catmull-Rom)."""
    p=skia.Path(); n=len(P); g=lambda i:P[i%n] if cerr else P[max(0,min(n-1,i))]; p.moveTo(*P[0])
    for i in range(n if cerr else n-1):
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2); p.cubicTo(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6,c[0]-(d[0]-b[0])/6,c[1]-(d[1]-b[1])/6,*c)
    if cerr: p.close()
    return p
def poli(P): p=skia.Path(); p.addPoly([skia.Point(*q) for q in P],True); return p
def cir(x,y,r,ry=None): p=skia.Path(); p.addOval(skia.Rect.MakeLTRB(x-r,y-(ry or r),x+r,y+(ry or r))); return p
def rect(a,b,c,d,r=0): p=skia.Path(); p.addRoundRect(skia.Rect.MakeLTRB(a,b,c,d),r,r); return p
def miembro(P,R):
    """Brazo o pierna: grosor que cambia a lo largo."""
    L=[];Q=[]
    for i,(x,y) in enumerate(P):
        a=P[max(i-1,0)];b=P[min(i+1,len(P)-1)]; d=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; nx,ny=-(b[1]-a[1])/d,(b[0]-a[0])/d; L.append((x+nx*R[i],y+ny*R[i]));Q.append((x-nx*R[i],y-ny*R[i]))
    return suave(L+Q[::-1])
def linea(P): return suave(P,False)
def som(p,dx=-20,dy=-9):
    q=skia.Path(p); q.offset(dx,dy); return skia.Op(p,q,skia.PathOp.kDifference_PathOp)
def pt(col,st=None,al=255,**k):
    q=skia.Paint(AntiAlias=True,Color=hx(col,al) if isinstance(col,str) else col,**k)
    if st: q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(st); q.setStrokeCap(skia.Paint.kRound_Cap); q.setStrokeJoin(skia.Paint.kRound_Join)
    return q
def osc(h,k): return '#%02X%02X%02X'%tuple(int(max(0,min(255,int(h[i:i+2],16)*k))) for i in(1,3,5))
W,H=1080,1920
FR=lambda w:skia.Typeface.MakeFromFile(str(AQUI/f'fuentes/fredoka-latin-{w}-normal.woff'))
F6,F7=FR(600),FR(700)
O='#2B1A40'
cl=lambda x,a=0.,b=1.:max(a,min(b,x))
sm=lambda f,a,d:(lambda u:u*u*(3-2*u))(cl((f-a)/d))
lerp=lambda a,b,u:a+(b-a)*u
def rebote(f,a,d=10):
    u=cl((f-a)/d); return 0 if u<=0 else 1+2.2*(u-1)**3+1.2*(u-1)**2
def P(c,p,col,o=8,sh=.84,d=(-16,-8)):
    if o: c.drawPath(p,pt(O,o*2))
    c.drawPath(p,pt(col))
    if sh: c.drawPath(som(p,*d),pt(osc(col,sh)))
def L(c,pts,w,col=O): c.drawPath(linea(pts),pt(col,w))
class T:                                                               # traslada, gira y escala dentro de un bloque
    def __init__(s,c,x=0,y=0,a=0,sx=1,sy=None): s.c=c; s.v=(x,y,a,sx,sx if sy is None else sy)
    def __enter__(s): x,y,a,sx,sy=s.v; s.c.save(); s.c.translate(x,y); s.c.rotate(a); s.c.scale(sx,sy)
    def __exit__(s,*a): s.c.restore()
def texto(c,s,px,x,y,col=O,tf=F7,bor=None,w=0):
    f=skia.Font(tf,px); f.setSubpixel(True); x-=f.measureText(s)/2
    if bor: q=pt(bor,w); c.drawString(s,x,y,f,q)
    c.drawString(s,x,y,f,pt(col))
def globo(c,lin,x,y,tx,ty,k,px=66,col='#FFFFFF',tc=O,grito=0,f=0):
    if k<=0: return
    fo=skia.Font(F7,px); w=max(fo.measureText(s) for s in lin)/2+48; h=len(lin)*px*1.08/2+34; 
    with T(c,x+(random.Random(f).uniform(-5,5) if grito else 0),y,0,k):
        if grito: N_=22; q=poli([((w+(46 if i%2 else 8))*math.cos(i*math.pi/N_)*1.06,(h+(40 if i%2 else 6))*math.sin(i*math.pi/N_)*1.12) for i in range(2*N_)])
        else: q=rect(-w,-h,w,h,min(h,54))
        d=skia.Path(); ux=cl(tx-x,-w*.6,w*.6); sg=1 if ty>y else -1; d.addPath(poli([(ux-26,sg*(h-14)),(ux+26,sg*(h-14)),(ux+(tx-x-ux)*.8,sg*h+(ty-y-sg*h)*.8)])); q=skia.Op(q,d,skia.PathOp.kUnion_PathOp); c.drawPath(q,pt(O,16)); c.drawPath(q,pt(col))
        for i,s in enumerate(lin): texto(c,s,px,0,-h+34+px*.86+i*px*1.08,tc)
def tarjeta(c,s,f,a,col='#FFC83D'):
    c.drawRect(skia.Rect.MakeWH(W,H),pt(col)); 
    for i in range(20): g=i*math.pi/10+f*.004; c.drawPath(poli([(540,900),(540+2000*math.cos(g),900+2000*math.sin(g)),(540+2000*math.cos(g+.157),900+2000*math.sin(g+.157))]),pt(osc(col,.94)))
    with T(c,540,900,-4,rebote(f,a,9)):
        for i,l in enumerate(s): texto(c,l,130,0,-40+i*140,'#FFFFFF',F7,O,30)
def camara(c,x,y,z,f=0,tem=0):
    r=random.Random(f*7+1); c.translate(540+r.uniform(-tem,tem),960+r.uniform(-tem,tem)); c.scale(z,z); c.translate(-x,-y)
VOZ=[]
def d(a,b,q,n): VOZ.append((a,b,q,n))
