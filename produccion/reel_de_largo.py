"""Corta un Reel (≤ 60 s) del audio de un video largo ya alineado, SIN generar voz nueva.

YAML del Reel (además de lo de largo.py, con `formato: vertical`):
  de: largo01-gta6                  # salida/<de>/voz.wav + alineacion.json
  tramos: [[108.4, 114.0], ...]     # segundos en la voz del largo (se ajustan a la mitad del silencio vecino)
  cierre: {archivo: r1-ingrid-toma1.mp3, ini: 53.12, fin: 53.96, texto: "¿Tú qué hubieras hecho?"}

Uso:  python reel_de_largo.py ../guiones/reels-gta6/r-gta-1-lucia.yaml   → salida/<id>/voz.wav + alineacion.json
      python largo.py <mismo yaml> video
"""
import json
import subprocess
import sys
from pathlib import Path

import yaml

from comun import RAIZ, SALIDA, duracion, ffmpeg

PAUSA = 0.32
# Facebook/Instagram bajan el alcance de lo que promociona otras plataformas: el remate NO dice "YouTube".
# (`cta-youtube.mp3` queda solo para Shorts de YouTube: `remate: youtube` en el YAML.)
REMATES = {
    "neutro": {"archivo": "cta-canal.mp3", "ini": 0.05, "fin": 4.55,
               "texto": "Si quieres todo el contexto, busca el video completo en Otoosantales."},
    "youtube": {"archivo": "cta-youtube.mp3", "ini": 0.08, "fin": 4.6,
                "texto": "Si quieres todo el contexto, el video completo está en mi canal de YouTube."},
}


def main(ruta):
    conf = yaml.safe_load(Path(ruta).read_text(encoding="utf-8"))
    src = SALIDA / conf["de"]
    datos = json.loads((src / "alineacion.json").read_text())
    pal = datos["palabras"]
    d = SALIDA / conf["id"]
    d.mkdir(parents=True, exist_ok=True)
    piezas, palabras, t = [], [], 0.0
    mapa = []   # (ini_original, fin_original, desplazamiento) para reubicar los turnos de quién habla
    sil = d / "pausa.wav"
    ffmpeg("-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", PAUSA, sil)
    for k, (a, b) in enumerate(conf["tramos"]):
        dentro = [p for p in pal if p["ini"] >= a - 0.15 and p["fin"] <= b + 0.15]
        antes = [p["fin"] for p in pal if p["fin"] <= dentro[0]["ini"]]
        despues = [p["ini"] for p in pal if p["ini"] >= dentro[-1]["fin"]]
        ini = (max(antes) + dentro[0]["ini"]) / 2 if antes else 0.0
        ini = max(ini, dentro[0]["ini"] - 0.25)
        fin = (min(despues) + dentro[-1]["fin"]) / 2 if despues else dentro[-1]["fin"] + 0.3
        fin = min(fin, dentro[-1]["fin"] + 0.3)
        out = d / f"t{k:02d}.wav"
        ffmpeg("-ss", f"{ini:.3f}", "-to", f"{fin:.3f}", "-i", src / "voz.wav", "-af",
               "afade=t=in:d=0.03,areverse,afade=t=in:d=0.04,areverse", "-ar", 48000, "-ac", 1, out)
        palabras += [{"palabra": p["palabra"], "ini": p["ini"] - ini + t, "fin": p["fin"] - ini + t, "escena": 0}
                     for p in dentro]
        mapa.append((ini, fin, t - ini))
        t += duracion(out) + PAUSA
        piezas += [out, sil]
    cierres = conf.get("cierre") or []
    cierres = [cierres] if isinstance(cierres, dict) else list(cierres)
    if conf.get("remate", "neutro"):   # Reels sacados de un largo: invitan al video completo
        cierres.append(REMATES[conf.get("remate", "neutro")])
    for n, c in enumerate(cierres):
        out = d / f"cierre{n}.wav"
        ffmpeg("-ss", c["ini"] - 0.08, "-to", c["fin"] + 0.25, "-i", RAIZ / "assets" / "voces" / c["archivo"], "-af",
               "loudnorm=I=-16:TP=-2,afade=t=in:d=0.03", "-ar", 48000, "-ac", 1, out)
        texto = c["texto"].split()
        dur = c["fin"] - c["ini"]
        palabras += [{"palabra": w, "ini": t + 0.08 + dur * i / len(texto), "fin": t + 0.08 + dur * (i + 1) / len(texto),
                      "escena": 0} for i, w in enumerate(texto)]
        piezas += [out, sil]
        t += duracion(out) + PAUSA
    piezas = piezas[:-1] if piezas and piezas[-1] == sil else piezas
    lista = d / "lista.txt"
    lista.write_text("".join(f"file '{p}'\n" for p in piezas))
    ffmpeg("-f", "concat", "-safe", 0, "-i", lista, "-ar", 48000, "-ac", 1, d / "voz.wav")
    total = duracion(d / "voz.wav")
    datos = {"secciones": [{"titulo": conf["id"], "texto": " ".join(p["palabra"] for p in palabras), "ini": 0.0,
                            "fin": total}], "palabras": palabras, "info": {"de": conf["de"]}, "duracion": total}
    (d / "alineacion.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1))
    # turnos (Yami/Tsuki) del largo, recortados y movidos a los tiempos del Reel
    if conf.get("turnos_de"):
        origen = json.loads((Path(ruta).parent / conf["turnos_de"]).read_text(encoding="utf-8"))
        nuevos = []
        for x in origen:
            for a, b, desp in mapa:
                i0, i1 = max(x["ini"], a), min(x["fin"], b)
                if i1 - i0 > 0.4:
                    nuevos.append({"voz": x["voz"], "ini": round(i0 + desp, 3), "fin": round(i1 + desp, 3),
                                   "texto": x["texto"]})
        (d / "turnos.json").write_text(json.dumps(nuevos, ensure_ascii=False, indent=1), encoding="utf-8")
    print(conf["id"], round(total, 1), "s")
    if total > 60:
        print("¡OJO! pasa de 60 s")


if __name__ == "__main__":
    main(sys.argv[1])
