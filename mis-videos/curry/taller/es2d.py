import skia,numpy as np,cv2,math,sys,json,random
from pathlib import Path
S=Path('/tmp/claude-0/s/686452549472/scratchpad'); OUT=S/'est'; W,H=1080,1920
tf=lambda n,w:skia.Typeface.MakeFromFile(str(next(S.glob(f'font/fontsource-{n}-*/package/files/{n}-latin-{w}-normal.woff')))); AN=tf('anton',400)
hx=lambda h,a=255:skia.Color(int(h[1:3],16),int(h[3:5],16),int(h[5:7],16),a)
PAL=dict(piel='#C68E66',pelo='#241915',barba='#2E1F19',jer='#1F4FB0',oro='#F4B836',blanco='#F6F1E6',bola='#E2722E',tinta='#17131A',ojo='#FFFFFF',iris='#5A4A24',labio='#9A5546',negro='#15121A')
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
def txt(s,px,x,y,al=.5):
    f=skia.Font(AN,px); w=f.measureText(s); p=skia.Path(); g=f.textToGlyphs(s); xs=f.getXPos(g,x-w*al)
    for q,xx in zip(g,xs):
        r=f.getPath(q)
        if r: r.offset(xx,y); p.addPath(r)
    return p
def figura():
    """Piezas de atrás hacia adelante: (nombre, color, forma, tipo)."""
    F=[]; a=lambda n,c,p,t='f':F.append((n,c,p,t))
    a('pierna_i','piel',miembro([(612,1240),(655,1372),(640,1410),(585,1545)],[52,42,40,25])); a('calc_i','blanco',miembro([(616,1468),(585,1552),(578,1580)],[34,28,28]))
    a('tenis_i','blanco',suave([(552,1562),(606,1566),(628,1604),(680,1640),(690,1668),(620,1672),(556,1640),(540,1600)])); a('suela_i','oro',suave([(538,1622),(600,1664),(692,1664),(690,1684),(612,1690),(536,1646)]))
    a('pierna_d','piel',miembro([(462,1240),(438,1378),(420,1416),(362,1530)],[56,44,42,26])); a('calc_d','blanco',miembro([(394,1462),(362,1540),(352,1566)],[35,29,29]))
    a('tenis_d','blanco',suave([(326,1546),(382,1556),(396,1596),(440,1640),(446,1668),(384,1668),(322,1624),(312,1584)])); a('suela_d','oro',suave([(310,1606),(366,1656),(448,1662),(444,1682),(372,1680),(306,1628)]))
    a('brazo_i','piel',miembro([(640,850),(724,800),(764,752),(742,672),(690,540),(676,500)],[44,40,38,34,24,22])); a('mano_i','piel',suave([(655,512),(650,470),(640,420),(652,400),(664,440),(668,398),(682,390),(686,436),(698,404),(711,408),(708,452),(724,440),(731,452),(710,494),(700,522)]))
    a('cuello','piel',miembro([(520,720),(524,800),(528,850)],[46,47,60]))
    a('playera','jer',suave([(436,806),(470,800),(498,842),(540,858),(574,836),(596,798),(634,806),(652,860),(640,930),(646,1020),(636,1120),(540,1138),(440,1124),(428,1020),(428,930),(408,866)])); a('viv_c','oro',linea([(470,802),(494,842),(538,862),(578,838),(598,800)]),'l'); a('viv_a','oro',linea([(408,866),(430,930),(429,1000)]),'l'); a('viv_b','oro',linea([(652,858),(641,925),(645,1000)]),'l')
    a('num','oro',txt('30',150,540,1040))
    a('short','jer',suave([(440,1108),(540,1122),(636,1106),(668,1210),(704,1322),(640,1352),(566,1346),(548,1240),(520,1350),(440,1372),(376,1348),(402,1220)])); a('viv_s1','oro',linea([(380,1334),(444,1354),(520,1332)]),'l'); a('viv_s2','oro',linea([(568,1330),(640,1336),(698,1308)]),'l'); a('cint','oro',linea([(442,1118),(540,1134),(634,1116)]),'l')
    a('oreja','piel',cir(436,640,17,28))
    a('cara','piel',suave([(446,560),(520,528),(594,552),(616,620),(610,690),(582,748),(536,770),(486,752),(450,700),(438,630)]))
    a('barba','barba',suave([(446,650),(462,690),(490,694),(520,684),(548,676),(580,684),(598,690),(613,650),(612,706),(586,760),(538,786),(484,768),(450,712)])); a('labio','labio',suave([(512,716),(546,706),(580,714),(562,730),(532,732)])); a('boca','blanco',suave([(520,717),(546,713),(572,716),(548,722)]))
    a('pelo','pelo',suave([(436,628),(428,570),(450,514),(510,484),(572,492),(612,530),(618,582),(604,592),(584,564),(520,560),(474,572),(458,600),(454,650)]))
    a('ojo1','ojo',suave([(490,634),(508,622),(530,632),(510,641)])); a('ojo2','ojo',suave([(562,630),(582,620),(600,630),(582,638)])); a('ir1','iris',cir(512,631,8)); a('ir2','iris',cir(584,629,8))
    a('ceja1','pelo',miembro([(480,612),(506,598),(534,608)],[4,7,5])); a('ceja2','pelo',miembro([(558,606),(584,596),(606,606)],[5,7,4])); a('nariz','tinta',linea([(550,634),(560,668),(548,676),(536,672)]),'d')
    a('bola','bola',cir(420,352,92)); 
    for i,q in enumerate(([(330,336),(420,362),(511,340)],[(404,262),(428,350),(416,444)],[(352,292),(396,352),(362,424)],[(484,288),(452,352),(492,408)])): a(f'cost{i}','tinta',linea(q),'d')
    a('brazo_d','piel',miembro([(424,856),(340,826),(296,770),(330,690),(388,540),(404,500)],[46,42,40,36,25,23])); a('mano_d','piel',suave([(382,512),(374,470),(352,432),(356,416),(372,426),(386,452),(388,404),(394,376),(408,378),(410,440),(422,396),(434,378),(446,388),(436,446),(454,428),(466,434),(452,476),(432,514)]))
    return F
