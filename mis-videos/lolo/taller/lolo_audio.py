import numpy as np,wave,math,sys
sys.argv=['x','n']
from lolo import VOZ,NF,S
from scipy.signal import butter,sosfilt
SR=48000; N=SR*NF//30; g=np.random.default_rng(5); mus=np.zeros(N); fx=np.zeros(N); vz=np.zeros(N)
fl=lambda x,a,k,b=None:sosfilt(butter(2,a if b is None else [a,b],k,fs=SR,output='sos'),x)
def pon(B,s,t0,v=1): i=int(t0*SR); s=s[:max(0,N-i)]; B[i:i+len(s)]+=s*v
tt=lambda d:np.arange(int(d*SR))/SR; mid=lambda m:440*2**((m-69)/12); sq=lambda p,a=.3:np.tanh(np.sin(p)/a)
F=lambda f:f/30
# voces: sílabas inventadas con formantes
FO=[(730,1090),(300,870),(530,1840),(570,840),(270,2290)]
def silaba(q,d,k,ult):
    t=tt(d); f0={'L':430,'P':165,'G':88}[q]*(1+.13*math.sin(k*2.3)+.06*math.cos(k*5.1)); gl=np.linspace(1,1.12 if ult else .94,len(t)); ph=2*np.pi*np.cumsum(f0*gl*(1+.012*np.sin(2*np.pi*7*t)))/SR
    s=sum(np.sin(h*ph)/h for h in range(1,24) if f0*h<9000); a,b=FO[(k*3+len(q)+k//2)%5]; z={'L':1.35,'P':.95,'G':.75}[q]; s=fl(s,a*z*.8,'band',a*z*1.25)*1.6+fl(s,b*z*.85,'band',b*z*1.18)*1.1+s*.12
    if q=='P': s=s*(1+.35*np.sin(2*np.pi*24*t))                       # gorjeo de paloma
    e=np.clip(t/.012,0,1)*np.clip((d-t)/.04,0,1); c=fl(g.standard_normal(len(t)),2500,'high')*np.exp(-t*90)*.25; return s*e+c
for a,b,q,n in VOZ:
    d=(b-a)/30/n
    for k in range(n): pon(vz,silaba(q,d*.86,k+a,k==n-1),F(a)+k*d,{'L':.5,'P':.62,'G':.8}[q])
# música: cumbia ligera, se corta para los chistes
BPM=100; b=60/BPM
def bajo(m,d=.32): t=tt(d); return (np.sin(2*np.pi*mid(m)*t)+.35*sq(2*np.pi*mid(m)*t))*np.exp(-t*5)*np.clip(t/.005,0,1)
def acor(m,d): t=tt(d); f=mid(m); s=sum(sq(2*np.pi*f*(1+x)*t,.5) for x in(-.004,.004)); return fl(s,2600,'low')*np.clip(t/.012,0,1)*np.clip((d-t)/.05,0,1)*.5
def guira(d=.07,v=1): t=tt(d); return fl(g.standard_normal(len(t)),5000,'high')*np.exp(-t*38)*v
def conga(f=210): t=tt(.22); return np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*40))/4))*np.exp(-t*17)
def bombo(): t=tt(.25); return np.sin(2*np.pi*(52*t+5*(1-np.exp(-t*30))))*np.exp(-t*13)
AC=[(45,(57,60,64)),(45,(57,60,64)),(40,(56,59,62)),(45,(57,60,64))]; ME=[(69,.5),(72,.5),(76,.75),(74,.25),(72,.5),(69,.5),(71,.5),(72,.5),(74,.5),(71,.5),(68,.75),(64,.25),(69,1),(None,1)]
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
cumbia(0,F(118)); rayon(F(118)); cumbia(F(328),F(400),1); rayon(F(401)); cumbia(F(470),F(596),1.65,1.05); cumbia(F(830),F(924),1,.75); cumbia(F(962),F(982),1,.8); rayon(F(982))
# efectos
def pop(t0,v=.3,f=500): t=tt(.09); pon(fx,np.sin(2*np.pi*(f*t+f*5*t*t))*np.sin(np.pi*t/.09),t0,v)
def ding(t0,f=1760,v=.2,d=.9): t=tt(d); pon(fx,(np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t))*np.exp(-t*6),t0,v)
def fiu(t0,d=.25,v=.25,a=400,z=2600): t=tt(d); s=g.standard_normal(len(t)); pon(fx,fl(s,a,'band',z)*np.sin(np.pi*t/d)**2,t0,v)
def golpe(t0,v=.8,f=60): t=tt(.6); pon(fx,np.sin(2*np.pi*(f*t+4*(1-np.exp(-t*25))))*np.exp(-t*8)+fl(g.standard_normal(len(t)),500,'low')*2*np.exp(-t*20),t0,v)
for i in range(10): ding(F(i*3),900+i*90,.05,.2)
fiu(F(6),.25,.3); fiu(F(34),.3,.3,300,1800)
for a in(50,182,250,334,370,628,720,874): pop(F(a))
for a in(120,800): fiu(F(a),.3,.5); ding(F(a)+.12,1320,.16); ding(F(a)+.24,1760,.16)
def grillo(t0,t1):
    x=t0
    while x<t1: [pon(fx,np.sin(2*np.pi*4300*tt(.035))*np.hanning(int(.035*SR)),x+j*.055,.11) for j in range(4)]; x+=.62
