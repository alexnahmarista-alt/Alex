import numpy as np,wave,math,sys
sys.argv=['x','n']
from gatos2 import VOZ,NF,S
from scipy.signal import butter,sosfilt
SR=48000; N=SR*NF//30; g=np.random.default_rng(5); mus=np.zeros(N); fx=np.zeros(N); vz=np.zeros(N)
fl=lambda x,a,k,b=None:sosfilt(butter(2,a if b is None else [a,b],k,fs=SR,output='sos'),x)
def pon(B,s,t0,v=1): i=int(t0*SR); s=s[:max(0,N-i)]; B[i:i+len(s)]+=s*v
tt=lambda d:np.arange(int(d*SR))/SR; mid=lambda m:440*2**((m-69)/12); sq=lambda p,a=.3:np.tanh(np.sin(p)/a)
F=lambda f:f/30
# voces: sílabas inventadas con formantes
FO=[(730,1090),(300,870),(530,1840),(570,840),(270,2290)]
def silaba(q,d,k,ult):
    t=tt(d); f0={'K':215,'P':330,'M':560,'B':700,'H':255,'T':420}[q]*(1+.13*math.sin(k*2.3)+.06*math.cos(k*5.1)); gl=(.86+.3*np.sin(np.pi*np.linspace(0,1,len(t))**.7))*(1.06 if ult else 1); ph=2*np.pi*np.cumsum(f0*gl*(1+.012*np.sin(2*np.pi*7*t)))/SR
    s=sum(np.sin(h*ph)/h for h in range(1,24) if f0*h<9000); a,b=FO[(k*3+len(q)+k//2)%5]; z={'K':1.0,'P':1.15,'M':1.4,'B':1.6,'H':1.05,'T':1.25}[q]; s=fl(s,a*z*.8,'band',a*z*1.25)*1.6+fl(s,b*z*.85,'band',b*z*1.18)*1.1+s*.12
    if 0: s=s*(1+.35*np.sin(2*np.pi*24*t))                       # gorjeo de paloma
    e=np.clip(t/.012,0,1)*np.clip((d-t)/.04,0,1); c=fl(g.standard_normal(len(t)),2500,'high')*np.exp(-t*90)*.25; return s*e+c
for a,b,q,n in VOZ:
    d=(b-a)/30/n
    for k in range(n): pon(vz,silaba(q,d*.86,k+a,k==n-1),F(a)+k*d,{'K':.62,'P':.55,'M':.5,'B':.48,'H':.6,'T':.7}[q])
# música: cumbia ligera, se corta para los chistes
BPM=112; b=60/BPM
def bajo(m,d=.32): t=tt(d); return (np.sin(2*np.pi*mid(m)*t)+.35*sq(2*np.pi*mid(m)*t))*np.exp(-t*5)*np.clip(t/.005,0,1)
def acor(m,d): t=tt(d); f=mid(m); s=sum(sq(2*np.pi*f*(1+x)*t,.5) for x in(-.004,.004)); return fl(s,2600,'low')*np.clip(t/.012,0,1)*np.clip((d-t)/.05,0,1)*.5
def guira(d=.07,v=1): t=tt(d); return fl(g.standard_normal(len(t)),5000,'high')*np.exp(-t*38)*v
def conga(f=210): t=tt(.22); return np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*40))/4))*np.exp(-t*17)
def bombo(): t=tt(.25); return np.sin(2*np.pi*(52*t+5*(1-np.exp(-t*30))))*np.exp(-t*13)
AC=[(48,(60,64,67)),(45,(57,60,64)),(41,(57,60,65)),(43,(59,62,67))]; ME=[(76,.5),(79,.5),(None,.5),(76,.5),(72,.75),(74,.25),(76,1),(74,.5),(72,.5),(69,.5),(72,.5),(74,.5),(71,.5),(67,1)]
def cumbia(t0,t1,vel=1,v=1,mel=1):
    B=np.zeros(N); bb=b/vel; k=0; x=t0
    while x<t1:
        r,ac=AC[(k//2)%4]; pon(B,bombo(),x,.55); pon(B,bajo(r),x,.5); pon(B,bajo(r+7),x+bb*.5,.36); pon(B,conga(),x+bb*.5,.22); pon(B,conga(280),x+bb*.75,.18)
        for j,w in((0,1),(.5,.55),(.75,.7)): pon(B,guira(v=w),x+j*bb,.17)
        for m in ac: pon(B,acor(m,bb*.3),x+bb*.5,.09)
        x+=bb; k+=1
    if mel:
        x=t0; i=0
        while x<t1: m,d=ME[i%len(ME)]; m and pon(B,acor(m,d*bb*.92),x,.15); x+=d*bb; i+=1
    e=np.zeros(N); i0,i1=int(t0*SR),min(N,int(t1*SR)); e[i0:i1]=1; e[max(i0,i1-900):i1]=np.linspace(1,0,i1-max(i0,i1-900)); global mus; mus+=B*e*v
def rayon(t0): t=tt(.35); pon(fx,fl(g.standard_normal(len(t)),600,'band',3500)*np.sin(2*np.pi*(9*t-10*t*t))*np.exp(-t*5)*1.6,t0,.5)

def pop(t0,v=.3,f=500): t=tt(.09); pon(fx,np.sin(2*np.pi*(f*t+f*5*t*t))*np.sin(np.pi*t/.09),t0,v)
def ding(t0,f=1760,v=.2,d=.9): t=tt(d); pon(fx,(np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t))*np.exp(-t*6),t0,v)
def fiu(t0,d=.25,v=.25,a=400,z=2600): t=tt(d); s=g.standard_normal(len(t)); pon(fx,fl(s,a,'band',z)*np.sin(np.pi*t/d)**2,t0,v)
def golpe(t0,v=.8,f=60): t=tt(.6); pon(fx,np.sin(2*np.pi*(f*t+4*(1-np.exp(-t*25))))*np.exp(-t*8)+fl(g.standard_normal(len(t)),500,'low')*2*np.exp(-t*20),t0,v)
def caja(t0,t1,v=.2):                                                  # cancioncita de cuna
    x=t0; i=0; N_=(72,79,76,79,69,76,72,76,65,72,69,72,67,74,71,74)
    while x<t1: t=tt(1.1); f=mid(N_[i%16]+12); pon(mus,(np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*3*t)*np.exp(-t*9))*np.exp(-t*4)*np.clip(t/.004,0,1),x,v); i+=1; x+=.3
