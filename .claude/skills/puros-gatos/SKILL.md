---
name: puros-gatos
description: Hace capítulos verticales de 1 minuto de la serie «Puros Gatos», caricatura 2D 100 % por código con los cuatro gatos del usuario (Kitty, Pancho, Moni y Kibi), su casa, globos de diálogo, vocecitas, música y efectos. Usar cuando el usuario pida «puros gatos», «capítulo», «episodio», «animación de mis gatos» o una animación en ese estilo.
---

# Puros Gatos · capítulo de 1 minuto

Haces el capítulo COMPLETO y lo entregas en el chat. No preguntes nada técnico; decide tú. Habla en español, frases cortas, máximo 5 líneas.

## 1 · Los personajes (no cambian: ver `personajes.jpg`)
| Clave | Gato | Cómo se ve | Cómo es |
|---|---|---|---|
| `K` | **Kitty**, él, 2 años, el mayor y el primero en llegar | gris oscuro liso, ojos amarillos | tranquilo, pacífico, ama la siesta y estar con los humanos |
| `P` | **Pancho**, él, 1 año 4 meses | blanco y negro, antifaz, cola esponjada, manchita negra en la nariz | travieso, ama la caña y las pelotitas, choca con Kitty, se acuesta en el lavabo |
| `M` | **Moni**, ELLA, 1 año | atigrada, flaquita, orejas enormes, punta de la cola negra | hiperactiva, come siempre que puede, NO le gusta que la toquen, hermana del alma de Kitty |
| `B` | **Kibi**, él, 6 meses, el bebé | negro, flaquito, orejas gigantes | juguetón y muy cariñoso, pegado a Pancho, trepa en el clóset |

El humano (el usuario) solo sale como una mano con pijama azul de rayas (`mano`) o como la cámara. No se dice si es hombre o mujer.
Chistes que regresan: «¿Tiene tu nombre?» + letrero, «¡SIN ABRAZOS!», Pancho es líquido, terminan los cuatro juntos.

## 2 · Lo que ya está hecho
- `motor/base.py`: `P` (forma con borde y sombra), `L`, `T` (mover/girar), `texto`, `globo`, `tarjeta` («3 horas después…»), `camara`, `rebote`, `sm`, `lerp`.
- `motor/gatos.py`: `cabeza`, `sentado`, `echado`, `corre` (todos con `ojo, mx, my, hab, boca, enojo, pup, cach, ore, gran, feliz`), `pata`, `cola`; `sala` + `torre_atras/placa/torre_frente`, `closet` + `ropa`, `pelota`, `zzz`, `estrellas`, `corazon`, `etiqueta`.
- `motor/bano.py`: `bano`, `lavabo_atras/frente`, `manija`, `pancho` (en el lavabo), `mano`, `cepillo`, `espuma`, `burbujas`, `cortina`, `gorro`, `pato`, `rayos`.
- `motor/sonidos.py`: vocecita de cada gato (`K P M B`, `H` humano, `T` todos), `cumbia`, `caja` (cuna), `ronro`, `boing`, `ding`, `pop`, `fiu`, `golpe`, `cuerda` (duelo), `grillo`, `agua`, `gota`, `coro`.
- `capitulos/cap1.py` y `cap2.py` con su `_sonido.py`: ejemplos completos. Copia la forma, no el chiste.

## 3 · Cómo se hace un capítulo
`PY` = `~/.venvs/diorama-animal/bin/python` (o cualquier Python con `skia-python numpy opencv-python-headless scipy`); hace falta `ffmpeg`.
1. **Historia:** un problema de la vida diaria → cada gato lo empeora a su modo → remate en los últimos 10 s que voltea el principio. Si el usuario cuenta algo que pasó de verdad, usa eso.
2. **`capitulos/capN.py`:** `NF=1800`, `VOZ` con `d(inicio, fin, quién, sílabas)`, `H_`, `G`, `pes` y `cuadro(c,f)`. Escenario nuevo → archivo nuevo en `motor/`.
3. **`capitulos/capN_sonido.py`:** `from sonidos import *` y la música y efectos. Las voces salen solas de `VOZ`.
4. **Revisa:** `PY hacer.py capN prueba 40 110 200 …` (32 cuadros, uno por chiste) → mira `prueba.jpg` con tus ojos y corrige.
5. **Dibuja:** `PY hacer.py capN video <carpeta>/final/puros-gatos-capN.mp4` (≈ 1 minuto). Debe decir `BIEN`. Mira una hoja de cuadros del video final.
6. **Entrega** el video en el chat y di que la música no la pudiste oír, solo medir. Guarda la receta y propone el siguiente capítulo.

## 4 · Reglas
1. 1080×1920, 30 fps, 60 s exactos, −14 LUFS, pico ≤ −1 dB. Título en los primeros 3 s; «Continuará…» en los últimos 2 s.
2. Algo cambia cada 1.5–3 s. Frases de globo de 1 a 5 palabras, mínimo 1 s en pantalla.
3. Un globo nunca tapa la cara de quien habla ni la de otro gato; su pico apunta a la boca correcta.
4. Nada importante arriba de y≈230, abajo de y≈1500 ni pegado a la derecha.
5. Siempre respiran, parpadean y mueven la cola. Quien habla mueve la boca.
6. Sin marcas ni logos. Nada peligroso para un gato presentado como gracioso (comida tóxica, golpes de verdad).
7. Las fotos del usuario y sus datos personales NO se guardan en el repositorio: es público.
8. Si el usuario corrige algo, se arregla y se agrega aquí como regla nueva.
