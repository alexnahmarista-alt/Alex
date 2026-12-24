"""El baño: lavabo, mano del humano, cepillo, tina con cortina, gorro y pato."""
from gatos import *
BEI='#F1E6D2'
def azulejo(c,col,junta,t=120,y1=1600):
    c.drawRect(skia.Rect.MakeLTRB(-600,-900,1700,y1),pt(col))
    for i in range(-5,15): c.drawRect(skia.Rect.MakeLTRB(i*t-3,-900,i*t+3,y1),pt(junta))
    for j in range(-6,14): c.drawRect(skia.Rect.MakeLTRB(-600,j*t+30,1700,j*t+36),pt(junta))
    for i,j in((1,3),(6,8),(3,9),(8,2),(0,7),(7,5)): c.drawPath(rect(i*t+10,j*t+46,i*t+t-10,j*t+t+22,6),pt(osc(col,.96)))
def bano(c,f):
    azulejo(c,'#F0D9D0','#FBEFEA'); c.drawRect(skia.Rect.MakeLTRB(-600,1600,1700,2700),pt('#B79C86'))
    for j in range(7):
        for i in range(-3,9): x=i*170+(j%2)*85; y=1690+j*92; c.drawPath(poli([(x-78,y),(x,y-84),(x+78,y),(x,y+84)]),pt('#CDB49C')); c.drawPath(poli([(x-46,y),(x,y-50),(x+46,y),(x,y+50)]),pt('#A98C75'))
    c.drawRect(skia.Rect.MakeLTRB(-600,1580,1700,1604),pt('#FBF4EC'))
    P(c,rect(300,300,780,740,40),'#D9A866',9,.86); c.drawPath(rect(330,330,750,710,24),pt('#CBE9F2')); clip(c,rect(330,330,750,710,24),lambda:[c.drawPath(poli([(x,760),(x+70,760),(x+330,280),(x+260,280)]),pt('#E6F6FA')) for x in(300,430)])
    P(c,rect(795,1090,1030,1400,24),BEI,9,.9); P(c,rect(850,1130,890,1150,8),'#D7DCE6',5,.8)      # taza
    P(c,suave([(790,1420),(1040,1420),(1020,1560),(960,1640),(970,1740),(850,1740),(860,1640),(806,1560)]),BEI,9,.88); P(c,rect(770,1390,1060,1430,20),'#FBF4E6',9,.9)
def lavabo_atras(c,f,agua=0):
    c.drawPath(rect(90,1080,860,1130,30),pt(O)); c.drawPath(rect(98,1088,852,1130,24),pt(osc(BEI,.93)))
    q=[(235,1120),(235,860),(250,760),(330,700),(420,716),(456,790)]; c.drawPath(linea(q),pt(O,56)); c.drawPath(linea(q),pt('#B9C2D0',38)); c.drawPath(linea([(226,1100),(226,860),(242,760),(326,694)]),pt('#EEF2F8',9)); P(c,rect(420,780,492,816,10),'#9AA5B6',7,.85)
def manija(c,a=0):
    with T(c,235,1062,a): P(c,rect(-74,-15,74,15,14),'#D7DCE6',7,.82); P(c,cir(0,0,25),'#EEF2F8',6,.86)
def lavabo_frente(c,nombre=0):
    P(c,suave([(130,1160),(820,1160),(800,1290),(690,1400),(480,1430),(270,1400),(150,1290)]),BEI,9,.88); P(c,rect(80,1112,870,1184,34),'#FBF4E6',9,.92)
    P(c,suave([(380,1426),(570,1426),(556,1560),(600,1750),(350,1750),(394,1560)]),BEI,9,.88)
    if nombre>0:
        with T(c,480,1290,-4,nombre): P(c,rect(-190,-56,190,56,8),'#FFF27A',7,.93); texto(c,'PANCHO',84,0,30,O); [P(c,rect(sg*190-34,-70,sg*190+34,-36,4),'#D8E6EE',4,0) for sg in(-1,1)]
def pancho(c,f,x=490,y=965,liq=0,**k):
    """Pancho acostado dentro del lavabo (va entre atrás y frente)."""
    s=liq*70; cu=suave([(270,1170),(300-s*.4,1030+s*.6),(420,960+s),(600,950+s),(760+s*.4,1010+s*.6),(810,1170)]); P(c,cu,GA['P']['c'],8,.88); clip(c,cu,lambda:(c.drawPath(suave([(610,900),(760,940),(840,1060),(720,1130),(620,1060)]),pt(GA['P']['o'])),c.drawPath(suave([(250,980),(350,960),(370,1080),(260,1190)]),pt(GA['P']['o']))))
def pancho_frente(c,f,x=490,y=965,liq=0,col=1,**k):
    if liq>.02: 
        q=suave([(290,1100),(420,1075),(620,1075),(740,1100),(748,1180+130*liq),(700,1200+210*liq),(650,1190+90*liq),(590,1190+170*liq),(520,1190+260*liq),(450,1190+110*liq),(390,1190+190*liq),(320,1180+100*liq)]); P(c,q,GA['P']['c'],8,.9)
    if col: cola(c,'P',[(770,1080),(850,1130),(872,1260),(850+math.sin(f*.1)*24,1350),(880+math.sin(f*.1)*44,1420)],46)
    if liq<.3: [pata(c,'P',[(x+sg*96,1070),(x+sg*104,1110),(x+sg*106,1160)],31) for sg in(-1,1)]
    cabeza(c,'P',x,y+liq*75+math.sin(f*.07)*3,1.12,f,**k)
