"""Reels r36–r41 del largo 06 (Elfen Lied), CORTADOS de su audio (sin voz nueva, 0 créditos).
Uso: python generar_cortes.py → reel_de_largo.py <yaml> → largo.py <yaml> video.
Los cues salen del largo.yaml: se toman los que caen dentro de los tramos (en orden), sin capítulos; letreros,
portadas y cosplays de los primeros 3.6 s se quitan (se enciman con el gancho)."""
import json, re
from pathlib import Path
import yaml
AQUI = Path(__file__).resolve().parent
L = yaml.safe_load((AQUI.parent / "largo.yaml").read_text(encoding="utf-8"))
TURNOS = json.loads((AQUI.parent / "turnos.json").read_text(encoding="utf-8"))
MARCA = re.compile(r"\[([^\]|]+)\|([^\]]+)\]")
txt = [MARCA.sub(lambda m: m.group(1), t["texto"]) for t in TURNOS]
IM = {k: dict(v) for k, v in L["imagenes"].items()}
for v in IM.values():
    if "ancho" in v:
        v["ancho"] = int(v["ancho"] * (1.3 if v["ancho"] > 300 else 1.55))
CTA = {"en": "Si quieres todo el contexto", "img": "caja", "cta": "VIDEO COMPLETO\nEN OTOOSANTALES", "canal": "OTOOSANTALES",
       "logos": ["youtube", "tiktok", "facebook"]}

R = {
 "r36-perrito":     ("Lucy no nació monstruo", "orfanato", "LUCY NO NACIÓ\nMONSTRUO", [[7.8, 14.4], [96.6, 144.4]]),
 "r37-rechazo":     ("El rechazo duele de verdad", "cerebro", "EL RECHAZO\nDUELE DE VERDAD", [[150.7, 205.2]]),
 "r38-no-monstruos": ("El rechazo no fabrica monstruos", "patio", "EL RECHAZO NO\nFABRICA MONSTRUOS", [[205.4, 229.5], [238.9, 266.9]]),
 "r39-bata-blanca": ("Los de bata blanca dan más miedo", "lab", "MÁS MIEDO\nQUE LUCY", [[324.1, 368.9]]),
 "r40-memoria":     ("¿Se puede borrar un trauma?", "album", "¿SE PUEDE BORRAR\nUN TRAUMA?", [[381.8, 435.7]]),
 "r41-perdonar":    ("Te quiero, pero no te perdono", "caja", "SPOILER: ¿LA PERDONA\nO NO?", [[519.5, 554.3], [612.0, 617.2]]),
}

# tiempo (en la voz del largo) del turno donde cae cada cue, buscando las frases en orden
cues, cur = [], 0
for c in L["cues"]:
    if "seccion" in c or "en" not in c:
        continue
    for k in range(cur, len(txt)):
        if c["en"] in txt[k]:
            cues.append((TURNOS[k]["ini"], c)); cur = k
            break

for rid, (titulo, img, gancho, tramos) in R.items():
    lista, off = [], 0.0
    for a, b in tramos:
        for t, c in cues:
            if a - 0.3 <= t < b:
                c = dict(c)
                if off + (t - a) < 3.6:
                    for x in ("tarjeta", "fuente", "dur", "portada", "lado_portada", "dur_portada", "cosplay",
                              "lado_cosplay", "inclina", "dur_cosplay", "alto_cosplay"):
                        c.pop(x, None)
                if off + (t - a) < 0.5:   # primera frase del Reel: la imagen la pone el gancho
                    continue
                if len(c) > 1:
                    lista.append(c)
        off += b - a
    conf = {"id": rid, "de": "largo06-elfen-lied", "guion": "x", "formato": "vertical", "titulo": titulo,
            "subs_dinamicos": True, "colores": True, "musica": "assets/musica/tsuki-nami-x-nami.mp3", "musica_lufs": -31,
            "ducking": 1.6, "portada_t": 0.6, "tramos": tramos, "remate": "neutro", "turnos_de": "../turnos.json",
            "turnos": "auto"}
    for k in ("turnos_irl_yami", "turnos_caras", "turnos_expr", "relleno"):
        if k in L:
            conf[k] = L[k]
    conf["imagenes"] = IM
    conf["cues"] = [{"seccion": 0, "img": img, "gancho": gancho, "dur_gancho": 3.2}] + lista + [dict(CTA)]
    (AQUI / f"{rid}.yaml").write_text(yaml.safe_dump(conf, allow_unicode=True, sort_keys=False, width=110), encoding="utf-8")
    print(rid, sum(b - a for a, b in tramos), "s,", len(lista), "cues")