FIG=figura()
def som(p,dx=-20,dy=-9):
    q=skia.Path(p); q.offset(dx,dy); return skia.Op(p,q,skia.PathOp.kDifference_PathOp)
def pt(col,st=None,al=255,**k):
    q=skia.Paint(AntiAlias=True,Color=hx(col,al) if isinstance(col,str) else col,**k)
    if st: q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(st); q.setStrokeCap(skia.Paint.kRound_Cap); q.setStrokeJoin(skia.Paint.kRound_Join)
    return q
def lienzo(c='#000000',w=W,h=H): s=skia.Surface(w,h); s.getCanvas().clear(hx(c)); return s,s.getCanvas()
def arr(s): return s.toarray(colorType=skia.kBGRA_8888_ColorType)[...,:3].copy()
def guarda(n,a): cv2.imwrite(str(OUT/f'{n}.png'),a)
def osc(h,k): return '#%02X%02X%02X'%tuple(int(max(0,min(255,int(h[i:i+2],16)*k))) for i in(1,3,5))
def aro(c,x,y,s=1,col='#E8552B',tab='#F6F1E6',red='#FFFFFF',st=None):
    c.save(); c.translate(x,y); c.scale(s,s); t=rect(-20,-250,250,-40,8)
    c.drawPath(t,pt(tab)); c.drawPath(t,pt(st or osc(tab,.55),8)); c.drawPath(rect(60,-160,170,-70),pt(col,8))
    for i in range(7): u=-125+i*30; c.drawPath(linea([(u,0),(u*.62-10,60),(u*.5-20,120)]),pt(red,5)); (i<6) and c.drawPath(linea([(u+30,0),((u)*.62-10,60),((u+30)*.5-20,120)]),pt(red,5))
    c.drawPath(rect(-140,-9,70,9,9),pt(col)); c.restore()
def dibuja(c,out=7,pal=PAL,som_=True,cab=1.0):
    for n,k,p,t in FIG:
        esc=cab!=1 and n.startswith(('cara','barba','labio','boca','pelo','ojo','ir','ceja','nariz','oreja'))
        c.save()
        if esc: c.translate(528,770); c.scale(cab,cab); c.translate(-528,-770)
        if t=='l': c.drawPath(p,pt(pal['tinta'],out*2+9)) if out else 0; c.drawPath(p,pt(pal[k],10))
        elif t=='d': c.drawPath(p,pt(pal[k],6))
        else:
            fi=n.startswith(('ojo','labio')); no=n.startswith(('ir','ceja','boca','barba'))
            if out and not no: c.drawPath(p,pt(pal['tinta'],5 if fi else out*2))
            c.drawPath(p,pt(pal[k]))
            if som_ and not n.startswith(('ojo','ir','ceja','labio','boca','num','suela')): c.drawPath(som(p),pt(osc(pal[k],.76)))
        c.restore()
