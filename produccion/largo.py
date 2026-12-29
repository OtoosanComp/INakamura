"""Arma un VIDEO LARGO horizontal (YouTube, 16:9) desde un guion en Markdown + voz ya generada por partes.

Uso:
  python largo.py ../guiones/largos/01-gta6-jason-lucia/largo.yaml voz      # une las partes y alinea con Whisper
  python largo.py ../guiones/largos/01-gta6-jason-lucia/largo.yaml video    # renderiza por partes (~2 min) y une
  python largo.py ... video --parte 2   # solo rehace una parte (si el contenedor se reinició)

El guion (`guion-adaptado.md`) usa secciones `## ...`; las líneas con `>` son notas y no se leen.
`[pantalla|voz]` = cómo se escribe | cómo se pronuncia (subtítulos usan la forma de pantalla).
En `largo.yaml` cada «cue» cambia la imagen cuando la voz dice la frase `en:` (o al iniciar la sección `seccion:`).
"""
import argparse
import json
import math
import re
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from comun import RAIZ, SALIDA, duracion, ffmpeg

W, H, FPS = 1280, 720, 30
# Disposición (se cambia con `formato: vertical` en el YAML → Reel 1080x1920 con zonas seguras)
VERTICAL = False
MARCA = True      # tipografía oficial: Dela Gothic One (títulos) + Mochiy Pop One (secundario); `marca: false` = Inter
COLORES = False   # `colores: true` → subtítulos naranja/morado/azul y Yami con halo de color
BASE, TOP, CY_FOTO, ALTO_COS = H, 40, H // 2 - 30, 560


def aplicar_formato(conf):
    global W, H, VERTICAL, BASE, TOP, CY_FOTO, ALTO_COS, ALTO_YAMI, COLORES
    COLORES = bool(conf.get("colores", False))
    global MARCA
    MARCA = bool(conf.get("marca", True))
    if conf.get("formato") == "vertical":
        W, H, VERTICAL = 1080, 1920, True
        BASE, TOP, CY_FOTO, ALTO_COS, ALTO_YAMI = 1560, 230, 740, 640, 400
PARTE_SEG = 120.0
FUNDIDO = 0.6
PAUSA_ENTRE_PARTES = 0.7
FUENTES = RAIZ / "assets" / "fuentes"
COBRE = (232, 115, 74)


def fuente(peso, tam):
    return ImageFont.truetype(str(FUENTES / f"InterDisplay-{peso}.otf"), tam)


DELA, MOCHIY = "DelaGothicOne-Regular.ttf", "MochiyPopOne-Regular.ttf"


def f_titulo(tam):
    return ImageFont.truetype(str(FUENTES / DELA), tam) if MARCA else fuente("Black", tam)


def f_suave(tam):
    return ImageFont.truetype(str(FUENTES / MOCHIY), tam) if MARCA else fuente("SemiBold", tam)


