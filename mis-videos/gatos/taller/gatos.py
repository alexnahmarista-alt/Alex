import sys,math,random
import lolo  # está en mis-videos/lolo/taller
from lolo import skia,np,cv2,suave,poli,cir,rect,miembro,linea,pt,osc,hx,S,P,L,T,texto,globo,tarjeta,camara,rebote,sm,lerp,cl,F7
W,H=1080,1920; NF=1800; O='#2B1A40'
GA={'K':dict(c='#737688',o='#5B5E70',l='#8D90A2',ore='#A98A98',iris='#E9D25A',nar='#3F3C4C',s=1.0,big='#D9DAE4',oh=1.0,fl=34),
    'P':dict(c='#FFFDF8',o='#2F2A38',l='#FFFFFF',ore='#E8B4BE',iris='#C6CC5E',nar='#F2919F',s=1.0,big='#BDB6C6',oh=1.0,fl=58),
    'M':dict(c='#A48E76',o='#5A4A40',l='#D9C6A8',ore='#D3A08E',iris='#A9CF8E',nar='#B5644F',s=.92,big='#FFFFFF',oh=1.18,fl=27),
    'B':dict(c='#403A4C',o='#403A4C',l='#544D62',ore='#8E6A72',iris='#E3D458',nar='#1E1926',s=.78,big='#8D869C',oh=1.28,fl=24)}
def clip(c,p,fn): c.save(); c.clipPath(p,doAntiAlias=True); fn(); c.restore()
def cabeza(c,g,x,y,s=1,f=0,a=0,ojo=1,mx=0,my=0,hab=0,boca='gato',enojo=0,pup=.55,cach=0,ore=0,gran=0,feliz=0):
    G_=GA[g]; col=G_['c']; dk=G_['o']
    with T(c,x,y,a,s):
        for sg in(-1,1):
            h=G_['oh']; tip=(sg*(100+34*ore),-100-104*h+70*ore); q=suave([(sg*28,-84),(sg*(58+12*ore),-150-40*h+60*ore),tip,(sg*(116+16*ore),-120+20*ore),(sg*116,-20),(sg*60,-40)])
            P(c,q,dk if g in'PB' else col,8,.85,(-10*sg if sg>0 else 8,0)); P(c,suave([(sg*54,-96),(sg*(74+12*ore),-138-34*h+56*ore),(sg*(96+32*ore),-104-84*h+68*ore),(sg*(104+14*ore),-104+16*ore),(sg*100,-52)]),G_['ore'],0,0)
        w=1+.1*cach; cab=suave([(-120*w,14),(-108,-58),(-56,-98),(0,-104),(56,-98),(108,-58),(120*w,14),(92*w,74),(0,96),(-92*w,74)])
        P(c,cab,col,8,.88)
        def marcas():
            if g=='P':
                for sg in(-1,1): c.drawPath(suave([(sg*14,-120),(sg*20,-60),(sg*30,-10),(sg*48,30),(sg*92,48),(sg*150,40),(sg*150,-130),(sg*60,-140)]),pt(dk))
            if g=='M':
                for d in(-34,-12,12,34): c.drawPath(suave([(d*1.0-6,-112),(d+6,-112),(d*.7+4,-58),(d*.7-3,-52)]),pt(dk))
                for sg in(-1,1):
                    for yy in(-6,24,50): c.drawPath(suave([(sg*132,yy-8),(sg*132,yy+8),(sg*84,yy+12),(sg*82,yy+7)]),pt(dk))
                    c.drawPath(suave([(sg*60,-72),(sg*78,-84),(sg*104,-60),(sg*96,-52)]),pt(dk))
            if g in'KB': c.drawPath(suave([(-70,-120),(70,-120),(40,-76),(-40,-76)]),pt(G_['l'],al=70))
        clip(c,cab,marcas)
        x0,y0=mx*12,my*8
        if g!='P': c.drawPath(suave([(x0-52,36),(x0-26,20),(x0,24),(x0+26,20),(x0+52,36),(x0+34,70),(x0,78),(x0-34,70)]),pt(G_['l'],al=255 if g=='M' else 150))
        for sg in(-1,1):
            ex,ey=sg*56+x0,-14+y0; r=32*(1+.22*gran)
            if feliz or ojo<.12:
                k=-1 if feliz else 1; lc=O if g not in'PB' else '#F4ECFF'; L(c,[(ex-25,ey-4*k),(ex,ey+11*k),(ex+25,ey-4*k)],8,lc)
            else:
                e=cir(ex,ey,r); c.drawPath(cir(ex,ey,r+7),pt('#17101F')); c.drawPath(e,pt(G_['iris'])); pw=lerp(6,24,pup)*(1.15 if gran else 1); c.drawPath(cir(ex+mx*8,ey+my*7,pw,min(r-5,25)),pt('#17101F')); c.drawPath(cir(ex+mx*8-9,ey+my*7-11,7),pt('#FFFFFF')); lid=dk if g in'PB' else col
                yb=ey-r-8+(2*r+10)*(1-ojo)
                clip(c,cir(ex,ey,r+7),lambda:(c.drawPath(poli([(ex-60,ey-90),(ex+60,ey-90),(ex+60,yb+(-sg)*enojo*22+enojo*12),(ex-60,yb+sg*enojo*22+enojo*12)]),pt(lid)), L(c,[(ex-60,yb+sg*enojo*22+enojo*12),(ex+60,yb-sg*enojo*22+enojo*12)],8,'#17101F') if ojo<.97 or enojo else None))
        P(c,suave([(x0-17,26),(x0,22),(x0+17,26),(x0+5,42),(x0-5,42)]),G_['nar'],5 if g!='B' else 3,0); 
        if g=='P': c.drawPath(cir(x0-5,39,9,7),pt('#1E1926'))
        lc=O if g!='B' else '#120D18'
        if hab>.12:
            q=suave([(x0-26,54),(x0,50),(x0+26,54),(x0+20,60+30*hab),(x0,64+38*hab),(x0-20,60+30*hab)]); P(c,q,'#7A1F3D',5,0); clip(c,q,lambda:c.drawPath(cir(x0,66+38*hab,18,14),pt('#FF6F8F')))
            for sg in(-1,1): c.drawPath(poli([(x0+sg*18,54),(x0+sg*9,54),(x0+sg*13,66)]),pt('#FFFFFF'))
        elif boca=='gato': L(c,[(x0-30,50),(x0-16,60),(x0,46),(x0+16,60),(x0+30,50)],7,lc)
        elif boca=='triste': L(c,[(x0-24,64),(x0,52),(x0+24,64)],7,lc)
        elif boca=='plana': L(c,[(x0-24,58),(x0+24,58)],7,lc)
        if cach:
            for sg in(-1,1): P(c,cir(x0+sg*52,50,30*cach,26*cach),G_['l'] if g!='P' else col,5,.9)
        for sg in(-1,1):
            for i,(d,e) in enumerate(((-14,-20),(4,0),(20,20))): L(c,[(x0+sg*66,42+i*9),(x0+sg*112,40+d),(x0+sg*160,42+d+e+3*math.sin(f*.1+i))],3.5,G_['big'])
