"""Hoja de personajes: hacer.py ficha prueba 0 · o cuadro 0 a tamaño completo."""
from gatos import *
NF=30; VOZ=[]
def cuadro(c,f):
    c.clear(hx('#FFF3E0')); texto(c,'PUROS GATOS',120,540,200,'#FF5F7E',F7,O,20)
    for i,(g,n,t,col,s) in enumerate((('K','KITTY','el mayor, tranquilo','#8E6BFF',1.0),('P','PANCHO','el travieso','#3FC7B4',1.0),('M','MONI','el torbellino','#FF8A3C',1.08),('B','KIBI','el bebé cariñoso','#FF5F7E',1.12))):
        x=290+500*(i%2); y=880+810*(i//2); P(c,rect(x-230,y-610,x+230,y+170,40),osc(col,1.0),9,.93); c.drawPath(cir(x,y-6,170,30),pt(O,al=60))
        sentado(c,g,x-20,y,s,8,pup=.7); texto(c,n,84,x,y+92,'#FFFFFF',F7,O,16); texto(c,t,40,x,y+146,'#FFFFFF')