def suave(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


# ---------------- guion ----------------

def secciones(md):
    out, actual = [], None
    for linea in Path(md).read_text(encoding="utf-8").splitlines():
        if linea.startswith("## "):
            if linea.startswith("## Fuentes"):
                break
            if not re.match(r"## (\d+[a-z]?\.|Aviso)", linea):
                actual = None
                continue
            actual = {"titulo": linea[3:].strip(), "texto": []}
            out.append(actual)
        elif actual and linea.strip() and not linea.startswith(">") and not linea.startswith("---"):
            actual["texto"].append(linea.strip())
    return [{"titulo": s["titulo"], "texto": " ".join(s["texto"])} for s in out if s["texto"]]


# ---------------- voz ----------------

def preparar_voz(conf, dir_out):
    import voz
    base = Path(conf["_dir"])
    partes = [RAIZ / p for p in conf["voz"]]
    lista = dir_out / "partes.txt"
    sil = dir_out / "silencio.wav"
    ffmpeg("-f", "lavfi", "-i", f"anullsrc=r=48000:cl=mono", "-t", PAUSA_ENTRE_PARTES, sil)
    norm = []
    for i, p in enumerate(partes):
        d = dir_out / f"p{i}.wav"
        ffmpeg("-i", p, "-ar", 48000, "-ac", 1, d)
        norm.append(d)
    with open(lista, "w") as f:
        for i, d in enumerate(norm):
            if i:
                f.write(f"file '{sil}'\n")
            f.write(f"file '{d}'\n")
    unida = dir_out / "voz_unida.wav"
    ffmpeg("-f", "concat", "-safe", 0, "-i", lista, "-c", "copy", unida)
    secs = secciones(base / conf["guion"])
    tramos, palabras, info = voz.desde_audio(unida, [s["texto"] for s in secs], dir_out / "voz.wav")
    datos = {"secciones": [{**s, "ini": a, "fin": b} for s, (a, b) in zip(secs, tramos)],
             "palabras": palabras, "info": info, "duracion": duracion(dir_out / "voz.wav")}
    (dir_out / "alineacion.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1))
    print(info, "duración", round(datos["duracion"], 1))


# ---------------- cues ----------------

def _n(t):
    import voz
    return [voz._norm(x) for x in t.split()]


def _buscar(normas, frase, desde):
    obj = _n(frase)
    for i in range(desde, len(normas) - len(obj) + 1):
        if normas[i:i + len(obj)] == obj:
            return i, i + len(obj) - 1
    raise SystemExit(f"No encontré la frase: {frase!r}")


def resolver_cues(conf, datos):
    """Cada cue ocurre en `seccion: N` o cuando se dice la frase `en:`. Con `hasta: "frase"` dura hasta que
    termina esa frase (Yami que habla). El orden del YAML tiene que ser cronológico."""
    pal = datos["palabras"]
    normas = [(_n(p["palabra"]) or [""])[0] for p in pal]
    secs = datos["secciones"]
    cues, desde = [], 0
    for c in conf["cues"]:
        if "seccion" in c:
            t = secs[c["seccion"]]["ini"] - (0.15 if c["seccion"] else 0)
            desde = next(i for i, p in enumerate(pal) if p["ini"] >= secs[c["seccion"]]["ini"] - 0.05)
            i0 = desde
        else:
            try:
                i0, _ = _buscar(normas, c["en"], desde)
            except SystemExit:   # cue fuera de orden en el YAML: se busca desde el principio
                i0, _ = _buscar(normas, c["en"], 0)
            t, desde = pal[i0]["ini"] - 0.1, i0 + 1
        c = {**c, "t": max(t, 0.0)}
        if "hasta" in c:
            _, i1 = _buscar(normas, c["hasta"], i0)
            c["t_fin"] = pal[i1]["fin"] + 0.35
        cues.append(c)
    if conf.get("turnos"):
        turnos_auto(conf, cues)
    rellenar(conf, datos, cues)
    cues.sort(key=lambda c: c["t"])
    # un rótulo suelto que cae encima de una tarjeta de capítulo espera a que ésta termine
    caps = [(c["t"], c["t"] + c.get("dur", 3.2)) for c in cues if c.get("capitulo")]
    for c in cues:
        if c.get("tarjeta") and not (c.get("capitulo") or c.get("img") or c.get("yami")):
            for a, b in caps:
                if a <= c["t"] < b:
                    c["t"] = b + 0.1
    if conf.get("turnos") and not VERTICAL:
        acomodar_turnos(cues, caps)
    if not VERTICAL and conf.get("sin_encimar", True):
        cues = sin_encimar(cues)
    return cues


def sin_encimar(cues):
    """16:9: ningún título pisa a otro. Un rótulo se va ANTES de que entre el siguiente (mínimo 1.3 s cada uno); rótulos,
    portadas y fotos esperan a que termine el título del capítulo o el gancho; el rótulo va del lado contrario a la foto."""
    GRUPOS = (("tarjeta", ("fuente", "lado_tarjeta"), "dur", 6.0), ("portada", ("lado_portada",), "dur_portada", 5.0),
              ("cosplay", ("lado_cosplay", "inclina", "alto_cosplay", "rebote"), "dur_cosplay", 6.0))
    base, sueltos = [], {g[0]: [] for g in GRUPOS}
    for c in cues:      # cada elemento en su propia cue, para poder moverlo sin mover el fondo
        c = dict(c)
        for clave, extras, dur, defecto in GRUPOS:
            if c.get(clave) and not (clave == "tarjeta" and c.get("capitulo")):
                n = {"t": c["t"], clave: c.pop(clave), dur: c.get(dur, defecto)}
                n.update({e: c.pop(e) for e in extras if e in c})
                if not c.get("capitulo") or dur != "dur":
                    c.pop(dur, None)
                sueltos[clave].append(n)
        base.append(c)
    titulos = [(c["t"], c["t"] + c.get("dur", 3.2)) for c in base if c.get("capitulo")]
    titulos += [(c["t"], c["t"] + c.get("dur_gancho", 3.0)) for c in base if c.get("gancho")]
    lado = {"portada": "lado_portada", "cosplay": "lado_cosplay"}
    for clave, _, dur, _ in GRUPOS:
        for n in sueltos[clave]:
            for a, b in titulos:
                if a <= n["t"] < b and (a > 1 or clave == "tarjeta"):
                    n[dur] = max(n[dur] - (b - n["t"]), 2.0)
                    n["t"] = b
    fotos = sorted(sueltos["portada"] + sueltos["cosplay"], key=lambda n: n["t"])
    datos = lambda n: next((n.get(lado[k], "izq"), d) for k, _, d, _ in GRUPOS if k in lado and n.get(k))
    for i, n in enumerate(fotos):
        l, dur = datos(n)
        for b in [m["t"] for m in fotos[i + 1:] if datos(m)[0] == l] + [a for a, _ in titulos]:
            if n["t"] < b < n["t"] + n[dur]:
                n[dur] = b - n["t"]
    tj = sorted(sueltos["tarjeta"], key=lambda n: n["t"])
    for i, n in enumerate(tj):
        if i:
            n["t"] = max(n["t"], tj[i - 1]["t"] + 1.3)
    for i, n in enumerate(tj):
        for b in [m["t"] for m in tj[i + 1:i + 2]] + [a for a, _ in titulos]:
            if n["t"] < b < n["t"] + n["dur"]:
                n["dur"] = b - n["t"]
        for m in sueltos["cosplay"]:
            if m["t"] < n["t"] + n["dur"] and n["t"] < m["t"] + m["dur_cosplay"]:
                n["lado_tarjeta"] = "izq" if m.get("lado_cosplay", "izq") == "der" else "der"
    return sorted(base + sum(sueltos.values(), []), key=lambda c: c["t"])


def acomodar_turnos(cues, caps):
    """16:9 con dos voces: si habla Tsuki (izquierda), el rótulo va a la derecha para no taparle la cara; el rótulo se
    quita cuando cambia quien habla; y la tarjeta de Tsuki espera a que termine el título del capítulo."""
    hablan = [c for c in cues if c.get("auto") and c.get("t_fin") and (c.get("yami") or c.get("tsuki") or c.get("irl") or c.get("tsuki_irl"))]
    for c in cues:
        if not c.get("tarjeta") or c.get("capitulo"):
            continue
        x = next((h for h in reversed(hablan) if h["t"] <= c["t"] + 0.6 < h["t_fin"]), None)
        if not x:
            continue
        lado = x.get("lado", "der")
        if lado == "izq":
            c.setdefault("lado_tarjeta", "der")
        sig = next((h for h in hablan if h["t"] >= x["t_fin"] - 0.6 and h is not x), None)
        if sig and sig.get("lado", "der") != lado:
            c["dur"] = max(min(c.get("dur", 6.0), sig["t"] - c["t"] + 0.1), 1.2)
    for h in hablan:
        if h.get("lado") == "izq":
            for a, b in caps:
                if a - 0.7 <= h["t"] < b and h["t_fin"] - b > 1.5:
                    h["t"] = b
                elif h["t"] < b and h["t_fin"] > a + 0.6:   # turno corto: el título se pasa a la derecha
                    next(c for c in cues if c.get("capitulo") and c["t"] == a)["lado_cap"] = "der"


def _fin_cue(c):
    fines = [c["t"] + 0.5]
    for clave, dur in (("yami", None), ("irl", None), ("tsuki", None), ("tsuki_irl", None), ("cosplay", "dur_cosplay"), ("sticker", "dur_sticker"),
                       ("capitulo", "dur"), ("foto", "dur_foto")):
        if c.get(clave):
            fines.append(c.get("t_fin", c["t"] + 4.0) if dur is None else c["t"] + c.get(dur, 6.0 if clave != "capitulo" else 3.2))
    return max(fines)


def turnos_auto(conf, cues):
    """Con `turnos: turnos.json` (de dialogo.py): en cada turno aparece quien habla (Yami a la derecha, Tsuki a la
    izquierda), alternando versión anime / IRL. Turnos muy cortos (< 2.5 s) se pegan al anterior de la misma voz.
    `turnos_expr: {indice: expresión}` cambia la cara de un turno (p. ej. {3: risa})."""
    ruta_t = SALIDA / conf["id"] / "turnos.json" if conf["turnos"] == "auto" else Path(conf["_dir"]) / conf["turnos"]
    ts = json.loads(ruta_t.read_text(encoding="utf-8"))
    expr = {int(k): v for k, v in (conf.get("turnos_expr") or {}).items()}
    cuenta = {"yami": 0, "tsuki": 0}
    for i, x in enumerate(ts):
        if x["voz"] == "nota":   # nota de voz a pantalla completa (ver `nota_voz`)
            cues.append({"t": x["ini"], "t_fin": x["fin"], "nota": True})
            continue
        if x["fin"] - x["ini"] < 1.2:
            continue
        v = x["voz"]
        n = cuenta[v]
        cuenta[v] += 1
        c = {"t": max(x["ini"] - 0.15, 0), "t_fin": x["fin"] + 0.25, "auto": True}
        irl_yami = conf.get("turnos_irl_yami")
        if v == "yami" and irl_yami and n % 3 == 1 and not expr.get(i):
            k = n // 3
            caras = next((q for p, q in (conf.get("turnos_caras") or {}).items() if x["texto"].startswith(p)), None)
            caras = caras or [irl_yami[(k + j) % len(irl_yami)] for j in range(3)]
            c.update(irl=caras, lado="der", cambio=max((x["fin"] - x["ini"]) / len(caras), 1.5))
        elif v == "yami":
            c.update(yami=expr.get(i, "seria"), lado="der")
        elif n % 2 == 0 or expr.get(i):
            c.update(tsuki=expr.get(i, "seria"), lado="izq")
        elif conf.get("turnos_irl_tsuki"):
            # Tsuki IRL estilo PNGtuber (como Yami): la cara de la expresión adecuada, rebotando con la voz.
            # `turnos_caras: {"inicio del texto del turno": [caras]}`; si no, rota `turnos_irl_tsuki`.
            caras = next((v for k, v in (conf.get("turnos_caras") or {}).items() if x["texto"].startswith(k)), None)
            if not caras:
                lst = conf["turnos_irl_tsuki"]
                caras = [lst[(n + j) % len(lst)] for j in range(3)]
            c.update(irl=caras, lado="izq", quien="tsuki", cambio=max((x["fin"] - x["ini"]) / len(caras), 1.5))
        else:
            c.update(tsuki_irl=True, lado="izq")
        cues.append(c)


def rellenar(conf, datos, cues):
    """Si pasan más de `umbral` s sin nada nuevo en pantalla, mete algo: Yami IRL hablando (PNGtuber), Yami 2D
    hablando o una foto de cosplay. En las secciones de `serias` solo Yami 2D (sin fotos ni chistes)."""
    r = conf.get("relleno")
    if not r:
        return
    import random
    rnd = random.Random(7)
    secs = datos["secciones"]
    total = datos["duracion"]
    pal = datos["palabras"]
    eventos = sorted(cues, key=lambda c: c["t"])
    tiempos = [c["t"] for c in eventos] + [total]
    ocupado = 0.0
    tipos = r.get("orden", ["irl", "yami", "cosplay"])
    n = 0
    nuevos = []
    for i, c in enumerate(eventos):
        ocupado = max(ocupado, _fin_cue(c))
        a, b = c["t"], tiempos[i + 1]
        t0 = max(a + r.get("espera", 2.5), ocupado + 0.6)
        while b - t0 > 3.5:
            sec = max([j for j, x in enumerate(secs) if x["ini"] <= t0] or [0])
            serio = sec in r.get("serias", [])
            tipo = "yami" if serio else tipos[n % len(tipos)]
            dur = min(r.get("dur", 6.0), b - t0 - 0.4)
            # termina en el final de una palabra para que no corte a la mitad
            fin = max([p["fin"] for p in pal if t0 + 2.0 <= p["fin"] <= t0 + dur] or [t0 + dur]) + 0.3
            nc = {"t": t0, "auto": True}
            lado = "der" if n % 3 != 2 else "izq"
            if tipo == "irl":
                nc.update(irl=rnd.sample(r["irl"], 3), t_fin=fin, lado=lado, cambio=max((fin - t0) / 3, 1.2))
            elif tipo == "yami":
                nc.update(yami=rnd.choice(r.get("yami", ["seria"])) if not serio else "seria", t_fin=fin, lado=lado)
            else:
                nc.update(cosplay=r["cosplay"][n // len(tipos) % len(r["cosplay"])], dur_cosplay=fin - t0,
                          lado_cosplay=lado, inclina=rnd.choice([-5, -3, 3, 5]))
            nuevos.append(nc)
            n += 1
            ocupado = fin
            t0 = fin + r.get("cada", 4.0)
    cues.extend(nuevos)


# ---------------- subtítulos dinámicos (al centro del espacio libre, palabra activa en naranja neón) ----------------

NEON = (255, 122, 47)


def bloques_dinamicos(palabras, max_pal=3, max_chars=20):
    out, act = [], []
    corte = re.compile(r"[.?!…:;,]$")
    for i, p in enumerate(palabras):
        act.append(p)
        texto = " ".join(x["palabra"] for x in act)
        sig = palabras[i + 1] if i + 1 < len(palabras) else None
        if (sig is None or corte.search(p["palabra"]) or len(act) >= max_pal
                or len(texto) + 1 + len(sig["palabra"]) > max_chars or sig["ini"] - p["fin"] > 0.5):
            out.append({"pal": [dict(x) for x in act], "ini": act[0]["ini"], "fin": act[-1]["fin"], "n": len(out)})
            act = []
    for a, b in zip(out, out[1:]):
        if b["ini"] - a["fin"] < 1.2:   # en pausas cortas se queda el bloque anterior (sin pantalla vacía)
            a["fin"] = b["ini"]
        else:
            a["fin"] += 0.5
    return out


def _limpia(w):
    return re.sub(r"(\.\.\.|…|,|\.|:|;)$", "", w)


_fd = {}


def render_bloque(b, activa, tam):
    color = PALETA_SUBS[b.get("n", 0) % len(PALETA_SUBS)] if COLORES else NEON
    k = ("sub", b["ini"], " ".join(p["palabra"] for p in b["pal"]), activa, tam)
    if k in _cache:
        return _cache[k]
    # Reels (vertical): tipografía de la marca también en los subtítulos (pedido del usuario, 7-dic)
    fz = _fd.setdefault(tam, ImageFont.truetype(str(FUENTES / DELA), int(tam * 0.9)) if VERTICAL and MARCA
                        else fuente("Black", tam))
    palabras = [_limpia(p["palabra"]).upper() for p in b["pal"]]
    esp = int(tam * 0.28)
    anchos = [fz.getbbox(w)[2] for w in palabras]
    w = sum(anchos) + esp * (len(palabras) - 1) + 40
    h = int(tam * 1.5)
    capa = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    brillo = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d, db = ImageDraw.Draw(capa), ImageDraw.Draw(brillo)
    x = 20
    for i, (pw, aw) in enumerate(zip(palabras, anchos)):
        if i == activa:
            db.text((x, 8), pw, font=fz, fill=color + (255,))
        d.text((x, 8), pw, font=fz, fill=color if i == activa else (255, 255, 255), stroke_width=max(4, tam // 12),
               stroke_fill=(0, 0, 0))
        x += aw + esp
    out = brillo.filter(ImageFilter.GaussianBlur(tam // 5))
    out.alpha_composite(capa)
    _cache[k] = out
    return out


def subtitulo_dinamico(f, bloques, t, izq_ocupado, der_ocupado, hay_foto=False):
    for b in bloques:
        if b["ini"] <= t < b["fin"]:
            break
    else:
        return
    activa = max([i for i, p in enumerate(b["pal"]) if p["ini"] - 0.05 <= t] or [0])
    if VERTICAL:   # tarjeta de quien habla abajo a un lado → subtítulo en la otra mitad, a su altura
        if izq_ocupado != der_ocupado:
            cx, cy, tam = (int(W * 0.66) if izq_ocupado else int(W * 0.34)), 1250, 60
        else:
            cx, cy, tam = W // 2, (1250 if hay_foto else 1150), 74
    elif izq_ocupado and der_ocupado:
        cx, cy, tam = W // 2, H - 95, 44
    elif der_ocupado:
        cx, cy, tam = int(W * 0.36), int(H * 0.56), 58
    elif izq_ocupado:
        cx, cy, tam = int(W * 0.64), int(H * 0.56), 58
    else:
        cx, cy, tam = W // 2, int(H * 0.62), 62
    im = render_bloque(b, activa, tam)
    maxw = int(W * 0.62) if (VERTICAL and izq_ocupado != der_ocupado) else W - 40
    if im.width > maxw:   # que no se salga de su mitad de pantalla
        im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
    dt = t - b["ini"]
    if dt < 0.12:  # aparece con un pequeño "pop"
        s = 0.85 + 0.15 * suave(dt / 0.12)
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))))
    f.alpha_composite(im, (cx - im.width // 2, cy - im.height // 2))


# ---------------- subtítulos (línea de hasta ~42 caracteres) ----------------

def bloques_subs(palabras, max_chars=42):
    out, act = [], []
    corte = re.compile(r"[.?!…:;]$")
    for i, p in enumerate(palabras):
        act.append(p)
        texto = " ".join(x["palabra"] for x in act)
        sig = palabras[i + 1] if i + 1 < len(palabras) else None
        coma = p["palabra"].endswith(",") and len(texto) > 22
        if (sig is None or corte.search(p["palabra"]) or coma
                or len(texto) + 1 + len(sig["palabra"]) > max_chars
                or sig["ini"] - p["fin"] > 0.6):
            out.append({"texto": texto.rstrip(",;"), "ini": act[0]["ini"], "fin": act[-1]["fin"]})
            act = []
    for a, b in zip(out, out[1:]):
        if b["ini"] - a["fin"] < 0.3:
            a["fin"] = b["ini"]
    return out


def _ts(s):
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def escribir_srt(subs, ruta):
    with open(ruta, "w", encoding="utf-8") as f:
        for i, s in enumerate(subs, 1):
            f.write(f"{i}\n{_ts(s['ini'])} --> {_ts(s['fin'])}\n{s['texto']}\n\n")




# ---------------- imágenes ----------------

CACHE_IMG = Path.home() / ".cache" / "proyecto-meta" / "imagenes"
ROCKSTAR = "https://www.rockstargames.com/VI/_next/static/media/"
_cache = {}


def _ruta(d):
    """`archivo` = ruta en el repo. `rockstar`/`url` = imagen de terceros: se descarga a la caché (NO se sube al repo)."""
    if "archivo" in d:
        return RAIZ / d["archivo"]
    url = ROCKSTAR + d["rockstar"] if "rockstar" in d else d["url"]
    destino = CACHE_IMG / (d.get("nombre") or url.rsplit("/", 1)[-1].split("?")[0])
    if not destino.exists():
        destino.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["curl", "-fsSL", "-m", "90", "-A", "Mozilla/5.0", "-o", str(destino), url], check=True)
    return destino


def imagen(ref, conf):
    if ref not in _cache:
        d = conf["imagenes"][ref]
        im = Image.open(_ruta(d)).convert("RGB")
        if "recorte" in d:
            im = im.crop(tuple(d["recorte"]))
        if max(im.size) > 2400:  # las de Rockstar vienen en 4K: con 2x de 720p sobra
            im.thumbnail((2400, 2400), Image.LANCZOS)
        _cache[ref] = im
    return _cache[ref]


def lienzo(ref, conf):
    """Imagen lista para el Ken Burns. Tiras muy anchas o retratos verticales: al centro, con fondo desenfocado."""
    k = ("lienzo", ref)
    if k not in _cache:
        im = imagen(ref, conf)
        ar = im.width / im.height
        d = conf["imagenes"][ref]
        if VERTICAL:
            if ar < 0.8:
                _cache[k] = im
                return im
            GW, GH = int(W * 1.12), int(H * 1.12)
            s_ = max(GW / im.width, GH / im.height)
            fondo = im.resize((int(im.width * s_) + 1, int(im.height * s_) + 1)).crop((0, 0, GW, GH))
            fondo = Image.blend(fondo.filter(ImageFilter.GaussianBlur(30)), Image.new("RGB", (GW, GH), (10, 6, 16)), 0.45)
            s_ = GW / im.width
            frente = im.resize((GW, int(im.height * s_)), Image.LANCZOS)
            fondo.paste(frente, (0, int(GH * 0.36) - frente.height // 2))
            _cache[k] = fondo
            return fondo
        if ar < 1 and d.get("llenar", str(d.get("archivo", "")).startswith("assets/fondos/") and "retrato" not in str(d.get("archivo", ""))):
            # fondo vertical de Reel (escenario sin personaje): se recorta a 16:9 y llena la pantalla
            h = int(im.width * 9 / 16)
            y0 = int((im.height - h) * d.get("y", 0.45))
            _cache[k] = im.crop((0, y0, im.width, y0 + h))
            return _cache[k]
        if 1.3 <= ar <= 2.0 or (ar > 2.0 and ar < 2.7 and im.height >= 700):  # panorámicas en HD: llenan
            _cache[k] = im
        else:
            GW, GH = int(W * 1.25), int(H * 1.25)
            s = max(GW / im.width, GH / im.height)
            fondo = im.resize((int(im.width * s) + 1, int(im.height * s) + 1)).crop((0, 0, GW, GH))
            fondo = fondo.filter(ImageFilter.GaussianBlur(28))
            fondo = Image.blend(fondo, Image.new("RGB", (GW, GH), (10, 6, 16)), 0.5)
            s = min(GW * 0.96 / im.width, GH * 0.94 / im.height)
            frente = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
            fondo.paste(frente, ((GW - frente.width) // 2, (GH - frente.height) // 2))
            _cache[k] = fondo
    return _cache[k]


def cubrir(im, t, dur, semilla):
    """Ken Burns: zoom 1.00↔1.10 y paneo leve, alternando dirección."""
    p = suave(t / max(dur, 0.1)) * 0.6 + min(max(t / max(dur, 0.1), 0), 1) * 0.4
    z = 1.0 + 0.10 * p if semilla % 2 == 0 else 1.10 - 0.10 * p
    esc = max(W / im.width, H / im.height)
    cw, ch = W / (esc * z), H / (esc * z)
    dx = (im.width - cw) * (0.5 + 0.35 * math.sin(semilla * 1.7) * (p - 0.5))
    dy = (im.height - ch) * (0.45 + 0.15 * math.cos(semilla) * (p - 0.5))
    a = cw / W
    return im.transform((W, H), Image.AFFINE, (a, 0, dx, 0, a, dy), Image.BILINEAR)


def _redondeada(w, h, r, color):
    m = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=color)
    return m


MORADO, CIAN = (186, 104, 255), (80, 200, 255)
PALETA_SUBS = [NEON, MORADO, CIAN]   # la palabra activa va rotando de color por bloque


def tarjeta_imagen(im, alto=None, ancho=None, borde=COBRE, r=24, grosor=4, brillo=None):
    """Foto en tarjeta redondeada con borde y sombra (RGBA). `brillo` = color de un halo suave (neón) alrededor."""
    s = (alto / im.height) if alto else (ancho / im.width)
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    m = 24 if not brillo else 40
    out = Image.new("RGBA", (im.width + 2 * m, im.height + 2 * m), (0, 0, 0, 0))
    sombra = Image.new("RGBA", out.size, (0, 0, 0, 0))
    if brillo:
        ImageDraw.Draw(sombra).rounded_rectangle((m - 6, m - 6, m + im.width + 6, m + im.height + 6), r + 6,
                                                 fill=brillo + (200,))
        out.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(18)))
    else:
        ImageDraw.Draw(sombra).rounded_rectangle((m, m + 8, m + im.width, m + im.height + 8), r, fill=(0, 0, 0, 170))
        out.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(12)))
    mascara = _redondeada(im.width, im.height, r, (255, 255, 255, 255)).split()[3]
    out.paste(im, (m, m), mascara)
    ImageDraw.Draw(out).rounded_rectangle((m, m, m + im.width - 1, m + im.height - 1), r, outline=borde + (230,),
                                          width=grosor)
    return out


_tarjetas = {}


def tarjeta(texto, sub=None):
    """Rótulo superior izquierdo: concepto en grande + fuente en chico."""
    k = (texto, sub)
    if k not in _tarjetas:
        f1, f2 = f_titulo(38), f_suave(26)
        w1 = f1.getbbox(texto)[2]
        w2 = f2.getbbox(sub)[2] if sub else 0
        w, h = max(w1, w2) + 56, 78 + (36 if sub else 0)
        im = _redondeada(w, h, 18, (14, 8, 22, 215))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 14, 7, h - 14), fill=COBRE + (255,))
        d.text((28, 16), texto, font=f1, fill=(255, 255, 255))
        if sub:
            d.text((28, 70), sub, font=f2, fill=(235, 200, 185))
        _tarjetas[k] = im
    return _tarjetas[k]