def cola(c,g,pts,w=None):
    w=w or GA[g]['fl']; col=GA[g]['o'] if g in'PB' else GA[g]['c']; n=len(pts); an=[w*.75]+[w]*(n-2)+[w*(.8 if g=='P' else .7)]; q=miembro(pts,an); P(c,q,col,8,.86)
    if g=='M':
        def an_():
            for i in range(1,n): u,v=pts[i-1],pts[i]; [c.drawPath(cir(lerp(u[0],v[0],k),lerp(u[1],v[1],k),11,w+6),pt(GA[g]['o'])) for k in(.35,.8)]
            c.drawPath(cir(*pts[-1],w*1.6),pt('#2F2733'))
        clip(c,q,an_)
def manchas(c,g,p,x0,x1,y0,y1):
    dk=GA[g]['o']; X=lambda u:lerp(x0,x1,u); Y=lambda v:lerp(y0,y1,v)
    if g=='M': clip(c,p,lambda:[c.drawPath(suave([(X(u),Y(-.1)),(X(u+.05),Y(-.1)),(X(u+.03),Y(.35)),(X(u+.05),Y(.62)),(X(u+.0),Y(.4))]),pt(dk)) for u in(.05,.2,.35,.5,.65,.8,.95)])
def pata(c,g,pts,w=30,man=1):
    col=GA[g]['c']; q=miembro(pts,[w*1.1]+[w]*(len(pts)-1)); P(c,q,col,8,.87); x,y=pts[-1]
    if g=='M':
        def r():
            for i in range(1,len(pts)): u,v=pts[i-1],pts[i]; [c.drawPath(cir(lerp(u[0],v[0],k),lerp(u[1],v[1],k),w+4,7),pt(GA[g]['o'])) for k in(.3,.7)]
        clip(c,q,r)
    P(c,suave([(x-w*1.1,y),(x-w*.6,y-w*.8),(x+w*.6,y-w*.8),(x+w*1.1,y),(x+w*.8,y+w*.75),(x-w*.8,y+w*.75)]),col,7,.9); [L(c,[(x+d*w,y+w*.25),(x+d*w,y+w*.62)],5,O if g!='B' else '#17101F') for d in(-.32,.32)]
def sentado(c,g,x,y,s=1,f=0,sx=1,izq=None,der=None,sq=0,cola_=1,**k):
    """Sentado de frente; y es el piso."""
    s*=GA[g]['s']; b=math.sin(f*.1)*3; col=GA[g]['c']; dl=.82 if g in'MB' else 1.
    with T(c,x,y,0,s*sx*(1+sq*.4),s*(1-sq)):
        t=math.sin(f*.11)*26
        if cola_: cola(c,g,[(70,-40),(170,-30),(214,-110),(190+t,-200),(226+t*1.5,-262)])
        cu=suave([(-78*dl,-300),(78*dl,-300),(112*dl,-190),(138*dl,-70),(112,0),(-112,0),(-138*dl,-70),(-112*dl,-190)]); P(c,cu,col,8,.87)
        if g=='P': clip(c,cu,lambda:(c.drawPath(suave([(70,-310),(160,-300),(170,-120),(96,-130),(60,-220)]),pt(GA[g]['o'])),c.drawPath(suave([(-160,-120),(-100,-110),(-86,-40),(-160,0)]),pt(GA[g]['o']))))
        if g=='M': clip(c,cu,lambda:[c.drawPath(suave([(sg*150,-230+i*62),(sg*150,-212+i*62),(sg*58,-196+i*62),(sg*56,-204+i*62)]),pt(GA[g]['o'])) for i in range(4) for sg in(-1,1)]+[L(c,[(-40,-262),(0,-244),(40,-262)],9,GA[g]['o'])])
        for sg in(-1,1): P(c,cir(sg*92,-22,46,26),col,7,.9)
        for q,sg in((izq,-1),(der,1)):
            if q is None: pata(c,g,[(sg*42,-170),(sg*42,-90),(sg*40,-20)],29*dl)
        cabeza(c,g,0,-372+b,1,f,**k)
        for q,sg in((izq,-1),(der,1)):
            if q is not None: pata(c,g,[(sg*62,-230),((sg*62+q[0])/2+sg*24,(-230+q[1])/2+24),q],29*dl)
