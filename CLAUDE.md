# Proyecto Meta — memoria para Claude

> Los VIDEOS LARGOS se trabajan en la rama **`proyecto-meta-videos-largos`** (video 01: GTA VI, Jason y Lucia).
> Esta rama (`proyecto-meta`) es para los Reels.

Rama `proyecto-meta` del repo OtoosanComp/INakamura (rama huérfana, separada del POS). El usuario trabaja **solo desde el
teléfono** con Claude Code en la nube: no tiene PC. Todo se produce en el contenedor y se le entrega con la herramienta de
envío de archivos. Escribe en español de México.

## Qué es
Contenido para **Yami Nakamura**, avatar IA (psicología oscura + anime + true crime) para monetizar en Facebook/Instagram.
Lee `biblia/biblia-yami.md` antes de escribir nada. Skills del proyecto: `yami-guion`, `yami-video`, `meta-publicar`.

## Decisiones tomadas (no re-discutir)
- Reels de **60 s o menos**, gancho en el segundo 1, idealmente uno al día **sin horario fijo** (no mencionar horarios en los videos).
  **Calendario interno**: Reels lun/mié/vie a la 1 pm y 8 pm; largo **domingo 7 pm (CDMX) en YouTube**, 8–10 min.
  Los Reels son la base del largo. Largo: entregar guion `.txt` (voz en off la hace el usuario en CapCut), Yami realista, poco lipsync.
- **BIBLIA MAESTRA DE LAS GEMELAS (25-dic): `biblia/biblia-maestra-gemelas.md` manda sobre todo.** Yami = enérgica, bromista,
  cosplayer que confecciona; Tsuki = kuudere sarcástica, artista y música. Dinámica: Yami interrumpe, Tsuki suspira y responde
  seca. No inventar anécdotas no establecidas (tratarlas como pendientes y preguntar a Otoosan). Leerla antes de cada guion.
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
- **Tipografía OFICIAL también en los Reels (7-dic, pedido del usuario):** la misma de los largos. **Dela Gothic One**
  en subtítulos (ASS, tam 76), gancho/cierre (`texto_grande` → `marca.texto_marca`, 2.ª línea con degradado de Yami y ✦)
  y etiquetas; **Mochiy Pop One** en el rótulo de las gemelas sobre su foto (`cosplay/<quien>-<personaje>` →
  «TSUKI · MIKASA», degradado de Tsuki azul→lavanda o de Yami cobre→morado; `gemelas-…` → «YAMI & TSUKI»).
  Fuentes OFL en `assets/fuentes/`; estilo en `produccion/marca.py`. Inter ya no se usa en lo nuevo.
- Subtítulos: se entregan quemados (`_subtitulado.mp4`) + `.es_LA.srt` aparte (CapCut móvil no importa .srt).
- ECC está vendorizado en `herramientas/ecc` (commit fijado); solo 15 skills activas. `herramientas/ecc-activar.sh` para más.
- Claude-Mem, Free-LLM/OmniRoute y MoneyPrinterV2 no sirven en la nube (ver `docs/pendientes-skills.md`).

## Estado (actualizar al terminar cada sesión)
- Entregados con voz Ingrid (sin uwu, sin horarios): presentación p0 (41 s, `assets/voces/p0-ingrid-toma2.mp3`) y Reel r1
  Kotonoha (55 s, `assets/voces/r1-ingrid-toma1.mp3`). r2 (Nice boat) y r3 (Kotonoha vs Yuno): guion y fondos listos.
- Reel 4 (yandere más popular, `guiones/semana-02-yandere-ranking/`): entregado (48 s), retratos detrás de Yami (`tras:`) y
  portadas oficiales al mencionar cada anime (`portada:`; se descargan a la caché, no se suben al repo público).
- Reel 5 (por qué el mundo se obsesionó con las yandere): entregado (55 s), con cosplays de las gemelas (`cosplay/…`,
  recortes de cara en `personajes/gemelas/cosplay/`). Siguiente: video largo de las yandere (junta Reels 1, 4 y 5).
- Reel 6 (Hikaru Nara, `guiones/semana-03-shigatsu/`): entregado (64 s con outro), solo Yami, portada de Shigatsu y
  música del usuario de fondo («Nami x Nami», `musica:` + `musica_lufs: -31`, sigue en el outro).
- Reel 7 (villanos guapos, `guiones/semana-04-villanos/`): entregado (55 s + outro). Guion del usuario (Gemini) ajustado;
  fondos al ÓLEO (`fondos.yaml` → `oleo: true`, `produccion/oleo.py`, pinceladas programadas); «Tense Bassline» de fondo;
  voz con pausas acortadas a 0.38 s (`produccion/pausas.py`); cosplays Tsuki Sukuna/Esdeath y Yami Hisoka.
  Completas (Patreon) en `~/.cache/proyecto-meta/cosplay-completo/` — se PIERDEN al cambiar de contenedor; el usuario las tiene.
  El sello @yami.nakamura aparece al irse el gancho (antes se enciman en la portada).
- ElevenLabs: plan Starter (33,654/mes); al 7-dic quedaban ~4,500.
- Mezcla: cada pista se iguala antes de mezclar (voz -16, música -31, efectos -27 LUFS; final -14). `render.py --remezclar`
  rehace solo el audio de un Reel ya armado. (Antes la voz de ElevenLabs quedaba 15 dB bajo los efectos.)
- Voces de CapCut: opción gratis para Reels; el usuario exporta la voz y se usa con `--audio` (pendiente de probar).
- Meta de largos: 1 por semana en YouTube (8–10 min). Primer largo: esquema en `guiones/semana-01-kotonoha/largo-domingo-ESQUEMA.md`.
- Pendiente: plan de pago de ElevenLabs; idea de APK (analizada, no iniciada); Yami realista como prueba; voz de Tsuki.

## Al empezar una sesión
1. `bash produccion/setup.sh` (los modelos no persisten entre contenedores).
2. Revisa `CLAUDE.md` → Estado, y `docs/pendientes-skills.md`.
3. Los videos van a `salida/` (ignorado por git). Fondos y recortes sí se suben.