def con_alfa(im, a):
    if a >= 0.999:
        return im
    c = im.copy()
    c.putalpha(c.split()[3].point(lambda v: int(v * a)))
    return c


# ---------------- Yami ----------------

LISTAS = RAIZ / "personajes" / "yami" / "anime" / "listas"
ALTO_YAMI = 470
_animador = None


LISTAS_TSUKI = RAIZ / "personajes" / "tsuki" / "anime" / "listas"
IRL_TSUKI = RAIZ / "personajes" / "tsuki" / "irl"
MENTA = (110, 235, 195)   # halo de Tsuki anime (sus ojos verdes)
ROJO_NEON = (255, 45, 85)  # marco y halo de Tsuki IRL


def yami_cara(expr, boca, parpadeo, quien="yami"):
    """Tarjeta anime que HABLA. `seria` abre la boca y parpadea (si existen esas versiones); las demás son fijas."""
    carpeta = LISTAS if quien == "yami" else LISTAS_TSUKI
    nombre = expr
    if expr == "seria":
        nombre = "seria" + ("-habla" if boca else "") + ("-parpadeo" if parpadeo else "")
        if not (carpeta / f"{nombre}.png").exists():
            nombre = "seria" + ("-habla" if boca else "")
    k = (quien, nombre)
    if k not in _cache:
        im = Image.open(carpeta / f"{nombre}.png")
        if im.mode == "RGBA":   # PNG con transparencia: fondo oscuro de la marca detrás
            fondo = Image.new("RGBA", im.size, (28, 16, 40, 255))
            fondo.alpha_composite(im)
            im = fondo
        color = MORADO if quien == "yami" else MENTA
        _cache[k] = tarjeta_imagen(im.convert("RGB"), alto=ALTO_YAMI,
                                   **({"borde": color, "brillo": color} if COLORES else {}))
    return _cache[k]