def echado(c,g,x,y,s=1,f=0,sx=1,cu_=1,cae=1,**k):
    """Echado de lado: cabeza a la izquierda; y es la superficie."""
    s*=GA[g]['s']; b=math.sin(f*.06)*5; col=GA[g]['c']; hb=1 if g!='M' else .88
    with T(c,x,y,0,s*sx,s):
        cola(c,g,[(300,-60),(372,-40),(392,40),(376+math.sin(f*.09)*16,120),(400+math.sin(f*.09)*30,180)] if cae else [(300,-50),(380,-30),(400,-10),(330,-6),(240,-14)])
        cu=suave([(-60,-10),(-70,-120),(20,-170-b),(150,-180-b*1.4),(280,-160-b),(336,-90),(320,-8),(140,4)]); P(c,cu,col,8,.87)
        if g=='P': clip(c,cu,lambda:(c.drawPath(suave([(20,-200),(150,-210),(160,-90),(90,-60),(30,-100)]),pt(GA[g]['o'])),c.drawPath(suave([(250,-200),(360,-180),(360,0),(290,-20),(240,-100)]),pt(GA[g]['o']))))
        manchas(c,g,cu,-20,320,-190,0)
        P(c,suave([(190,0),(180,-70),(240,-112),(310,-80),(322,0)]),col,7,.9)
        if cae: pata(c,g,[(-20,-50),(-40,0),(-46,52)],27); pata(c,g,[(66,-50),(78,0),(74,56)],27)
        else: pata(c,g,[(40,-40),(-20,-18),(-90,-14)],25); pata(c,g,[(90,-40),(60,-18),(20,-12)],25)
        cabeza(c,g,-46,-140+b*.6,.98,f,**k)
def corre(c,g,x,y,s=1,f=0,sx=1,**k):
    """Corriendo hacia la derecha; y es el piso."""
    s*=GA[g]['s']; p=f*.9; br=math.sin(p)*14; col=GA[g]['c']
    with T(c,x,y-26-abs(math.sin(p))*26,math.cos(p)*5,s*sx,s):
        cola(c,g,[(-150,-170),(-240,-200),(-320,-180+br),(-390,-230-br)])
        for i,(bx,ph) in enumerate(((-110,0),(90,2.6),(-140,.7),(60,3.3))): a=math.sin(p+ph); pata(c,g,[(bx,-110),(bx+a*50,-60),(bx+a*110,-22-max(0,math.cos(p+ph))*30)],24)
        cu=suave([(-180,-150),(-120,-216),(0,-206-br),(110,-220),(160,-150),(100,-84),(-20,-78),(-140,-84)]); P(c,cu,col,8,.86)
        if g=='P': clip(c,cu,lambda:(c.drawPath(suave([(-200,-230),(-90,-230),(-100,-120),(-200,-90)]),pt(GA[g]['o'])),c.drawPath(suave([(10,-240),(110,-240),(80,-140),(10,-150)]),pt(GA[g]['o']))))
        manchas(c,g,cu,-160,130,-220,-70); cabeza(c,g,176,-236,.94,f,**k)
# ------------------------------------------------------------ la casa
def _pared():
    a=np.zeros((1500,1500,4),np.uint8); a[...,3]=255; c=skia.Surface(a,colorType=skia.kRGBA_8888_ColorType).getCanvas(); c.clear(hx('#E9DAC4')); r=random.Random(4); y=0
    while y<1500:
        h=r.choice((26,34,44)); x=-r.uniform(0,150)
        while x<1500:
            w=r.uniform(90,300); col=r.choice(('#EADCC6','#E2D0B4','#DCC5A2','#EFE4D2','#C9A67E','#B9835C','#B5AAA4','#E6D6BE')); c.drawPath(rect(x+2,y+2,x+w-2,y+h-2,5),pt(col)); c.drawPath(rect(x+6,y+h-8,x+w-6,y+h-3,2),pt(osc(col,.9))); x+=w
        y+=h
    for v in(500,1000): c.drawRect(skia.Rect.MakeLTRB(v-3,0,v+3,1500),pt('#FBF4E8')); c.drawRect(skia.Rect.MakeLTRB(0,v-3,1500,v+3),pt('#FBF4E8'))
    c.drawRect(skia.Rect.MakeWH(1500,1500),pt('#FFF3E0',al=70)); return skia.Image.fromarray(a.copy(),colorType=skia.kRGBA_8888_ColorType)
