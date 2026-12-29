"""Reels r31 y r32 (Elfen Lied), con voz propia + cierre de marca. python generar.py → une cta-canal.mp3 y escribe los YAML.
Antes: dialogo.py <reel>/guion.md armar <id> --pausas --tempo X"""
import json, subprocess, sys
from pathlib import Path
import yaml
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[3]
V = RAIZ / "assets/voces"
CTA = "Si quieres todo el contexto, busca el video completo en Otoosantales."
TV = "https://static.tvmaze.com/uploads/images/original_untouched/"
AN = "https://s4.anilist.co/file/anilistcdn/"
largo = yaml.safe_load((AQUI.parent / "largo.yaml").read_text())["imagenes"]
IMG = {k: dict(v) for k, v in largo.items() if k[:2] in ("c_", "i_", "p_", "f_", "k_", "s_") or k in
       ("caja", "orfanato", "playa", "reloj", "escalera", "puerta", "opera", "partitura", "espejo", "ventana")}
for k, v in IMG.items():   # en vertical los fotogramas van más grandes
    if "ancho" in v: v["ancho"] = int(v["ancho"] * (1.3 if v["ancho"] > 300 else 1.55))
# viñetas del video que mandó el usuario (recortes sin desnudos ni sangre): solo en la caché, NO en el repo
CACHE = Path.home() / ".cache/proyecto-meta/imagenes"
for k, w in (("promesa", 700), ("soldados", 760), ("perfil", 760), ("canto", 820), ("menique", 700), ("nyu", 600)):
    IMG["m_" + k] = {"archivo": str(CACHE / f"el-m-{k}.png"), "ancho": w, "titulo": "MANGA · © LYNN OKAMOTO"}
IMG["m_menique"]["titulo"] = "LA PROMESA"
IMG["gamer"] = {"archivo": "assets/fondos/h-cuarto-gamer.jpg"}
IMG["cartas"] = {"archivo": "assets/fondos/v-cartas.jpg"}
IMG["laboratorio"] = {"archivo": "assets/fondos/e-laboratorio.jpg"}
O = "personajes/tsuki/irl/originales/"
for k, a, r in (("neutral", "01_neutral", [180, 60, 1010, 1100]), ("sonrisa", "02_media_sonrisa", [132, 20, 962, 1060]),
                ("sorpresa", "03_sorpresa", [180, 60, 1010, 1100]), ("pensativa", "04_pensativa", [215, 20, 1045, 1060]),
                ("suave", "05_hablando_suave", [180, 60, 1010, 1100]), ("musica", "07_escuchando_musica", [0, 20, 768, 980])):
    IMG["ti_" + k] = {"archivo": f"{O}{a}.png", "recorte": r}
IMG["comentario"] = {"archivo": str(CACHE / "el-comentario-doblaje.png"), "ancho": 820, "titulo": "GRACIAS POR LA IDEA ♥"}
def port(k, en, lado="der", dur=5.5): return {"en": en, "portada": k, "lado_portada": lado, "dur_portada": dur}
FIN = {"en": "Si quieres todo el contexto", "img": "caja", "cta": "VIDEO COMPLETO\nEN OTOOSANTALES", "canal": "OTOOSANTALES",
       "logos": ["youtube", "tiktok", "facebook"]}
