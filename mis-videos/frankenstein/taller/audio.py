import numpy as np, wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; N=SR*30; t=np.arange(N)/SR; g=np.random.default_rng(3); mus=np.zeros((N,2)); fx=np.zeros((N,2))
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
# ---- ambiente
for c in (0,1):
    fx[:,c]+=ruido(700,7000,[(0,.02),(4.9,.02),(5.05,.2),(7.2,.2),(7.25,.05),(8.6,.05),(8.65,.012),(10,.02),(15,.02),(17,0),(25.9,0),(26.05,.2),(29.55,.22),(29.62,0),(30,0)])      # lluvia
    v=curva([(0,.06),(5,.1),(7.2,.14),(8.6,.05),(8.7,0),(10,.05),(17,.1),(19,.4),(21,.42),(26,.42),(29.5,.3),(29.62,0),(30,0)])*(1+.5*np.sin(2*np.pi*.23*t+c)+.25*np.sin(2*np.pi*.61*t)); fx[:,c]+=bp(g.standard_normal(N),180,650)*v     # viento
# pluma, burbujas, chispas
for a in np.arange(2.05,3.75,.19): k=int(.13*SR); pon(fx,hp(g.standard_normal(k),2800)*np.hanning(k)*.09*g.uniform(.6,1),a+g.uniform(0,.04),1,-.1)
for a in np.sort(g.uniform(.3,5,16)): k=int(.05*SR); tt=np.arange(k)/SR; f=g.uniform(350,800); pon(fx,np.sin(2*np.pi*(f*tt+f*6*tt**2))*np.hanning(k),a,.07,.4)
def chispa(d): k=int(d*SR); return hp(g.standard_normal(k),1500)*(g.random(k)<.02)*np.exp(-np.arange(k)/k*2)*2+.2*np.sign(np.sin(2*np.pi*110*np.arange(k)/SR))*env(k,.005,d*.6)*.5
for a in (.47,1.13,1.37,3.2,4.37,4.6): pon(fx,chispa(.17),a,.28,.3)
k=int(3.5*SR); tt=np.arange(k)/SR; pon(fx,lp(np.sign(np.sin(2*np.pi*(50*tt+4*tt**2))),1400)*np.linspace(0,1,k)**2,5.0,.13)      # carga eléctrica
fx[int(8.5*SR):int(8.6*SR)]*=np.linspace(1,.2,int(.1*SR))[:,None]
# truenos anclados a los rayos de la imagen
for f,v,c in ((160,.3,.4),(196,1.0,1),(222,.28,.2),(268,.0,0),(312,.25,0),(421,.3,0),(660,.45,.3),(690,.6,.6),(752,.6,.5),(796,.3,0),(842,.5,.3),(882,1.05,1)): v and pon(fx,trueno(4 if f!=882 else .72,c),f/30,v*.75,g.uniform(-.3,.3))
k=int(1.0*SR); tt=np.arange(k)/SR; pon(fx,(bp(g.standard_normal(k),500,2600)*.7+bp(g.standard_normal(k),250,500))*np.sin(np.pi*np.clip(tt/.75,0,1))**1.4,9.02,.55)     # primera bocanada
for j in range(9): a=9.95+j*.62-(j>6)*.03; [pon(fx,timbal(.5,48),a+d,v) for d,v in ((0,.42),(.2,.26))]                                                    # latido
for j in range(16): k=int(.5*SR); tt=np.arange(k)/SR; f=g.uniform(2200,7000); pon(fx,np.sin(2*np.pi*f*tt)*np.exp(-tt*g.uniform(12,30)),13.8+abs(g.normal(0,.05)),.07,g.uniform(-.2,.6))      # vidrio
def golpe(d,f,b): k=int(d*SR); tt=np.arange(k)/SR; return np.sin(2*np.pi*f*tt)*np.exp(-tt*11)+lp(g.standard_normal(k),b)*2.2*np.exp(-tt*22)
k=int(1.3*SR); tt=np.arange(k)/SR; pon(fx,bp(np.sign(np.sin(2*np.pi*(70+25*np.sin(tt*5))*tt*3)),300,1500)*env(k,.4,.3),15.75,.045)   # rechinido
pon(fx,golpe(1.2,52,500),16.93,.95); pon(fx,golpe(.4,150,1600),18.38,.55,.1); pon(fx,golpe(.4,135,1600),18.46,.45,.2)
for a in (*np.arange(17.3,18.0,.36),*np.arange(19.1,21,.5)): k=int(.2*SR); pon(fx,bp(g.standard_normal(k),900,3800)*np.hanning(k)*(g.random(k)<.4),a,.3)       # pasos en la nieve
for a in (21.55,21.9,22.3,22.75,23.1): k=int(.6*SR); tt=np.arange(k)/SR; pon(fx,(np.sin(2*np.pi*(900*np.exp(-tt*9)+90)*tt)*.6+hp(g.standard_normal(k),1200)*(g.random(k)<.05))*np.exp(-tt*9),a,.34,g.uniform(-.3,.3))   # hielo
# ---- música: re menor. Tema: re–fa–mi–la
for m,a,d in ((38,.0,5.2),(50,.5,1.5),(53,1.8,1.2),(52,2.9,.9),(45,3.7,1.4)): pon(mus,cuerda(m,d+.5,.35,.7,1100),a,.75 if m!=38 else .5,-.15)
for j,m in enumerate((38,45,50,53,57,61,62,65)): d=6.55-5.0-j*.13; pon(mus,cuerda(m,d,1.1,.12,1500+j*250),5.0+j*.13,.34,(j%3-1)*.4)
k=int(1.5*SR); pon(mus,cuerda(74,1.5,1.4,.05,5000)*np.linspace(0,1,k)**2,5.05,.6)
for m in (26,38,45,50): pon(mus,cuerda(m,1.9,.01,1.3,1500),196/30,.6)
pon(mus,timbal(2.4,50),196/30,1.0)
pon(mus,cuerda(86,4.9,1.6,1.0,6000,3),10.05,.17,.3); pon(mus,cuerda(87,3.2,1.6,1.0,6000,3),11.6,.12,-.3)
for m,a in ((38,10.0),(39,12.4)): pon(mus,cuerda(m,2.7,.5,.8,700),a,.75)
for m,a in ((62,15.2),(65,15.9),(64,16.6),(57,17.5),(62,18.4),(65,19.0),(69,19.6),(64,20.3)): pon(mus,piano(m),a,.42,.15)
for m,a,d in ((50,15.1,2.4),(46,17.4,1.9),(43,19.1,2.1),(57,15.1,2.4),(53,17.4,1.9),(58,19.1,2.1)): pon(mus,cuerda(m,d+.3,.6,.7,1300),a,.36,-.2)
for notas,a,d in (((38,50,57,62,65),21,1.2),((34,46,53,58,65),22.2,1.2),((31,43,55,58,67),23.4,1.15),((33,45,57,61,69),24.55,1.1)):
    for j,m in enumerate(notas): pon(mus,cuerda(m,d+.12,.12,.25,2600),a,.42,(j%3-1)*.4)
    for m in notas[2:]: pon(mus,coro(m,d+.2),a,.42,.1)
    pon(mus,timbal(1.5,55),a,.8); pon(mus,timbal(1,60),a+d*.66,.4)
