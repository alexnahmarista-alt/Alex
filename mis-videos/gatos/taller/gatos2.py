import sys,math,random
from gatos import *
from gatos import _pared
import gatos
NF=1800; VOZ=[]
def d(a,b,q,n): VOZ.append((a,b,q,n))
d(86,122,'P',5); d(172,226,'H',10); d(246,258,'P',1); d(322,350,'P',4)
d(384,412,'K',5); d(434,452,'K',3); d(474,506,'P',6); d(520,534,'K',1); d(594,622,'K',4)
d(668,698,'M',4); d(778,818,'P',5); d(866,892,'B',4); d(996,1032,'K',6); d(1062,1090,'M',4)
d(1122,1156,'H',5); d(1182,1228,'P',8); d(1378,1410,'H',5); d(1444,1476,'H',5); d(1548,1592,'P',7); d(1632,1650,'K',1); d(1682,1718,'T',4)
def H_(f,q): return max([0]+[.3+.7*abs(math.sin((f-a)/(b-a)*n*math.pi)) for a,b,k,n in VOZ if (k==q or k=='T') and a<=f<b])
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
def cuadro(c,f):
    hK,hP,hM,hB=[H_(f,q) for q in'KPMB']; pp=dict(pup=.6)
    if f<360:                                                          # 1 · Pancho en el lavabo y la mano
        z=1.0+.08*sm(f,20,60)-.08*sm(f,140,20)+.12*sm(f,236,10)-.12*sm(f,262,10); c.save(); camara(c,540,lerp(960,980,z-1),z); bano(c,f); lavabo_atras(c,f)
        liq=sm(f,284,16)*(1-.0*sm(f,350,10)); o=.45 if f<150 else (.9 if f<236 else .6); w=(6*math.sin(f*1.1)*(284<=f<306)); kw=dict(liq=liq,ojo=pes(f,o),mx=0 if f<150 else .7,my=-.2,hab=hP,boca='plana' if f>=150 else 'gato',feliz=f<84,pup=.45,a=8*liq)
        manija(c); pancho(c,f,**kw); lavabo_frente(c); c.save(); c.translate(w,0); pancho_frente(c,f,**kw); c.restore()
        if f>=150: en=1-(1-cl((f-150)/14))**2; emp=sm(f,272,12)*(1-sm(f,306,12)); mano(c,lerp(1300,860,en)-190*emp,lerp(700,900,emp),f,dedo=emp>.3,cep=emp<=.3)
        c.restore(); k=G(f,6,76)
        if k>0:
            with T(c,540,1450,-3,k): P(c,rect(-450,-150,450,150,44),'#FF5F7E',10,.9); texto(c,'PUROS GATOS',122,0,0,'#FFFFFF',F7,O,18); texto(c,'Cap. 2: El lavabo es de Pancho',55,0,92,'#FFF0A0')
        globo(c,['Mi cama nueva.'],490,560,490,780,G(f,82,146),80); globo(c,['¿Me dejas lavarme','los dientes?'],520,430,860,640,G(f,168,240),76); globo(c,['No.'],420,560,480,760,G(f,242,272),120); globo(c,['Soy líquido.'],490,560,495,830,G(f,318,360),84)
    elif f<640:                                                        # 2 · Kitty negocia
        if f<420 or f>=586:
            c.save(); camara(c,560,960,1.02); bano(c,f); lavabo_atras(c,f); manija(c); kw=dict(ojo=pes(f,.6),mx=.8,hab=hP,boca='plana' if f<586 else 'gato',enojo=.3 if f<586 else 0,feliz=f>=604); pancho(c,f,**kw); lavabo_frente(c,1 if f>=586 else 0); pancho_frente(c,f,**kw)
            en=cl((f-360)/16); yk=lerp(1760,1400,en)-220*math.sin(en*math.pi); sentado(c,'K',905,yk,.86,f,ojo=pes(f,.6,40),mx=-.8,hab=hK,boca='plana',enojo=.25 if f<586 else 0); c.restore()
            globo(c,['Yo me encargo.'],640,600,880,880,G(f,380,420),78); globo(c,['…Bien jugado.'],640,600,880,880,G(f,590,640),78)
        elif f<540:
            for j,(g,y0,y1,col) in enumerate((('K',0,955,'#8E6BFF'),('P',965,1920,'#3FC7B4'))):
                en=1-(1-cl((f-420)/9))**3; c.save(); c.clipRect(skia.Rect.MakeLTRB(0,y0,W,y1)); c.translate((1-en)*(1100 if j else -1100),0); c.drawRect(skia.Rect.MakeLTRB(0,y0,W,y1),pt(col))
                for i in range(14): v=(i*173+f*(38 if j else -38))%1500-200; c.drawPath(rect(v,y0+60+i*64,v+260,y0+72+i*64,6),pt(osc(col,.88)))
                du=g=='K' and f>=514; cabeza(c,g,540,y0+640,2.9+.1*sm(f,430,100),f,ojo=.78 if not du else .95,enojo=0 if du else .8,pup=.12 if not du else .5,mx=(.3 if j==0 else -.3),hab=(hK if j==0 else hP)*.8,boca='plana' if g=='K' or f<506 else 'gato'); c.restore()
            c.drawRect(skia.Rect.MakeLTRB(0,948,W,972),pt(O)); globo(c,['Bájate.'],540,300,540,500,G(f,430,464),100); globo(c,['¿Tiene tu nombre?'],540,1180,540,1400,G(f,470,540),84); globo(c,['…No.'],540,300,540,500,G(f,516,540),100)
        else:
            c.save(); z=sm(f,540,12); camara(c,480,lerp(1080,1230,z),lerp(1.15,1.75,z)); bano(c,f); lavabo_atras(c,f); manija(c); kw=dict(feliz=1); pancho(c,f,**kw); lavabo_frente(c,rebote(f,546,9)); pancho_frente(c,f,**kw)
            if f>556: r=90+10*math.sin(f*.5); [L(c,[(480+math.cos(a)*(r+150),1290+math.sin(a)*r),(480+math.cos(a)*(r+200),1290+math.sin(a)*(r+40))],10,'#FFE14A') for a in [i*math.pi/6 for i in range(12)]]
            c.restore()
    elif f<1300:                                                       # 3 · agua, Kibi, todos y la mano
        c.save(); z=1.0+.1*sm(f,740,20)-.1*sm(f,836,20); camara(c,lerp(540,440,(z-1)*10),lerp(960,940,(z-1)*10),z,f,8*(738<=f<750)); bano(c,f); lavabo_atras(c,f)
        ag=sm(f,738,6)*(1-sm(f,940,10)); kin=rebote(f,978,10); bin_=cl((f-896)/16); 
        if f<660:
            u=(f-640)/20; x=lerp(-420,1400,u); [L(c,[(x-260-i*20,1640+i*30),(x-560-i*50,1640+i*30)],8,'#FFFFFF') for i in range(5)]
        if ag>0: c.drawPath(rect(436,812,476,lerp(812,1130,ag),14),pt('#7FCBF0')); c.drawPath(rect(446,812,456,lerp(812,1130,ag),5),pt('#D8F3FF'))
        mira=1 if f>=1108 else 0; pz=778<=f<856
        if f>=978: 
            P(c,suave([(470,1130),(490,830),(620,720),(750,830),(780,1130)]),GA['K']['c'],8,.88); cabeza(c,'K',625,lerp(1050,665,kin),.98,f,ojo=pes(f,.55,40),hab=hK,boca='plana',mx=.5 if mira else 0,my=.3)
        kw=dict(ojo=pes(f,.7 if not mira else .85),mx=(-.6 if f<740 else .0) if f<860 else (.7 if (f<980 or mira) else 0),my=0 if not mira else -.4,hab=hP,feliz=pz or 912<=f<976,boca='gato' if f>770 else 'plana',ore=.5*(740<=f<766),gran=740<=f<762)
        if f<978: manija(c,90*sm(f,716,22)*(1-sm(f,936,10)))
        else: manija(c,0)
        pancho(c,f,**kw)
        if f>=912: P(c,suave([(650,1140),(660,1040),(740,1000),(820,1040),(830,1140)]),GA['B']['c'],8,.88)
        lavabo_frente(c,1); pancho_frente(c,f,col=f<900,**kw)
        if ag>.5: c.drawPath(suave([(400,840),(456,820),(512,840),(560,900),(456,870),(352,900)]),pt('#7FCBF0')) ; [c.drawPath(cir(456+math.cos(i*1.1)*(50+90*((f*.07+i*.13)%1)),846-60*math.sin(math.pi*((f*.07+i*.13)%1)),9),pt('#A9E0F8')) for i in range(9)]; burbujas(c,f,300,760,1080,12)
        if f>=912:
            pata(c,'B',[(700,1070),(690,1110),(690,1156)],24); pata(c,'B',[(790,1070),(800,1110),(800,1156)],24); cabeza(c,'B',750,955+30*math.sin(cl((f-912)/10)*math.pi),.92,f,ojo=pes(f,1,20),pup=.95,hab=hB,feliz=f<976 or 1040<f<1108,a=-8,mx=.6 if mira else -.3)
            if f<990: [corazon(c,620+math.sin(i*2+f*.05)*60,900-300*((f*.02+i/4)%1),.8*(1-((f*.02+i/4)%1))+.2) for i in range(4)]
        elif f>=842: t=bin_; en=cl((f-842)/14); y=lerp(1760,1400,en)-220*math.sin(en*math.pi); (sentado(c,'B',905,y,1.0,f,ojo=pes(f),pup=1,mx=-.7,hab=hB) if t<=0 else corre(c,'B',lerp(905,760,t),lerp(1400,1080,t)-240*math.sin(t*math.pi),1.0,f,-1,feliz=1))
        if f>=656:                                                     # Moni en la orilla
            en=cl((f-656)/12); y=lerp(1700,1118,en)-150*math.sin(en*math.pi); gr=sm(f,712,8)*(1-sm(f,742,8)); sus=778<=f<860
            sentado(c,'M',135,y,.8,f,ojo=pes(f,1,10),mx=.7,gran=sus,hab=hM,pup=.4,boca='gato' if f<770 else 'plana',der=(130,lerp(-120,-70,gr)) if 706<f<752 else None,cach=.0)
        if f>=1108: en=1-(1-cl((f-1108)/14))**2; ca=sm(f,1240,20); mano(c,lerp(1300,905,en),lerp(640,760,ca),f,cep=1,caida=ca,a=-10*ca)
        c.restore(); globo(c,['¡Yo sé cómo!'],330,560,150,760,G(f,664,708),84); globo(c,['Ah… jacuzzi.'],620,470,560,790,G(f,774,834),88); globo(c,['¿Hay lugar?'],700,680,890,930,G(f,862,898),84); globo(c,['Háganse','para allá.'],620,300,625,450,G(f,992,1048),80); globo(c,['Sin tocarme.'],320,500,150,740,G(f,1058,1104),80); globo(c,['¿Y mis dientes?'],600,330,880,520,G(f,1118,1172),84); globo(c,['Ahí está','la regadera.'],400,1420,490,1150,G(f,1178,1246),84)
    elif f<1350: tarjeta(c,['Al día','siguiente…'],f,1300,'#8E6BFF')
    elif f<1500:                                                       # 4 · ¡libre!
        lu=1-sm(f,1436,8); c.save(); z=1.0+.12*sm(f,1350,80); camara(c,520,1000,z); bano(c,f); lu>0 and rayos(c,480,1060,f,al=int(110*lu)); lavabo_atras(c,f); manija(c); lavabo_frente(c,1)
        if lu>0: [brillo(c,x,y,(26+16*math.sin(f*.2+i*2))*lu) for i,(x,y) in enumerate(((180,1010),(640,1010),(800,1060),(330,1240),(690,1270),(560,900)))]
        P(c,suave([(640,1010),(740,1010),(728,1112),(652,1112)]),'#8FD3F5',7,.86)            # vaso vacío
        en=1-(1-cl((f-1362)/14))**2; mano(c,lerp(1350,880,en),830+40*(1-lu),f,cep=0,dedo=f>=1440,a=0 if f<1440 else -14); c.restore()
        globo(c,['¡Está libre!'],540,430,860,660,G(f,1374,1428),96); globo(c,['¿Y mi cepillo?'],540,430,860,660,G(f,1440,1492),88)
    else:                                                              # 5 · la regadera
        ab=sm(f,1512,16)*(1-sm(f,1728,14)); mir=f>=1606; gr=1682<=f<1720; c.save(); camara(c,540,960,1.0,f,12*(1682<=f<1700)); azulejo(c,'#A9E0DA','#D8F5F1',120,2000)
        P(c,rect(820,330,860,560,10),'#D7DCE6',7,.82); P(c,suave([(740,560),(940,560),(900,520),(780,520)]),'#EEF2F8',7,.85); [L(c,[(760+i*32,590+((f*26+i*130)%560)),(756+i*32,630+((f*26+i*130)%560))],7,'#7FCBF0') for i in range(6)]
        def cp(g,x0,x1,y): P(c,suave([(x0,1300),(x0+20,y+60),((x0+x1)/2,y),(x1-20,y+60),(x1,1300)]),GA[g]['c'],8,.88)
        cp('B',440,660,860); ra=0 if mir else math.sin(f*.7)*34; cabeza(c,'B',550,745,1.0,f,ojo=pes(f,1,20),pup=.95,gran=gr,hab=hB,feliz=not mir,my=.3)
        cp('K',110,370,1010); cabeza(c,'K',240,900,1.02,f,ojo=pes(f,.6,40) if mir else 0,hab=hK,boca='plana' if mir else 'gato',ore=.6,a=-4); gorro(c,240,905,1.04,-4)
        cp('M',740,960,1010); cabeza(c,'M',845,915,1.0,f,ojo=pes(f,1,10),gran=mir,hab=hM,mx=0 if mir else math.sin(f*.1),pup=.5,a=4); pato(c,850,810,.95,6*math.sin(f*.1))
        cp('P',390,690,1080); cabeza(c,'P',540,1060,1.14,f,ojo=pes(f,.8),feliz=not mir and f<1600,hab=hP,boca='gato' if not mir else 'plana',a=3*math.sin(f*.7)*(not mir),enojo=.5*gr)
        espuma(c,[470,520,566,612],950,f,30)
        cx=640+ra; cepillo(c,cx,1010,-62+ra*.3,.95); pata(c,'B',[(610,850),(700,930),(cx+10,1010)],23)
        P(c,suave([(60,1270),(1020,1270),(1000,1480),(900,1610),(180,1610),(80,1480)]),'#FFFFFF',10,.92); P(c,rect(30,1220,1050,1290,34),'#FFFFFF',10,.94); espuma(c,range(90,1010,76),1216,f,46); [P(c,rect(x,1600,x+80,1680,18),'#FFC83D',8,.84) for x in(180,820)]
        c.drawRect(skia.Rect.MakeLTRB(-100,1680,1200,2200),pt('#CDB49C')); burbujas(c,f,100,980,1180,14); cortina(c,ab,f); c.restore()
        globo(c,['Más a la izquierda…'],540,430,540,900 if 0 else 640,0,80); globo(c,['Más a la','izquierda…'],300,560,480,900,G(f,1544,1604),80); globo(c,['¿Qué?'],280,560,240,790,G(f,1628,1664),96); globo(c,['¡OCUPADO!'],540,430,540,600,G(f,1682,1730),160,'#FF5F7E','#FFFFFF',1,f)
        if f>=1746:
            with T(c,540,900,-3,rebote(f,1746,9)): P(c,rect(-440,-120,440,130,44),'#8E6BFF',10,.9); texto(c,'Continuará…',140,0,42,'#FFFFFF',F7,O,22)
gatos.cuadro=cuadro
if __name__=='__main__':
    if sys.argv[1]=='t':
        import subprocess; i,n=int(sys.argv[2]),int(sys.argv[3]); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r','30','-i','-','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p',str(S/f'gb{i}.mp4')],stdin=subprocess.PIPE)
        for f in range(NF*i//n,NF*(i+1)//n): p.stdin.write(hacer(f).tobytes())
        p.stdin.close(); assert p.wait()==0
    else:
        I=[cv2.putText(cv2.resize(cv2.cvtColor(hacer(int(x)),cv2.COLOR_RGBA2BGR),(290,516),interpolation=cv2.INTER_AREA),x,(5,18),0,.5,(0,0,255),2) for x in sys.argv[2:]]
        while len(I)%8: I.append(I[0]*0)
        cv2.imwrite(str(S/'gp.jpg'),np.vstack([np.hstack(I[i:i+8]) for i in range(0,len(I),8)]))
