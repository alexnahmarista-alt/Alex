import sys,math,random
from es2d import skia,np,cv2,suave,poli,cir,rect,miembro,linea,pt,osc,som,hx,S
sys.path.insert(0,str(S))
W,H=1080,1920; NF=1080
FR=lambda w:skia.Typeface.MakeFromFile(str(next(S.glob(f'font/fontsource-fredoka-*/package/files/fredoka-latin-{w}-normal.woff')))); F6,F7=FR(600),FR(700)
O='#2B1A40'; ROSA,ROSO,BRAN='#FFA9C4','#F57FA6','#E0457A'
cl=lambda x,a=0.,b=1.:max(a,min(b,x)); sm=lambda f,a,d:(lambda u:u*u*(3-2*u))(cl((f-a)/d)); lerp=lambda a,b,u:a+(b-a)*u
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
def taco(c,x,y,s=1,a=0):
    with T(c,x,y,a,s):
        P(c,suave([(-62,8),(-40,-44),(0,-62),(40,-44),(62,8)]),'#E3A53C',6,.8); 
        for i,(u,v,col) in enumerate(((-44,-24,'#C8452E'),(-22,-46,'#D9552F'),(4,-52,'#C8452E'),(28,-42,'#D9552F'),(46,-20,'#C8452E'),(-32,-40,'#7DBB4B'),(16,-54,'#7DBB4B'),(38,-34,'#FFF4E0'),(-8,-56,'#FFF4E0'))): c.drawPath(cir(u,v,11 if i<5 else 6),pt(col))
        P(c,suave([(-66,14),(-48,-26),(0,-40),(48,-26),(66,14),(0,22)]),'#F7C65B',6,.86)
        for u,v in((-24,-6),(8,2),(30,-8),(-6,-18)): c.drawPath(cir(u,v,4),pt('#E3A53C'))
# ------------------------------------------------------------ Lolo, el ajolote
def lolo(c,x,y,s=1,f=0,mx=0,my=0,boca='sonrisa',hab=0,ojo=1,gran=0,ceja=0,izq=(-150,250),der=(150,250),sq=0,sudor=0,giro=0,tela=0,cuerpo=1,mejilla=1):
    b=math.sin(f*.12)*4
    with T(c,x,y+b,giro,s*(1+sq*.5),s*(1-sq)):
        if cuerpo:
            P(c,suave([(-96,80),(96,80),(118,230),(108,400),(-108,400),(-118,230)]),ROSA); P(c,suave([(-62,150),(62,150),(88,250),(92,400),(-92,400),(-88,250)]),'#FFF7EA',6); L(c,[(-62,152),(-84,96)],9,'#FFF7EA'); L(c,[(62,152),(84,96)],9,'#FFF7EA'); taco(c,0,262,.62)
        for sg in(-1,1):                                                 # branquias
            for i,(ay,an,l) in enumerate(((-62,-38,112),(-12,-6,122),(40,26,104))):
                an+=math.sin(f*.13+i*.9+sg)*5; ca,sa=math.cos(math.radians(an)),math.sin(math.radians(an)); base=(sg*132,ay); pun=lambda d,e:(base[0]+sg*(d*ca-e*sa*-1*0-e*0)+0, base[1]+d*sa+e)
                pts=[]
                for k in range(6): d=22+k*l*.17; pts.append((base[0]+sg*d*ca,base[1]+d*sa-(26+8*(k%2)-k*2)))
                pts.append((base[0]+sg*(l+16)*ca,base[1]+(l+16)*sa))
                for k in range(5,-1,-1): d=22+k*l*.17; pts.append((base[0]+sg*d*ca,base[1]+d*sa+(26+8*(k%2)-k*2)))
                P(c,suave(pts),BRAN,7,.84); L(c,[(base[0]+sg*6,base[1]),(base[0]+sg*l*.9*ca,base[1]+l*.9*sa)],13,ROSO)
        P(c,suave([(-150,18),(-146,-52),(-92,-108),(0,-124),(92,-108),(146,-52),(150,18),(112,78),(0,98),(-112,78)]),ROSA,8,.88)
        if mejilla:
            for sg in(-1,1): c.drawPath(cir(sg*104+mx*8,34,24,16),pt('#FF7FA3',al=170))
        for sg in(-1,1):                                                 # ojos
            ex,ey=sg*74+mx*10,-16+my*8
            if gran: r=lerp(20,46,gran); P(c,cir(ex,ey-6,r),'#FFFFFF',6,0); c.drawPath(cir(ex+mx*14,ey-6+my*12,lerp(18,11,gran)),pt(O))
            elif ojo<.15: L(c,[(ex-22,ey),(ex,ey+9),(ex+22,ey)],9)
            else: c.drawPath(cir(ex,ey,20,24*ojo),pt(O)); c.drawPath(cir(ex-6,ey-9*ojo,7,7*ojo),pt('#FFFFFF'))
            if ceja: L(c,[(ex-sg*26,ey-54+18*ceja),(ex+sg*24,ey-54-14*ceja)],10)
        mxx=mx*12
        if hab>.12:
            a=hab; q=suave([(mxx-44,30),(mxx,24),(mxx+44,30),(mxx+30,34+40*a),(mxx,38+52*a),(mxx-30,34+40*a)]); P(c,q,'#7A1F3D',6,0); c.save(); c.clipPath(q,doAntiAlias=True); c.drawPath(cir(mxx,44+52*a,26,18),pt('#FF6F8F')); c.restore()
        elif boca=='sonrisa': L(c,[(mxx-62,28),(mxx-34,48),(mxx,54),(mxx+34,48),(mxx+62,28)],9)
        elif boca=='triste': L(c,[(mxx-44,54),(mxx,38),(mxx+44,54)],9)
        elif boca=='plana': L(c,[(mxx-40,44),(mxx+40,44)],9)
        elif boca=='onda': L(c,[(mxx-50,44),(mxx-26,34),(mxx,48),(mxx+26,34),(mxx+50,46)],9)
        elif boca=='o': P(c,cir(mxx,50,16,20),'#7A1F3D',6,0)
        with T(c,0,-104+(-14 if gran>.5 else 0),math.sin(f*.12)*1.5):
            P(c,suave([(-86,8),(-60,-58),(0,-84),(60,-58),(86,8),(0,20)]),'#FFFDF5',7,.88); L(c,[(-84,2),(0,14),(84,2)],15,'#E8452B')
        if tela: 
            for q in([(150,-60),(210,-120)],[(150,-60),(232,-70)],[(150,-60),(170,-140)],[(176,-112),(196,-104),(212,-66)],[(164,-92),(182,-86),(194,-64)]): L(c,q,3.5,'#FFFFFF')
        for i in range(int(sudor)): t=(f*.05+i*.37)%1; sg=(-1,1,-1,1)[i%4]; c.drawPath(suave([(sg*(110+50*t),-90-40*t+90*t*t-16),(sg*(110+50*t)+10,-90-40*t+90*t*t+4),(sg*(110+50*t),-90-40*t+90*t*t+14),(sg*(110+50*t)-10,-90-40*t+90*t*t+4)]),pt('#8FDCFF'))
