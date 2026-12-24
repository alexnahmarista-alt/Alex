---
name: gatos-3d
description: Hace reels verticales 100 % animados por código en el formato «Gatos 3D»: un gatito 3D caricatura de pelo esponjoso y ojos enormes, en una casa de colores pastel tipo juguete, que explica un dato curioso de su comportamiento («¿Sabías que tu gato cree que…?») con datos verificados; arriba una píldora roja con el tema y el subtítulo blanco grueso palabra por palabra con la palabra clave en caja azul; tarjetitas con ícono, globos de «miau» y corazones; voz con ElevenLabs. Sirve igual para perros u otras mascotas. Usar cuando el usuario pida «gatos 3D», «datos curiosos de gatos», «por qué mi gato hace X», «mascota 3D peludita».
---

# Gatos 3D · reel animado por código (Blender)

Haces el video COMPLETO y lo entregas: guion → voz → animación → render → QA → video final abierto. No entregues planes ni partes.
Un video a la vez, con el tema y la voz del usuario. Nada de producción masiva ni de automatizar canales.

**Cómo está hecho este kit:** el motor es el de «Diorama animal 3D» (Blender Eevee, animal 3D animado por código, anclas por palabra, textos
compuestos con skia, voz, master y QA ya probados). Su manual completo está en **`BASE-motor.md`**: de ahí salen los comandos, la instalación,
la voz, las anclas, el QA y las reglas generales. **Este SKILL.md manda sobre `BASE-motor.md` en todo lo que sea look, guion y ritmo**
(este formato NO es low-poly facetado: es suave, con pelo y colores pastel).
Si el usuario te corrige algo nuevo, agrégalo a la sección 7 de ESTE archivo en el mismo turno.

**Regla de oro: una vez que empiezas, no le preguntas nada al usuario** ni le pides que confirme o elija: tú decides todo
(variante, guion, escenas, música, reintentos, gasto de voz) y sigues hasta entregar el video. Lo único que se le pide a la persona es la voz, AL FINAL (§ 0b).

## 0 · Primera vez
Primero, `BASE-motor.md § 0`: un solo comando instala todo (lo corres tú, en segundo plano) y la única pregunta es la de la voz. **El gato, la sala y las capas de texto YA VIENEN HECHOS** en
`motor/variantes/gatos/` (no se construyen): `gato.py` (gatito atigrado con pelo esponjoso por mechones, ojos enormes con brillo, rig por
objetos: respira, ladea la cabeza, parpadea, mueve orejas y cola), `sala.py` (sala pastel y luz de día), `comun3d.py` (materiales mate,
pelaje atigrado y el nodo de pelo), `escena_demo.py` (escena de Blender, cámara y render), `textos.py` (píldora, subtítulo con sombra dura,
caja azul, tarjetita, «?», corazones, destellos) y `motor.py` (comandos). Las fuentes **Nunito** (Black) y **Space Mono** (Bold) ya están
en `motor/nucleo/fuentes/` con su OFL.txt. Para comprobar que todo funciona, corre la demo (8 s, sin voz):
```
~/.venvs/gatos-3d/bin/python motor/variantes/gatos/motor.py demo --salida demo-gatos-3d.mp4
~/.venvs/gatos-3d/bin/python motor/variantes/gatos/motor.py prueba 1.5 5.5     # solo cuadros de control (JPG)
```
Blender se busca en la variable `BLENDER`, luego en el PATH y luego en `/Applications/Blender.app`; ffmpeg en `FFMPEG`, el PATH o
el de `imageio-ffmpeg`.