def tsuki_irl_cara(boca, parpadeo):
    """Tsuki realista que HABLA: neutral / habla / parpadeo / habla-parpadeo (misma foto, solo cambian boca y ojos)."""
    nombre = "habla" if boca else "neutral"
    if parpadeo:
        nombre = "habla-parpadeo" if boca else "parpadeo"
    k = ("tsuki_irl", nombre)
    if k not in _cache:
        im = Image.open(IRL_TSUKI / f"{nombre}.jpg").convert("RGB").crop((180, 60, 1010, 1100))
        _cache[k] = tarjeta_imagen(im, alto=ALTO_YAMI + 20, borde=(255, 255, 255), grosor=6,
                                   brillo=MENTA if COLORES else None)
    return _cache[k]


def animador(d, palabras):
    global _animador
    if _animador is None:
        from render import Animador
        _animador = Animador(d / "voz.wav", palabras)
    return _animador


def entrada(t, ini, fin, dur_in=0.45, dur_out=0.35):
    """0→1 al entrar, 1→0 al salir (con suavizado)."""
    return suave((t - ini) / dur_in) * suave((fin - t) / dur_out)


# ---------------- capítulos, rótulos, créditos ----------------

def capitulo(f, c, t, conf):
    dur = c.get("dur", 3.2)
    dt = t - c["t"]
    a = entrada(t, c["t"], c["t"] + dur, 0.4, 0.5)
    # banda oscura a la izquierda
    k = ("banda",)
    if k not in _cache:
        g = np.clip(1.25 - np.linspace(0, 1.6, W), 0, 1) ** 1.3
        alfa = (np.tile(g, (H, 1)) * 215).astype(np.uint8)
        _cache[k] = Image.fromarray(np.dstack([np.full((H, W, 3), (12, 6, 20), np.uint8), alfa]), "RGBA")
    der = c.get("lado_cap") == "der"
    f.alpha_composite(con_alfa(_cache[k].transpose(Image.FLIP_LEFT_RIGHT) if der else _cache[k], a))
    x = int((W * 0.47 if der else 70) - 60 * (1 - suave(dt / 0.5)))
    if a > 0.05:
        capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        dc.text((x, 230), c.get("numero", ""), font=f_suave(30), fill=COBRE + (255,))
        y = 272
        for linea in c["capitulo"].split("\n"):
            if MARCA:
                import marca
                kk = ("capm", linea)
                if kk not in _cache:
                    _cache[kk] = marca.texto_marca(linea, DELA, 66, destello=False)
                im_l = _cache[kk]
                capa.alpha_composite(im_l, (x - 30, y - 34))
                y += 86
            else:
                dc.text((x, y), linea, font=fuente("Black", 72), fill=(255, 255, 255, 255))
                y += 82
        if c.get("sub"):
            dc.text((x + 2, y + 12), c["sub"], font=f_suave(28), fill=(235, 200, 185, 255))
        dc.rectangle((x, 220, x + int(140 * suave(dt / 0.7)), 224), fill=COBRE + (255,))
        f.alpha_composite(con_alfa(capa, a))
    if c.get("retrato"):
        k = ("retrato", c["retrato"])
        if k not in _cache:
            _cache[k] = tarjeta_imagen(imagen(c["retrato"], conf), alto=560)
        im = _cache[k]
        xr = int(W - im.width - 40 + (im.width + 60) * (1 - suave(dt / 0.55)) + (im.width + 60) * (1 - suave(
            (c["t"] + dur - t) / 0.45)))
        f.alpha_composite(im, (xr, (H - im.height) // 2 - 20))


def cosplay(f, c, t, conf):
    """Foto grande tipo polaroid, un poco inclinada, que entra deslizándose por un lado."""
    dur = c.get("dur_cosplay", 6.0)
    a = entrada(t, c["t"], c["t"] + dur, 0.5, 0.4)
    k = ("cos", c["cosplay"], c.get("inclina", -4))
    if k not in _cache:
        im = tarjeta_imagen(imagen(c["cosplay"], conf), alto=c.get("alto_cosplay", ALTO_COS), borde=(255, 255, 255),
                            grosor=10, r=10)
        _cache[k] = im.rotate(c.get("inclina", -4), expand=True, resample=Image.BICUBIC)
    im = _cache[k]
    izq = c.get("lado_cosplay", "izq") == "izq"
    x_final = 40 if izq else W - im.width - 40
    x_fuera = -im.width - 20 if izq else W + 20
    dt = t - c["t"]
    rebote = 1.0 + (0.06 * math.sin(min(dt / 0.35, 1) * math.pi) if c.get("rebote") else 0)
    if rebote > 1.001:
        im = im.resize((int(im.width * rebote), int(im.height * rebote)))
    f.alpha_composite(im, (int(x_fuera + (x_final - x_fuera) * a), CY_FOTO - im.height // 2))


def portada(f, c, t, conf):
    """Portada oficial chica (referencia), abajo a la izquierda, con título y año."""
    dur = c.get("dur_portada", 5.0)
    a = entrada(t, c["t"], c["t"] + dur, 0.4, 0.4)
    k = ("port", c["portada"])
    if k not in _cache:
        d = conf["imagenes"][c["portada"]]
        im = tarjeta_imagen(imagen(c["portada"], conf), ancho=d.get("ancho", 170), borde=COBRE, grosor=4, r=12)
        ancho_t = int(f_suave(26).getlength(d.get("titulo", ""))) + 34
        out = Image.new("RGBA", (max(im.width, 260, ancho_t), im.height + 40), (0, 0, 0, 0))
        out.alpha_composite(im)
        ImageDraw.Draw(out).text((24, im.height - 14), d.get("titulo", ""), font=f_suave(26),
                                 fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
        _cache[k] = out
    im = _cache[k]
    if VERTICAL:
        f.alpha_composite(con_alfa(im, a), (int(W - im.width - 20 + 40 * (1 - a)), TOP - 10))
    elif c.get("lado_portada") == "der":   # arriba a la derecha: libre aunque hable alguien a la izquierda
        f.alpha_composite(con_alfa(im, a), (int(W - im.width - 20 + 40 * (1 - a)), TOP))
    elif c.get("cosplay") and c.get("lado_cosplay", "izq") == "izq":   # no encimar con la foto de cosplay
        f.alpha_composite(con_alfa(im, a), (int(W - im.width - 20 + 40 * (1 - a)), BASE - im.height - 100))
    else:
        f.alpha_composite(con_alfa(im, a), (int(20 - 40 * (1 - a)), BASE - im.height - 100))


def yami_irl(f, c, t, conf, energia):
    """Yami (o Tsuki, `quien: tsuki`) realista "hablando" estilo PNGtuber: rebota con la voz y cambia de expresión."""
    fin = c.get("t_fin", c["t"] + 4.0)
    caras = c["irl"] if isinstance(c["irl"], list) else [c["irl"]]
    i = min(int((t - c["t"]) / c.get("cambio", 2.4)), len(caras) - 1)
    tsuki = c.get("quien") == "tsuki"
    k = ("irl", caras[i], tsuki)
    if k not in _cache:
        _cache[k] = tarjeta_imagen(imagen(caras[i], conf), alto=ALTO_YAMI + 20,
                                   borde=(255, 120, 140) if tsuki else (255, 255, 255), grosor=6,
                                   brillo=(ROJO_NEON if tsuki else CIAN) if COLORES else None)
    im = _cache[k]
    a = entrada(t, c["t"], fin)
    s = 1.0 + 0.035 * min(energia, 1.2)
    im = im.resize((int(im.width * s), int(im.height * s)))
    izq = c.get("lado", "der") == "izq"
    x_final = 30 if izq else W - im.width - 30
    x_fuera = -im.width - 10 if izq else W + 10
    y = int(BASE - im.height - 60 - 14 * min(energia, 1.2))
    f.alpha_composite(im, (int(x_fuera + (x_final - x_fuera) * a), y))


def foto_persona(f, c, t, conf):
    """Foto real de un investigador con su nombre y crédito."""
    dur = c.get("dur_foto", 7.0)
    a = entrada(t, c["t"], c["t"] + dur)
    k = ("foto", c["foto"])
    if k not in _cache:
        im = tarjeta_imagen(imagen(c["foto"], conf), alto=330, borde=(255, 255, 255), grosor=6)
        dd = conf["imagenes"][c["foto"]]
        w = im.width
        out = Image.new("RGBA", (w, im.height + 76), (0, 0, 0, 0))
        out.alpha_composite(im)
        d = ImageDraw.Draw(out)
        d.text((26, im.height - 6), dd.get("persona", ""), font=fuente("ExtraBold", 28), fill=(255, 255, 255),
               stroke_width=3, stroke_fill=(0, 0, 0))
        d.text((26, im.height + 30), dd.get("credito", ""), font=fuente("SemiBold", 16), fill=(220, 220, 220),
               stroke_width=2, stroke_fill=(0, 0, 0))
        _cache[k] = out
    im = _cache[k]
    x = int(W - im.width - 40 + (im.width + 60) * (1 - a))
    f.alpha_composite(im, (x, TOP + 30))


def credito(f, texto):
    k = ("cred", texto)
    if k not in _cache:
        fz = fuente("SemiBold", 17)
        w = fz.getbbox(texto)[2] + 20
        im = _redondeada(w, 28, 10, (0, 0, 0, 120))
        ImageDraw.Draw(im).text((10, 4), texto, font=fz, fill=(235, 235, 235))
        _cache[k] = im
    im = _cache[k]
    f.alpha_composite(im, (W - im.width - 14, 12 if not VERTICAL else TOP - 40))


def _cta_logos(c):
    """Tarjeta de marca: «VIDEO COMPLETO» + «OTOOSANTALES» (degradado de Yami) + logos de YouTube, TikTok y Facebook."""
    import marca
    arriba = marca.texto_marca(c["cta"].split("\n")[0], DELA, 58 if VERTICAL else 44, destello=False,
                               degradado=[(255, 255, 255), (235, 225, 255)])
    canal = marca.texto_marca(c.get("canal", "OTOOSANTALES"), DELA, 80 if VERTICAL else 66)
    lado = 128 if VERTICAL else 92
    logos = [Image.open(RAIZ / "assets" / "logos" / f"{n}.png").convert("RGBA").resize((lado, lado), Image.LANCZOS)
             for n in c.get("logos", ["youtube", "tiktok", "facebook"])]
    sep = lado // 3
    fila_w = len(logos) * lado + (len(logos) - 1) * sep
    w = max(arriba.width, canal.width, fila_w + 80) + 40
    h = int(arriba.height * 0.72) + int(canal.height * 0.78) + lado + 70
    im = _redondeada(w, h, 44, (18, 8, 30, 225))
    ImageDraw.Draw(im).rounded_rectangle((2, 2, w - 3, h - 3), 42, outline=(186, 104, 255, 230), width=5)
    y = -int(arriba.height * 0.14)
    im.alpha_composite(arriba, ((w - arriba.width) // 2, y)); y += int(arriba.height * 0.72)
    im.alpha_composite(canal, ((w - canal.width) // 2, y - int(canal.height * 0.12))); y += int(canal.height * 0.78)
    x = (w - fila_w) // 2
    for lg in logos:
        im.alpha_composite(lg, (x, y)); x += lado + sep
    if im.width > W - 70:   # que no toque los bordes de la pantalla
        im = im.resize((W - 70, int(im.height * (W - 70) / im.width)), Image.LANCZOS)
    return im


def cta(f, c, t):
    """Letrero del final de los Reels que salen de un largo. Con `logos:` es la tarjeta de marca (Otoosantales +
    YouTube/TikTok/Facebook); sin `logos:`, el letrero rojo "VIDEO COMPLETO EN YOUTUBE ▶"."""
    if c.get("logos"):
        k = ("cta_logos", c["cta"], W)
        if k not in _cache:
            _cache[k] = _cta_logos(c)
        im = _cache[k]
        dt = t - c["t"]
        s = (0.7 + 0.3 * suave(dt / 0.25)) * (1 + 0.02 * math.sin(dt * 5))
        im2 = im.resize((int(im.width * s), int(im.height * s)))
        y = (TOP + 60) if VERTICAL else 40
        f.alpha_composite(con_alfa(im2, suave(dt / 0.2)), ((W - im2.width) // 2, y))
        return
    k = ("cta", c["cta"], W)
    if k not in _cache:
        lineas = c["cta"].split("\n")
        fz = f_titulo(64 if VERTICAL else 48)
        tw = max(fz.getbbox(l)[2] for l in lineas)
        lh = fz.size + 16
        w, h = tw + 220, lh * len(lineas) + 60
        color = (255, 0, 51) if "YOUTUBE" in c["cta"].upper() else COBRE
        im = _redondeada(w, h, 36, color + (240,))
        d = ImageDraw.Draw(im)
        cx, cy, r = 95, h // 2, 48
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255))
        d.polygon([(cx - 16, cy - 24), (cx - 16, cy + 24), (cx + 26, cy)], fill=color)
        for i, l in enumerate(lineas):
            d.text((175, 30 + i * lh), l, font=fz, fill=(255, 255, 255))
        _cache[k] = im
    im = _cache[k]
    dt = t - c["t"]
    s = (0.7 + 0.3 * suave(dt / 0.25)) * (1 + 0.025 * math.sin(dt * 6))
    im2 = im.resize((int(im.width * s), int(im.height * s)))
    y = (TOP + 120) if VERTICAL else 60
    f.alpha_composite(con_alfa(im2, suave(dt / 0.2)), ((W - im2.width) // 2, y))


def gancho(f, c, t):
    """Texto grande arriba (gancho del segundo 1 o pregunta final). 2.ª línea en naranja neón."""
    dur = c.get("dur_gancho", 3.0)
    a = entrada(t, c["t"], c["t"] + dur, 0.2, 0.3)
    k = ("gancho", c["gancho"], W)
    if k not in _cache and MARCA:
        import marca
        piezas = []
        for i, l in enumerate(c["gancho"].split("\n")):
            deg = marca.YAMI if i % 2 else [(255, 255, 255), (235, 225, 255)]
            pz = marca.texto_marca(l, DELA, 96 if VERTICAL else 56, degradado=deg, destello=(i % 2 == 1))
            if pz.width > W - 20:
                pz = pz.resize((W - 20, int(pz.height * (W - 20) / pz.width)), Image.LANCZOS)
            piezas.append(pz)
        alto = sum(int(p.height * 0.78) for p in piezas) + 40
        capa = Image.new("RGBA", (W, alto), (0, 0, 0, 0))
        y = 0
        for pz in piezas:
            capa.alpha_composite(pz, ((W - pz.width) // 2, y))
            y += int(pz.height * 0.78)
        _cache[k] = capa
    if k not in _cache:
        lineas = c["gancho"].split("\n")
        tam = 84 if VERTICAL else 64
        while tam > 40 and max(fuente("Black", tam).getbbox(l)[2] for l in lineas) > W - 90:
            tam -= 4
        fz = fuente("Black", tam)
        capa = Image.new("RGBA", (W, (tam + 22) * len(lineas) + 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(capa)
        for i, l in enumerate(lineas):
            w = d.textbbox((0, 0), l, font=fz)[2]
            d.text(((W - w) // 2, 10 + i * (tam + 22)), l, font=fz, fill=NEON if i % 2 else (255, 255, 255),
                   stroke_width=8, stroke_fill=(0, 0, 0))
        _cache[k] = capa
    im = _cache[k]
    dt = t - c["t"]
    if dt < 0.18:
        s = 0.8 + 0.2 * suave(dt / 0.18)
        im2 = im.resize((int(im.width * s), int(im.height * s)))
        f.alpha_composite(con_alfa(im2, a), ((W - im2.width) // 2, TOP - (30 if MARCA else -20)))
    else:
        f.alpha_composite(con_alfa(im, a), (0, TOP - (30 if MARCA else -20)))


_fs = None


def subtitulo(f, texto):
    global _fs
    _fs = _fs or fuente("ExtraBold", 36)
    d = ImageDraw.Draw(f)
    w = d.textbbox((0, 0), texto, font=_fs)[2]
    d.text(((W - w) // 2, BASE - 88), texto, font=_fs, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))


def vineta():
    k = ("vineta",)
    if k not in _cache:
        g = np.linspace(0, 1, 230) ** 1.6
        a = np.zeros((H, W), np.uint8)
        a[H - 230:] = (g * 175)[:, None].astype(np.uint8)
        _cache[k] = Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), a]), "RGBA")
    return _cache[k]


def barra_progreso(f, t, total, marcas):
    if VERTICAL:
        return
    d = ImageDraw.Draw(f)
    d.rectangle((0, H - 5, W, H), fill=(255, 255, 255, 40))
    d.rectangle((0, H - 5, int(W * t / total), H), fill=COBRE + (255,))
    for m in marcas:
        x = int(W * m / total)
        d.rectangle((x - 1, H - 9, x + 1, H), fill=(255, 255, 255, 200))


# ---------------- nota de voz a pantalla completa ----------------

NOTA_ESPERA = 0.7   # corte total (pantalla negra, silencio absoluto) antes de que empiece el tarareo
NOTA_PREVIO = 0.15  # siseo de radio justo antes de la voz


def audio_nota(conf, d):
    """`nota_voz: {audio, img, texto}` → el audio con sonido de grabación de radio (banda angosta, siseo y crujidos)."""
    import soundfile as sf
    origen = RAIZ / conf["nota_voz"]["audio"]
    destino = d / f"nota-{origen.stem}.wav"
    if not destino.exists() or destino.stat().st_mtime < origen.stat().st_mtime:
        crudo = d / f"nota-crudo-{origen.stem}.wav"
        ffmpeg("-i", origen, "-af", "highpass=f=380:p=2,highpass=f=300,lowpass=f=3100:p=2,lowpass=f=3400,"
               "acompressor=threshold=-24dB:ratio=5:attack=8:release=120,vibrato=f=0.9:d=0.035,volume=6dB,"
               "loudnorm=I=-19:TP=-4", "-ar", 48000, "-ac", 1, crudo)
        x, sr = sf.read(str(crudo), dtype="float32")
        x = np.tanh(x * 1.8) / 1.8
        n = len(x) + int((NOTA_PREVIO + 0.7) * sr)          # el siseo empieza antes y termina después de la voz
        r = np.random.default_rng(3)
        ruido = np.fft.irfft(np.fft.rfft(r.normal(size=n)) * np.interp(
            np.fft.rfftfreq(n, 1 / sr), [0, 250, 500, 2800, 3600, 24000], [0, 0, 1, 1, 0, 0]), n)
        y = ruido / ruido.std() * 0.0055
        for k in r.integers(0, n - 400, int(n / sr * 7)):
            y[k:k + 200] += r.uniform(0.01, 0.045) * np.exp(-np.arange(200) / 18) * r.choice([-1, 1])
        m = int(0.12 * sr)
        y[:m] *= np.linspace(0, 1, m); y[-m:] *= np.linspace(1, 0, m)
        i = int(NOTA_PREVIO * sr)
        y[i:i + len(x)] += x
        sf.write(str(destino), y.astype(np.float32), sr)
    return destino


def _envolvente_nota(conf, d):
    k = ("env_nota", conf["nota_voz"]["audio"])
    if k not in _cache:
        import soundfile as sf
        x, sr = sf.read(str(audio_nota(conf, d)), dtype="float32")
        paso = sr // 100
        e = np.sqrt(np.array([np.mean(x[i:i + paso * 3] ** 2) for i in range(0, len(x) - paso, paso)]))
        e = np.convolve(np.clip(e - 0.012, 0, None), np.ones(5) / 5, "same")
        _cache[k] = (e / max(np.percentile(e, 97), 1e-6), len(x) / sr)
    return _cache[k]


def nota_voz(f, c, t, conf, d):
    """Pantalla completa: la escena difuminada y una línea de lado a lado que se mueve con la voz (nota de voz)."""
    nv = conf["nota_voz"]
    a = entrada(t, c["t"] + NOTA_ESPERA - 0.2, c["t_fin"], 0.2, 0.5)
    if t < c["t"] + NOTA_ESPERA:   # se corta todo: negro
        f.paste((0, 0, 0, 255), (0, 0, W, H))
    k = ("nota_fondo", nv["img"])
    if k not in _cache:
        im = imagen(nv["img"], conf)
        s = max(W * 1.12 / im.width, H * 1.12 / im.height)
        im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(7))
        _cache[k] = Image.blend(im, Image.new("RGB", im.size, (6, 6, 18)), 0.4)   # se ve al 60 %
    p = (t - c["t"]) / (c["t_fin"] - c["t"])
    im = _cache[k]
    x0 = int((im.width - W) * (0.2 + 0.6 * p)); y0 = (im.height - H) // 2
    capa = im.crop((x0, y0, x0 + W, y0 + H)).convert("RGBA")
    e, dur = _envolvente_nota(conf, d)
    ta = t - c["t"] - (NOTA_ESPERA - NOTA_PREVIO)
    xs = np.arange(0, W + 1, 4)
    ret = np.abs(xs - W / 2) / W * 0.9      # la onda nace en el centro y viaja hacia los lados
    amp = np.interp(ta - ret, np.arange(len(e)) / 100, e, left=0, right=0)
    borde = np.clip(1.15 - (np.abs(xs - W / 2) / (W / 2)) ** 2, 0.1, 1)
    onda = np.sin(xs * 0.045 - t * 9) * 0.6 + np.sin(xs * 0.083 + t * 13) * 0.4
    ys = H * 0.52 + onda * (3 + 120 * amp * borde)
    pts = list(zip(xs.tolist(), ys.tolist()))
    neon = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(neon).line(pts, fill=ROJO_NEON + (255,), width=12, joint="curve")
    chica = neon.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(4)).resize((W, H))
    capa.alpha_composite(chica); capa.alpha_composite(chica)
    dc = ImageDraw.Draw(capa)
    dc.line(pts, fill=(255, 225, 232, 255), width=4, joint="curve")
    seg = min(max(ta - NOTA_PREVIO, 0), max(dur - NOTA_PREVIO - 0.7, 0))
    if int(t * 2) % 2 == 0:
        dc.ellipse((60, 58, 80, 78), fill=ROJO_NEON + (255,))
    dc.text((94, 48), nv.get("texto", "NOTA DE VOZ"), font=f_suave(28), fill=(255, 255, 255, 235))
    dc.text((W - 170, 48), f"{int(seg // 60)}:{int(seg % 60):02d}", font=f_suave(28), fill=(255, 255, 255, 235))
    if nv.get("credito"):
        dc.text((60, H - 52), nv["credito"], font=fuente("SemiBold", 20), fill=(235, 235, 235, 190))
    f.alpha_composite(con_alfa(capa, a))


# ---------------- cuadro ----------------

def cuadro(t, conf, cues, subs, total, d_out=None, palabras=None):
    con_img = [c for c in cues if c.get("img")]
    idx = max([j for j, c in enumerate(con_img) if c["t"] <= t] or [0])
    c = con_img[idx]
    fin = con_img[idx + 1]["t"] if idx + 1 < len(con_img) else total + 2
    f = cubrir(lienzo(c["img"], conf), t - c["t"], fin - c["t"] + FUNDIDO, idx)
    if idx > 0 and t - c["t"] < FUNDIDO:
        p = con_img[idx - 1]
        g = cubrir(lienzo(p["img"], conf), t - p["t"], c["t"] - p["t"] + FUNDIDO, idx - 1)
        f = Image.blend(g, f, suave((t - c["t"]) / FUNDIDO))
    f = f.convert("RGBA")
    cred = conf["imagenes"][c["img"]].get("credito")
    f.alpha_composite(vineta())
    hay_capitulo = False
    izq = der = hay_foto = False
    for c in cues:
        if c.get("capitulo") and c["t"] <= t < c["t"] + c.get("dur", 3.2):
            capitulo(f, c, t, conf)
            hay_capitulo = True
    for c in cues:
        if c.get("tarjeta") and c["t"] <= t < c["t"] + c.get("dur", 6.0) and not c.get("capitulo"):
            dt = t - c["t"]
            a = entrada(t, c["t"], c["t"] + c.get("dur", 6.0), 0.35, 0.35)
            im = tarjeta(c["tarjeta"], c.get("fuente"))
            x = int(-im.width + (40 + im.width) * suave(dt / 0.45))
            if c.get("lado_tarjeta") == "der":
                x = W - im.width - x
            f.alpha_composite(con_alfa(im, a), (x, TOP if VERTICAL else TOP - 16))
        if c.get("foto") and c["t"] <= t < c["t"] + c.get("dur_foto", 7.0):
            foto_persona(f, c, t, conf)
        quien = "yami" if c.get("yami") else ("tsuki" if c.get("tsuki") else ("tsuki_irl" if c.get("tsuki_irl") else None))
        if quien and c["t"] <= t < c.get("t_fin", c["t"] + 4.0):
            lado = c.get("lado", "der" if quien == "yami" else "izq")
            izq, der = (True, der) if lado == "izq" else (izq, True)
            fin_y = c.get("t_fin", c["t"] + 4.0)
            boca, parp, energia = animador(d_out, palabras).estado(t)
            expr = c.get(quien) if quien != "tsuki_irl" else "seria"
            im = tsuki_irl_cara(boca, parp) if quien == "tsuki_irl" else yami_cara(expr, boca, parp, quien)
            a = entrada(t, c["t"], fin_y)
            en_izq = lado == "izq"
            x_final = 30 if en_izq else W - im.width - 30
            x_fuera = -im.width - 10 if en_izq else W + 10
            x = int(x_fuera + (x_final - x_fuera) * a)
            y = int(BASE - im.height - 70 - 6 * energia * (expr != "seria"))
            f.alpha_composite(im, (x, y))
        if c.get("cosplay") and c["t"] <= t < c["t"] + c.get("dur_cosplay", 6.0):
            if not VERTICAL:   # en vertical la foto va arriba: no ocupa el lado de los subtítulos
                izq, der = (True, der) if c.get("lado_cosplay", "izq") == "izq" else (izq, True)
            hay_foto = True
            cosplay(f, c, t, conf)
        if c.get("portada") and c["t"] <= t < c["t"] + c.get("dur_portada", 5.0):
            if not VERTICAL and c.get("lado_portada") != "der" and conf["imagenes"][c["portada"]].get("ancho", 170) > 200:
                izq = True   # portada grande a la izquierda: el subtítulo se recorre
            elif not VERTICAL and c.get("lado_portada") == "der" and conf["imagenes"][c["portada"]].get("ancho", 170) > 200:
                der = True
            portada(f, c, t, conf)
        if c.get("irl") and c["t"] <= t < c.get("t_fin", c["t"] + 4.0):
            izq, der = (True, der) if c.get("lado", "der") == "izq" else (izq, True)
            yami_irl(f, c, t, conf, animador(d_out, palabras).estado(t)[2])
        if c.get("sticker") and c["t"] <= t < c["t"] + c.get("dur_sticker", 2.8):
            dt = t - c["t"]
            k = ("st", c["sticker"], c.get("tam", 250))
            if k not in _cache:
                _cache[k] = tarjeta_imagen(imagen(c["sticker"], conf), ancho=c.get("tam", 250),
                                           borde=(255, 255, 255), grosor=7, r=26)
            st = _cache[k]
            fin_st = c["t"] + c.get("dur_sticker", 2.8)
            s = 1.0 + 0.12 * math.sin(min(dt / 0.3, 1) * math.pi)
            sub = suave(dt / 0.3) * suave((fin_st - t) / 0.3)
            if sub > 0.02:
                izq, der = (True, der) if c.get("lado", "der") == "izq" else (izq, True)
                im = st.resize((int(st.width * s), int(st.height * s))) if s > 1.001 else st
                st_izq = c.get("lado", "der") == "izq"   # no pisar `izq`: lo usan los subtítulos
                x = 30 if st_izq else W - im.width - 30
                y = int(BASE - 110 - im.height * sub)
                f.alpha_composite(im.rotate(-4 if not st_izq else 4, expand=True, resample=Image.BICUBIC),
                                  (x, max(y, 10)))
    for c in cues:
        if c.get("cta") and c["t"] <= t:
            cta(f, c, t)
        if c.get("gancho") and c["t"] <= t < c["t"] + c.get("dur_gancho", 3.0):
            gancho(f, c, t)
            if c["t"] > 1.0:          # la pregunta final ya está en grande: sin subtítulo repetido
                hay_capitulo = True
    for c in cues:
        if c.get("nota") and c["t"] <= t < c["t_fin"]:
            nota_voz(f, c, t, conf, d_out)
            hay_capitulo = True
    if cred and not hay_capitulo:
        credito(f, cred)
    if not hay_capitulo:
        if conf.get("subs_dinamicos"):
            subtitulo_dinamico(f, subs, t, izq, der, hay_foto)
        else:
            for s in subs:
                if s["ini"] <= t < s["fin"]:
                    subtitulo(f, s["texto"])
                    break
    if any(c.get("nota") and c["t"] <= t < c["t"] + NOTA_ESPERA - 0.2 for c in cues):
        return f.convert("RGB")   # corte total: ni la barra
    barra_progreso(f, t, total, [c["t"] for c in cues if c.get("capitulo")])
    return f.convert("RGB")


# ---------------- render ----------------

def cargar(ruta_conf):
    conf = yaml.safe_load(Path(ruta_conf).read_text(encoding="utf-8"))
    conf["_dir"] = str(Path(ruta_conf).parent)
    aplicar_formato(conf)
    datos = json.loads((SALIDA / conf["id"] / "alineacion.json").read_text())
    cues = resolver_cues(conf, datos)
    subs = bloques_dinamicos(datos["palabras"]) if conf.get("subs_dinamicos") else bloques_subs(datos["palabras"])
    return conf, datos, cues, subs


def _render_parte(args):
    ruta_conf, n, t0, t1, destino = args
    conf, datos, cues, subs = cargar(ruta_conf)
    d = SALIDA / conf["id"]
    total = datos["duracion"] + conf.get("cola", 0.6 if VERTICAL else 1.5)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "21", "-pix_fmt", "yuv420p", str(destino)], stdin=subprocess.PIPE)
    for k in range(int(round((t1 - t0) * FPS))):
        p.stdin.write(cuadro(t0 + k / FPS, conf, cues, subs, total, d, datos["palabras"]).tobytes())
    p.stdin.close()
    p.wait()
    return n


def musica_en_bucle(origen, total, destino, cruce=2.5):
    import soundfile as sf
    a, sr = sf.read(str(origen), dtype="float32", always_2d=True)
    n, c = int(total * sr), int(cruce * sr)
    out = a.copy()
    while len(out) < n:
        rampa = np.linspace(0, 1, c)[:, None]
        mezcla = out[-c:] * (1 - rampa) + a[:c] * rampa
        out = np.concatenate([out[:-c], mezcla, a[c:]])
    out = out[:n]
    fade = np.minimum(1, np.minimum(np.arange(n) / (1.5 * sr), (n - np.arange(n)) / (3.0 * sr)))[:, None]
    sf.write(str(destino), out * fade, sr)


def musica_por_tramos(origen, total, destino, tramos, cruce=1.5):
    """`musica_tramos: [[t_video, t_cancion], ...]`: en cada t_video la canción salta a t_cancion (con cruce) y sigue en bucle."""
    import soundfile as sf
    a, sr = sf.read(str(origen), dtype="float32", always_2d=True)
    n, c = int(total * sr), int(cruce * sr)
    out = np.zeros((n, a.shape[1]), np.float32)
    lc = int(2.5 * sr)   # bucle: el final se cruza con el principio
    r = np.linspace(0, 1, lc)[:, None]
    ciclo = np.concatenate([a[-lc:] * (1 - r) + a[:lc] * r, a[lc:-lc]])
    for k, (tv, tc) in enumerate(tramos):
        i0 = int(tv * sr)
        i1 = min(int(tramos[k + 1][0] * sr) + c, n) if k + 1 < len(tramos) else n
        ini = int(tc * sr)
        larga = np.concatenate([a[ini:-lc]] + [ciclo] * (1 + (i1 - i0) // len(ciclo)))[:i1 - i0].copy()
        if k:
            larga[:c] *= np.linspace(0, 1, c)[:, None]
        if k + 1 < len(tramos):
            larga[-c:] *= np.linspace(1, 0, c)[:, None]
        out[i0:i1] += larga
    fade = np.minimum(1, np.minimum(np.arange(n) / (0.3 * sr), (n - np.arange(n)) / (3.0 * sr)))[:, None]
    sf.write(str(destino), out * fade, sr)


def ruta_outro(conf):
    """Outro de marca (logo OtooTales con el gato, 10 s, sin audio). `outro: false` en el YAML lo quita."""
    if conf.get("outro", True) is False:
        return None
    r = RAIZ / "assets" / "outro" / ("outro-vertical.mp4" if VERTICAL else "outro-horizontal.mp4")
    return r if r.exists() else None


def mezclar_audio(conf, d, cues, total):
    import audio
    from render import normalizar
    vn = d / "voz_n.wav"
    normalizar(d / "voz.wav", vn, -16)
    mus = d / "musica.wav"
    outro = ruta_outro(conf)
    extra = duracion(outro) if outro else 0.0
    if conf.get("musica_tramos"):
        musica_por_tramos(RAIZ / conf["musica"], total + extra, mus, conf["musica_tramos"])
    elif conf.get("musica"):
        musica_en_bucle(RAIZ / conf["musica"], total + extra, mus)
    else:
        audio.musica(total + extra, mus)
    mn = d / "musica_n.wav"
    normalizar(mus, mn, conf.get("musica_lufs", -29))
    if outro:   # en el outro ya no hay voz: la música sube (≈ -22 LUFS) y se desvanece al final
        sube = 10 ** ((conf.get("outro_lufs", -30) - conf.get("musica_lufs", -29)) / 20)
        tmp = d / "musica_outro.wav"
        ffmpeg("-i", mn, "-af", f"volume='if(lt(t,{total:.3f}),1,1+({sube:.3f}-1)*min((t-{total:.3f})/0.8,1))':eval=frame",
               tmp)
        tmp.replace(mn)
    nota = next((c for c in cues if c.get("nota")), None)
    if nota:   # nota de voz: la música se calla del todo y regresa después de la frase que sigue
        a, b = nota["t"], nota["t_fin"] + conf["nota_voz"].get("regresa", 2.5)
        tmp = d / "musica_nota.wav"
        ffmpeg("-i", mn, "-af", f"volume='1-min(1,max(0,min((t-{a - 0.04:.3f})/0.04,({b + 2.5:.3f}-t)/2.5)))':eval=frame", tmp)
        tmp.replace(mn)
    fx = d / "efectos.wav"
    capitulos = [0.0] + [c["t"] for c in cues if c.get("capitulo")]
    entradas = [c["t"] for c in cues if c.get("sticker") or c.get("yami") or c.get("irl") or c.get("rebote")]
    audio.efectos(total, capitulos, fx, entradas_yami=entradas)
    fxn = d / "efectos_n.wav"
    normalizar(fx, fxn, -30)
    mezcla = d / "mezcla.wav"
    # la música baja cuando hablan (ducking, `ducking: ratio`, 4 por defecto; 1 = no baja) y vuelve en las pausas
    ffmpeg("-i", vn, "-i", mn, "-i", fxn, "-filter_complex",
           "[0]asplit=2[v][sc];[1]aformat=channel_layouts=stereo[m];[sc]aformat=channel_layouts=stereo,apad[sc2];"
           f"[m][sc2]sidechaincompress=threshold=0.02:ratio={conf.get('ducking', 4)}:attack=80:release=700:makeup=1[md];"
           "[v][md][2]amix=inputs=3:duration=longest:normalize=0", mezcla)
    if nota:
        ms = int((nota["t"] + NOTA_ESPERA - NOTA_PREVIO) * 1000)
        tmp = d / "mezcla_nota.wav"
        ffmpeg("-i", mezcla, "-i", audio_nota(conf, d), "-filter_complex",
               f"[1]adelay={ms}:all=1,aformat=channel_layouts=stereo[n];[0]aformat=channel_layouts=stereo,"
               f"volume='if(between(t,{nota['t']:.3f},{nota['t_fin'] - 0.3:.3f}),0,1)':eval=frame[m];"
               "[m][n]amix=inputs=2:duration=first:normalize=0", tmp)
        tmp.replace(mezcla)
    final_a = d / "audio_final.wav"
    normalizar(mezcla, final_a, -14)
    return final_a


def video(ruta_conf, solo=None, sin_partes=False):
    conf, datos, cues, subs = cargar(ruta_conf)
    d = SALIDA / conf["id"]
    total = datos["duracion"] + conf.get("cola", 0.6 if VERTICAL else 1.5)
    seg = conf.get("parte_seg", 15.0 if VERTICAL else PARTE_SEG)
    n = math.ceil(total / seg)
    # una parte ya hecha solo se reutiliza si es más nueva que el YAML y la alineación (si no, quedaría la imagen vieja)
    ref = max(p.stat().st_mtime for p in (Path(ruta_conf), d / "alineacion.json") if p.exists())
    trabajos = []
    for i in range(n):
        t0, t1 = i * seg, min((i + 1) * seg, total)
        destino = d / f"parte{i + 1}.mp4"
        vigente = destino.exists() and destino.stat().st_mtime > ref
        if (solo is None and vigente) or (solo is not None and solo != i + 1):
            continue
        trabajos.append((ruta_conf, i + 1, t0, t1, destino))
    if not sin_partes:
        with ProcessPoolExecutor(max_workers=4) as ex:
            for k in ex.map(_render_parte, trabajos):
                print("parte", k, "lista", flush=True)
    final_a = mezclar_audio(conf, d, cues, total)
    lista = d / "video.txt"
    outro = ruta_outro(conf)
    lista.write_text("".join(f"file 'parte{i + 1}.mp4'\n" for i in range(n)) + (f"file '{outro}'\n" if outro else ""))
    salida = d / f"{conf['id']}_subtitulado.mp4"
    ffmpeg("-f", "concat", "-safe", 0, "-i", lista, "-i", final_a, "-map", "0:v", "-map", "1:a",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", salida)
    escribir_srt(bloques_subs(datos["palabras"]), d / f"{conf['id']}.es-419.srt")
    cuadro(conf.get("portada_t", 2.0), conf, cues, [], total, d, datos["palabras"]).save(d / "portada.jpg", quality=90)
    caps = [(c["t"], c["capitulo"].replace("\n", " ")) for c in cues if c.get("capitulo")]
    print("capítulos:", [(f"{int(t // 60)}:{int(t % 60):02d}", n) for t, n in caps])
    print(salida, round(duracion(salida), 1), "s")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("conf")
    ap.add_argument("paso", choices=["voz", "video", "cues", "audio", "muestra"])
    ap.add_argument("--parte", type=int)
    ap.add_argument("--t", type=float, nargs="*", help="segundos para `muestra` (cuadros sueltos)")
    a = ap.parse_args()
    if a.paso == "voz":
        conf = yaml.safe_load(Path(a.conf).read_text(encoding="utf-8"))
        conf["_dir"] = str(Path(a.conf).parent)
        d = SALIDA / conf["id"]
        d.mkdir(parents=True, exist_ok=True)
        preparar_voz(conf, d)
    elif a.paso == "cues":
        conf, datos, cues, subs = cargar(a.conf)
        for c in cues:
            que = " ".join(f"{k}={c[k]}" for k in ("img", "capitulo", "tarjeta", "yami", "tsuki", "tsuki_irl", "irl", "cosplay", "portada", "sticker", "foto") if c.get(k))
            print(f"{c['t']:7.1f}  {c.get('t_fin', 0) or '':>6} {que}")
    elif a.paso == "muestra":
        conf, datos, cues, subs = cargar(a.conf)
        d = SALIDA / conf["id"]
        for t in a.t:
            cuadro(t, conf, cues, subs, datos["duracion"] + 1.5, d, datos["palabras"]).save(d / f"muestra_{t:.1f}.jpg")
    elif a.paso == "audio":
        video(a.conf, sin_partes=True)
    else:
        video(a.conf, a.parte)
