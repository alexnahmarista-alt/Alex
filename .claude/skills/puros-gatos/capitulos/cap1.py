"""Capítulo 1 · La siesta de Kitty"""
from gatos import *
NF=1800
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
