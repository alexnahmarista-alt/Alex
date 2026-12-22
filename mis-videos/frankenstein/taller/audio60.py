import numpy as np, wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; N=SR*60; t=np.arange(N)/SR; g=np.random.default_rng(11); mus=np.zeros((N,2)); fx=np.zeros((N,2))
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x); lp=lambda x,a:sosfilt(butter(2,a,'low',fs=SR,output='sos'),x); hp=lambda x,a:sosfilt(butter(2,a,'high',fs=SR,output='sos'),x)
def pon(B,s,t0,vol=1,pan=0):
    i=int(t0*SR); s=s[:max(0,N-i)]; B[i:i+len(s),0]+=s*vol*np.sqrt((1-pan)/2)*1.41; B[i:i+len(s),1]+=s*vol*np.sqrt((1+pan)/2)*1.41
def env(n,a,r): e=np.ones(n); a=int(a*SR); r=int(r*SR); e[:a]=np.linspace(0,1,a)**1.5; e[-r:]*=np.linspace(1,0,r)**1.5; return e
def curva(pts): return np.interp(t,[p[0] for p in pts],[p[1] for p in pts])
midi=lambda m:440*2**((m-69)/12)
def cuerda(m,d,a=.35,r=.6,br=1800,n=5):
    """Sección de cuerdas: varias sierras desafinadas con vibrato y cuerpo."""
    k=int(d*SR); tt=np.arange(k)/SR; s=np.zeros(k); f=midi(m)
    for j in range(n):
        vib=1+.0035*np.sin(2*np.pi*(5+.3*j)*tt+j)*np.clip(tt/.5,0,1); ph=2*np.pi*np.cumsum(f*(1+(j-n//2)*.0018)*vib)/SR+g.uniform(0,6)
        for h in range(1,13):
            if f*h<9000: s+=np.sin(h*ph)/h**1.25*(1 if h%2 else .8)
    s=lp(s,br)+.02*bp(g.standard_normal(k),1500,5000); return s/n*env(k,min(a,d*.4),min(r,d*.5))*.35
def piano(m,d=2.6):
    k=int(d*SR); tt=np.arange(k)/SR; f=midi(m); return sum(np.sin(2*np.pi*f*h*(1+.0004*h*h)*tt)*np.exp(-tt*(1.3+.7*h))/h**1.4 for h in range(1,9))*.4*np.clip(tt/.004,0,1)
def coro(m,d):
    k=int(d*SR); s=cuerda(m,d,.8,.9,4000,7); return (bp(s,450,850)*1.6+bp(s,950,1300)*.8+lp(s,350)*.7)*1.2
def timbal(d=1.8,f=62):
    k=int(d*SR); tt=np.arange(k)/SR; return (np.sin(2*np.pi*(f*tt+4*(1-np.exp(-tt*30))/30*f/20))*np.exp(-tt*3.2)+.25*lp(g.standard_normal(k),300)*np.exp(-tt*14))
def trueno(d=4,cerca=1.):
    k=int(d*SR); tt=np.arange(k)/SR; s=lp(g.standard_normal(k),170)*9; am=np.interp(tt,np.linspace(0,d,22),np.abs(g.normal(.6,.4,22)))*np.exp(-tt*1.15); s*=am
    c=hp(g.standard_normal(k),900)*np.exp(-tt*16)*cerca*.75; return np.tanh(1.3*(s*.6+c))*np.clip(tt/.003,0,1)
def ruido(a,b,pts): return bp(g.standard_normal(N),a,b)*curva(pts)

def M(s): return s+(4 if s<5 else 7.6 if s<15 else 11 if s<17.2 else 14.8 if s<19 else 18.6 if s<21 else 22.6 if s<23.4 else 30)
def C(*L): return curva(L)
# ---- ambiente: viento afuera, lluvia, sala callada adentro
for c in (0,1):
    fx[:,c]+=bp(g.standard_normal(N),700,7000)*C((0,0),(8.9,.0),(9,.015),(12.5,.02),(12.65,.2),(14.8,.2),(14.85,.05),(16.2,.05),(16.25,.012),(22.6,.02),(25.8,.02),(26.2,0),(46,.03),(49.7,.05),(50,0),(55.9,0),(56.05,.2),(59.55,.22),(59.62,0),(60,0))
    v=C((0,.32),(3.7,.3),(4.05,.06),(9,.08),(12.6,.12),(14.8,.14),(16.2,.05),(16.3,0),(17.6,.05),(22.6,.07),(26,.1),(28.2,.24),(32,.28),(33.8,.16),(37.6,.4),(39.6,.4),(45.9,.42),(46.1,.1),(49.7,.14),(49.9,.5),(56,.42),(59.5,.3),(59.62,0),(60,0))*(1+.5*np.sin(2*np.pi*.23*t+c)+.25*np.sin(2*np.pi*.61*t)); fx[:,c]+=bp(g.standard_normal(N),180,650)*v
def campana(f=146.8,d=5):
    k=int(d*SR); tt=np.arange(k)/SR; return sum(a*np.sin(2*np.pi*f*h*tt)*np.exp(-tt*q) for h,a,q in ((.5,.5,.6),(1,.6,.8),(1.19,.45,1.1),(1.5,.3,1.4),(2,.45,1.5),(2.52,.2,2.2),(3.01,.15,3)))*np.clip(tt/.003,0,1)*.6
pon(fx,campana(),.12,.3,.3); pon(fx,campana(),2.35,.2,.35); pon(fx,campana(),56.3,.16,-.4)
def chispa(d): k=int(d*SR); return hp(g.standard_normal(k),1500)*(g.random(k)<.02)*np.exp(-np.arange(k)/k*2)*2+.2*np.sign(np.sin(2*np.pi*110*np.arange(k)/SR))*env(k,.005,d*.6)*.5
def pluma(a,v=.09): k=int(.13*SR); pon(fx,hp(g.standard_normal(k),2800)*np.hanning(k)*v*g.uniform(.6,1),a,1,-.1)
for a in np.arange(6.05,7.7,.19): pluma(a+g.uniform(0,.04))
for a in np.sort(g.uniform(4.3,12.5,26)): k=int(.05*SR); tt=np.arange(k)/SR; f=g.uniform(350,800); pon(fx,np.sin(2*np.pi*(f*tt+f*6*tt**2))*np.hanning(k),a,.07,.4)
for a in (.47,1.13,1.37,3.2,4.37,4.6): pon(fx,chispa(.17),M(a),.28,.3)
def golpe(d,f,b): k=int(d*SR); tt=np.arange(k)/SR; return np.sin(2*np.pi*f*tt)*np.exp(-tt*11)+lp(g.standard_normal(k),b)*2.2*np.exp(-tt*22)
for a in (9.9,10.8,11.7): pon(fx,golpe(.35,120,900),a,.16)                                                                                       # cada salto de días
k=int(3.5*SR); tt=np.arange(k)/SR; pon(fx,lp(np.sign(np.sin(2*np.pi*(50*tt+4*tt**2))),1400)*np.linspace(0,1,k)**2,12.6,.13)
fx[int(16.1*SR):int(16.2*SR)]*=np.linspace(1,.2,int(.1*SR))[:,None]
for f,v,c in ((160,.3,.4),(196,1.0,1),(222,.28,.2),(312,.25,0),(421,.3,0),(660,.45,.3),(690,.6,.6),(752,.6,.5),(796,.3,0),(842,.5,.3),(882,1.05,1)): pon(fx,trueno(4 if f!=882 else .72,c),M(f/30),v*.75,g.uniform(-.3,.3))
pon(fx,trueno(3.4,1),46+50/30,.8,.1); pon(fx,trueno(2.6,.2),46+88/30,.35,-.2)                                                                       # la silueta en la ventana
k=int(1.0*SR); tt=np.arange(k)/SR; pon(fx,(bp(g.standard_normal(k),500,2600)*.7+bp(g.standard_normal(k),250,500))*np.sin(np.pi*np.clip(tt/.75,0,1))**1.4,16.62,.55)
def latido(a,b,p): 
    x=a
    while x<b: [pon(fx,timbal(.5,48),x+dd,v) for dd,v in ((0,.42),(.2,.26))]; x+=p
latido(17.55,22.4,.62); latido(46.3,47.6,.7); latido(48.3,49.7,.62)
for j in range(16): k=int(.5*SR); tt=np.arange(k)/SR; f=g.uniform(2200,7000); pon(fx,np.sin(2*np.pi*f*tt)*np.exp(-tt*g.uniform(12,30)),21.4+abs(g.normal(0,.05)),.07,g.uniform(-.2,.6))
k=int(1.3*SR); tt=np.arange(k)/SR; pon(fx,bp(np.sign(np.sin(2*np.pi*(70+25*np.sin(tt*5))*tt*3)),300,1500)*env(k,.4,.3),26.75,.045)
pon(fx,golpe(1.2,52,500),27.93,.95); pon(fx,golpe(.4,150,1600),33.18,.55,.1); pon(fx,golpe(.4,135,1600),33.26,.45,.2)
def paso(a,v=.3): k=int(.2*SR); pon(fx,bp(g.standard_normal(k),900,3800)*np.hanning(k)*(g.random(k)<.4),a,v)
for a in (*np.arange(32.05,32.8,.36),*np.arange(37.7,39.5,.5),*np.arange(42.25,43.5,.39),*np.arange(49.9,53.3,.52)): paso(a)
for a in (39.9,44.0+.1): paso(a,.4)
k=int(.25*SR); tt=np.arange(k)/SR; pon(fx,np.sin(2*np.pi*(700*tt+1500*tt**2))*np.exp(-tt*20),33.8+49/30,.32)                                        # la gota
k=int(.5*SR); pon(fx,bp(g.standard_normal(k),300,1800)*np.hanning(k),46+30/30,.2)                                                                     # se apaga la vela
for a in (21.55,21.9,22.3,22.75,23.1): k=int(.6*SR); tt=np.arange(k)/SR; pon(fx,(np.sin(2*np.pi*(900*np.exp(-tt*9)+90)*tt)*.6+hp(g.standard_normal(k),1200)*(g.random(k)<.05))*np.exp(-tt*9),a+22.6,.34,g.uniform(-.3,.3))
# ---- música: re menor. Tema: re–fa–mi–la
def T(L,a,v,inst=cuerda,pan=0,**q):
    for m,d,l in L: pon(mus,inst(m,l,**q) if inst is not cuerda else cuerda(m,l+.4,.3,.6,1200),a+d,v,pan)
def fondo(ms,a,d,v,br=1300,pan=-.2):
    for j,m in enumerate(ms): pon(mus,cuerda(m,d+.4,.7,.8,br),a,v,pan+j*.15)
fondo((38,45,53),0,4.1,.36); T(((62,.3,0),(65,1.2,0),(64,2.1,0),(57,3.1,0)),0,.42,lambda m,l:piano(m),.15)                                               # cementerio
T(((38,0,5),(50,.5,1.5),(53,1.8,1.2),(52,2.9,.9),(45,3.7,1.4)),4,.7,pan=-.15)
for j in range(24): m=(62,65,69,65,64,67,70,67)[j%8]; pon(mus,piano(m,.9),9+j*.15,.13+.006*j,(j%3-1)*.4)                                                # los días pasan
fondo((38,50),9,1.9,.45); fondo((34,46,53),10.8,1.8,.45,1700)
for j,m in enumerate((38,45,50,53,57,61,62,65)): dd=1.55-j*.09; pon(mus,cuerda(m,dd,.5,.1,1500+j*250),12.6+j*.09,.34,(j%3-1)*.4)
k=int(1.5*SR); pon(mus,cuerda(74,1.5,1.4,.05,5000)*np.linspace(0,1,k)**2,12.65,.6)
for m in (26,38,45,50): pon(mus,cuerda(m,1.9,.01,1.3,1500),196/30+7.6,.6)
pon(mus,timbal(2.4,50),196/30+7.6,1.0)
pon(mus,cuerda(86,4.9,1.6,1.0,6000,3),17.65,.17,.3); pon(mus,cuerda(87,3.2,1.6,1.0,6000,3),19.2,.12,-.3)
for m,a in ((38,17.6),(39,20.0)): pon(mus,cuerda(m,2.7,.5,.8,700),a,.75)
# la soledad: piano y cuerdas tibias
fondo((50,57,65),22.7,3.2,.26); T(((62,0,0),(69,.8,0),(65,1.6,0),(64,2.4,0)),22.8,.36,lambda m,l:piano(m),.15)
fondo((50,57),26.0,2.2,.36); T(((62,.2,0),(65,.9,0),(64,1.6,0)),26,.42,lambda m,l:piano(m),.15)
fondo((46,53,62),28.2,1.9,.3,1700); fondo((41,53,60),30.1,1.9,.3,1700); T(((65,.1,0),(69,.55,0),(70,1.0,0),(74,1.5,0),(72,2.0,0),(69,2.45,0),(65,2.9,0),(67,3.35,0)),28.2,.34,lambda m,l:piano(m),.2)      # calor: fa mayor
fondo((43,55,58),32.0,1.7,.36); T(((67,.2,0),(65,.9,0)),32,.36,lambda m,l:piano(m),.2)
fondo((38,50,57),33.8,3.7,.3); pon(mus,cuerda(81,3.4,1.5,1.0,6000,3),34.3,.1,.3); T(((74,.1,0),(69,.7,0),(65,1.65,0),(63,2.3,0),(62,3.0,0)),33.8,.34,lambda m,l:piano(m),.1)
fondo((43,50,58),37.6,1.9,.38); T(((69,.1,0),(65,.7,0),(64,1.4,0)),37.6,.42,lambda m,l:piano(m),.1)
fondo((46,53,58,62),39.6,1.9,.34,1800); fondo((45,52,57,61),41.5,2.0,.38,1800); T(((62,.3,1.2),(65,1.3,.9),(64,2.2,1.3)),39.6,.4,pan=.2)
# venganza
def bloque(notas,a,d,v=.42,co=.42):
    for j,m in enumerate(notas): pon(mus,cuerda(m,d+.12,.12,.25,2600),a,v,(j%3-1)*.4)
    for m in notas[2:]: pon(mus,coro(m,d+.2),a,co,.1)
    pon(mus,timbal(1.5,55),a,.8); pon(mus,timbal(1,60),a+d*.66,.4)
bloque((38,50,57,62,65),43.6,1.2); bloque((34,46,53,58,65),44.8,1.15)
pon(mus,cuerda(38,1.7,.3,.3,600),46.0,.6); pon(mus,cuerda(87,1.6,1.2,.05,6000,3),46.05,.16,.3)
for m in (26,38,44,50,56): pon(mus,cuerda(m,2.0,.01,1.2,2200),46+50/30,.5)
pon(mus,timbal(2.4,48),46+50/30,1.0); pon(mus,cuerda(86,2.0,.6,.6,6000,3),47.7,.14,-.3)
bloque((38,50,57,62,69),49.8,1.8,.38,.34); bloque((41,53,57,60,69),51.6,1.8,.38,.34)
for j in range(12): pon(mus,timbal(.5,58),49.8+j*.3,.22 if j%2 else .36)
bloque((31,43,55,58,67),53.4,1.15); bloque((33,45,57,61,69),54.55,1.1)
for m,a,d_ in ((38,56.0,3.6),(50,56.1,1.0),(53,56.95,.9),(52,57.7,.9),(45,58.45,1.1)): pon(mus,cuerda(m,d_+.2,.3,.4,1100),a,.8 if m!=38 else .5,-.15)
for m in (62,65,69): pon(mus,coro(m,2.3),57.2,.2)
pon(mus,timbal(.7,45),882/30+30,.9)
k=int(2.2*SR); tt=np.arange(k)/SR
def sala(B,w): return B+w*np.stack([fftconvolve(B[:,c],lp(g.standard_normal(k),4500)*np.exp(-tt*2.8)*.035)[:N] for c in (0,1)],1)
mus=sala(mus,.8); fx=sala(fx,.3)
mus*=C((0,1),(16.15,1),(16.24,0),(17.52,0),(17.57,1),(47.1,1),(47.2,.12),(47.6,.12),(47.64,1),(59.6,1),(59.68,0),(60,0))[:,None]; fx*=C((0,0),(.03,1),(59.62,1),(59.72,0),(60,0))[:,None]
B=mus*.62+fx*.8; B=np.tanh(B/np.abs(B).max()*2.0)*.8
w=wave.open('/tmp/claude-0/s/686452549472/scratchpad/mezcla60.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((B*32767).astype(np.int16).tobytes()); w.close()
R=lambda X,i,q:20*np.log10(np.sqrt((X[i*SR:(i+1)*SR]**2).mean())*q+1e-9)
print([round(R(B,i,1)) for i in range(60)]); print('musica-efectos',[round(R(mus,i,.62)-R(fx,i,.8)) for i in range(60)])