REELS = {
 "r31-shampoo": dict(titulo="El ending de Elfen Lied", cues=[
    {"seccion": 0, "img": "opera", "gancho": "MISA DE FUNERAL…\n¿Y SHAMPOO?", "dur_gancho": 3.2},
    {**port("p_casco", "de nuestro papá"), "img": "opera"},
    {"en": "y cierra como comercial", "img": "ventana"},
    {"en": "El opening está en latín", "img": "partitura", "tarjeta": "«LILIUM»", "fuente": "Opening · canta Kumiko Noma", "dur": 6},
    {"en": "Luego ves el capítulo", "img": "orfanato"},
    {"en": "Pop feliz", "img": "playa", "tarjeta": "«BE YOUR GIRL»", "fuente": "Ending · Chieko Kawabe", "dur": 6},
    {"en": "se llama contraste emocional", "img": "espejo", "tarjeta": "CONTRASTE EMOCIONAL", "fuente": "Schellenberg y cols., 2012", "dur": 7},
    {"en": "el opening es Lucy", "img": "escalera", "cosplay": "c_lucy2", "lado_cosplay": "der", "inclina": 4, "dur_cosplay": 4, "alto_cosplay": 480},
    {"en": "El ending es", "img": "playa", "cosplay": "c_nyu", "lado_cosplay": "der", "inclina": -4, "dur_cosplay": 5, "alto_cosplay": 480},
    {"en": "Dime la verdad", "img": "caja"}, FIN]),
 "r32-dos-finales": dict(titulo="Los dos finales de Elfen Lied", musica="assets/musica/whispers-in-ash.mp3",
   # abre el piano solo de la canción; vuelve cuando Lucy canta (se ajusta con tramos_en: frase → segundo de la canción)
   tramos_en={"Y lo cura cantando": 66.1}, cues=[
    {"seccion": 0, "img": "escalera", "gancho": "ELFEN LIED TIENE\nDOS FINALES", "dur_gancho": 3.2},
    {"en": "El anime acabó en", "img": "reloj", "tarjeta": "SPOILERS DE LOS DOS", "fuente": "Anime: 2004 · Manga: 2005", "dur": 6},
    {"en": "En el anime, Kouta", "img": "escalera", "tarjeta": "FINAL 1: EL ANIME", "dur": 2.8},
    port("f_abrazo", "pero que la quiere", "der", 4.5),
    {"en": "alguien llega a la puerta", "img": "puerta"},
    {**port("p_manga12", "El manga no te", "der", 5), "img": "ventana", "tarjeta": "FINAL 2: EL MANGA", "dur": 6},
    {**port("m_promesa", "con una condición", "der", 5), "img": "playa"},
    {**port("m_soldados", "y no los dejan", "der", 3.2)},
    {**port("k_kouta", "lo recibe él", "der", 4), "img": "laboratorio"},
    {**port("m_perfil", "también puede curarlo", "der", 5), "img": "espejo"},
    {**port("m_canto", "Y lo cura cantando", "der", 7), "img": "opera"},
    {"en": "Perdón, se me metió", "img": "partitura", "cosplay": "c_nyu", "lado_cosplay": "der", "inclina": 4, "dur_cosplay": 4, "alto_cosplay": 440},
    {"en": "Adentro solo queda", "img": "orfanato"},
    {**port("m_menique", "Lucy le había pedido", "der", 7), "img": "ventana"},
    {"en": "Diez años después", "img": "escalera", "tarjeta": "10 AÑOS DESPUÉS", "dur": 5},
    {"en": "Y encuentran una botella", "img": "cartas", "tarjeta": "LA CARTA DE LUCY", "dur": 5},
    {**port("m_nyu", "Decía que lo quería", "der", 5)},
    {"en": "Y entonces aparecen", "img": "playa", "cosplay": "c_lucy2", "lado_cosplay": "izq", "inclina": -4, "dur_cosplay": 5, "alto_cosplay": 420},
    {"en": "igualitas a ella", "cosplay": "c_nyu", "lado_cosplay": "der", "inclina": 4, "dur_cosplay": 3.6, "alto_cosplay": 420},
    {"en": "Qué buen gusto", "cosplay": "c_selfie", "lado_cosplay": "der", "inclina": 4, "dur_cosplay": 2.5, "alto_cosplay": 420},
    {"en": "El anime te deja", "img": "puerta"},
    {"en": "Con cuál final", "img": "escalera", "gancho": "¿ANIME\nO MANGA?", "dur_gancho": 3}, FIN]),
 "r42-doblajes": dict(titulo="¿En qué doblaje viste Elfen Lied?", cues=[
    {"seccion": 0, "img": "caja", "gancho": "¿CASTELLANO\nO LATINO?", "dur_gancho": 3.2},
    {"en": "Y nosotras", "irl": ["i_burlona", "i_risa"], "hasta": "Ya, güey"},
    {**port("comentario", "Este comentario", "der", 7.5), "img": "ventana"},
    {"en": "tiene más de un doblaje", "img": "escalera", "portada": "p_casco", "lado_portada": "der", "dur_portada": 4},
    {"en": "Papá la vio en castellano", "tarjeta": "CASTELLANO · ESPAÑA", "fuente": "Buzz Channel · Lucy: María Rosa Guillén", "dur": 6},
    {"en": "Nosotras la vimos en latino", "img": "orfanato", "tarjeta": "LATINO · 2016", "fuente": "DVD sin censura + Crunchyroll", "dur": 5},
    {"en": "Lucy es Alondra", "cosplay": "c_lucy2", "lado_cosplay": "der", "inclina": 4, "dur_cosplay": 4.5, "alto_cosplay": 460,
     "tarjeta": "LUCY: ALONDRA HIDALGO", "fuente": "Kouta: Bruno Coronel", "dur": 5},
    {"en": "en sus páginas raras", "img": "gamer", "irl": ["i_sorpresa", "i_burlona"], "hasta": "con subtítulos"},
    {"en": "Y en japonés suena", "img": "playa", "tarjeta": "でも、やっぱり日本語が一番だよね", "fuente": "«Pero el japonés sigue siendo el mejor»", "dur": 8},
    {"en": "Perdón, papá", "cosplay": "c_nyu", "lado_cosplay": "der", "inclina": -4, "dur_cosplay": 3.5, "alto_cosplay": 440},
    {"en": "también hay doblaje en inglés", "img": "partitura", "tarjeta": "INGLÉS · 2005", "fuente": "ADV Films", "dur": 4},
    {"en": "en cuál la viste", "img": "caja", "gancho": "¿CASTELLANO, LATINO\nO JAPONÉS?", "dur_gancho": 3.4}, FIN]),
}
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]))
for ident, r in REELS.items():
    if len(sys.argv) > 1 and ident not in sys.argv[1:]: continue
    d = AQUI / ident
    out = V / f"{ident}-final.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", V / f"{ident}-dialogo.mp3", "-i", V / "cta-canal.mp3", "-filter_complex",
        "[0]aresample=48000,aformat=channel_layouts=mono,apad=pad_dur=0.3[a];[1]aresample=48000,aformat=channel_layouts=mono,loudnorm=I=-18:TP=-2,aresample=48000[b];[a][b]concat=n=2:v=0:a=1",
        "-q:a", "2", str(out)], check=True)
    t = (d / "guion-voz.md").read_text()
    if CTA not in t: (d / "guion-voz.md").write_text(t.rstrip() + "\n" + CTA + "\n")
    usa = json.dumps(r["cues"])
    irl_y = ["i_neutral", "i_pensativa", "i_sorpresa", "i_burlona"]; irl_t = ["ti_neutral", "ti_sonrisa", "ti_pensativa", "ti_sorpresa", "ti_musica"]
    conf = dict(id=ident, guion="guion-voz.md", voz=[f"assets/voces/{out.name}"], formato="vertical", titulo=r["titulo"],
        subs_dinamicos=True, colores=True, musica=r.get("musica", "assets/musica/tsuki-nami-x-nami.mp3"), musica_lufs=-28.5 if "musica" in r else -31, ducking=1.6, portada_t=0.6,
        turnos="turnos.json", turnos_irl_yami=irl_y, turnos_irl_tsuki=irl_t,
        imagenes={k: v for k, v in IMG.items() if f'"{k}"' in usa or k in irl_y + irl_t}, cues=r["cues"])
    if "tramos_en" in r:
        ts = json.loads((d / "turnos.json").read_text())
        conf["musica_tramos"] = [[0, 0]] + [[round(next(x["ini"] for x in ts if x["texto"].startswith(f)), 1), s] for f, s in r["tramos_en"].items()]
        conf["outro_lufs"] = -27.5
    (d / f"{ident}.yaml").write_text(yaml.safe_dump(conf, allow_unicode=True, sort_keys=False, width=140))
    print(ident, round(dur(out), 1), "s")