PARED=_pared()
def sala(c,f,ventana=1):
    c.drawImage(PARED,-210,-40); c.drawRect(skia.Rect.MakeLTRB(-600,-900,1700,-38),pt('#F6E7D2')); c.drawRect(skia.Rect.MakeLTRB(-600,1450,1700,1484),pt('#FFF8EC')); c.drawRect(skia.Rect.MakeLTRB(-600,1484,1700,2600),pt('#C98F62'))
    for i in range(7): c.drawRect(skia.Rect.MakeLTRB(-600,1484+i*92,1700,1490+i*92),pt('#B27A50')); [c.drawRect(skia.Rect.MakeLTRB(x,1484+i*92,x+6,1576+i*92),pt('#B27A50')) for x in range(-500+(i%2)*170,1600,340)]
    if ventana:
        P(c,rect(60,330,380,760,16),'#FFFFFF',8,.9); c.drawPath(rect(84,354,356,736,8),pt('#8FD3F5')); c.drawPath(cir(290,430,38),pt('#FFE27A')); [c.drawPath(cir(120+((f*.3+i*150)%330)-40,560+i*56,46,18),pt('#FFFFFF')) for i in range(0)]; c.drawPath(suave([(84,736),(84,640),(150,600),(230,660),(300,620),(356,680),(356,736)]),pt('#7DBB6B')); L(c,[(220,354),(220,736)],12,'#FFFFFF'); L(c,[(84,545),(356,545)],12,'#FFFFFF')
    c.drawPath(cir(420,1700,430,120),pt('#E8637E')); c.drawPath(cir(420,1700,370,94),pt('#F58FA2')); c.drawPath(cir(420,1700,280,66),pt('#E8637E'))
PEL='#A9A4B4'
def peludo(x0,y0,x1,y1):
    n=int((x1-x0)/44); return suave([(lerp(x0,x1,i/n),y0+(6 if i%2 else -6)) for i in range(n+1)]+[(x1+14,(y0+y1)/2)]+[(lerp(x1,x0,i/n),y1+(6 if i%2 else -6)) for i in range(n+1)]+[(x0-14,(y0+y1)/2)])
def torre_atras(c,f):
    P(c,rect(430,1230,950,1560,30),PEL,9,.88); P(c,suave([(560,1560),(556,1400),(630,1320),(750,1320),(824,1400),(820,1560)]),'#4A4358',7,0); P(c,rect(400,1200,980,1246,20),osc(PEL,1.0),9,.9)
    P(c,rect(500,960,570,1204),PEL,8,.85); P(c,rect(810,960,880,1204),'#3B3546',8,.85); [L(c,[(814,976+i*15),(876,980+i*15)],4,'#5A5268') for i in range(15)]
    a=math.sin(f*.08)*10; L(c,[(690,960),(690+a,1060)],6); P(c,cir(690+a*1.2,1086,34),'#C6C0D2',7,.88)
def torre_frente(c,f,letrero=1):
    P(c,peludo(410,884,970,970),'#BDB7C9',9,.88)
def placa(c):
    P(c,rect(585,1252,795,1312,12),'#FFC83D',7,.9); texto(c,'KITTY',52,690,1301,O)
def pelota(c,x,y,a=0,r=44):
    with T(c,x,y,a): P(c,cir(0,0,r),'#FF5F7E',7,.85); L(c,[(-r*.9,-6),(0,10),(r*.9,-6)],8,'#FFF0A0')
def zzz(c,x,y,f):
    for i in range(3): t=(f*.011+i/3)%1; texto(c,'Z',int(40+50*t),x+90*t+math.sin(t*7)*14,y-210*t,'#FFFFFF',F7,O,14) if t>.05 else 0
def etiqueta(c,n,d_,col,k,y=1330,x=540):
    if k<=0: return
    with T(c,x,y,-3,k): P(c,rect(-370,-105,370,105,34),col,10,.9); texto(c,n,112,0,6,'#FFFFFF',F7,O,18); texto(c,d_,50,0,74,'#FFFFFF')
def estrellas(c,x,y,f):
    for i in range(5): a=f*.2+i*1.257; q=[(x+120*math.cos(a)+(20 if j%2==0 else 9)*math.sin(j*math.pi/5),y+30*math.sin(a)-(20 if j%2==0 else 9)*math.cos(j*math.pi/5)) for j in range(10)]; P(c,poli(q),'#FFE14A',4,0)
def corazon(c,x,y,s,al=1): q=suave([(0,30),(-34,-4),(-30,-30),(-10,-32),(0,-16),(10,-32),(30,-30),(34,-4)]); c.save(); c.translate(x,y); c.scale(s,s); P(c,q,'#FF4F78',6,.88); c.restore()
CAM=[('#7DB98A',0),('#F1E3C8',0),('#F6EAD6',0),('#7FDCC0',0),('#6F84B8',0),('#EDE6E0',0),('#8FBDE6',0)]; GAN=('#FF9A6B','#E2443E','#45BEDB','#2F9A7A','#2B2433','#FFFFFF','#7A5BC0')
def closet(c,f,sac=0):
    c.drawRect(skia.Rect.MakeLTRB(-600,-900,1700,2600),pt('#BFA793')); c.drawRect(skia.Rect.MakeLTRB(-600,1500,1700,2600),pt('#A9764E')); c.drawRect(skia.Rect.MakeLTRB(-600,1488,1700,1506),pt('#8A5D3C'))
    P(c,rect(-100,730,1200,758),'#D7DCE6',7,.8)