def cepillo(c,x,y,a=0,s=1):
    with T(c,x,y,a,s): P(c,rect(-13,-190,13,130,12),'#3FC7B4',7,.85); P(c,rect(-42,-192,-10,-108,8),'#FFFFFF',6,.88); [L(c,[(-40,-176+i*20),(-14,-176+i*20)],3,'#B9D4E6') for i in range(4)]
PIEL='#EDBE94'
def mano(c,x,y,f=0,cep=1,dedo=0,a=0,caida=0):
    with T(c,x,y+math.sin(f*.12)*5,a):
        q=miembro([(760,-190),(400,-90),(170,-16)],[120,104,92]); P(c,q,'#6FA8E8',9,.86); clip(c,q,lambda:[L(c,[(200+i*90,-260),(150+i*90,120)],20,'#FFFFFF') for i in range(7)]); P(c,miembro([(190,-24),(110,-6)],[58,54]),PIEL,8,.87)
        if cep: cepillo(c,10,-10,-8+70*caida)
        P(c,suave([(-62,-50),(10,-74),(92,-60),(118,0),(92,62),(10,74),(-60,56),(-76,4)]),PIEL,8,.88)
        if dedo: P(c,miembro([(10,-36),(-80,-34),(-150,-26)],[28,26,24]),PIEL,8,.88); c.drawPath(cir(0,-34,30,24),pt(PIEL))
        for i in range(1 if dedo else 0,3): L(c,[(-68,-20+i*28),(-8,-20+i*28)],7)
        P(c,miembro([(80,-52),(24,-62),(-26,-40)],[27,25,23]),PIEL,7,.9) if not dedo else None
def espuma(c,xs,y,f,r=40):
    for i,x in enumerate(xs): rr=r*(.75+.35*((i*37)%10)/10); P(c,cir(x,y+math.sin(f*.07+i)*5-(i%3)*10,rr),'#F4FBFF',5,.94)
def burbujas(c,f,x0,x1,y,n=10):
    for i in range(n): t=(f*.012+i/n)%1; x=lerp(x0,x1,(i*.618)%1)+math.sin(f*.05+i)*20; c.drawPath(cir(x,y-420*t,10+i%4*7),pt('#BFE9FA',al=int(170*(1-t)))); c.drawPath(cir(x-4,y-420*t-5,4),pt('#FFFFFF',al=int(255*(1-t))))
def cortina(c,u,f):
    L(c,[(-50,300),(1130,300)],34); L(c,[(-50,300),(1130,300)],20,'#D7DCE6')
    for sg in(-1,1):
        w=lerp(545,120,u); x0,x1=(0-20,w) if sg<0 else (1080-w,1100); n=6; dw=(x1-x0)/n
        q=skia.Path(); q.moveTo(x0,310); q.lineTo(x1,310)
        q.lineTo(x1+math.sin(f*.1)*6,1640); [q.quadTo(x1-(i+.5)*dw,1680,x1-(i+1)*dw,1640) for i in range(n)]; q.close(); P(c,q,'#FF8FA8',9,.9)
        def pl():
            for i in range(n): c.drawPath(rect(x0+(i+.7)*dw,310,x0+(i+1)*dw,1700),pt('#E8708C',al=130))
            for i in range(n*2):
                for j in range(9): c.drawPath(cir(x0+(i+.5)*dw/2*1.0,400+j*150+(i%2)*75,15*(.45+.55*(1-u)),15),pt('#FFF0A0'))
        clip(c,q,pl)
        for i in range(n): P(c,cir(x0+(i+.5)*dw,304,13),'#FFC83D',4,0)
def gorro(c,x,y,s,a):
    with T(c,x,y,a,s): P(c,suave([(-126,-40),(-134,-130),(-60,-206),(60,-206),(134,-130),(126,-40),(0,-66)]),'#7FD6F2',8,.86); [c.drawPath(cir(u,v,13),pt('#FFFFFF')) for u,v in((-76,-120),(-20,-160),(50,-140),(90,-90),(0,-96),(-50,-80))]; L(c,[(-126,-40),(0,-64),(126,-40)],20,O); L(c,[(-124,-42),(0,-66),(124,-42)],9,'#FFFFFF')
def pato(c,x,y,s=1,a=0):
    with T(c,x,y,a,s): P(c,suave([(-60,0),(-66,-40),(-20,-46),(30,-40),(70,-58),(60,4),(0,24)]),'#FFD84A',6,.88); P(c,cir(-30,-72,36),'#FFD84A',6,.9); c.drawPath(suave([(-50,-52),(-10,-52),(0,-34),(-50,-34)]),pt('#FFD84A')); P(c,suave([(-62,-76),(-96,-66),(-62,-56)]),'#FF8A3C',5,0); c.drawPath(cir(-40,-80,6),pt(O))
def rayos(c,x,y,f,col='#FFE98A',al=120,n=14):
    for i in range(n): a=i*2*math.pi/n+f*.008; c.drawPath(poli([(x,y),(x+1500*math.cos(a),y+1500*math.sin(a)),(x+1500*math.cos(a+.2),y+1500*math.sin(a+.2))]),pt(col,al=al))
def brillo(c,x,y,r): c.drawPath(poli([(x+(r if i%2==0 else r*.24)*math.sin(i*math.pi/4),y-(r if i%2==0 else r*.24)*math.cos(i*math.pi/4)) for i in range(8)]),pt('#FFFFFF'))
