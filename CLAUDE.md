# Proyecto Meta — memoria para Claude

> **Rama `proyecto-meta-videos-largos`**: aquí se trabajan los VIDEOS LARGOS (YouTube, 8–10 min, domingo 7 pm).
> Video 01: `guiones/largos/01-gta6-jason-lucia/` — guion verificado (`guion-adaptado.md`), texto para la voz de CapCut
> (`voz-capcut.txt`). El usuario sube la voz y las fotos a `entrada/` (o las manda por el chat).
> Video 01 ARMADO con voz ElevenLabs (Ingrid, 1 toma, `assets/voces/largo01-parte{1,2,3}.mp3`, 7,692 créditos):
> `produccion/largo.py <largo.yaml> voz|cues|video [--parte N]` (16:9 720p, render por partes de 2 min en paralelo,
> imágenes del usuario en `entrada/fotos/`, cambios de imagen/rótulos/stickers por frase en `largo.yaml`).
> Publicación: `publicar-youtube.txt`. Plan: GTA el jueves 26-nov (única vez), largo 02 yandere el domingo.
> Las fotos realistas sugerentes que mande el usuario NO se usan ni se suben (regla de la biblia).
> v2 (pedido del usuario: más atractivo visual): Yami anime habla (lipsync `yami: seria`, `hasta:`) entrando por un lado
> en frases clave; stickers Yami IRL; tarjetas de capítulo con retratos HD; arte OFICIAL de Rockstar (`rockstar:` →
> se descarga a ~/.cache/proyecto-meta/imagenes, NO al repo) con crédito en pantalla; foto de Kahneman (Commons);
> música del usuario `assets/musica/tense-bassline.mp3` en bucle a -29 LUFS con ducking bajo la voz; barra de progreso.
> `largo.py ... muestra --t 24 91` saca cuadros sueltos para revisar; `... audio` rehace solo la mezcla.
> Largo 02 (yandere, domingo): ARMADO. `guiones/largos/02-yandere/guion.md` (🔁 = audio reutilizado de r1/r4/r5) →
> `produccion/montaje.py guion.md textos|armar largo02` (corta audios viejos en silencios + 3 partes nuevas) →
> `assets/voces/largo02-montaje.mp3` → `largo.py largo.yaml voz|video`. Nuevos elementos en largo.py: `cosplay:` (foto
> inclinada), `portada:` (portada oficial chica), `irl: [caras]` (Yami realista estilo PNGtuber, rebota con la voz),
> fondos verticales de Reels se recortan a 16:9. Cosplays con escote: chibi "¡Tsuki, tápate!" (`personajes/yami/chibi/`).
> De él salen r6 (ranking mundial) y r7 (videojuegos): ENTREGADOS (`guiones/largos/02-yandere/reels/`). Eslogan: "Ven, no tengas miedo… yo te explico."
> Los Reels siguen en la rama `proyecto-meta`; al terminar un largo, fusionar aquí → proyecto-meta si hace falta.

## Notas del usuario para los siguientes largos y Reels (28-nov, tras revisar el largo 02 v2)
- **Subtítulos dinámicos: SÍ** (`subs_dinamicos: true`: al centro del espacio libre, palabra activa en naranja neón). Se quedan así.
- **Punto medio de visuales:** el v2 se pasó un poco (demasiadas apariciones). Usar `relleno` más espaciado
  (p. ej. `espera: 4`, `cada: 7`, `dur: 5`) y menos stickers/cosplays seguidos; que cada aparición tenga motivo.
- **Sí usar material real de la época** en casos y datos: recortes/portadas de periódicos, portadas de revistas o juegos,
  con crédito en pantalla y "© de sus respectivos autores" en la descripción (uso de comentario). Siguen prohibidas las
  fotos de víctimas, cuerpos, sangre o escenas del crimen.