def brazos(c,x,y,s,izq,der,f=0):
    """Manos delante del mostrador (coordenadas propias de Lolo)."""
    with T(c,x,y+math.sin(f*.12)*4,0,s):
        for sg,(hx_,hy) in((-1,izq),(1,der)): P(c,miembro([(sg*92,128),((sg*92+hx_)/2+sg*34,(128+hy)/2+24),(hx_,hy)],[28,25,22]),ROSA,7,.88); P(c,suave([(hx_-28,hy-8),(hx_-14,hy-30),(hx_+14,hy-30),(hx_+28,hy-8),(hx_+20,hy+22),(hx_-20,hy+22)]),ROSA,7,.88)
# ------------------------------------------------------------ Palomo, el cliente (mira a la izquierda)
def palomo(c,x,y,s=1,f=0,cab=0,hab=0,ojo=.55,paso=0,ala=0,male=1,delan=0,abre=0,mira=0):
    with T(c,x,y,0,s):
        for i,sg in enumerate((-1,1)):
            u=math.sin(paso+i*math.pi) if paso else 0; fx=sg*36+u*38; fy=-max(0,math.cos(paso+i*math.pi))*24 if paso else 0; L(c,[(sg*34,-90),(fx,-12+fy)],24); L(c,[(sg*34,-90),(fx,-12+fy)],12,'#F08A3C')
            for d in(-34,-6,24): L(c,[(fx,-12+fy),(fx+d-14,2+fy)],20)
            for d in(-34,-6,24): L(c,[(fx,-12+fy),(fx+d-14,2+fy)],10,'#F08A3C')
        P(c,suave([(90,-230),(210,-150),(236,-104),(196,-90),(90,-120)]),'#6D7A93',7); P(c,suave([(-128,-250),(-96,-370),(0,-400),(96,-340),(140,-220),(104,-104),(0,-70),(-100,-110)]),'#9AA8BF',8,.86)
        hx_,hy=-34+cab,-470; P(c,suave([(-112,-330),(-104+cab*.7,-440),(hx_-20,-500),(hx_+66,-470),(74,-370),(84,-300),(-20,-270)]),'#3FA58C',8,.84); c.drawPath(suave([(-110,-322),(-104,-352),(0,-318),(78,-344),(84,-300),(-20,-270)]),pt('#8A5FC0'))
        P(c,suave([(hx_-84,hy),(hx_-66,hy-66),(hx_,hy-92),(hx_+68,hy-62),(hx_+80,hy+10),(hx_+44,hy+62),(hx_-40,hy+60)]),'#7F8DA8',8,.86)
        ab=hab*30; P(c,suave([(hx_-76,hy+8),(hx_-150,hy+26+ab),(hx_-82,hy+40+ab*.6)]),'#D98A3A',7,0) if hab>.1 else None
        P(c,suave([(hx_-74,hy-14),(hx_-118,hy-6),(hx_-166,hy+20-ab*.2),(hx_-112,hy+26-ab*.3),(hx_-72,hy+26-ab*.2)]),'#F2B04E',7,.86); P(c,suave([(hx_-92,hy-24),(hx_-66,hy-32),(hx_-58,hy-8),(hx_-88,hy-4)]),'#FFFFFF',5,0)
        for ex in(hx_-42,hx_+26):
            r=30; c.drawPath(cir(ex,hy-22,r+7),pt(O)); c.drawPath(cir(ex,hy-22,r),pt('#FF9A3C')); c.drawPath(cir(ex-8+mira*8,hy-20,13),pt(O)); c.drawPath(cir(ex-13+mira*8,hy-26,5),pt('#FFFFFF')); c.save(); c.clipPath(cir(ex,hy-22,r+1),doAntiAlias=True); yb=hy-22-r+2*r*(1-ojo); c.drawPath(rect(ex-40,hy-70,ex+40,yb),pt('#6D7A93')); c.restore(); L(c,[(ex-r,yb),(ex+r,yb)],7)
        if delan: P(c,suave([(-110,-292),(-10,-262),(82,-296),(126,-180),(92,-96),(0,-74),(-94,-104),(-122,-200)]),'#FFF7EA',7,.9); texto(c,'NUEVO',44,2,-160,'#E8452B')
        else: P(c,suave([(-30,-300),(2,-306),(14,-284),(-8,-266),(-34,-280)]),'#E8452B',6,0); P(c,suave([(-30,-272),(4,-268),(20,-180),(-8,-146),(-42,-184)]),'#E8452B',6,.82)
        if male:
            mx_,my=(-190,-150) if ala else (30,-110)
            P(c,rect(mx_-84,my-20,mx_+84,my+84,14),'#8A5230',7,.82); L(c,[(mx_-26,my-22),(mx_-22,my-46),(mx_+22,my-46),(mx_+26,my-22)],12); P(c,rect(mx_-16,my+10,mx_+16,my+36,5),'#F2B84B',5,0)
            if abre:
                with T(c,mx_+84,my-20,-0,1,1): P(c,poli([(0,0),(-168,0),(-190,-90*abre),(-10,-96*abre)]),'#A8683E',7,.82)
        if ala: P(c,suave([(60,-330),(-20,-318),(-110,-250),(-196,-196),(-214,-164),(-170,-150),(-60,-184),(60,-220),(100,-280)]),'#7F8DA8',7,.84)
        else: P(c,suave([(70,-336),(14,-300),(4,-214),(40,-136),(120,-100),(150,-150),(132,-280)]),'#7F8DA8',7,.84); L(c,[(38,-190),(84,-152),(124,-138)],7,'#5B6780'); L(c,[(34,-230),(84,-190),(134,-176)],7,'#5B6780')