def ruido(sg,s,w=W,h=H): return cv2.resize(cv2.GaussianBlur(np.random.default_rng(s).normal(0,1,(int(h/sg)+1,int(w/sg)+1)).astype(np.float32),(0,0),1),(w,h),interpolation=cv2.INTER_CUBIC)*2
random.seed(4)
# ------------------------------------------------ estilos
def caricatura():
    s,c=lienzo('#63C5EA'); 
    for i in range(24): a=i*math.pi/12; c.drawPath(poli([(420,352),(420+2400*math.cos(a),352+2400*math.sin(a)),(420+2400*math.cos(a+.13),352+2400*math.sin(a+.13))]),pt('#7FD3F2'))
    c.drawPath(suave([(-200,1560),(540,1470),(1280,1560),(1280,2100),(-200,2100)]),pt('#F0A24E')); c.drawPath(linea([(-60,1760),(540,1690),(1140,1760)]),pt('#FFF4DC',16)); c.drawPath(cir(520,1790,230,34),pt('#C97B2F')); aro(c,850,560,1.05,st='#17131A'); dibuja(c,8,cab=1.28); guarda('caricatura',arr(s))
def recortes():
    s,c=lienzo('#F3E3C3'); sh=skia.ImageFilters.DropShadow(9,14,9,9,hx('#3A2414',120))
    pe=lambda p,col,r=0:(c.save(),c.drawPath(p,pt(col,ImageFilter=sh)),c.restore())
    for r,col in((760,'#F7C873'),(590,'#F2A65A'),(420,'#FBEBC0')): pe(suave([(480+r*(1+.02*math.sin(i*2.7))*math.cos(i*math.pi/9),620+r*(1+.02*math.cos(i*3.1))*math.sin(i*math.pi/9)) for i in range(18)]),col)
    pe(suave([(-80,1580),(260,1530),(620,1570),(1180,1520),(1180,2020),(-80,2020)]),'#2A6F77'); pe(suave([(-80,1740),(400,1700),(1180,1750),(1180,2020),(-80,2020)]),'#1D5560')
    pe(rect(800,330,1040,520,6),'#FBF5E6'); pe(rect(870,410,970,490),'#E8552B'); pe(rect(872,424,968,482),'#FBF5E6'); pe(rect(740,540,930,560,8),'#C93F22')
    for n,k,p,t in FIG:
        if n in('ir1','ir2'): c.drawPath(p,pt('#241915')); continue
        if t=='l': q=skia.Path(); pt('#000000',14).getFillPath(p,q); pe(q,PAL[k])
        elif t=='d': c.drawPath(p,pt('#5B2A17',6))
        else: pe(p,PAL[k])
    a=arr(s).astype(np.float32); g=ruido(1.3,1)*4+ruido(5,2)*3; lx=ruido(1.3,3); a+=(g+np.roll(lx,1,1)*2-lx*2)[...,None]; guarda('recortes',np.clip(a,0,255).astype(np.uint8))