## 0b · La voz se pide AL FINAL, de uno en uno (manda sobre cualquier otra parte que diga cuándo preguntar)
Primero haz todo lo que no necesita voz (datos, guion, prueba sin voz) sin preguntar nada. Cuando ya solo falte la voz
(si `PY "<SKILL>/instalar/voz_ia.py" --estado` ya dice qué eligió, no preguntes):
- Si trabajas en la computadora de la persona (no en la nube del chat de Claude) y `--puede` dice ELEVEN_OK: corre `PY "<SKILL>/instalar/voz_ia.py" --pedir` en segundo plano. Abre en el navegador de la persona
  una página de SU compu para pegar la llave (tú nunca la ves); la valida, la guarda en `~/.club-videos/elevenlabs.env` (permisos 600,
  fuera de la skill), elige su voz y dice el saldo. Dile: «Ahora necesito tu llave de ElevenLabs para que el video tenga voz. Te abrí una
  página: dale clic al botón azul que dice "Abrir ElevenLabs".» Guíala de a un paso, con frases cortas, y espera su «listo» antes del
  siguiente: entrar o crear su cuenta (la contraseña la escribe ella en la página de ElevenLabs: **nunca se la pidas**), «Create API Key»,
  ponerle un nombre, copiarla y pegarla en la página. Cuando salga LLAVE_GUARDADA, sigue. **Nunca repitas ni copies la llave.**
  Si sale SIN_NAVEGADOR: que la pegue en el chat y pásala por la entrada (`--clave -`), nunca dentro del comando.
- Si estás en la nube (chat de Claude en el celular o la web), si no tiene cuenta, no quiere, o sale ELEVEN_BLOQUEADO: `--sin-ia`, dale el guion y dile «¿Me mandas una nota de voz
  leyendo este texto? Así el video lleva tu voz.»; con el audio, `PY "<SKILL>/instalar/voz_propia.py" <proyecto> <archivo>`.
- Si tampoco quiere grabarse: `PY "<SKILL>/instalar/voz_compu.py" <proyecto>` (voz gratis de la computadora) y termina el video.

**En la nube o en Linux:** el instalador es el mismo (`bash "<SKILL>/instalar/instalar.sh"`). Si Blender o el modelo de Whisper no se
pueden bajar de su página, los baja de PyPI o de la copia pública: no hagas nada distinto. ElevenLabs suele estar bloqueado en la nube:
entonces la voz es la grabada de la persona o la de la computadora (§ 0b).

## 1 · Flujo por cada video
El de `BASE-motor.md § 1` y § 4 (escena por tema + `guion.json` con `lineas`, `eventos`, `textos`) con el motor `motor/variantes/gatos/motor.py`
y estas diferencias:
1. **Investiga el comportamiento** en fuentes serias (etología, veterinarias, universidades, artículos científicos). Fuentes con URL en
   `descripcion.md`. Si el dato es una teoría y no un hecho, el guion lo dice («se cree», «los expertos piensan»). Nada inventado.
2. Tabla frase → qué hace el gato en pantalla → tarjetita/ícono → palabra clave. Una escena por idea.
3. Enséñale tabla y guion en pocas líneas y sigue sin esperar su aprobación (decide tú).

## 2 · El estilo (medido cuadro por cuadro en el formato original)
**Formato:** 1080×1920, 30 fps, 60–80 s (original: 74.7 s), voz cálida y cercana, **música de fondo continua, suave y muy baja**
(piano/caja de música; opcional, solo con derechos), efectos tiernos.

### 2.1 El gato (protagonista)
- **Gatito caricatura** estilo juguete de peluche: cabeza grande y redonda (≈ 40 % del cuerpo), **ojos enormes** negros brillantes con iris
  amarillo `#F2C230` y dos brillos blancos, nariz rosa triangular, bigotes blancos largos y finos, orejas con interior rosa, patitas cortas.
- **Pelo esponjoso real** (Blender hair curves / partículas, 1.5–3 cm, con mechones en la punta): atigrado café `#8A5A33` con rayas oscuras
  `#3E2616` y pecho/patas crema `#F1E3C8`. Otros gatos del reparto: gris atigrado plateado, naranja `#E8913A`; un ratón blanco de juguete.
- **Animación viva siempre:** respira, mueve la cola en S, parpadea, gira la cabeza a quien habla, orejas que se mueven. Gestos de gato reales:
  amasar con las patitas, parpadeo lento, frotarse, sentarse, maullar (boca abierta + globo).

### 2.2 Los sets (casa de juguete pastel)
- **Sala:** sofá verde lima `#A8C06C` muy redondeado con cojines blanco y amarillo `#F2D978`, mesita/vaso de madera, tapete de rayas
  crema/rosa/verde pálido, pared blanca, ventana con cortinas amarillas, cuadro con dibujo de gato. Luz suave de día, sombras suaves.
