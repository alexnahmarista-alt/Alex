import skia,cv2,numpy as np
from es2d import txt,pt,hx,OUT,AN
L=[('facetas','1. El que ya conoces'),('plastilina','2. Plastilina'),('bloques','3. Bloques'),('papel3d','4. Papel doblado'),('maqueta','5. Maqueta'),('caricatura','6. Caricatura'),('recortes','7. Recortes de papel'),('sombras','8. Sombras negras'),('comic','9. Cómic'),('gis','10. Pizarrón con gis'),('lapiz','11. Cuaderno a lápiz'),('acuarela','12. Acuarela'),('pixel','13. Videojuego'),('letras','14. Letras que se mueven'),('mapa','15. Mapa animado'),('grafica','16. Gráfica')]
w,h=540,960; g=30; T=92; s=skia.Surface(4*w+5*g,4*(h+T)+g); c=s.getCanvas(); c.clear(hx('#15131A'))
for i,(n,t) in enumerate(L):
    x=g+(i%4)*(w+g); y=(i//4)*(h+T); a=cv2.resize(cv2.imread(str(OUT/f'{n}.png')),(w,h),interpolation=cv2.INTER_AREA); a=np.dstack([a,np.full((h,w),255,np.uint8)]).copy(); c.drawPath(txt(t,46,x,y+68,0),pt('#FFFFFF')); c.drawImage(skia.Image.fromarray(a,colorType=skia.kBGRA_8888_ColorType),x,y+T)
s.makeImageSnapshot().save(str(OUT.parent/'estilos-curry.png'),skia.kPNG)