# ------------------------------------------------------------ calle y puesto
rnd=random.Random(8); EST=[(rnd.uniform(0,W),rnd.uniform(0,820),rnd.uniform(2,5),rnd.uniform(0,6)) for _ in range(60)]
CASAS=[(-60,250,640,'#5B3A86'),(250,520,520,'#7A3F86'),(520,800,700,'#4A3A8C'),(800,1140,560,'#6D3F8E')]; VEN=[(x0+38+i*82,y+70+j*120,rnd.random()<.45) for x0,x1,y,_ in CASAS for i in range(int((x1-x0-50)/82)) for j in range(5)]
def fondo(c,f):
    sh=skia.GradientShader.MakeLinear([skia.Point(0,0),skia.Point(0,1300)],[hx('#1F1550'),hx('#5B2A86'),hx('#F0648C')]); c.drawRect(skia.Rect.MakeLTRB(-600,-900,1700,2300),skia.Paint(Shader=sh))
    for x,y,r,a in EST: c.drawPath(cir(x,y,r*(.7+.3*math.sin(f*.09+a))),pt('#FFF4D0'))
    c.drawPath(cir(860,300,96),pt('#FFF0C2')); c.drawPath(cir(820,280,20),pt('#F2DDA0')); c.drawPath(cir(886,338,14),pt('#F2DDA0'))
    for x0,x1,y,col in CASAS: c.drawPath(rect(x0,y,x1,1500),pt(col)); c.drawPath(rect(x0-8,y-22,x1+8,y+10,4),pt(osc(col,.75)))
    for x,y,on in VEN: c.drawPath(rect(x,y,x+46,y+66,6),pt('#FFCF6B' if on else '#33235F'))
    c.drawRect(skia.Rect.MakeLTRB(-600,1470,1700,1560),pt('#9A86B8')); c.drawRect(skia.Rect.MakeLTRB(-600,1556,1700,2400),pt('#4A3D6B'))
    for i in range(-3,8): c.drawRect(skia.Rect.MakeLTRB(i*220,1470,i*220+6,1556),pt('#7D6A9E')); c.drawPath(poli([(i*260,1790),(i*260+130,1790),(i*260+110,1822),(i*260-24,1822)]),pt('#F6D77A'))
    PC=('#FF5F7E','#FFC83D','#3FC7B4','#8E6BFF','#FF8A3C')                # papel picado
    for k,(y0,am) in enumerate(((150,70),)):
        L(c,[(i*120-120,y0+am*math.sin((i-.0)*math.pi/9)) for i in range(12)],5,'#F3E6FF')
        for i in range(12):
            x=i*100-20; y=y0+am*math.sin((x+120)/120*math.pi/9); 
            with T(c,x,y,4*math.sin(f*.07+i)): q=skia.Path(); q.addPath(poli([(-42,0),(42,0),(42,74),(28,92),(14,74),(0,92),(-14,74),(-28,92),(-42,74)])); [q.addPath(cir(u,v,8)) for u,v in((-18,24),(18,24),(0,50))]; q.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(q,pt(PC[i%5]))