- **Jardín:** pasto low-poly en conos verdes claros, árbol de tronco cilíndrico con copa redonda, flores blancas, tronco hueco; luz clara.
- **Calle:** pared de ladrillo rosado y banqueta blanca (para gatos de la calle).
- **Cama de dona** amarilla con borde punteado (mamá con gatitos).
- Todo en materiales mate tipo arcilla/plástico suave, esquinas redondeadas, sin contornos. Profundidad de campo suave al fondo.

### 2.3 La persona («tú», el humano)
Muñeco tipo maniquí de madera pintado: cabeza esférica color piel con pelo café en casco, ojos de punto y sonrisa simple, playera naranja
`#E8743B`, jeans azules `#3F5FA8`, tenis blancos; articulaciones de cilindros. Solo aparece cuando la frase habla de «tú»/«contigo»
(acaricia, se sienta en el sofá, mano gigante que acaricia la cabeza del gato al final).

### 2.4 Texto (capas fijas)
- **Píldora de tema** (y≈210): rectángulo rojo `#D84848` radio 8 px, texto blanco **Space Mono Bold 24 px en MAYÚSCULAS** con espaciado
  amplio («EN SU CABEZA», «IDIOMA GATO», «TE AMA»). Cambia en cada idea. Sombra suave debajo.
- **Subtítulo** (y≈290–420, máx. 2 renglones, 3–7 palabras): **Nunito Black 64 px** blanco con contorno oscuro fino y **sombra dura gris
  oscuro desplazada 4 px hacia abajo** (efecto 3D). Palabra por palabra: las que vienen al 0 % y cada una entra con fundido rápido.
- **Palabra clave:** encerrada en caja redondeada (radio 10 px) con **borde azul `#3B8BEB` de 4 px** y relleno azul muy claro translúcido
  (`#CFE4FA` al 45 %). Una por bloque.
- **Tarjetitas con ícono** (≈ 130 px): tarjeta blanca redondeada con sombra suave, ícono simple de línea/color pastel arriba y etiqueta gris
  pequeña abajo («Bebé», «Gatito», «Tamaño», «Idioma gato», «Leche de mamá», «Te quiero», «Mamá · Eres tú»). Entra con pop junto al gato.
- **Globos y signos:** globo de diálogo blanco con borde gris («¿Miau?», «¡Miau!»), signos «?» flotantes, puntos suspensivos, copo azul
  (congelado), tache rosa sobre el globo, corazones rosas `#F48FB1` que suben, anillos amarillos de «clic» al amasar.

### 2.5 Cámara
Planos medios y primeros planos a la altura del gato (cámara baja), lente 50–70 mm, **empuje lento constante**; corte seco al cambiar de
idea/set; primer plano de la cara para los momentos tiernos (parpadeo lento, «te ama»). El gato siempre en el tercio de abajo o al centro,
entre y≈900 y y≈1650; nunca tapado por los textos.

### 2.6 Audio
Voz del usuario en una toma, tono tierno. Efectos: maullido corto de gatito en cada «miau», pop de tarjetita, ronroneo bajo en los momentos
tiernos, campanita al revelar. Nunca encima de una palabra clave. Música opcional muy baja. −14 LUFS, pico ≤ −1 dBTP.

## 3 · Guion (fórmula)
1. **Gancho = dato sorprendente en pregunta:** «¿Sabías que tu gato [cree/hace] [algo inesperado]?» + «Suena raro, pero…» (≤ 6 s).
2. **El mito:** «Muchos creen que… pero [lo que de verdad pasa].»
3. **La explicación** en 3–5 pasos de causa y efecto, cada uno con su escena (naturaleza → casa → «y llegas tú»).
4. **«Y aquí viene lo raro»** (el dato más sorprendente, verificado).
5. **«Mira a tu gato»:** 2–3 conductas que el público puede comprobar HOY en su propio gato.
6. **Cierre tierno** que regresa al gancho y habla al dueño («Tu bebé gigante todavía te ama»).
Segunda persona, presente, frases de 2–5 s, 160–210 palabras. Temas que caben: por qué amasa, por qué tira cosas, por qué te trae regalos,
por qué duerme tanto, por qué se mete en cajas… (y en perros: por qué te huele, por qué inclina la cabeza…).

