"""Escribe los YAML de los Reels r25–r30 del largo 05 (cortados de su audio, sin voz nueva).
Uso: python generar.py → luego reel_de_largo.py <yaml> y largo.py <yaml> video."""
from pathlib import Path
import yaml
AQUI = Path(__file__).parent
L = yaml.safe_load((AQUI.parent / "largo.yaml").read_text(encoding="utf-8"))
IM = {k: {a: b for a, b in v.items() if a != "y"} for k, v in L["imagenes"].items()}
for p in ("p_film", "p_disco", "p_conf"):
    IM[p]["ancho"] = 300
CTA = {"en": "Si quieres todo el contexto", "img": "gata", "cta": "VIDEO COMPLETO\nEN OTOOSANTALES", "canal": "OTOOSANTALES",
       "logos": ["youtube", "tiktok", "facebook"]}


def t(en, img=None, tarjeta=None, fuente=None, dur=6, **k):
    c = {"en": en, **k}
    if img: c["img"] = img
    if tarjeta: c.update(tarjeta=tarjeta, dur=dur)
    if fuente: c["fuente"] = fuente
    return c


R = {
 "r25-gata-lennon": ("La canción que nació de una muerte", "gata", "NO LA ESCRIBIÓ\nJUAN GABRIEL",
   [[111.0, 158.6]],
   [t("La escribió un español", "vinilo", portada="p_conf", lado_portada="der", dur_portada=6),
    t("Y lo que contó", "nyork"), t("En diciembre del ochenta", None, "NUEVA YORK, 1980", "Entrevista con El País, 2014", 7),
    t("Regresó con esa tristeza", "jardin"),
    t("él no era la gata", "piano", "ÉL NO ERA LA GATA", "Inventaba personajes", 6)]),
 "r26-gata-no-ruega": ("La gata que no ruega", "corazon", "EL DESPECHO\nMÁS DIGNO",
   [[193.1, 222.5], [224.3, 243.4]],
   [t("Esta no hace ninguna", "paraguas"), t("hasta que se compara", "gata"), t("Es la versión ochentera", "mensajes"),
    t("sientes el golpe", "cerebro", "SUPRESIÓN EXPRESIVA", "Gross y Levenson, 1997", 7),
    t("esconder la tristeza no la apaga", "ventana", "ESCONDERLA NO LA APAGA", None, 6)]),
 "r27-por-que-sufrir": ("¿Por qué nos gusta la música triste?", "cama", "¿POR QUÉ LE\nPONES REPETIR?",
   [[336.1, 375.1], [380.6, 392.1]],
   [t("le puso música triste", "cerebro", "RIKEN, JAPÓN", "Kawakami et al., 2013", 7), t("Y no coincidía", "corazon"),
    t("Lo explican como", "cama", "EMOCIÓN PRESTADA", "Sientes sin pagar el precio", 7),
    t("Y otra encuesta", "album"), t("lo que más sentimos", None, "ES NOSTALGIA", "Taruffi y Koelsch, 2014", 6)]),
 "r28-cancion-de-tu-mama": ("La canción que heredaste de tu mamá", "sala", "HEREDASTE LA MÚSICA\nDE TU MAMÁ",
   [[0.0, 10.5], [418.5, 422.9], [430.6, 465.3]],
   [t("Mucha gente que hoy", "vinilo"), t("A unos universitarios", "aula", "LA MÚSICA DE TUS PAPÁS", "Krumhansl y Zupnick, 2013", 7),
    t("los primeros años ochenta", "vinilo"), t("Se te pegó en el coche", "coche"), t("No solo heredaste", "sala"),
    t("Por eso el cover pega", "tokio", portada="p_disco", lado_portada="der", dur_portada=6)]),
 "r29-nina-del-closet": ("La niña que cantaba en un clóset", "jaula", "ADO CANTABA\nEN UN CLÓSET",
   [[467.9, 477.0], [516.4, 559.7]],
   [t("Eso le quita", "luces"), t("Antes de ser famosa", "aula"), t("Su refugio era", "closet", "SU REFUGIO", "nippon.com · libro «Vivarium», 2026", 7),
    t("se habla del efecto", "monitor", "EFECTO DE DESINHIBICIÓN", "John Suler, 2004", 7), t("Para ella fue", "closet"), t("Este año salió un libro", "ventana")]),
 "r30-gata-insulto": ("«Gata» era un insulto en México", "gata", "«GATA» ERA\nUN INSULTO",
   [[0.0, 6.3], [170.3, 177.7], [162.2, 169.8], [178.5, 188.9], [579.4, 591.5]],
   [t("Pero en México", "callejon"), t("era un insulto clasista", None, "MÉXICO, AÑOS 80", "Insulto a trabajadoras del hogar", 5),
    t("En Madrid", "madrid", "MADRID: «GATOS»", "Apodo cariñoso", 6), t("Y mira cómo terminó", "karaoke"),
    t("Una madrileña la volvió", "vinilo", portada="p_conf", lado_portada="der", dur_portada=3),
    t("una japonesa que cantaba", "closet"), t("Ninguno vivió esa", "luces")]),
}
for rid, (titulo, img, gancho, tramos, cues) in R.items():
    conf = {"id": rid, "de": "largo05-ado", "guion": "x", "formato": "vertical", "titulo": titulo, "subs_dinamicos": True,
            "colores": True, "musica": L["musica"], "musica_lufs": -31, "ducking": 1.6, "portada_t": 0.6, "tramos": tramos,
            "remate": "neutro", "turnos_de": "../turnos.json", "turnos": "auto"}
    for k in ("turnos_irl_yami", "turnos_irl_tsuki", "turnos_caras"):
        conf[k] = L[k]
    todas = [{"seccion": 0, "img": img, "gancho": gancho, "dur_gancho": 3.2}] + cues + [dict(CTA)]
    conf["imagenes"] = IM
    conf["cues"] = todas
    (AQUI / f"{rid}.yaml").write_text(yaml.safe_dump(conf, allow_unicode=True, sort_keys=False, width=110), encoding="utf-8")
