"""Voz de un video con DOS personajes (Yami y Tsuki) a partir de un guion con líneas `YAMI:` / `TSUKI:`.

Uso:
  python dialogo.py <guion.md> textos              → partes-voz/<voz>-parte{N}.txt (< 2,900 caracteres cada una)
  python dialogo.py <guion.md> armar <id> [--pausas] → con assets/voces/<id>-<voz>-parte{N}.mp3 ya descargadas:
                                                       corta cada línea, las intercala en orden y crea
                                                       assets/voces/<id>-dialogo.mp3, guion-voz.md y turnos.json
"""
import json
import re
import sys
from pathlib import Path

from comun import RAIZ, ffmpeg, duracion
from montaje import MARCA, cortes_parte

VOCES = RAIZ / "assets" / "voces"
LIMITE = 2900
PAUSA_MISMA, PAUSA_CAMBIO = 0.28, 0.42
NOTA_SEG = float(sys.argv[sys.argv.index("--nota") + 1]) if "--nota" in sys.argv else 11.0
PAUSAS = "--pausas" in sys.argv
TEMPO = float(sys.argv[sys.argv.index("--tempo") + 1]) if "--tempo" in sys.argv else 1.0   # p. ej. 1.06 (sin cambiar tono)
if PAUSAS:
    PAUSA_MISMA, PAUSA_CAMBIO = 0.22, 0.32   # entre líneas de la misma voz / al cambiar de voz


def lineas(md):
    out, sec = [], None
    for l in Path(md).read_text(encoding="utf-8").split("## Verificación")[0].splitlines():
        m = re.match(r"^## (\d+[a-z]?)\.\s*(.*)", l)
        if m:
            sec = l[3:].strip()
            out.append({"tipo": "seccion", "titulo": sec})
            continue
        m = re.match(r"^(YAMI|TSUKI): (.*)", l.strip())
        if m and sec:
            out.append({"tipo": "linea", "voz": m.group(1).lower(), "texto": m.group(2).strip()})
        m = re.match(r"^NOTA: ", l.strip())   # nota de voz (tarareo): aquí solo va el hueco; el audio lo pone largo.py
        if m and sec:
            out.append({"tipo": "nota"})
    return out


def partes(md):
    """Asigna cada línea a una parte por voz, sin pasar de LIMITE caracteres."""
    ls = [x for x in lineas(md) if x["tipo"] == "linea"]
    tam, n = {}, {}
    for x in ls:
        v = x["voz"]
        largo = len(MARCA.sub(lambda m: m.group(2), x["texto"])) + 1
        if v not in n or tam[v] + largo > LIMITE:
            n[v] = n.get(v, 0) + 1
            tam[v] = 0
        tam[v] += largo
        x["parte"] = n[v]
    return ls


def textos(md):
    d = Path(md).parent / "partes-voz"
    d.mkdir(exist_ok=True)
    grupos = {}
    for x in partes(md):
        grupos.setdefault((x["voz"], x["parte"]), []).append(MARCA.sub(lambda m: m.group(2), x["texto"]))
    for (v, p), ts in sorted(grupos.items()):
        t = "\n".join(ts)
        (d / f"{v}-parte{p}.txt").write_text(t, encoding="utf-8")
        print(f"{v}-parte{p}: {len(t)} caracteres")


def segmentos(txt, grupo):
    """[(línea del guion o None, texto)] en el orden en que se GRABÓ. Así, con la voz ya generada, el guion puede cambiar
    de orden una línea, partirla en dos o quitarle un pedazo sin volver a gastar créditos."""
    if not txt.exists():
        return [(x, x["texto"]) for x in grupo]
    quedan = [(x, MARCA.sub(lambda m: m.group(2), x["texto"])) for x in grupo]
    out = []
    for linea in txt.read_text(encoding="utf-8").splitlines():
        exacta = next((q for q in quedan if q[1] == linea), None)
        if exacta:
            out.append(exacta)
            quedan.remove(exacta)
            continue
        dentro = sorted((linea.find(q[1]), k) for k, q in enumerate(quedan) if len(q[1]) > 8 and q[1] in linea)
        usados, pos = [], 0
        for i, k in dentro:
            if linea[pos:i].strip():
                out.append((None, linea[pos:i].strip()))
            out.append(quedan[k])
            usados.append(quedan[k])
            pos = i + len(quedan[k][1])
        if linea[pos:].strip():
            out.append((None, linea[pos:].strip()))
        for q in usados:
            quedan.remove(q)
    if quedan:
        raise SystemExit("Sin grabar: " + " | ".join(q[1] for q in quedan))
    return out