- **Reels que salen de un largo** (`produccion/reel_de_largo.py` + `largo.py` con `formato: vertical`): al final, después
  de "¿Tú qué hubieras hecho?", va la voz reutilizable `assets/voces/cta-canal.mp3` ("Si quieres todo el contexto, busca
  el video completo en Otoosantales", se agrega sola) + letrero cobrizo `cta: "VIDEO COMPLETO\nEN OTOOSANTALES"`. ≤ 60 s.
  **No decir "YouTube" ni usar su rojo/logo en Facebook/Instagram** (Meta baja el alcance de lo que promociona otras
  plataformas). `remate: youtube` (voz `cta-youtube.mp3` + letrero rojo) solo para Shorts que se suban a YouTube.
- **Outro de marca en TODOS los Reels y largos** (29-nov): logo OtooTales con el gato, 10 s (`assets/outro/`, sin la
  marca de CapCut, recortado en círculo). `largo.py` lo pega solo (`outro: false` lo quita); en el outro la música sube a
  `outro_lufs: -30`. Así los Reels quedan en ~66–70 s (contenido ≤ 60 s + outro) y pasan del minuto para TikTok.
- **Música:** con la música genérica, `musica_lufs: -50` (a -29/-36/-42 el usuario la oyó alta). Con la canción de Tsuki
  (largo 03 en adelante) va audible todo el video: `-31` + `ducking: 1.6` (ver Largo 03 v2). La voz está bien así.
- **Aprendizajes del análisis de YouTube Studio al largo de GTA (1-dic; promedio de vista: 7 s):**
  1. **Gancho:** el tema (nombre del juego/anime/caso) se dice en la PRIMERA frase y desde el cuadro 0 se ve una imagen
     reconocible del tema (arte oficial/portada). Nada de reflexión genérica de 18 s ni fotos que no correspondan
     (en GTA salió Vinewood = Los Santos, no Vice City).
  2. **Avisos cortos:** spoilers + "no es diagnóstico" en UNA frase hablada (≤ 5 s); el resto como rótulo en pantalla.
  3. **Conceptos densos:** nunca > 10–12 s con la misma imagen; los términos clave aparecen uno por uno al decirlos
     (p. ej. PREVISIBILIDAD → FIABILIDAD → FE), con zoom lento.
  4. Ya aplicado desde el largo 02: subtítulos dinámicos, relleno, Yami IRL/2D, fondos representativos.
- **Etiquetas discutidas** (1-dic, comentario en YouTube: "Kurumi no es yandere"): antes de meter a un personaje en un
  ranking/lista, revisar si la etiqueta se debate; si sí, decirlo ("las que los fans llaman…", "¿cuenta?") y ponerlo en
  pantalla (`fuente: "¿Yandere? Los fans lo debaten"`). Kurumi: su obsesión por Shido es más por su poder que por amor.
- **Colores (2-dic):** `colores: true` → la palabra activa del subtítulo rota naranja/morado/azul; Yami 2D con borde y
  halo morado, Yami IRL con halo azul. Usarlo en todo lo nuevo. Guiones con más sabor (humor ligero, frases con chispa),
  sin perder la verificación. Reel 8 "No son yandere" (Yumeko/Kurumi): entregado; pregunta final abre el tema de las
  4 "dere" clásicas (posible largo). La voz larga se ajusta quitando pausas > 0.38 s antes que acelerar.
- **Tipografía OFICIAL de la marca (2-dic):** A = **Dela Gothic One** (títulos, ganchos, rótulos, capítulos, CTA) y
  C = **Mochiy Pop One** (textos secundarios, nombres, frases tiernas/cómicas, títulos de portada). Ambas OFL en
  `assets/fuentes/`. Estilo `produccion/marca.py` → `texto_marca()`: degradado por personaje (Yami: cobre→rosa→morado;
  Tsuki: azul hielo→lavanda), contorno doble, halo de neón y destellos ✦. `largo.py` la usa por defecto (`marca: false`
  vuelve a Inter). Subtítulos dinámicos siguen en Inter (más legibles en movimiento). Miniaturas y portadas: igual.
- **Duración de los largos (5-dic):** 10 min + unos segundos CON el outro (≈ 9,000–9,200 caracteres de voz a ~15.5
  car/s + pausas entre turnos). Objetivo: anuncios a mitad (≥ 8 min) y más horas de reproducción (llevaban 9 h al 5-dic).
- **Tsuki** entra como "la experta en música" (voz ElevenLabs `COANbszvV52xy2i5YDYX`, la eligió el usuario). Yami lleva la
  psicología; se pasan la palabra con humor. Largo 03: `guiones/largos/03-musica-anime/guion.md` (YAMI:/TSUKI:).
- **Largo 03 (música del anime, 5-dic): ARMADO** (10:37 con outro). Flujo de DOS voces: `produccion/dialogo.py guion.md
  textos` → partes por voz (< 2,900 car.) → ElevenLabs 1 toma → `assets/voces/<id>-<voz>-parteN.mp3` → `dialogo.py guion.md
  armar <id>` → `<id>-dialogo.mp3` + `guion-voz.md` + `turnos.json`. En `largo.yaml`, `turnos: turnos.json` pone sola la
  tarjeta de quien habla (Yami der · Tsuki izq), alternando anime/IRL (`turnos_expr`, `turnos_irl_yami`).
  Tsuki animada: `produccion/tsuki_expresiones.py` → `personajes/tsuki/anime/listas/` (habla con boca, SIN parpadeo: el
  fleco cruza los ojos); Tsuki IRL: `personajes/tsuki/irl/{neutral,habla,parpadeo,habla-parpadeo}.jpg` (halo menta).
  Reels: pre r09–r11 (`remate: false`), post r12–r15 (CTA) en `reels/` con `turnos_de: ../turnos.json`; textos en
  `reels/publicar.txt`; YouTube en `publicar-youtube.txt` + `miniaturas/miniatura-a.jpg`.
  `largo.py ... video` rehace solas las partes más viejas que el YAML o la alineación (antes reusaba la imagen vieja).
  En Reels, el letrero de un concepto NO va en la primera frase (se encima con el gancho de 0–3.2 s).
  **v2 (5-dic, notas del usuario):** Tsuki IRL "hablando" (boca pegada) se veía rara → ahora es PNGtuber como Yami IRL:
  caras fijas `ti_*` (de `personajes/tsuki/irl/originales/`) que rebotan con la voz, marco y halo ROJO NEÓN; la cara
  por turno sale de `turnos_caras: {"inicio del texto": [caras]}` (si no, rota `turnos_irl_tsuki`). La boca 2D de
  Tsuki ya no deja aro oscuro (`tsuki_expresiones.boca_abierta`). Música: «Nami x Nami» (canción de Tsuki, del
  usuario, `assets/musica/tsuki-nami-x-nami.mp3`) en bucle TODO el video y TODOS los Reels: `musica_lufs: -31` +
  `ducking: 1.6` (baja poco al hablar; queda ~21 dB bajo la voz). El usuario: "la canción debe estar en todo el video".
  Portadas con `lado_portada: der` van arriba a la derecha (no tapan a quien habla a la izquierda).
- En general el formato del largo 02 v2 gustó: estructura, guion, Yami 2D + IRL estilo PNGtuber, chibi de censura.
- **Largo 04 (villanos guapos, 14-dic): VOZ LISTA + v1 ARMADO** (`guiones/largos/04-villanos/`). Pedido del usuario:
  **SOLO habla Yami**; Tsuki sale en fotos/cosplays (su voz solo cuando haga falta como experta en música). Voz Ingrid
  1 toma, 4 partes (`assets/voces/largo04-yami-parte{1-4}.mp3` → `dialogo.py ... armar largo04` → 639 s, ~10:50 con outro,
  4,689 créditos). Fondos al óleo `v-*` (`fondos.yaml` con `oleo: true`). **v2 (14-dic)** con los cosplays del
  usuario (Tsuki-Sukuna, Yami-Hisoka, Yami-Light + Tsuki-L, Tsuki con sudadera; ver `cosplays-y-material.md`) y miniatura
  `miniaturas/miniatura-a.jpg`. Fotos anchas: `alto_cosplay` 330–500 para que no tapen los subtítulos.
- **Reels del largo 04 (15-dic, este chat):** 8 Reels r16–r23 en `guiones/largos/04-villanos/reels/` (orden y textos en
  `publicar.txt`). **Pedido del usuario: al final, Otoosantales + logos de YouTube, TikTok y Facebook** → cue
  `cta: "VIDEO COMPLETO\n…"` + `logos: [youtube, tiktok, facebook]` (`_cta_logos` en `largo.py`; PNG en `assets/logos/`,
  íconos de Simple Icons, CC0). Esto reemplaza la regla anterior de "no logo de YouTube en Meta" porque el usuario lo pidió;
  si rinde poco en FB/IG, sacar versión sin `logos:`. En vertical los subtítulos dinámicos van en **Dela Gothic One**
  (tipografía de marca en Reels, 7-dic). Los letreros/portadas de la primera frase se quitan (se enciman con el gancho).
  La rama `ccr-76ee9ad7-vilshw` (otro chat) se fusionó aquí el 15-dic: esta rama ya tiene todo lo de largos 01–04.
- **REGLA DE ORDEN (23-dic, pedido del usuario): el chat/rama `ccr-76ee9ad7-vilshw` es SOLO para videos LARGOS.** Los Reels
  que salgan de un largo se guardan en `proyecto-meta-videos-largos`. Antes de crear cualquier Reel o largo: `git fetch` y
  revisar las otras ramas para no duplicar (el 23-dic se hizo un Reel de Ado que ya existía como r24).
- **Largo 05 (Ado y «La gata bajo la lluvia», 23-dic): ARMADO** (`guiones/largos/05-ado/`, 10:41 con outro). Yami (voz nueva) +
  Tsuki con sus cosplays estilo Ado. Sin audio, clips ni fotos de Ado/Rocío Dúrcal (Content ID); solo portadas oficiales
  (caché). En miniatura o portada, la foto de Tsuki lleva la etiqueta «cosplay de Tsuki» (Ado no muestra su cara).
  Nuevo en `largo.py` (16:9 a dos voces): el rótulo va a la derecha si habla Tsuki (`lado_tarjeta`), su tarjeta espera al
  título del capítulo, `turnos_caras` también sirve para Yami IRL, `y:` elige el recorte de un fondo vertical.
  Caras 2D de Yami: seria, pensativa, sorprendida, susurrando, leyendo, tierna (las demás son solo de Tsuki).
- **Reels del largo 05: r25–r30** en `guiones/largos/05-ado/reels/` de la rama `proyecto-meta-videos-largos` (NO en la de
  largos). `generar.py` escribe los YAML. El r24 ya lo subió el usuario. Siguiente largo acordado: maquiavelismo vs 腹黒.
- **Largo 06 (Elfen Lied, 24-dic): ARMADO** (`guiones/largos/06-elfen-lied/`, ~10:35 con outro). SOLO habla Yami y cita a
  Tsuki ("le pregunté a mi hermana para confirmar"). "Nuestro papá" = el usuario (otoosan); es su anime favorito.
  **Permiso nuevo del usuario: sí usar algunos fotogramas del anime y portadas del manga** en puntos clave: 1 por episodio,
  chicos (`portada:` ancho 440, arriba a la derecha), ≤ 7 s, con «ELFEN LIED · EP. N» y © en pantalla; sin sangre ni
  desnudos, nunca clips ni a pantalla completa. Van por `url:` a la caché, NO al repo (TVmaze, AniList; MangaDex se baja a mano).
  Cosplays Tsuki-Lucy/Nyu recortados sin sangre. Reels r31 (ending "shampoo", SOLO Tsuki) y r32 (dos finales) en la rama
  `proyecto-meta-videos-largos`. Siguiente: maquiavelismo vs 腹黒.
  **Música del largo 06:** «Whispers in Ash» (`assets/musica/whispers-in-ash.mp3`, canción del usuario hecha en Google Flow con
  plan de pago; letra japonesa + «Lacrimosa»). `musica_tramos: [[t_video, t_cancion], ...]` en el YAML: abre el piano solo, luego
  la canción en bucle, y en el capítulo de «Lilium» vuelve el piano. NO usar la melodía real de «Lilium» (Content ID).
  **r32 v2 (24-dic): HECHO**, 2:02 con outro (el usuario pidió que durara más), en `proyecto-meta-videos-largos`. Viñetas sacadas del
  video que mandó (solo caché `el-m-*.png`, NO al repo). **Letrero de censura en viñetas: «H. CENSURA»** (no "¡Tsuki, tápate!"):
  franja maciza pegada a un recorte que ya excluye el desnudo; nunca se usan viñetas con desnudos ni sangre.
  Revisar los fondos generados: una silueta bajo una cadena de columpio parecía un ahorcado; se cambió.
- **Largo 07 (Navidad en el anime, 29-dic): ARMADO** (`guiones/largos/07-navidad-anime/`, 10:54 con outro). Yami + Tsuki. **El canon está en la
  rama `proyecto-meta-videos-largos`: `biblia/biblia-maestra-gemelas.md` (manda sobre todo) y `biblia/fiestas-mexico-japon.md`** → leerlas antes
  de cada guion (`git show origin/proyecto-meta-videos-largos:biblia/...`). Yami interrumpe y Tsuki responde seca; no inventar anécdotas (§7 = propuestas).
  **Nota de voz** (nuevo en `largo.py`): línea `NOTA: tarareo` en el guion + `dialogo.py ... armar <id> --nota 10` deja el hueco, y `nota_voz: {audio, img,
  texto, credito}` pone la escena difuminada a pantalla completa, la línea que sigue la voz, sonido de radio y la música en cero.
  El tarareo es la melodía de «Rodolfo» (decisión del usuario; puede haber reclamo) → `largo-b.yaml` = versión con «Noche de paz». `tarareo/tararear_sachi.py`
  afina el «mmm» de Tsuki. Chibi nuevo: `personajes/tsuki/chibi/no-ensenes-de-mas.png` («Yami, ¡no enseñes de más!»); el de Yami sigue siendo «Tsuki, tápate».
  Las fotos navideñas se recortan por encima del escote ANTES de poner el chibi. Música: «Yule of Shadows» (del usuario) a -33.
  **v2 (notas del usuario):** el tarareo va AL ABRIR el caso 1: «Caso número uno» → corte total a negro y silencio (0.7 s, `NOTA_ESPERA`) → tarareo →
  «¿Dolió, cierto?…» → la historia. Los cortes de voz ahora caen en el silencio REAL (`montaje._silencio`; antes se comían finales de frase) y
  `dialogo.py armar` acepta reordenar, partir o recortar líneas ya grabadas (sigue el orden de `partes-voz/`) sin gastar créditos.
  **v3 (notas del usuario):** imágenes de anime GRANDES (fotogramas `ancho: 620`, portadas 290; el usuario batallaba para verlas con lentes),
  fotos de las gemelas a CUERPO COMPLETO (`alto_cosplay` 580–640) con los chibis de censura tapando (`fotos_cuerpo.py`; solo se sube la versión con
  letrero). `largo.py` → `sin_encimar()`: en 16:9 ningún título pisa a otro. Extras para suscriptores: `docs/extras-suscriptores.md`.
  El choque cultural de mamá se cuenta aquí; el r33 NO se subió: el Reel debe salir cortado de este largo.
- Reels de **60 s o menos**, gancho en el segundo 1, idealmente uno al día **sin horario fijo** (no mencionar horarios en los videos).
  **Calendario interno**: Reels lun/mié/vie a la 1 pm y 8 pm; largo **domingo 7 pm (CDMX) en YouTube**, 8–10 min.
  Los Reels son la base del largo. Largo: entregar guion `.txt` (voz en off la hace el usuario en CapCut), Yami realista, poco lipsync.
- **Nada de "uwu" ni expresiones así.** Cierre: "¿Tú qué hubieras hecho?". No abrir susurrando.
- **VOCES (15-dic):** Yami NUEVA = voz propia "Yami" de ElevenLabs (`6ERJcnJ8PkTcnAF6w4Rd`, diseñada y guardada por el
  usuario: mexicana joven, cálida, parecida a Ingrid con timbre propio). Tsuki = `COANbszvV52xy2i5YDYX`. Ingrid queda de
  respaldo. Prueba: Reel 8 «Los genios psicópatas» (1 toma, 429 créditos, 233 Hz, 95.8 % de coincidencia con Whisper).
  Si el usuario la aprueba, usar "Yami" en todo lo nuevo (Reels y largos).
- **Voz: ElevenLabs v4, voz "Ingrid - natural & soft" (KVJNlB9xei0FCE8ekWnI), SIN indicaciones de tono y SIN cambio de tono.**
  (Antes "Kevin": con [whispering]/[serious] bajaba a 120–140 Hz y sonaba masculina; Ingrid queda en ~220 Hz, nunca < 195.)
  Revisar cada toma con `scratchpad`/evaluar: mediana ≥ 190 Hz y ninguna ventana de 4 s < 170 Hz. Flujo: `voz.prompt_eleven(escenas)` arma el texto con `[tono]` por escena → generar con el conector
  de ElevenLabs (1 llamada por Reel, 2 tomas) → descargar a `assets/voces/` → `render.py guion.yaml --audio toma.mp3`.
  Elegir la toma con mejor coincidencia de Whisper. ~1 crédito por carácter (Reel ≈ 800 × 2 tomas). Plan gratis: 10k/mes y
  NO permite uso comercial → para monetizar hace falta un plan de pago (pendiente, el usuario lo resolverá).
  Respaldo gratis: Kokoro (`personajes/yami/voz.yaml`, Sol3 196 Hz) si no hay créditos.
- **Yami = anime "Mystery & Mind"** (cabello rojo cobrizo con moño negro, ojos verdes, pecas, chamarra negra/morada, choker).
  `personajes/yami/anime/`: originales de ChatGPT + `listas/` escaladas x4. `yami/seria` habla (boca) y parpadea;
  `yami/susurrando|pensativa|sorprendida|leyendo|tierna` son fijas (se mueven con la voz). Fotos realistas: `yamireal/<recorte>`.
- Yami entra desde abajo (rebote + barrido + campanita) en sus escenas. Portada = cuadro 0.6 s (`portada.jpg`).
- Kotonoha: ilustración ORIGINAL inspirada (`assets/fondos/kotonoha-retrato.jpg`), no arte oficial (derechos/monetización).
- Imágenes: Yami = recortes de rostro de sus referencias (sin tomas sugerentes); fondos = anime generado localmente
  (MeinaMix V11 + LCM, OpenRAIL-M). Nunca clips/capturas de anime.
- Subtítulos: se entregan quemados (`_subtitulado.mp4`) + `.es_LA.srt` aparte (CapCut móvil no importa .srt).
- ECC está vendorizado en `herramientas/ecc` (commit fijado); solo 15 skills activas. `herramientas/ecc-activar.sh` para más.
- Claude-Mem, Free-LLM/OmniRoute y MoneyPrinterV2 no sirven en la nube (ver `docs/pendientes-skills.md`).

## Estado (actualizar al terminar cada sesión)
- Entregados con voz Ingrid (sin uwu, sin horarios): presentación p0 (41 s, `assets/voces/p0-ingrid-toma2.mp3`) y Reel r1
  Kotonoha (55 s, `assets/voces/r1-ingrid-toma1.mp3`). r2 (Nice boat) y r3 (Kotonoha vs Yuno): guion y fondos listos.
- Reel 4 (yandere más popular, `guiones/semana-02-yandere-ranking/`): entregado (48 s), retratos detrás de Yami (`tras:`) y
  portadas oficiales al mencionar cada anime (`portada:`; se descargan a la caché, no se suben al repo público).
- Reel 5 (por qué el mundo se obsesionó con las yandere): entregado (55 s), con cosplays de las gemelas (`cosplay/…`,
  recortes de cara en `personajes/gemelas/cosplay/`). Siguiente: video largo de las yandere (junta Reels 1–5).
- ElevenLabs: plan **Creator** desde el 14-dic (121,141 créditos/mes; antes Starter). Por el conector MCP la voz cuesta
  la mitad (largo de 10 min ≈ 4,700). Lo de abajo es historia del Starter:
  Usados: 29,149 al 14-dic (largos 01, 02 y 03 —este 9,109—, r5, r7, r8, frases de cierre). Quedan 4,505 → ~5 Reels a 1 toma
  y NO alcanza para un largo; los Reels que salen de un largo no gastan (se cortan del audio). Otro largo de 10 min ≈ 9,200.
  Sin cobro excedente en Starter: al acabarse se detiene. Presupuesto: Reel ≈ 800 créditos por toma; largo ≈ 7,900 (1 toma,
  por partes; repetir solo la parte que falle). Mezcla al mes: 2 largos + Reels. El usuario pidió **1 sola toma** e imágenes sin gastar de más.
- Mezcla: cada pista se iguala antes de mezclar (voz -16, música -31, efectos -27 LUFS; final -14). `render.py --remezclar`
  rehace solo el audio de un Reel ya armado. (Antes la voz de ElevenLabs quedaba 15 dB bajo los efectos.)
- Voces de CapCut: opción gratis para Reels; el usuario exporta la voz y se usa con `--audio` (pendiente de probar).
- Meta de largos: 1 por semana en YouTube (8–10 min). Primer largo: esquema en `guiones/semana-01-kotonoha/largo-domingo-ESQUEMA.md`.
- Pendiente: idea de APK (analizada, no iniciada); Yami realista como prueba. Voz y animación de Tsuki: HECHAS (largo 03).

## Al empezar una sesión
1. `bash produccion/setup.sh` (los modelos no persisten entre contenedores).
2. Revisa `CLAUDE.md` → Estado, y `docs/pendientes-skills.md`.
3. Los videos van a `salida/` (ignorado por git). Fondos y recortes sí se suben.
