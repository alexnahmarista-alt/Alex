"""Capítulo 2 · El lavabo es de Pancho"""
from bano import *
NF=1800; VOZ=[]
def d(a,b,q,n): VOZ.append((a,b,q,n))
d(86,122,'P',5); d(172,226,'H',10); d(246,258,'P',1); d(322,350,'P',4)
d(384,412,'K',5); d(434,452,'K',3); d(474,506,'P',6); d(520,534,'K',1); d(594,622,'K',4)
d(668,698,'M',4); d(778,818,'P',5); d(866,892,'B',4); d(996,1032,'K',6); d(1062,1090,'M',4)
d(1122,1156,'H',5); d(1182,1228,'P',8); d(1378,1410,'H',5); d(1444,1476,'H',5); d(1548,1592,'P',7); d(1632,1650,'K',1); d(1682,1718,'T',4)
def H_(f,q): return max([0]+[.3+.7*abs(math.sin((f-a)/(b-a)*n*math.pi)) for a,b,k,n in VOZ if (k==q or k=='T') and a<=f<b])
G=lambda f,a,b:rebote(f,a,7)*(1-sm(f,b-4,4)) if a<=f<b else 0
pes=lambda f,o=1,k=0:.05 if (f+k)%89 in(0,1,2,3) else o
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