def sombras():
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d=np.hypot(xx-470,(yy-760)*.8)/1050; d=np.clip(d,0,1)[...,None]; A,B,C_=[np.array(v,np.float32) for v in((120,205,255),(40,110,235),(28,14,40))]; a=np.where(d<.45,A+(B-A)*d/.45,B+(C_-B)*np.clip((d-.45)/.5,0,1)); im=np.dstack([a,np.full((H,W),255)]).clip(0,255).astype(np.uint8).copy(); c=skia.Surface(im,colorType=skia.kBGRA_8888_ColorType).getCanvas(); N='#0C0810'
    for i in range(7): a0=-1.9+i*.28; c.drawPath(poli([(470,-120),(470+2400*math.cos(a0+1.9+.35),-120+2400*math.sin(a0+1.9+.35)),(470+2400*math.cos(a0+1.9+.45),-120+2400*math.sin(a0+1.9+.45))]),pt('#FFE6B0',al=26))
    aro(c,870,590,1.0,N,'#00000000'[:7],N,N) if False else None
    c.drawPath(rect(850,340,1060,540,4),pt(N,12)); c.drawPath(rect(910,430,1000,500),pt(N,8)); c.drawPath(rect(724,560,900,574,7),pt(N)); c.drawPath(rect(1020,540,1050,1700),pt(N)); c.drawPath(rect(890,545,1040,562),pt(N))
    for i in range(6): u=732+i*30; c.drawPath(linea([(u,574),(812+(u-812)*.6,640),(812+(u-812)*.5,690)]),pt(N,4)); (i<5) and c.drawPath(linea([(u+30,574),(812+(u-812)*.6,640)]),pt(N,4))
    for i in range(15): x=-20+i*80+random.uniform(-14,14); y=1690+random.uniform(-26,26); c.drawPath(cir(x,y,34,40),pt(N)); c.drawPath(suave([(x-66,1960),(x-58,y+62),(x,y+36),(x+58,y+62),(x+66,1960)]),pt(N)); (i%3==1) and (c.drawPath(miembro([(x-48,y+80),(x-66,y-30),(x-52,y-110)],[17,14,10]),pt(N)),c.drawPath(miembro([(x+48,y+80),(x+66,y-30),(x+56,y-120)],[17,14,10]),pt(N)))
    todo=skia.Path()
    for n,k,p,t in FIG:
        if t=='f': todo=skia.Op(todo,p,skia.PathOp.kUnion_PathOp)
    c.drawPath(todo,pt(N)); c.save(); c.clipPath(todo,doAntiAlias=True); q=skia.Path(todo); q.offset(9,7); c.drawPath(skia.Op(todo,q,skia.PathOp.kDifference_PathOp),pt('#FFC86A')); c.restore()
    for n,k,p,t in FIG:
        if n.startswith('cost'): c.drawPath(p,pt('#E8843A',5))
    c.drawPath(FIG[[f[0] for f in FIG].index('num')][2],pt('#E8843A',5)); guarda('sombras',im[...,:3])