def ronro(t0,t1,v=.12): t=tt(t1-t0); pon(fx,fl(g.standard_normal(len(t)),90,'band',420)*(.5+.5*sq(2*np.pi*25*t))*np.clip(np.sin(np.pi*t/1.5)**2+.15,0,1)*np.clip(t/.4,0,1)*np.clip((t1-t0-t)/.4,0,1)*2,t0,v)
def boing(t0,v=.3): t=tt(.28); pon(fx,np.sin(2*np.pi*(240*t+260*t*t))*np.exp(-t*12),t0,v)
def cuerda(t0,m,v=.3): t=tt(1.6); f=mid(m); pon(fx,sum(np.sin(2*np.pi*f*k*t)/k*np.exp(-t*(2+k)) for k in range(1,8)),t0,v)

def grillo(t0,t1):
    x=t0
    while x<t1: [pon(fx,np.sin(2*np.pi*4300*tt(.035))*np.hanning(int(.035*SR)),x+j*.055,.11) for j in range(4)]; x+=.62
def agua(t0,t1,v=.16): t=tt(t1-t0); s=fl(g.standard_normal(len(t)),700,'band',6000)*(1+.3*fl(g.standard_normal(len(t)),12,'low')*8); pon(fx,s*np.clip(t/.1,0,1)*np.clip((t1-t0-t)/.25,0,1),t0,v)
def gota(t0,v=.22,f=900): t=tt(.12); pon(fx,np.sin(2*np.pi*(f*t+f*3*t*t))*np.exp(-t*35),t0,v)
def coro(t0,d,ms,v=.1): t=tt(d); [pon(fx,fl(sum(sq(2*np.pi*mid(m)*(1+x)*t+3*x,.8) for x in(-.005,0,.005)),1400,'low')*np.clip(t/.25,0,1)*np.clip((d-t)/.3,0,1)*(1+.1*np.sin(2*np.pi*5*t)),t0,v) for m in ms]
def talla(a,z): [pon(fx,fl(g.standard_normal(int(.1*SR)),2200,'band',6500)*np.hanning(int(.1*SR)),F(x),.2) for x in np.arange(a,z,4.5)]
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

duck=np.ones(N)
for a,z,_,_ in VOZ: i,j=int((F(a)-.06)*SR),int((F(z)+.1)*SR); duck[i:j]=.42
duck=np.convolve(duck,np.ones(2400)/2400,'same'); R=mus*duck*.5+fx*.8+vz*.55; R*=np.clip((N-np.arange(N))/(SR*.12),0,1); R=np.tanh(R/np.percentile(np.abs(R),99.8)*1.1)*.8
w=wave.open(str(S/'gatos2.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((R*32767).astype(np.int16).tobytes()); w.close()
q=lambda X,i:round(20*np.log10(np.sqrt((X[i*SR:(i+1)*SR]**2).mean())+1e-9)); print([q(R,i) for i in range(NF//30)]); print('voz/resto',[(a,round(20*math.log10(np.sqrt((vz[int(F(a)*SR):int(F(z)*SR)]**2).mean())*.55/np.sqrt(((mus*duck*.5+fx*.8)[int(F(a)*SR):int(F(z)*SR)]**2).mean())))) for a,z,_,_ in VOZ])