def atras(c,f,luz=9,dos=0):
    """Parte del puesto que va detrás de Lolo."""
    c.drawPath(rect(120,640,960,1140),pt('#3A2560')); 
    for x in(106,944): P(c,rect(x,620,x+30,1150),'#C98B52',6,.8)
    for j in range(3): c.drawPath(rect(640,740+j*104,900,752+j*104),pt('#C98B52')); [P(c,rect(660+i*58,694+j*104,694+i*58,740+j*104,8),('#E8452B','#7DBB4B','#FFC83D','#F3E6FF')[(i+j)%4],4,.8) for i in range(4)]
def trompo(c,x,y,f,vel=.1,cort=0):
    L(c,[(x,y-330),(x,y)],12,'#C9CFDB'); P(c,rect(x-74,y-22,x+74,y,8),'#C9CFDB',6,.8); a=[92,86,80,72,62,52,42]
    for i,r in enumerate(a[::-1]): yy=y-60-(6-i)*36; r*=1-.25*cort; P(c,suave([(x-r,yy),(x-r*.9,yy-24),(x+r*.9,yy-24),(x+r,yy),(x+r*.9,yy+22),(x-r*.9,yy+22)]),('#D9552F','#C8452E')[i%2],5,.8); u=math.sin(f*vel+i*1.3); c.drawPath(rect(x+u*r*.7-8,yy-14,x+u*r*.7+8,yy+10,5),pt('#8E2B1C' if math.cos(f*vel+i*1.3)>0 else ('#D9552F','#C8452E')[i%2]))
    P(c,suave([(x-46,y-292),(x-40,y-336),(x+40,y-336),(x+46,y-292)]),'#FFC83D',6,.82); [L(c,[(x,y-334),(x+d,y-376)],10,'#5BA646') for d in(-26,-8,10,28)]