for m,a,d in ((38,26.0,3.6),(50,26.1,1.0),(53,26.95,.9),(52,27.7,.9),(45,28.45,1.1)): pon(mus,cuerda(m,d+.2,.3,.4,1100),a,.8 if m!=38 else .5,-.15)
for m in (62,65,69): pon(mus,coro(m,2.3),27.2,.2)
pon(mus,timbal(.7,45),882/30,.9)
# sala
k=int(2.2*SR); tt=np.arange(k)/SR
def sala(B,w): return B+w*np.stack([fftconvolve(B[:,c],lp(g.standard_normal(k),4500)*np.exp(-tt*2.8)*.035)[:N] for c in (0,1)],1)
mus=sala(mus,.8); fx=sala(fx,.3)
sil=curva([(0,1),(8.55,1),(8.64,0),(9.92,0),(9.97,1),(29.6,1),(29.68,0),(30,0)]); mus*=sil[:,None]; fx*=curva([(0,.0),(.03,1),(29.62,1),(29.72,0),(30,0)])[:,None]
B=mus*.62+fx*.8; B=np.tanh(B/np.abs(B).max()*1.9)*.8
w=wave.open('/tmp/claude-0/s/686452549472/scratchpad/mezcla.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((B*32767).astype(np.int16).tobytes()); w.close()
rms=[round(20*np.log10(np.sqrt((B[int(i*SR):int((i+1)*SR)]**2).mean())+1e-9)) for i in range(30)]; print(rms); m=[round(20*np.log10((np.sqrt((mus[i*SR:(i+1)*SR]**2).mean())*.62+1e-9)/(np.sqrt((fx[i*SR:(i+1)*SR]**2).mean())*.8+1e-9))) for i in range(30)]; print('musica-efectos',m)