def comic():
    s,c=lienzo('#FFFFFF'); im=s
    def panel(P,fondo,punt,fn):
        q=poli(P); c.save(); c.clipPath(q,doAntiAlias=True); c.drawPath(q,pt(fondo))
        for y in range(0,H,26):
            for x in range(0,W,26): c.drawCircle(x+13*((y//26)%2),y,3+7*y/H,pt(punt))
        fn(); c.restore(); c.drawPath(q,pt('#17131A',12))
    def p1():
        for i in range(46): a=i*math.pi/23+.03*(i%3); c.drawPath(poli([(470+430*math.cos(a),560+430*math.sin(a)),(470+2000*math.cos(a),560+2000*math.sin(a)),(470+2000*math.cos(a+.05),560+2000*math.sin(a+.05))]),pt('#17131A'))
        c.save(); c.translate(70,-30); c.scale(.93,.93); dibuja(c,8); c.restore()
    panel([(36,36),(1044,36),(1044,1180),(36,1290)],'#FFD23F','#F7A823',p1)
    def p2(): c.save(); c.translate(-1010,-690); c.scale(2.35,2.35); c.translate(0,280-15); dibuja(c,4.5); c.restore()
    panel([(36,1330),(500,1280),(460,1884),(36,1884)],'#F0562F','#C93A1E',p2)
    def p3(): c.save(); aro(c,800,1560,1.35,st='#17131A'); c.restore(); c.drawPath(cir(752,1640,70),pt('#17131A',16)); c.drawPath(cir(752,1640,70),pt('#E2722E')); c.drawPath(linea([(686,1630),(752,1650),(820,1632)]),pt('#17131A',6)); c.drawPath(linea([(742,1572),(758,1640),(748,1710)]),pt('#17131A',6))
    panel([(540,1276),(1044,1222),(1044,1884),(500,1884)],'#38A9E0','#2388BE',p3)
    c.save(); c.translate(780,1790); c.rotate(-7); t=txt('¡ZAS!',190,0,60); c.drawPath(t,pt('#17131A',34)); c.drawPath(t,pt('#FFFFFF',14)); c.drawPath(t,pt('#FFD23F')); c.restore(); c.drawPath(rect(60,60,620,150),pt('#FFFFFF')); c.drawPath(rect(60,60,620,150),pt('#17131A',7)); c.drawPath(txt('Desde lejísimos…',60,340,128),pt('#17131A')); guarda('comic',arr(s))
def trazo_ruidoso(P,rep,amp,w,col,c,al):
    for _ in range(rep):
        m=skia.PathMeasure(P,False)
        while True:
            L=m.getLength(); n=max(4,int(L/34)); q=[]
            for i in range(n+1):
                pq=m.getPosTan(L*i/n); pos=pq[0] if isinstance(pq,tuple) else pq; q.append((pos.x()+random.gauss(0,amp),pos.y()+random.gauss(0,amp)))
            if len(q)>2: c.drawPath(linea(q),pt(col,w,al))
            if not m.nextContour(): break
def achurado(c,p,col,paso,ang,w,al,amp=1.2):
    b=p.getBounds(); c.save(); c.clipPath(p,doAntiAlias=True); cx,cy=b.centerX(),b.centerY(); r=math.hypot(b.width(),b.height())/2+10; u=(math.cos(ang),math.sin(ang)); v=(-u[1],u[0]); d=-r
    while d<r: P=[(cx+v[0]*d+u[0]*e+random.gauss(0,amp),cy+v[1]*d+u[1]*e+random.gauss(0,amp)) for e in np.linspace(-r,r,5)]; c.drawPath(linea(P),pt(col,w,al)); d+=paso*random.uniform(.8,1.2)
    c.restore()
def gis():
    s,c=lienzo('#000000'); B='#F4F2E6'; col=dict(piel='#E8B48C',jer='#6FA3F2',oro='#F7D154',bola='#F2914E',pelo='#CFCAC0',barba='#CFCAC0',blanco=B,ojo=B,iris=B,labio='#E8B48C',tinta=B)
    for n,k,p,t in FIG:
        if t=='f' and not n.startswith(('ojo','ir','boca')): c.drawPath(p,pt('#000000'))
        if t=='f' and k in('jer','bola','pelo','barba','oro') : achurado(c,p,col[k],13 if k!='pelo' and k!='barba' else 9,-.9,7 if n!='num' else 12,150)
        trazo_ruidoso(p,1,1.1,8 if t=='f' else 6,col[k],c,255)
    A=[(420,352),(560,190),(720,170),(840,270),(900,430)]
    pp=pt('#F7D154',9); pp.setPathEffect(skia.DashPathEffect.Make([34,26],0)); c.drawPath(linea([(500,250),(600,175),(730,170),(840,260),(896,400)]),pp)
    trazo_ruidoso(rect(880,330,1050,500),1,1,8,B,c,255); trazo_ruidoso(rect(800,520,960,536),1,1,8,'#F2914E',c,255)
    for i in range(5): trazo_ruidoso(linea([(806+i*36,540),(850+i*16,620)]),1,1,5,B,c,220); trazo_ruidoso(linea([(950-i*36,540),(910-i*16,620)]),1,1,5,B,c,220)
    trazo_ruidoso(linea([(60,1720),(540,1712),(1020,1722)]),2,2,8,B,c,230); trazo_ruidoso(txt('3',250,935,1010),1,1,9,'#F7D154',c,255); achurado(c,txt('3',250,935,1010),'#F7D154',14,-.8,8,170)
    a=arr(s).astype(np.float32)/255; g=np.clip(.62+ruido(1.6,5)*.42+ruido(4,6)*.2,0,1)[...,None]; a=a*g; bg=np.array((62,74,44),np.float32)/255*(1+.05*ruido(60,7)+.05*ruido(18,8))[...,None]; ha=cv2.GaussianBlur(a,(0,0),9)*.16; guarda('gis',(np.clip(bg+(1-bg)*a+ha,0,1)*255).astype(np.uint8))
def lapiz():
    s,c=lienzo('#FBF8EF')
    for y in range(150,H,64): c.drawLine(0,y,W,y,pt('#9CC3E0',2.5,170))
    c.drawLine(130,0,130,H,pt('#E58A8A',3.5,190)); 
    for y in(260,960,1660): c.drawCircle(60,y,26,pt('#CFC9B8')); c.drawCircle(63,y+3,24,pt('#8D8778'))
    G='#33323A'; c.save(); c.translate(40,0)
    for n,k,p,t in FIG:
        if t=='f' and not n.startswith('ir'): c.drawPath(p,pt('#FBF8EF',al=235))
        if t=='f':
            if k in('pelo','barba'): achurado(c,p,G,6,-1.0,4,190); achurado(c,p,G,8,.5,3,140)
            elif k=='jer': achurado(c,p,G,13,-.85,3.2,130)
            elif k=='iris': c.drawPath(p,pt(G))
            if k not in('ojo','iris','blanco','labio'): achurado(c,som(p,-26,-10),G,8,-.85,3,135)
            if n=='num': c.drawPath(p,pt('#FBF8EF'))
        trazo_ruidoso(p,3 if t=='f' else 2,1.7,2.8,G,c,170)
    trazo_ruidoso(linea([(150,1730),(540,1722),(980,1734)]),3,3,3,G,c,150); achurado(c,cir(500,1760,220,22),G,9,.05,3,120); c.restore()
    a=arr(s).astype(np.float32); a+=(ruido(1.2,2)*5)[...,None]*(1.3-a.mean(2,keepdims=True)/255); a+=ruido(2,9)[...,None]*2; guarda('lapiz',np.clip(a,0,255).astype(np.uint8))
def acuarela():
    pap=np.full((H,W,3),(236,246,250),np.float32)/255; a=pap.copy(); rg=ruido(26,3); rm=ruido(9,4)
    def mancha(p,col,al=.85,bl=3,wob=7,sem=0):
        nonlocal a
        s,c=lienzo('#000000'); c.drawPath(p,pt('#FFFFFF')); m=arr(s)[...,0].astype(np.float32)/255; dx=(ruido(30,20+sem)*wob).astype(np.float32); dy=(ruido(30,50+sem)*wob).astype(np.float32); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); m=cv2.remap(m,xx+dx,yy+dy,cv2.INTER_LINEAR); m=cv2.GaussianBlur(m,(0,0),bl)
        bor=np.clip(m-cv2.GaussianBlur(m,(0,0),bl+9),0,1)*1.1; den=m*al*np.clip(.62+.2*rg+.14*rm,.2,1)+bor*m*.55; k=np.array([int(col[i:i+2],16) for i in(5,3,1)],np.float32)/255; a=a*(1-den[...,None]*(1-k))
    mancha(suave([(120,420),(420,120),(840,200),(1000,620),(900,1100),(520,1240),(160,1040)]),'#F6B33C',.55,16,60,1); mancha(suave([(560,260),(980,300),(1020,760),(700,820)]),'#4FA3D9',.45,20,60,2); mancha(suave([(60,1640),(540,1580),(1040,1650),(1000,1800),(480,1850),(90,1780)]),'#D9853B',.6,12,40,3)
    r=random.Random(3)
    for i in range(34): mancha(cir(r.uniform(60,1020),r.uniform(120,1800),r.uniform(5,20)),r.choice(('#F6B33C','#4FA3D9','#E2722E')),.6,2,4,i%9) if i<12 else None
    base=skia.Path()
    for n,k,p,t in FIG:
        if t=='f': base=skia.Op(base,p,skia.PathOp.kUnion_PathOp)
    s,c=lienzo('#000000'); c.drawPath(base,pt('#FFFFFF')); m=cv2.GaussianBlur(arr(s)[...,:1],(0,0),4).astype(np.float32)[...,None]/255; a=a*(1-m*.86)+pap*m*.86
    for i,(n,k,p,t) in enumerate(FIG):
        if t=='f' and n not in('num',) and not n.startswith(('ceja','ir','labio')):
            s,c=lienzo('#000000'); c.drawPath(p,pt('#FFFFFF')); m=cv2.GaussianBlur(arr(s)[...,0],(0,0),2).astype(np.float32)[...,None]/255; a=a*(1-m*.93)+pap*m*.93
        if n=='num': s,c=lienzo('#000000'); c.drawPath(p,pt('#FFFFFF')); m=arr(s)[...,:1].astype(np.float32)/255; a=a*(1-m*.9)+pap*m*.9
        if t=='f' and k not in('blanco','ojo'):
            if n in('num','barba','pelo','labio') or n.startswith(('ceja','ir')): mancha(p,PAL[k],.95,1.6,2,i%5)
            else: mancha(p,{'piel':'#D49A6C','jer':'#2F63C8'}.get(k,PAL[k]),.92,2.6,4,i%5); mancha(som(p,-30,-12),{'piel':'#A9623E','jer':'#1B3A86','bola':'#A8441C'}.get(k,PAL[k]),.5,6,5,i%5)
        elif t=='l': q=skia.Path(); pt('#000000',11).getFillPath(p,q); mancha(q,PAL['oro'],.9,1.6,2,1)
    s,c=lienzo('#FFFFFF')
    for n,k,p,t in FIG: trazo_ruidoso(p,1,.8,2.6,'#3A2A2A',c,150)
    a*=arr(s).astype(np.float32)/255; g=ruido(1.7,11); a*=(1+.022*(g-np.roll(g,1,0)*.8))[...,None]; guarda('acuarela',(np.clip(a,0,1)*255).astype(np.uint8))
def pixel():
    w,h=135,240; s,c=lienzo('#1B1F4B',w,h); c.scale(.125,.125); o=lambda p,col:c.drawPath(p,(lambda q:(q.setAntiAlias(False),q)[1])(pt(col)))
    for y in range(0,12): o(rect(0,820+y*32,W,852+y*32),('#232A66','#2A3278')[y%2])
    r=random.Random(2)
    for f in range(5):
        for i in range(19): x=i*60+(f%2)*30-10; y=850+f*78+r.choice((0,8)); o(rect(x+10,y,x+42,y+32),r.choice(('#8A5A3A','#D9A679','#5E3B26'))); o(rect(x,y+32,x+52,y+78),r.choice(('#C93F5A','#E8B23A','#3FA38A','#5A6AD8')))
    o(rect(0,1240,W,1270),'#0E1130'); o(rect(0,1270,W,H),'#C9823F')
    for i in range(0,14): o(rect(0,1300+i*56,W,1308+i*56),'#B06E30')
    for i in range(12): 
        for j in range(6): o(rect(i*104+(j%2)*52,1300+j*112,i*104+(j%2)*52+8,1356+j*112),'#B06E30')
    o(rect(0,1740,W,1764),'#FFF1D0'); o(rect(860,330,1064,520),'#F2F2FF'); o(rect(910,420,1008,492),'#E8452B'); o(rect(926,436,992,476),'#F2F2FF'); o(rect(764,530,900,548),'#E8452B'); o(rect(1020,520,1052,1300),'#6A6FA8')
    for i in range(5): o(poli([(768+i*30,548),(776+i*30,548),(800+i*16,640),(792+i*16,640)]),'#F2F2FF'); o(poli([(890-i*30,548),(898-i*30,548),(874-i*16,640),(866-i*16,640)]),'#F2F2FF')
    for n,k,p,t in FIG:
        if t=='f' and not n.startswith(('ojo','ir','boca','labio','ceja','num')): q=pt('#120E1E',26); q.setAntiAlias(False); c.drawPath(p,q)
        if n.startswith(('ojo','ir','boca','ceja','nariz','num')): continue
        if t=='f': o(p,PAL[k]); (n.startswith(('labio','suela'))) or o(som(p,-22,-8),osc(PAL[k],.74))
        elif t=='l': q=pt(PAL[k],14); q.setAntiAlias(False); c.drawPath(p,q)
        else: q=pt('#120E1E',9); q.setAntiAlias(False); c.drawPath(p,q)
    for x in(496,568): o(rect(x,618,x+32,642),'#FFFFFF'); o(rect(x+16,618,x+32,642),'#120E1E'); o(rect(x-8,594,x+40,602),'#241915')
    D={'3':('111','001','111','001','111'),'0':('111','101','101','101','111'),'+':('000','010','111','010','000')}
    def dig(ch,x,y,u,col): [o(rect(x+i*u,y+j*u,x+i*u+u,y+j*u+u),col) for j,f in enumerate(D[ch]) for i,v in enumerate(f) if v=='1']
    dig('3',476,924,16,PAL['oro']); dig('0',548,924,16,PAL['oro']); dig('+',720,120,32,'#FFE14A'); dig('3',840,120,32,'#FFE14A')
    for i in range(3): x=64+i*88; [o(rect(x+a*8,96+b*8,x+a*8+8,104+b*8),'#FF4B5C') for b,f in enumerate(('0110110','1111111','1111111','0111110','0011100','0001000')) for a,v in enumerate(f) if v=='1']
    guarda('pixel',cv2.resize(arr(s),(W,H),interpolation=cv2.INTER_NEAREST))
def letras():
    s,c=lienzo('#F4B836'); N='#17131A'
    def t(x,px,cx,cy,ang,col): c.save(); c.translate(cx,cy); c.rotate(ang); c.drawPath(txt(x,px,0,px*.38),pt(col)); c.restore()
    for i in range(3): c.save(); c.translate(-26*(3-i),0); c.drawPath(txt('TIRA',470,560,560),pt('#1F4FB0',6,110)); c.restore()
    t('TIRA',470,560,380,0,'#1F4FB0'); t('DESDE',150,250,770,-90,N); t('LEJÍ',290,610,775,0,N); t('SIMOS',290,640,1065,0,N); c.drawPath(rect(0,1235,W,H),pt('#1F4FB0')); t('Y ENTRA',235,540,1405,-4,'#FFFFFF')
    for i,r in enumerate((250,190,130)): pass
    c.drawPath(cir(540,1690,150),pt('#E2722E'))
    for q in([(390,1690),(540,1710),(690,1690)],[(540,1540),(556,1690),(540,1840)],[(436,1584),(486,1690),(436,1798)],[(644,1584),(594,1690),(644,1798)]): c.drawPath(linea(q),pt(N,9))
    for i,x in enumerate((90,190,290)): c.drawPath(rect(x-40+i*20,1640+i*36,x+70,1652+i*36,6),pt('#F4B836')); c.drawPath(rect(790,1640+i*36,960-i*36,1652+i*36,6),pt('#F4B836'))
    guarda('letras',arr(s))
def mapa():
    d=json.load(open(S/'mapa.json')); s,c=lienzo('#12305A'); k=1.06; X=lambda p:(p[0]*k+18,p[1]*k+640)
    for r in d['p']: q=poli([X(p) for p in r]); q.offset(0,16); c.drawPath(q,pt('#0A1D3A'))
    for r in d['p']: q=poli([X(p) for p in r]); c.drawPath(q,pt('#3C74B4')); c.drawPath(q,pt('#5E93CE',2.5))
    A,D,F=[X(d['c'][n]) for n in('Akron','Davidson','SF')]
    for a,b,h in((A,D,-10),(D,F,-330)):
        m=((a[0]+b[0])/2+(70 if h==-10 else 0),(a[1]+b[1])/2+h); q=skia.Path(); q.moveTo(*a); q.quadTo(*m,*b); w=pt('#F4B836',10); w.setPathEffect(skia.DashPathEffect.Make([26,20],0)); c.drawPath(q,w)
    for i,(p,t1,t2,x,y) in enumerate(((A,'1 · NACE','Akron',800,620),(D,'2 · ESTUDIA','Davidson',820,1190),(F,'3 · JUEGA','San Francisco',250,1190))):
        c.drawLine(*p,x,y-(60 if i else -90),pt('#FFFFFF',4)); c.drawPath(cir(*p,22),pt('#FFFFFF')); c.drawPath(cir(*p,14),pt('#E8552B')); b=rect(x-190,y-60,x+190,y+90,18); c.drawPath(b,pt('#FFFFFF')); c.drawPath(txt(t1,52,x,y+4),pt('#1F4FB0')); c.drawPath(txt(t2,52,x,y+72),pt('#17131A'))
    c.drawPath(txt('EL CAMINO DE CURRY',104,540,370),pt('#F4B836')); c.save(); c.translate(330,1330); c.scale(.33,.33); c.translate(0,-230); dibuja(c,9); c.restore(); guarda('mapa',arr(s))
def grafica():
    s,c=lienzo('#101a33'); c.drawPath(txt('TRIPLES EN LA NBA',112,540,370),pt('#FFFFFF')); B=1500; 
    for x,v,n,col,sub in((300,2973,'RAY ALLEN','#6E7FA8','total de su carrera'),(720,4000,'CURRY','#F4B836','al 13 de marzo de 2025')):
        h=v/4000*720; c.drawPath(rect(x-120,B-h,x+120,B,14),pt(col)); c.drawPath(txt(f'{v:,}',104,x,B-h-24) if v<4000 else txt('4,000',104,x,B-h+120),pt('#FFFFFF' if v<4000 else '#17131A')); c.drawPath(txt(n,62,x,B+84),pt('#FFFFFF')); c.drawPath(txt(sub,38,x,B+140),pt('#B9C6E6'))
    c.drawLine(110,B,970,B,pt('#FFFFFF',6)); c.save(); c.translate(720-540*.27,B-720-1690*.27+4); c.scale(.27,.27); c.translate(40,0); dibuja(c,10); c.restore(); guarda('grafica',arr(s))
if __name__=='__main__':
    for n in sys.argv[1:]: globals()[n]()
