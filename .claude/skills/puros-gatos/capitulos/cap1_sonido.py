from sonidos import *
cumbia(0,F(84),1,.8); caja(F(84),F(214),.2); ronro(F(132),F(392)); caja(F(264),F(300),.0); cumbia(F(214),F(388),1,.55); golpe(F(392),.9,90); pop(F(393),.35,260); [ding(F(396+i*4),1700+i*130,.09,.5) for i in range(5)]
[boing(F(a),.2) for a in(190,202,214,226,238,250)]; fiu(F(376),.4,.3,400,1800); fiu(F(420),.3,.5)
[cuerda(F(424+a),m,.34) for a,m in((0,40),(8,47),(16,52),(24,55),(60,52),(68,51),(84,40),(108,47),(116,46))]; cuerda(F(546),40,.34); grillo_=None
fiu(F(548),.35,.3); [ding(F(562+i*3),1568*2**(k/12),.18,1.1) for i,k in enumerate((0,4,7))]
grillo(F(603),F(634)); cumbia(F(640),F(760),1.7,.7)
for a in(640,657,674,858): fiu(F(a),.5,.6,500,4000)
for i in range(12): t=tt(.05); pon(fx,fl(g.standard_normal(len(t)),700,'band',2600)*np.exp(-t*70),F(642+i*4),.35)
[pon(fx,fl(g.standard_normal(3000),1500,'band',5000)*np.exp(-np.arange(3000)/SR*70),F(742+i*7),.4) for i in range(3)]; golpe(F(812),.8,75); pop(F(764),.2)
for i,m in enumerate((67,65,64,60)): t=tt(.55); pon(fx,fl(sq(2*np.pi*mid(m)*(1+.008*np.sin(2*np.pi*6*t))*t,.5),1500,'low')*np.clip(t/.03,0,1)*np.clip((.55-t)/.08,0,1),F(866+i*11),.13)
for i in range(6): t=tt(.12); pon(fx,fl(g.standard_normal(len(t)),900,'band',3500)*np.hanning(len(t)),F(960+i*4),.4)
pop(F(985),.4,380); ding(F(987),1568,.16); fiu(F(1056),.6,.35,400,2200); golpe(F(1076),.5,110); cumbia(F(1080),F(1168),1,.75); [ding(F(1080+i*5),1318*2**(k/12),.1,.8) for i,k in enumerate((0,4,7,12,16))]
caja(F(1170),F(1376),.22); ronro(F(1262),F(1376),.2); fiu(F(1304),.25,.25)
for i in range(8): t=tt(.09); [pon(fx,sq(2*np.pi*1900*t,.5)*np.hanning(len(t)),F(1382+i*6)+j*.0,.13*(i%4<3)) for j in(0,)]
for a,m in((1436,60),(1448,63),(1460,66),(1472,69)): t=tt(.5); f=mid(m); pon(fx,np.sin(2*np.pi*f*t)*np.exp(-t*8),F(a),.3); pop(F(a),.12,300)
ding(F(1488),880,.15); [golpe(F(a),.35,130) or boing(F(a),.18) for a in(1590,1602,1614)]; fiu(F(1628),.25,.2)
golpe(F(1704),.7,80); cumbia(F(1744),F(1800),1,.95); pop(F(1750),.3)
for a,_,_,_ in VOZ: pop(F(a)-.08,.14,520)