## 4 · Gato, sets y humano
**Ya vienen hechos en `motor/variantes/gatos/`** (probados con la demo): para cada video se reutilizan y solo se agregan escenas.
- `gato.py`: `construir(paleta)` arma el gatito (cuerpo, pecho crema, ancas, patas con patitas crema, cabeza grande con hocico crema, ojos
  enormes con iris amarillo y 2 brillos, nariz rosa, orejas con interior rosa, bigotes y cola en cadena) con **pelo por mechones** (nodo de
  geometría de `comun3d.grupo_pelo`: conos finos repartidos sobre la superficie con el mismo material atigrado; Eevee lo aguanta, ~2 s por
  cuadro a 1080×1920). Paletas `cafe`, `gris`, `naranja`. `animar(partes, f)` es función pura del cuadro: respira, mueve la cola en S,
  ladea la cabeza, parpadeo rápido y **parpadeo lento**, orejas atentas; los tiempos de cada gesto se pasan en `guion`.
  Falta por agregar cuando el guion lo pida: `caminar`, `amasar`, `maullar` (boca), `frotar`, `congelarse`.
- **`mis_gatos.py`: LOS GATOS DEL USUARIO (Kitty, Pancho, Moni y Kibi). Son los protagonistas por defecto; el café solo si lo pide.**
  `construir('K'|'P'|'M'|'B', lugar, giro, detalle=.55)` y `posar(p, f, fps, T, gestos)`: párpados, boca, mirada, ladeo, orejas caídas,
  amasar, levantar la pata, agacharse y cola. Cómo es cada uno: `puros-gatos/SKILL.md`. Moni es ella; los otros tres, él.
  `mi_casa.py`: pared de piedritas, piso de madera, tapete y torre gris. `escena_mis_gatos.py`: los cuatro juntos (o `--solo K`), plantilla
  de escena; `fijar()` aligera el pelo y NO se quita (sin eso tarda 4 veces más). En la nube, ~10 s por cuadro a escala .6.
- `sala.py`: `sala()` y `luz_de_dia()` con los colores de § 2.2. Faltan `jardin()`, `calle()` y `cama_dona()` (mismo estilo: cajas
  redondeadas con `comun3d.caja_redonda` y materiales `mate`).
- `humano.py`: todavía no existe; se hace la primera vez que un guion lo necesite (el muñeco de § 2.3).
- `textos.py`: las capas de § 2.4 (píldora, subtítulo con sombra dura y caja azul de varias palabras, tarjetita con ícono, «?», corazones,
  destellos). Para un video nuevo se escribe un guion como `GUION_DEMO` con los tiempos de las palabras (anclas de la voz).
- `escena_demo.py`: plantilla de escena (sala + gato + cámara baja de 50 mm con empuje lento y regreso para el loop).

## 5 · Voz, QA y reglas generales
Las de `BASE-motor.md § 5 a § 8` (toma corrida, que quepa en el saldo, nunca regenerar una voz que ya salió bien, choques 0, QA `ok: true`).

## 6 · Lista de revisión de este formato
- [ ] El gato tiene pelo esponjoso, ojos enormes con brillo y se mueve SIEMPRE (nada congelado más de 1 s).
- [ ] Lo que hace el gato en pantalla es literalmente lo que dice la frase (amasa cuando dice «amasa», maúlla cuando dice «maúlla»).
- [ ] Píldora roja con el tema en cada idea, subtítulo blanco con sombra dura y UNA palabra clave en caja azul por bloque.
- [ ] Tarjetitas con ícono en los conceptos, nunca más de una a la vez.
- [ ] Colores pastel y luz suave en todo; sin contornos negros (no es el estilo toon).
- [ ] Nada importante arriba de y≈180, abajo de y≈1650 ni en la columna derecha (x > 980).

## 7 · Reglas de este formato (obligatorias)
- Datos de comportamiento verificados; si es teoría, se dice. Nada que recomiende algo dañino para el animal.
- Ternura sin burla: nunca se ríe del animal ni del dueño.
- Sin marcas ni logos (de comida, arena, juguetes) en los sets.
- Un video a la vez, con la voz del usuario.
- En sus videos salen sus cuatro gatos (`mis_gatos.py`), con sus colores y su carácter; sus fotos nunca se suben al repositorio.
