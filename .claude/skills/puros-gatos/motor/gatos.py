"""Los cuatro gatos (cabeza, sentado, echado, corre) y su casa (sala con torre, clóset)."""
from base import *
O='#2B1A40'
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
