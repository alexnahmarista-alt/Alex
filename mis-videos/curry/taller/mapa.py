import json,math
d=json.load(open('atlas/package/states-albers-10m.json')); tr=d['transform']; s,t=tr['scale'],tr['translate']; A=[]
for a in d['arcs']:
    x=y=0; L=[]
    for p in a: x+=p[0]; y+=p[1]; L.append((x*s[0]+t[0],y*s[1]+t[1]))
    A.append(L)
def anillo(r):
    o=[]
    for i in r: L=A[i] if i>=0 else A[~i][::-1]; o+=L if not o else L[1:]
    return o
P=[]
for g in d['objects']['states']['geometries']:
    if g['properties']['name'] in('Alaska','Hawaii','Puerto Rico'): continue
    for q in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]):
        r=anillo(q[0])
        if len(r)>12: P.append(r)
def alb(lon,lat):
    r=math.radians; p1,p2=r(29.5),r(45.5); n=(math.sin(p1)+math.sin(p2))/2; c=math.cos(p1)**2+2*n*math.sin(p1); f=lambda la:math.sqrt(c-2*n*math.sin(la))/n
    q=lambda lo,la:(f(la)*math.sin(n*lo),f(la)*math.cos(n*lo)); a=q(r(lon+96),r(lat)); b=q(r(-.6),r(38.7)); return 487.5+1300*(a[0]-b[0]),305+1300*(a[1]-b[1])
json.dump(dict(p=P,c={k:alb(*v) for k,v in dict(Akron=(-81.52,41.08),Davidson=(-80.85,35.50),SF=(-122.42,37.77)).items()}),open('mapa.json','w')); print(len(P),json.load(open('mapa.json'))['c'])