def frente(c,f,luz=9,dos=0,plat=1,tr=1,cort=0,vel=.1):
    P(c,rect(70,1130,1010,1186,14),'#F2C27A',8,.84); P(c,rect(100,1186,980,1540,6),'#E8452B',8,.86)
    for i in range(5): P(c,suave([(150+i*180,1240),(230+i*180,1236),(236+i*180,1310),(190+i*180,1350),(146+i*180,1310)]) if 0 else cir(180+i*180,1290,46),('#FFC83D','#3FC7B4')[i%2],5,.86)
    c.drawPath(rect(100,1420,980,1452),pt('#FFC83D')); [P(c,cir(x,1540,52),'#3A2B52',8,.8) or c.drawPath(cir(x,1540,20),pt('#C9CFDB')) for x in(260,820)]
    if tr: trompo(c,250,1130,f,vel,cort)
    if plat: P(c,suave([(660,1128),(690,1104),(850,1104),(880,1128)]),'#FFF7EA',6,.86); [taco(c,712+i*58,1092,.6,-4+i*4) for i in range(3)]
    n=9                                                                # toldo y letrero
    for i in range(n): x=60+i*(960/n); w=960/n; P(c,suave([(x,520),(x+w,520),(x+w,650),(x+w*.5,690),(x,650)]) if 0 else (lambda q:(q.moveTo(x+20*(4.5-i)/4.5*0,500),q.lineTo(x+w,500),q.lineTo(x+w,640),q.arcTo(skia.Rect.MakeLTRB(x,596,x+w,684),0,180,False),q.close(),q)[-1])(skia.Path()),('#FF5F7E','#FFF7EA')[i%2],6,.9)
    P(c,rect(170,372,910,506,26),'#FFC83D',9,.88); texto(c,'TACOS LOLO' if not dos else 'LOLO Y PALOMO',92 if not dos else 82,540,470,O)
    for i in range(10):
        x=196+i*76; on=i<luz; c.drawPath(cir(x,372,15),pt(O)); c.drawPath(cir(x,372,10),pt(('#FFFFFF' if (i+int(f/8))%2 else '#FFF0A0') if on else '#6B5A3A'))
def humo(c,x,y,f,n=3):
    for i in range(n): t=(f*.014+i/n)%1; c.drawPath(cir(x+math.sin(t*6+i)*22,y-190*t,16+34*t),pt('#FFFFFF',al=int(95*(1-t))))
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
def torre(c,x,y,f,n=26,osci=1,m=3):
    for i in range(n): r=i//m; k=i%m; taco(c,x+(k-(m-1)/2)*84+(r%2)*22-11+math.sin(f*.09)*r*r*.9*osci,y-r*56,.74,math.sin(f*.09+r)*3)
def mosca(c,x,y,f):
    c.drawPath(cir(x-11,y-13,13,8),pt('#DDF3FF',al=200)); c.drawPath(cir(x+11,y-13+(f%2)*4,13,8),pt('#DDF3FF',al=200)); c.drawPath(cir(x,y,13,10),pt('#17101F')); c.drawPath(cir(x-8,y-3,4),pt('#E8452B'))
def hab(f,a,b): return (0.35+.65*abs(math.sin(f*.55))*(.6+.4*math.sin(f*.23+a))) if a<=f<b else 0
def camara(c,x,y,z,f=0,tem=0):
    r=random.Random(f*7+1); c.translate(540+r.uniform(-tem,tem),960+r.uniform(-tem,tem)); c.scale(z,z); c.translate(-x,-y)
def gato(c,k):
    """Sombra del siguiente cliente."""
    q=suave([(330,2100),(300,1500),(350,1150),(430,960),(400,760),(436,520),(470,400),(560,520),(700,520),(800,400),(828,520),(860,760),(830,960),(930,1150),(980,1500),(960,2100)]); return q