grillo(F(152),F(196)); grillo(F(252),F(326)); grillo(F(404),F(418)); grillo(F(760),F(778))
t=tt(4); vi=fl(g.standard_normal(len(t)),250,'band',800)*(.4+.4*np.sin(2*np.pi*.4*t))*np.sin(np.pi*t/4); pon(fx,vi,F(150),.5)
def zumba(a,z):
    t=tt(F(z-a)); pon(fx,sq(2*np.pi*np.cumsum(185+22*np.sin(2*np.pi*5*t)+12*np.sin(2*np.pi*13*t))/SR,.4)*np.sin(np.pi*np.clip(t/F(z-a),0,1))**.5,F(a),.09)
zumba(192,219); zumba(236,262)
for i in range(6): t=tt(.05); pon(fx,fl(g.standard_normal(len(t)),900,'band',3000)*np.exp(-t*80),F(302+i*6.3),.5)
ding(F(328),1320,.18); ding(F(330),1980,.18); golpe(F(420),.9,70); t=tt(.7); [pon(fx,sq(2*np.pi*f*t,.4)*np.exp(-t*5),F(420),.09) for f in(233,247,349,370)]
for i in range(22): t=tt(.06); pon(fx,fl(g.standard_normal(len(t)),2500,'band',9000)*np.exp(-t*60),F(472+i*5.4),.4)
for i in range(16): pop(F(476+i*7),.12,420+i*28)
ding(F(592),1568,.3,1.4); ding(F(596),2093,.25,1.4)
fiu(F(682),.2,.35,300,1500); [ding(F(694+i*3),2093*2**(k/12),.13,1.) for i,k in enumerate((0,4,7,12))]
t=tt(.35); pon(fx,np.sin(2*np.pi*(900*t-900*t*t))*np.sin(np.pi*t/.35)**.5,F(778),.22); golpe(F(792),1.,50)
for i,(a,v) in enumerate(((797,.5),(799,.5))): pass
for i in range(26): t=tt(.09); f=g.uniform(500,1500); pon(fx,np.sin(2*np.pi*(f*t+f*4*t*t))*np.hanning(len(t)),F(834+i*3.4),.07); 
for a in range(832,922,7): t=tt(.12); pon(fx,fl(g.standard_normal(len(t)),1800,'band',4200)*np.hanning(len(t)),F(a),.16)
golpe(F(926),.8,80)
t=tt(3.2); [pon(fx,fl(sq(2*np.pi*f*(1+.004*np.sin(2*np.pi*5.5*t))*t,.6),1100,'low')*np.clip(t/.7,0,1)*np.clip((3.2-t)/.3,0,1),F(984),.1) for f in(55,58.3,110,164.8,233)]
golpe(F(984),.9,45); golpe(F(994),.6,45); t=tt(.16); pon(fx,np.sin(2*np.pi*(260*t-500*t*t))*np.hanning(len(t)),F(1034),.4); golpe(F(1036),.9,48); ding(F(1037),1175,.12,1.3)
duck=np.ones(N)
for a,z,_,_ in VOZ: i,j=int((F(a)-.06)*SR),int((F(z)+.1)*SR); duck[i:j]=.42
duck=np.convolve(duck,np.ones(2400)/2400,'same'); R=mus*duck*.5+fx*.8+vz*.55; R*=np.clip((N-np.arange(N))/(SR*.12),0,1); R=np.tanh(R/np.percentile(np.abs(R),99.8)*1.1)*.8
w=wave.open(str(S/'lolo.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((R*32767).astype(np.int16).tobytes()); w.close()
q=lambda X,i:round(20*np.log10(np.sqrt((X[i*SR:(i+1)*SR]**2).mean())+1e-9)); print([q(R,i) for i in range(NF//30)]); print('voz/resto',[(a,round(20*math.log10(np.sqrt((vz[int(F(a)*SR):int(F(z)*SR)]**2).mean())*.55/np.sqrt(((mus*duck*.5+fx*.8)[int(F(a)*SR):int(F(z)*SR)]**2).mean())))) for a,z,_,_ in VOZ])
