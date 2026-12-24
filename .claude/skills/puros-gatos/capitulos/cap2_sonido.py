from sonidos import *
cumbia(0,F(80),1,.8); caja(F(80),F(148),.2); ronro(F(20),F(150),.12); [gota(F(a)) for a in(146,240,262)]
fiu(F(150),.35,.35); cumbia(F(160),F(240),1,.5); golpe(F(244),.35,120); t=tt(.7); pon(fx,np.sin(2*np.pi*(420*t-190*t*t))*np.sin(np.pi*t/.7)**.6*(1+.4*np.sin(2*np.pi*14*t)),F(286),.2)
[boing(F(a),.16) for a in(286,293,300)]; caja(F(316),F(360),.16); fiu(F(360),.45,.35); boing(F(374),.2); cumbia(F(376),F(418),1,.5); fiu(F(420),.3,.5)
[cuerda(F(424+a),m,.34) for a,m in((0,40),(8,47),(16,52),(24,55),(44,52),(52,51),(60,40),(92,46))]; fiu(F(538),.3,.3); golpe(F(546),.4,140); [ding(F(550+i*3),1568*2**(k/12),.18,1.1) for i,k in enumerate((0,4,7,12))]
cumbia(F(586),F(640),1,.6); cumbia(F(640),F(712),1.7,.6); fiu(F(640),.55,.6,500,4000); boing(F(656),.22)
for i in range(5): t=tt(.09); pon(fx,np.sin(2*np.pi*(1300+120*i)*t+3*np.sin(2*np.pi*90*t))*np.hanning(len(t)),F(716+i*4.5),.1)
agua(F(738),F(950)); golpe(F(740),.45,100); caja(F(772),F(850),.22); ronro(F(772),F(858),.16); fiu(F(842),.4,.3); boing(F(856),.2); fiu(F(896),.5,.35,400,2200); golpe(F(912),.4,110); [gota(F(912+i*3),.2,700+i*160) for i in range(6)]
[ding(F(918+i*5),1318*2**(k/12),.1,.8) for i,k in enumerate((0,4,7,12,16))]; cumbia(F(940),F(1106),1,.62); boing(F(980),.25); fiu(F(1108),.35,.35); [gota(F(a),.2) for a in(1112,1174,1250,1272)]; grillo(F(1236),F(1296))
for i,m in enumerate((67,65,64,60)): t=tt(.4); pon(fx,fl(sq(2*np.pi*mid(m)*(1+.008*np.sin(2*np.pi*6*t))*t,.5),1500,'low')*np.clip(t/.03,0,1)*np.clip((.4-t)/.08,0,1),F(1244+i*11),.12)
fiu(F(1300),.3,.5); ding(F(1304),1320,.16); ding(F(1308),1760,.16); coro(F(1350),F(90),(60,64,67,72,76)); [ding(F(1352+i*9),2093*2**((i*4%12)/12),.06,1.) for i in range(9)]; rayon(F(1437)) if 'rayon' in globals() else None
agua(F(1500),F(1512),.08); fiu(F(1510),.6,.45,1200,5000); agua(F(1514),F(1732),.07); talla(1520,1602); cumbia(F(1520),F(1604),1,.6); rayon(F(1604)); gota(F(1620),.2); gota(F(1666),.2)
golpe(F(1682),.7,80); fiu(F(1726),.55,.45,1200,5000); cumbia(F(1742),F(1800),1,.95); pop(F(1746),.3)
for a,_,_,_ in VOZ: pop(F(a)-.08,.14,520)