def armar(md, ident):
    todas = lineas(md)
    ls = partes(md)
    tmp = RAIZ / "salida" / ident / "dialogo"
    tmp.mkdir(parents=True, exist_ok=True)
    cortes = {}
    for clave in sorted({(x["voz"], x["parte"]) for x in ls}):
        grupo = [x for x in ls if (x["voz"], x["parte"]) == clave]
        ruta = VOCES / f"{ident}-{clave[0]}-parte{clave[1]}.mp3"
        segs = segmentos(Path(md).parent / "partes-voz" / f"{clave[0]}-parte{clave[1]}.txt", grupo)
        for (x, _), c in zip(segs, cortes_parte(ruta, [t for _, t in segs])):
            if x is not None:
                cortes[id(x)] = (ruta, *c)
    sil = {}
    for nombre, dur in (("misma", PAUSA_MISMA), ("cambio", PAUSA_CAMBIO)):
        sil[nombre] = tmp / f"pausa-{nombre}.wav"
        ffmpeg("-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", dur, sil[nombre])
    piezas, turnos, t, prev = [], [], 0.0, None
    huecos = {}   # NOTA: → silencio de NOTA_SEG después de la línea anterior
    k = -1
    for x in todas:
        k += x["tipo"] == "linea"
        if x["tipo"] == "nota":
            huecos[k] = True
    for k, x in enumerate(ls):
        src, ini, fin = cortes[id(x)]
        out = tmp / f"{k:03d}.wav"
        ffmpeg("-ss", f"{ini:.3f}", "-to", f"{fin:.3f}", "-i", src, "-af",
               ("" if TEMPO == 1.0 else f"atempo={TEMPO},") + "loudnorm=I=-18:TP=-2:LRA=11,afade=t=in:d=0.03,areverse,afade=t=in:d=0.05,areverse",
               "-ar", 48000, "-ac", 1, out)
        if prev is not None:
            p = sil["cambio" if prev != x["voz"] else "misma"]
            piezas.append(p)
            t += duracion(p)
        if PAUSAS:   # --pausas: silencios > 0.38 s dentro de la línea se acortan (Reels de ≤ 60 s)
            import pausas
            corto = tmp / f"{k:03d}-p.wav"
            pausas.acortar(out, corto)
            out = corto
        dur = duracion(out)
        turnos.append({"voz": x["voz"], "ini": round(t, 3), "fin": round(t + dur, 3), "texto": x["texto"]})
        piezas.append(out)
        t += dur
        prev = x["voz"]
        if k in huecos:
            h = tmp / "hueco-nota.wav"
            ffmpeg("-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", NOTA_SEG, h)
            piezas.append(h)
            turnos.append({"voz": "nota", "ini": round(t, 3), "fin": round(t + NOTA_SEG, 3), "texto": ""})
            t += NOTA_SEG
    lista = tmp / "lista.txt"
    lista.write_text("".join(f"file '{p}'\n" for p in piezas))
    destino = VOCES / f"{ident}-dialogo.mp3"
    ffmpeg("-f", "concat", "-safe", 0, "-i", lista, "-c:a", "libmp3lame", "-q:a", 2, destino)
    limpio = []
    for x in todas:
        if x["tipo"] == "nota":
            continue
        limpio.append(f"\n## {x['titulo']}\n" if x["tipo"] == "seccion" else x["texto"])
    (Path(md).parent / "guion-voz.md").write_text("\n".join(limpio) + "\n", encoding="utf-8")
    (Path(md).parent / "turnos.json").write_text(json.dumps(turnos, ensure_ascii=False, indent=1), encoding="utf-8")
    print(destino, round(t, 1), "s,", len(turnos), "líneas")


if __name__ == "__main__":
    md, paso = sys.argv[1], sys.argv[2]
    textos(md) if paso == "textos" else armar(md, sys.argv[3])