def ropa(c,f,sac=0):
    for i in range(9):
        x=-10+i*135; col=CAM[i%7][0]; a=math.sin(f*.9+i)*5*sac*(1 if 2<=i<=6 else .3)
        with T(c,x,744,a):
            L(c,[(0,34),(0,4),(14,-16),(0,-30),(-14,-16)],11,O); L(c,[(0,34),(0,4),(14,-16),(0,-30),(-14,-16)],5,GAN[i%7]); q=suave([(-20,36),(20,36),(78,76),(96,250),(88,480),(-88,480),(-96,250),(-78,76)]); P(c,q,col,7,.86)
            if i%7==0: clip(c,q,lambda:[L(c,[(-100+j*26,30),(-100+j*26,490)],4,'#5E9A6C') for j in range(9)]+[L(c,[(-100,50+j*26),(100,50+j*26)],4,'#5E9A6C') for j in range(18)])
            L(c,[(-20,40),(0,74),(20,40)],7); L(c,[(0,74),(0,470)],5,osc(col,.78)); [c.drawPath(cir(9,130+j*90,6),pt('#FFFFFF')) for j in range(4)]
# ------------------------------------------------------------ guion
VOZ=[]
def d(a,b,q,n): VOZ.append((a,b,q,n))
d(88,128,'K',6); d(226,250,'P',3); d(270,282,'K',1); d(306,332,'P',4); d(344,356,'K',1)
d(438,474,'K',7); d(498,532,'P',6); d(570,584,'K',1)
d(706,740,'M',7); d(768,796,'P',4); d(814,846,'M',4)
d(914,950,'P',6); d(1002,1034,'B',4); d(1098,1138,'P',6)
d(1192,1236,'P',7); d(1266,1290,'K',4); d(1318,1356,'M',6)
d(1502,1526,'M',3); d(1548,1578,'P',5); d(1632,1682,'K',9); d(1704,1740,'T',2)
def H_(f,q): return max([0]+[.3+.7*abs(math.sin((f-a)/(b-a)*n*math.pi)) for a,b,k,n in VOZ if (k==q or k=='T') and a<=f<b])
G=lambda f,a,b:rebote(f,a,7)*(1-sm(f,b-4,4)) if a<=f<b else 0
pes=lambda f,o=1,k=0:.05 if (f+k)%89 in(0,1,2,3) else o
CK,CP,CM,CB='#8E6BFF','#3FC7B4','#FF8A3C','#FF5F7E'
def cuadro(c,f):
    hK,hP,hM,hB=[H_(f,q) for q in'KPMB']
    if f<420:                                                          # 1 y 2 · la siesta y Pancho
        q=sm(f,0,170); golpe=f>=392; c.save(); z=lerp(1.12,1.0,sm(f,176,34)) if f>=90 else lerp(1.0,1.12,sm(f,20,60)); camara(c,lerp(540,600,(z-1)/.12),lerp(960,900,(z-1)/.12),z,f,16*(392<=f<404)); sala(c,f); torre_atras(c,f); placa(c)
        if f<130: o=lerp(.75,.4,sm(f,60,60))
        elif f<266: o=0
        elif f<300: o=.42
        elif f<340: o=0
        elif f<364: o=.42
        else: o=0
        torre_frente(c,f); echado(c,'K',540,908+(6 if golpe else 0),1.0,f,ojo=1 if golpe else o,gran=golpe and f<404,mx=-.8 if f>=266 and o else 0,my=.6 if f>=266 and o else 0,hab=hK,a=(-12*(1-sm(f,392,16)) if golpe else 0),enojo=sm(f,404,8) if golpe else 0,boca='plana' if f>=266 else 'gato',pup=.3 if golpe else .5)
        if 130<=f<392 and not(262<f<300 or 338<f<368): zzz(c,560,620,f)
        if f>=180:
            en=cl((f-180)/34)
            if en<1: corre(c,'P',lerp(-300,235,en),1720,.9,f)
            else: tir=sm(f,372,8)*(1-sm(f,386,10)); sentado(c,'P',235,1720,.92,f,sq=.06*math.sin(cl((f-214)/14)*math.pi),ojo=pes(f),mx=.8,my=-.6,pup=.9,hab=hP,boca='gato' if f<368 else 'gato',ore=.5*golpe,der=(170,lerp(-120,-330,tir)) if f>=214 and f<392 else None,gran=golpe)
            if f<376: bx=lerp(-200,430,en); pelota(c,bx,1690-abs(math.sin(f*.28))*(110 if en<1 or 300>f>250 else 60),f*8)
            else:
                t=(f-376)/16
                if t<=1: pelota(c,lerp(430,500,t),lerp(1600,700,t)-160*math.sin(t*math.pi),f*20)
                else: u=(f-392)/28; pelota(c,500-520*u,700+1000*u*u-120*u,f*20)
        if golpe: estrellas(c,495,590,f)
        c.restore(); k=G(f,6,76)
        if k>0:
            with T(c,540,1390,-3,k): P(c,rect(-440,-150,440,150,44),'#FF5F7E',10,.9); texto(c,'PUROS GATOS',122,0,0,'#FFFFFF',F7,O,18); texto(c,'Cap. 1: La siesta de Kitty',60,0,92,'#FFF0A0')
        globo(c,['Por fin…','mi siesta.'],560,440,480,620,G(f,84,146),78); etiqueta(c,'KITTY','el mayor · experto en siestas',CK,G(f,100,176),1400)
        etiqueta(c,'PANCHO','el travieso · 0 % de paciencia',CP,G(f,222,300),1130,470) if 0 else None
        globo(c,['¿Jugamos?'],330,1010,240,1240,G(f,222,262),78); globo(c,['No.'],560,450,490,650,G(f,266,298),96); globo(c,['¿Y ahora?'],330,1010,240,1240,G(f,302,338),78); globo(c,['No.'],560,450,490,650,G(f,342,370),96)
    elif f<640:                                                        # 3 · el duelo
        if f<546:
            c.drawRect(skia.Rect.MakeWH(W,H),pt('#F2A03C')); 
            for j,(g,y0,y1,col) in enumerate((('K',0,955,'#8E6BFF'),('P',965,1920,'#3FC7B4'))):
                en=1-(1-cl((f-420)/9))**3; c.save(); c.clipRect(skia.Rect.MakeLTRB(0,y0,W,y1)); c.translate((1-en)*(1100 if j else -1100),0); c.drawRect(skia.Rect.MakeLTRB(0,y0,W,y1),pt(col))
                for i in range(14): v=(i*173+f*(38 if j else -38))%1500-200; c.drawPath(rect(v,y0+60+i*64,v+260,y0+72+i*64,6),pt(osc(col,.88)))
                cabeza(c,g,540,y0+640,2.9+.1*sm(f,430,110),f,ojo=.78,enojo=.8,pup=.12,mx=(.3 if j==0 else -.3),hab=(hK if j==0 else hP)*.8,boca='plana'); c.restore()
            c.drawRect(skia.Rect.MakeLTRB(0,948,W,972),pt(O)); globo(c,['Esta torre es mía.'],540,300,540,500,G(f,434,488),84); globo(c,['¿Tiene tu nombre?'],540,1180,540,1400,G(f,494,544),84)
        elif f<600:
            c.save(); z=sm(f,548,14); camara(c,lerp(620,680,z),lerp(1100,1170,z),lerp(1.1,1.75,z)); sala(c,f); torre_atras(c,f); placa(c); torre_frente(c,f); echado(c,'K',540,908,1,f,ojo=.6,enojo=.3,hab=hK,boca='plana',mx=-.5,my=.8)
            if f>562: r=70+10*math.sin(f*.5); [L(c,[(690+math.cos(a)*(r+90)*1.25,1282+math.sin(a)*r),(690+math.cos(a)*(r+130)*1.25,1282+math.sin(a)*(r+36))],10,'#FFE14A') for a in [i*math.pi/6 for i in range(12)]]
            c.restore(); globo(c,['Sí.'],800,330,330,400,G(f,566,600),120)
        else:
            c.save(); camara(c,300,1450,1.7+.05*sm(f,600,40)); sala(c,f); sentado(c,'P',300,1720,.92,f,ojo=.95,pup=.4,boca='plana',mx=.7 if f<618 else -.5,my=-.5 if f<618 else 0,ore=.8*sm(f,612,8)); c.restore()
    elif f<900:                                                        # 4 · Moni
        c.save(); camara(c,540,960,1.0,f,14*(812<=f<830)+5*(f<690)); sala(c,f); torre_atras(c,f); placa(c); torre_frente(c,f); echado(c,'K',540,908,1,f,ojo=pes(f,.6),mx=.0 if f>690 else math.sin(f*.3),my=.7,feliz=700<f<858,boca='gato')
        ab=764<=f<812; tr=f>=858; sentado(c,'P',215 if f>=690 else 215,1720,.88,f,ojo=pes(f,.9 if not tr else .6,30),mx=.7 if f>=690 else math.sin(f*.3),pup=.9 if ab else .4,hab=hP,boca='triste' if tr else ('gato' if ab else 'plana'),ore=.9*(812<=f)+0,izq=(-190,-290) if ab else None,der=(190,-290) if ab else None)
        def migas(x,y,n=8): [c.drawPath(cir(x-60*i+math.sin(i*5)*20,y-abs(math.sin(f*.5+i))*70,9),pt('#8A5230')) for i in range(n)]
        if f<690:
            t=f-640; sd=1 if t<17 or t>=34 else -1; u=(t%17)/17
            if t<34: x=lerp(-500,1580,u) if sd>0 else lerp(1580,-500,u)
            else: x=lerp(-500,600,1-(1-cl((t-34)/14))**2)
            for i in range(6): L(c,[(x-sd*(260+i*20),1500+i*34),(x-sd*(560+i*50),1500+i*34)],8,'#FFFFFF')
            corre(c,'M',x,1740,1.0,f,sd,cach=1,gran=1); migas(x-sd*200,1690)
        elif f<858: gr=812<=f<850; sentado(c,'M',620,1750,1.0,f,ojo=pes(f),gran=gr,cach=1-.6*sm(f,752,20),hab=hM,mx=-.8,enojo=.55 if not ab else .1,pup=.35,sq=.1*math.sin(cl((f-690)/10)*math.pi)-.05*gr,boca='plana',izq=(-150,-330) if gr else None,ore=.4*gr)
        else:
            u=(f-858)/16
            if u<1: x=lerp(620,1600,u*u); corre(c,'M',x,1750,1.0,f,1,cach=.4); migas(x-200,1700,5)
            for i in range(6): t=(f-858)/26; t<1 and c.drawPath(cir(560+i*50-60*t,1700-60*t*(i%3),30+30*t),pt('#FFFFFF',al=int(190*(1-t))))
        c.restore(); globo(c,['¡Con mi hermano','no te metas!'],590,1040,620,1290,G(f,702,758),70); etiqueta(c,'MONI','el torbellino · come y corre',CM,G(f,700,764),400) if 0 else None
        globo(c,['¿Un abrazo?'],380,1090,225,1290,G(f,764,810),78); globo(c,['¡SIN ABRAZOS!'],540,1080,620,1290,G(f,812,856),112,'#FF8A3C','#FFFFFF',1,f)
    elif f<1170:                                                       # 5 · el clóset y Kibi
        sac=(962<=f<1000); c.save(); camara(c,540,lerp(1000,960,sm(f,900,60)),1.04); closet(c,f); sal=rebote(f,985,9); salto=cl((f-1056)/20)
        if f>=985 and f<1056: 
            with T(c,560,0): 
                for px in(-70,74): pata(c,'B',[(px*.8,760),(px,860),(px*1.2,lerp(760,930,sal))],25)
        if f>=985 and f<1056: P(c,suave([(560-80,790),(560-90,700),(560+20,lerp(760,650,sal)),(560+130,700),(560+120,800)]),GA['B']['c'],8,.86)
        ropa(c,f,1 if sac else .15)
        if 985<=f<1056:
            for px in(-84,92): pata(c,'B',[(560+px*.8,740),(560+px,830),(560+px*1.1,900)],25)
            cabeza(c,'B',560,lerp(900,690,sal),1.02,f,a=math.sin(f*.15)*5,ojo=pes(f),pup=1,my=.8,hab=hB)
        abz=f>=1076; ap=-.12*math.sin(cl((f-1076)/12)*math.pi); sentado(c,'P',400,1740,1.0,f,ojo=pes(f,.6 if f<985 else 1),my=.7 if f<962 else (-.9 if not abz else 0),mx=.5 if 962<=f<1076 else 0,boca='triste' if f<985 else 'gato',hab=hP,feliz=1076<=f<1096 or f>1142,ore=.9*(f<962),sq=-ap,pup=.8)
        if 1056<=f<1076: t=salto; corre(c,'B',lerp(560,640,t),lerp(1000,1720,t*t)-120*math.sin(t*math.pi),1.1,f,-1,feliz=1)
        if abz:
            sentado(c,'B',610,1750,1.15,f,-1 if 0 else 1,feliz=1,a=-14,izq=(-215,-250),sq=-ap*.8)
            for i in range(6): t=((f-1076)*.017+i/6)%1; (f-1076)*.017+i/6>=.17*0 and t<.95 and corazon(c,430+i*44+math.sin(t*6+i)*20,1290-330*t,(.5+.7*t)*(1 if t<.8 else (1-t)*5))
        c.restore(); globo(c,['Nadie quiere','jugar…'],420,1010 if 0 else 1060,400,1240,G(f,910,958),74); globo(c,['¡Yo sí, hermano!'],540,380,560,500,G(f,998,1052),80); etiqueta(c,'KIBI','el bebé · abrazos gratis',CB,0)
        globo(c,['Ven… tengo','una idea.'],330,960,390,1230,G(f,1096,1158),74) if f<1170 else 0
    elif f<1380:                                                       # 6 · todos a la torre
        c.save(); z=sm(f,1170,190); camara(c,lerp(620,600,z),lerp(890,940,z),lerp(1.08,1.02,z)); sala(c,f); tar=sm(f,1240,130); torre_atras(c,f); placa(c)
        sentado(c,'B',850,900,.92,f,cola_=0,ojo=pes(f,.8) if f<1300 else 0,feliz=1180<f<1262,hab=0,mx=-.6); sentado(c,'P',690,900,.78,f,cola_=0,ojo=pes(f,.7,20) if f<1300 else 0,hab=hP,mx=-.6,my=.4); torre_frente(c,f)
        echado(c,'K',500,912,.98,f,ojo=(.95 if f<1262 else .5) if f<1300 else 0,gran=f<1190,mx=.8 if f<1262 else 0,my=-.6 if f<1262 else 0,hab=hK,boca='plana' if f<1262 else 'gato',pup=.3)
        if f>=1304: en=cl((f-1304)/10); sentado(c,'M',lerp(-240,190,en),1740,.95,f,ojo=pes(f,.7) if f<1362 else 0,hab=hM,mx=.4,boca='plana')
        if f>=1300: zzz(c,560,500,f)
        c.restore(); c.drawRect(skia.Rect.MakeWH(W,H),pt('#FF8A3C',al=int(60*tar)))
        globo(c,['Ya no quiero jugar.','Quiero dormir.'],560,320,690,500,G(f,1190,1244),70); globo(c,['…Está bien.'],270,560,420,740,G(f,1262,1304),78); globo(c,['Yo aquí, a un','metro. Gracias.'],360,1040,220,1210,G(f,1316,1370),68)
    elif f<1430:                                                       # 7 · reloj
        c.drawRect(skia.Rect.MakeWH(W,H),pt('#1A1440')); r=random.Random(3); [c.drawPath(cir(r.uniform(0,W),r.uniform(0,H),r.uniform(2,6)),pt('#FFF4D0',al=int(130+120*math.sin(f*.1+i)))) for i in range(70)]
        with T(c,540,860,math.sin(f*1.5)*3*(f>1405),rebote(f,1380,9)): P(c,rect(-380,-190,380,190,50),'#3A2F6B',12,.85); c.drawPath(rect(-330,-140,330,140,30),pt('#120C2A')); texto(c,'5:00',250,0,88,'#FF5F7E')
        texto(c,'de la mañana',90,540,1200,'#FFFFFF',F7,O,22)
    else:                                                              # 8 · así te despiertan
        lz=sm(f,1488,14); c.drawRect(skia.Rect.MakeWH(W,H),pt('#F1E4D2')); c.drawPath(cir(540,860,330),pt('#FFF6E4')); P(c,cir(540,700,90),'#FFFFFF',7,.92); gr=1704<=f<1742; tem=(lambda k:random.Random(f*5+k).uniform(-9,9)*gr)
        OR=[('K',540,740,1.4,(540,-200),-2),('M',255,1120,1.36,(-260,1330),12),('B',835,1070,1.4,(1340,1300),-14),('P',545,1440,1.5,(545,2150),3)]; AP={'K':1436,'M':1448,'B':1460,'P':1472}
        if lz>0:
            for g,x,y,s,q,a in OR: P(c,miembro([(x,y),((x+q[0])/2,(y+q[1])/2),q],[115*s*GA[g]['s'],150*s*GA[g]['s'],190*s*GA[g]['s']]),GA[g]['o'] if g=='P' and 0 else GA[g]['c'],8,.87)
        for i,(g,x,y,s,_,a) in enumerate(OR):
            hb={'K':hK,'M':hM,'P':hP,'B':hB}[g]; en=rebote(f,AP[g],8)
            if en<=0: continue
            w=GA[g]['s']
            cabeza(c,g,x+tem(i),y+tem(i+9)+(1-en)*60,s*(.92+.08*w),f,a=a+math.sin(f*.05+i)*3,ojo=pes(f,1,i*17),pup=.95,hab=hb,mx=0,my=.3,cach=.4*(g=='M'),boca='gato' if g!='K' else 'plana')
        if f<1504:                                                     # a oscuras, solo ojos
            c.drawRect(skia.Rect.MakeWH(W,H),pt('#0D0820',al=int(250*(1-lz))))
            for i,(g,x,y,s,_,a) in enumerate(OR):
                en=rebote(f,AP[g],8)
                if en>0 and lz<1:
                    with T(c,x,y+(1-en)*60,a+math.sin(f*.05+i)*3,s*(.92+.08*GA[g]['s'])): [(c.drawPath(cir(sg*56,-12,32,32*en),pt(GA[g]['iris'],al=int(255*(1-lz)))),c.drawPath(cir(sg*56,-10,22,24*en),pt('#17101F',al=int(255*(1-lz))))) for sg in(-1,1)]
        for t0 in(1590,1602,1614):
            if t0-6<=f<t0+6: u=1-abs(f-t0)/6; pata(c,'P',[(1010,2100),(900,1750),(lerp(760,590,u),lerp(1700,1000,u))],lerp(60,120,u))
        globo(c,['¿Respira?'],235,745,255,960,G(f,1500,1542),80); globo(c,['Pícale la cara.'],545,1100,545,1250,G(f,1546,1588),80); globo(c,['Humano…','¿y mi desayuno?'],540,330,540,590,G(f,1630,1698),84); globo(c,['¡¡MIAU!!'],540,350,540,600,G(f,1704,1746),170,'#FF5F7E','#FFFFFF',1,f)
        if f>=1750:
            with T(c,540,360,-3,rebote(f,1750,9)): P(c,rect(-440,-120,440,130,44),'#FF5F7E',10,.9); texto(c,'Continuará…',140,0,42,'#FFFFFF',F7,O,22)
    # nombres de presentación
    if 222<=f<300: etiqueta(c,'PANCHO','el travieso · ¿jugamos?',CP,.8*G(f,226,300),1400,725)
    if 700<=f<764: etiqueta(c,'MONI','el torbellino · come y corre',CM,G(f,700,762),400)
    if 1004<=f<1070: etiqueta(c,'KIBI','el bebé · abrazos gratis',CB,G(f,1004,1056),1130)
def hacer(f):
    a=np.zeros((H,W,4),np.uint8); a[...,3]=255; c=skia.Surface(a,colorType=skia.kRGBA_8888_ColorType).getCanvas(); cuadro(c,f); return a
if __name__=='__main__':
    if sys.argv[1]=='t':
        import subprocess; i,n=int(sys.argv[2]),int(sys.argv[3]); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r','30','-i','-','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p',str(S/f'ga{i}.mp4')],stdin=subprocess.PIPE)
        for f in range(NF*i//n,NF*(i+1)//n): p.stdin.write(hacer(f).tobytes())
        p.stdin.close(); assert p.wait()==0
    else:
        I=[cv2.putText(cv2.resize(cv2.cvtColor(hacer(int(x)),cv2.COLOR_RGBA2BGR),(290,516),interpolation=cv2.INTER_AREA),x,(5,18),0,.5,(0,0,255),2) for x in sys.argv[2:]]
        while len(I)%8: I.append(I[0]*0)
        cv2.imwrite(str(S/'gp.jpg'),np.vstack([np.hstack(I[i:i+8]) for i in range(0,len(I),8)]))