# ------------------------------------------------------------ guion por cuadros
VOZ=[]                                                                 # (inicio, fin, quién, sílabas) para el sonido
def d(a,b,q,n): VOZ.append((a,b,q,n))
d(52,86,'L',9); d(186,212,'L',4); d(254,282,'L',7); d(338,356,'L',3); d(372,398,'P',5); d(424,440,'L',2); d(632,672,'L',6); d(724,752,'P',6); d(878,904,'P',5); d(928,942,'L',2); d(1004,1030,'G',5)
H_=lambda f,q:max([0]+[hab(f,a,b) for a,b,k,_ in VOZ if k==q])
G=lambda f,a,b:rebote(f,a,7)*(1-sm(f,b-4,4)) if a<=f<b else 0
def cuadro(c,f):
    pes=0.05 if (f%97) in(0,1,2,3) else 1
    if f<120:                                                          # 1 · abre
        q=sm(f,0,110); c.save(); camara(c,540,lerp(960,900,q),lerp(1.0,1.14,q)); fondo(c,f); lu=int(f/3); atras(c,f); s=rebote(f,34,12); y=lerp(1330,905,s); 
        lolo(c,560,y,1,f,mx=0,ojo=pes,hab=H_(f,'L')) if f>=34 else 0; frente(c,f,lu); humo(c,770,1080,f)
        if f>46: br=sm(f,46,8); w_=math.sin(f*.35)*18; brazos(c,560,y,1,(lerp(-120,-215,br),lerp(230,-60,br)+w_),(lerp(120,215,br),lerp(230,-60,br)-w_),f)
        c.restore(); k=G(f,6,34)
        globo(c,['¡Por fin abrí','mi taquería!'],540,640,560,800,G(f,50,120),76)
        if k>0:
            with T(c,540,1420,-3,k): P(c,rect(-430,-130,430,130,40),'#FF5F7E',10,.88); texto(c,'LOLO EL TAQUERO',86,0,-10,'#FFFFFF'); texto(c,'Cap. 1: El primer cliente',58,0,76,'#FFF0A0')
    elif f<150: tarjeta(c,['3 horas','después…'],f,120)
    elif f<300:                                                        # 2 · nadie viene
        c.save(); z=sm(f,150,120); camara(c,lerp(540,560,z),lerp(960,950,z),lerp(1.12,1.34,z)); fondo(c,f); atras(c,f); ido=f>=236
        t=cl((f-196)/22); u=cl((f-236)/22); mxx=lerp(lerp(980,690,t),1180,u)+(math.sin(f*.8)*16 if t<1 or u>0 else 0); myy=lerp(lerp(700,1106,t),560,u)+(math.sin(f*1.1)*22 if t<1 or u>0 else 0); mi=cl((mxx-560)/300,-1,1) if f>=196 else math.sin(f*.03)*.3
        lolo(c,560,1000,1,f*.6,mx=mi,my=.5 if t>=1 and u<=0 else 0,ojo=(.5 if f<196 else .95) if pes==1 else .05,boca='plana' if not ido else 'triste',hab=H_(f,'L')*.6,tela=1,ceja=-.5 if ido else 0,mejilla=0); frente(c,f); brazos(c,560,1000,1,(-150,112),(136,112),f)
        if f>=196: mosca(c,mxx,myy,f)
        rx=1250-(f-150)*11; ry=1640-abs(math.sin(f*.13))*90
        with T(c,rx,ry,-f*7): [L(c,[(62*math.cos(a),62*math.sin(a)),(20*math.cos(a+2),20*math.sin(a+2)),(62*math.cos(a+2.4),62*math.sin(a+2.4))],8,'#C99A5B') for a in [i*.7 for i in range(9)]]
        c.restore(); globo(c,['Ni una mosca…'],540,560,560,770,G(f,182,234),74); globo(c,['Ya se fue','la mosca.'],540,560,560,760,G(f,250,300),74)
    elif f<470:                                                        # 3 · el cliente
        c.save(); zc=sm(f,404,10); fr=f>=420; camara(c,lerp(600,560,zc),lerp(1010,900,zc),lerp(1.05,1.75,zc) if not fr else 1.5+.12*sm(f,420,40),f,14 if 420<=f<444 else 0); fondo(c,f); atras(c,f); an=cl((f-300)/40); px_=lerp(1420,860,an); br=sm(f,328,8)*(1-sm(f,374,10)); hop=abs(math.sin((f-328)*.3))*46*(br>0); gr=sm(f,402,5)
        lolo(c,430,930-hop,1,f,mx=.8 if gr<.5 else .1,ojo=pes,hab=H_(f,'L')*(1.25 if fr else 1),gran=gr,boca='sonrisa' if gr<.3 else 'o'); frente(c,f,plat=0,tr=0); trompo(c,205,1130,f)
        brazos(c,430,930-hop,1,(lerp(-140,-200,max(br,gr)),lerp(196,-40,br)),(lerp(140,200,max(br,gr)),lerp(196,-40,br)),f)
        palomo(c,px_,1640,1.0,f,cab=-26*max(0,math.sin(f*.5)) if an<1 else 0,hab=H_(f,'P'),paso=f*.5 if an<1 else 0); c.restore()
        globo(c,['¡Un cliente!'],420,560,430,740,G(f,334,368),80); globo(c,['Deme cien','tacos.'],610,600,850,1010,G(f,370,404),80); globo(c,['¿¿CIEN??'],540,500,540,700,G(f,420,470),150,'#FFC83D',grito=1,f=f)
    elif f<604:                                                        # 4 · a cocinar
        t=f-470; n=int(1+99*sm(f,474,112)); c.save(); camara(c,540,930,1.12,f,5); c.drawRect(skia.Rect.MakeLTRB(-300,-300,1500,2300),pt('#FF8A3C'))
        for i in range(30): a=i*math.pi/15+t*.05; c.drawPath(poli([(540,900),(540+2200*math.cos(a),900+2200*math.sin(a)),(540+2200*math.cos(a+.1),900+2200*math.sin(a+.1))]),pt('#FFA95C'))
        lolo(c,560,880,1.1,f,mx=math.sin(t*.5),boca='onda',ceja=.8,sudor=4,sq=.05*math.sin(t*1.1),mejilla=1); P(c,rect(-40,1130,1120,1200,14),'#F2C27A',8,.84); c.drawRect(skia.Rect.MakeLTRB(-100,1200,1180,2300),pt('#E8452B')); trompo(c,240,1130,f,1.1,sm(f,480,110))
        for sg in(-1,1):
            a=t*1.05+(sg>0)*2; q=(560+sg*(150+70*math.cos(a)),1040+60*math.sin(a)); P(c,miembro([(560+sg*96,1010),(560+sg*190,1070-20*math.sin(a)),q],[30,27,24]),ROSA,7,.88)
            with T(c,q[0],q[1],sg*-60+40*math.sin(a),sg,1): P(c,poli([(-10,-10),(120,-26),(150,0),(120,14),(-10,12)]),'#E6EBF5',6,.86); P(c,rect(-40,-14,0,16,6),'#5B3A2A',6,0)
        for i in range(8): c.drawPath(cir(60+i*150,1330,50),pt(O)); c.drawPath(cir(60+i*150,1330,42),pt(('#FFC83D','#3FC7B4')[i%2]))
        c.drawRect(skia.Rect.MakeLTRB(-100,1480,1180,1520),pt('#FFC83D'))
        for k in range(9): u=((t*.035+k/9)%1); taco(c,lerp(300,860,u),1000-460*math.sin(math.pi*u)+90*u,.8,u*520)
        for i in range(min(n,40)//2): taco(c,740+(i%4)*92+(i//4%2)*20,1120-(i//4)*54,.8)
        c.restore()
        with T(c,540,400,-3,1+.12*abs(math.sin(t*.6))): texto(c,str(n),250,0,60,'#FFFFFF',F7,O,40)
    elif f<800:                                                        # 5 · la cuenta
        c.save(); zc=sm(f,756,8); des=cl((f-778)/14); camara(c,lerp(560,430,zc),lerp(1010,900,zc),lerp(1.05,1.7,zc),f,10 if 792<=f<800 else 0); fondo(c,f); atras(c,f); ab=sm(f,682,8); tic=.5+.5*math.sin(f*2.2) if 758<f<778 else 0
        lolo(c,345-des*60,955+des*des*620,1,f*1.5,mx=.7 if zc<.5 else .5,ojo=.75,gran=0 if f<712 else sm(f,712,5)*(.8+.2*tic),boca='onda' if f<712 else 'plana',hab=H_(f,'L')*.7,sudor=3 if f<712 else 0,giro=-38*des,ceja=-.4 if f<712 else 0,mejilla=0)
        frente(c,f,plat=0,tr=0); torre(c,700,1100,f,27,.55); des==0 and brazos(c,345,955,1,(-120,166),(130,166),f)
        palomo(c,895,1640,1.0,f,hab=H_(f,'P'),ala=1 if f>676 else 0,abre=ab,ojo=.55 if f<700 else .7)
        if f>=694: s=rebote(f,694,10); mx_,my=690,lerp(1470,1300,s); [c.drawPath(poli([(mx_+a*math.cos(g),my+a*math.sin(g)),(mx_+16*math.cos(g+.4),my+16*math.sin(g+.4)),(mx_+16*math.cos(g-.4),my+16*math.sin(g-.4))]),pt('#FFF0A0')) for i in range(8) for g,a in [(i*math.pi/4+f*.03,64+16*math.sin(f*.3+i))]]; P(c,suave([(mx_-20,my+4),(mx_-10,my-16),(mx_+14,my-14),(mx_+22,my+6),(mx_,my+18)]),'#E8B870',5,.82)
        c.restore(); globo(c,['Son… dos mil','pesos.'],400,540,350,790,G(f,628,680),74); globo(c,['¿Acepta','migajas?'],640,640,860,1020,G(f,720,758),84)
    elif f<830: tarjeta(c,['5 minutos','después…'],f,800,'#3FC7B4')
    elif f<962:                                                        # 6 · a lavar
        c.save(); camara(c,540,960,1+.06*sm(f,830,120),f,12 if 926<=f<942 else 0); fondo(c,f); atras(c,f); gr=926<=f<946
        lolo(c,330,930,1,f,mx=.7,boca='plana',ceja=.9,ojo=.8,hab=H_(f,'L')*1.3,sq=-.06 if gr else 0); frente(c,f,plat=0,tr=0); L(c,[],1) if 0 else None
        if not gr: 
            with T(c,330,930+math.sin(f*.12)*4): P(c,miembro([(-96,130),(-60,196),(70,170)],[28,26,22]),ROSA,7,.88); P(c,miembro([(96,130),(64,214),(-66,186)],[28,26,22]),ROSA,7,.88)
        else: brazos(c,330,930,1,(-140,190),(250,60),f)
        for i in range(15): x=606+math.sin(f*.06)*i*.5+(i%3)*4; P(c,suave([(x-80,1128-i*30),(x-62,1108-i*30),(x+62,1108-i*30),(x+80,1128-i*30),(x,1136-i*30)]),'#FFF7EA',5,.85)
        v=math.sin(f*.45)*(0 if 874<=f<906 or gr else 1); palomo(c,850,1660,1.0,f,male=0,delan=1,ala=1,hab=H_(f,'P'),cab=v*8,ojo=.5 if not gr else 1)
        with T(c,640,1480,v*24): P(c,cir(0,0,74),'#FFF7EA',7,.86); P(c,cir(0,0,44),'#FFFFFF',4,0)
        for i in range(9): t=(f*.018+i*.11)%1; c.drawPath(cir(620+i*22+math.sin(i*3+f*.05)*30,1470-260*t,10+i%4*5),pt('#D8F5FF',al=int(190*(1-t)))); c.drawPath(cir(616+i*22+math.sin(i*3+f*.05)*30,1466-260*t,4),pt('#FFFFFF',al=int(255*(1-t))))
        c.restore(); globo(c,['¿Y hay','propina?'],690,640,840,1030,G(f,874,922),82); globo(c,['¡LAVA!'],420,520,340,760,G(f,926,962),160,'#FF5F7E','#FFFFFF',1,f)
    else:                                                              # 7 · ¿quién viene?
        c.save(); so=sm(f,978,22); camara(c,540,960,1+.1*sm(f,962,110)); fondo(c,f); atras(c,f); mi=sm(f,984,6); tem=math.sin(f*1.7)*4*mi
        lolo(c,250+tem,930,1,f,mx=lerp(.4,.2,mi),my=-.6*mi,ojo=pes,gran=mi,boca='sonrisa' if mi<.4 else 'onda',sudor=3*mi); frente(c,f,dos=1,plat=0,tr=0); brazos(c,250+tem,930,1,(-110,190),(130,190),f); palomo(c,880-tem,1660,.94,f,male=0,delan=1,ojo=lerp(.55,1,mi),mira=0)
        c.restore(); c.drawRect(skia.Rect.MakeWH(W,H),pt('#120A2A',al=int(120*so))); q=gato(c,0); q.offset(0,lerp(2600,620,so)); c.save(); c.translate(120,520); c.scale(.66,.66); c.drawPath(q,pt('#120A2A',al=225))
        if f>994:
            o=rebote(f,994,8)
            for ex in(550,720): c.drawPath(cir(ex,1270,42,30*o),pt('#FFE14A')); c.drawPath(cir(ex,1270,9,28*o),pt('#120A2A'))
            L(c,[(560,1374),(600,1400),(635,1378),(670,1400),(710,1374)],9,'#FFE14A')
        c.restore(); globo(c,['Buenas noches…'],540,700,580,1200,G(f,1002,1080),82,'#120A2A','#FFE14A')
        if f>=1036:
            with T(c,540,1620,-3,rebote(f,1036,9)): texto(c,'Continuará…',150,0,0,'#FFFFFF',F7,O,34)
def hacer(f):
    a=np.zeros((H,W,4),np.uint8); a[...,3]=255; c=skia.Surface(a,colorType=skia.kRGBA_8888_ColorType).getCanvas(); cuadro(c,f); return a
if __name__=='__main__':
    if sys.argv[1]=='t':
        import subprocess; i,n=int(sys.argv[2]),int(sys.argv[3]); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r','30','-i','-','-an','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p',str(S/f'lo{i}.mp4')],stdin=subprocess.PIPE)
        for f in range(NF*i//n,NF*(i+1)//n): p.stdin.write(hacer(f).tobytes())
        p.stdin.close(); assert p.wait()==0
    else:
        I=[cv2.putText(cv2.resize(cv2.cvtColor(hacer(int(x)),cv2.COLOR_RGBA2BGR),(320,569),interpolation=cv2.INTER_AREA),x,(5,18),0,.5,(255,255,255),2) for x in sys.argv[2:]]
        while len(I)%6: I.append(I[0]*0)
        cv2.imwrite(str(S/'lp.jpg'),np.vstack([np.hstack(I[i:i+6]) for i in range(0,len(I),6)]))
