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
largo = yaml.safe_load(Path("/home/user/INakamura/guiones/largos/06-elfen-lied/largo.yaml").read_text())["imagenes"]
IMG = {k: dict(v) for k, v in largo.items() if k[:2] in ("c_", "i_", "p_", "f_", "k_", "s_") or k in
       ("caja", "orfanato", "playa", "reloj", "escalera", "puerta", "opera", "partitura", "espejo", "ventana")}
for k, v in IMG.items():   # en vertical los fotogramas van más grandes
    if "ancho" in v: v["ancho"] = int(v["ancho"] * (1.3 if v["ancho"] > 300 else 1.55))
O = "personajes/tsuki/irl/originales/"
for k, a, r in (("neutral", "01_neutral", [180, 60, 1010, 1100]), ("sonrisa", "02_media_sonrisa", [132, 20, 962, 1060]),
                ("sorpresa", "03_sorpresa", [180, 60, 1010, 1100]), ("pensativa", "04_pensativa", [215, 20, 1045, 1060]),
                ("suave", "05_hablando_suave", [180, 60, 1010, 1100]), ("musica", "07_escuchando_musica", [0, 20, 768, 980])):
    IMG["ti_" + k] = {"archivo": f"{O}{a}.png", "recorte": r}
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
 "r32-dos-finales": dict(titulo="Los dos finales de Elfen Lied", cues=[
    {"seccion": 0, "img": "escalera", "gancho": "ELFEN LIED TIENE\nDOS FINALES", "dur_gancho": 3.2},
    {"en": "El anime acabó en", "img": "reloj", "tarjeta": "SPOILERS DEL MANGA", "fuente": "Anime: 2004 · Manga: 2005", "dur": 6},
    {**port("f_abrazo", "Kouta le dice que", "izq"), "img": "escalera"},
    {"en": "alguien llega a la puerta", "img": "puerta"},
    {**port("p_manga12", "El manga sí te", "der", 6.5), "img": "ventana"},
    {**port("k_kouta", "Y es Kouta quien", "der"), "img": "playa"},
    {**port("p_manga1", "Diez años después", "der", 3), "img": "orfanato"},
    {"en": "a su hija le pusieron", "cosplay": "c_nyu", "lado_cosplay": "der", "inclina": 4, "dur_cosplay": 3, "alto_cosplay": 440},
    {"en": "Y un día aparecen", "img": "escalera", "cosplay": "c_lucy2", "lado_cosplay": "izq", "inclina": -4, "dur_cosplay": 5, "alto_cosplay": 420},
    {"en": "Qué buen gusto", "cosplay": "c_selfie", "lado_cosplay": "der", "inclina": 4, "dur_cosplay": 3, "alto_cosplay": 420},
    {"en": "El anime te deja", "img": "puerta"}, FIN]),
}
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]))
for ident, r in REELS.items():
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
        subs_dinamicos=True, colores=True, musica="assets/musica/tsuki-nami-x-nami.mp3", musica_lufs=-31, ducking=1.6, portada_t=0.6,
        turnos="turnos.json", turnos_irl_yami=irl_y, turnos_irl_tsuki=irl_t,
        imagenes={k: v for k, v in IMG.items() if f'"{k}"' in usa or k in irl_y + irl_t}, cues=r["cues"])
    (d / f"{ident}.yaml").write_text(yaml.safe_dump(conf, allow_unicode=True, sort_keys=False, width=140))
    print(ident, round(dur(out), 1), "s")
