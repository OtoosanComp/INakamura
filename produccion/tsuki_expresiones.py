"""Tsuki anime: escala x4 sus expresiones (PNG con transparencia) y arma la cara que HABLA y PARPADEA.

A la base frontal (Hoja_A_fila1_pose01) se le dibuja una boca abierta y los ojos cerrados (mismo encuadre,
así no "brinca" al cambiar). Salida: personajes/tsuki/anime/listas/{seria,seria-habla,seria-parpadeo,
seria-habla-parpadeo,<expresión>}.png
Uso: python tsuki_expresiones.py
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from comun import RAIZ
from mejorar import escalar_x4

BASE = RAIZ / "personajes" / "tsuki" / "anime"
# nombre → archivo original (las demás expresiones son fijas y rebotan con la voz)
EXPRESIONES = {
    "seria": "Hoja_A_fila1_pose01", "señala": "Hoja_A_fila1_pose02", "suspiro": "Hoja_A_fila1_pose03",
    "risa": "Hoja_A_fila1_pose05", "enojada": "Hoja_A_fila1_pose06", "nerviosa": "Hoja_A_fila1_pose07",
    "sorprendida": "Hoja_A_fila2_pose01", "pensativa": "Hoja_A_fila2_pose03", "paz": "Hoja_A_fila2_pose04",
    "audifonos": "Hoja_A_fila2_pose06", "cafe": "Hoja_A_fila2_pose07", "duda": "Hoja_B_fila2_pose01",
    "carcajada": "Hoja_B_fila2_pose03", "saludo": "Hoja_B_fila3_pose03", "baquetas": "Hoja_B_fila3_pose04",
    "orgullosa": "Hoja_B_fila1_pose03",
}
BOCA = (739, 656, 25, 15)               # centro x, y y radios (en la imagen x4)
OJOS = [(160 * 4, 109 * 4, 70, 30), (214 * 4, 130 * 4, 44, 24)]


def x4(nombre):
    im = Image.open(BASE / "originales" / f"{nombre}.png").convert("RGBA")
    rgb = escalar_x4(Image.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, 255)), im).convert("RGB"))
    a = im.split()[3].resize(rgb.size, Image.LANCZOS)
    out = rgb.convert("RGBA")
    out.putalpha(a)
    return out


def boca_abierta(im):
    im = im.copy()
    cx, cy, rx, ry = BOCA
    arr = np.asarray(im)
    piel = tuple(int(v) for v in arr[int(cy + ry * 2.6), int(cx)][:3]) + (255,)
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0))   # tapa los labios cerrados
    ImageDraw.Draw(capa).ellipse((cx - rx * 1.5, cy - ry * 1.1, cx + rx * 1.5, cy + ry * 1.2), fill=piel)
    im.alpha_composite(capa.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(im)
    d.ellipse((cx - rx, cy - ry * 0.6, cx + rx, cy + ry), fill=(92, 34, 48, 255))
    d.ellipse((cx - rx * 0.6, cy + ry * 0.15, cx + rx * 0.6, cy + ry * 0.95), fill=(214, 112, 124, 255))
    d.arc((cx - rx, cy - ry * 0.6, cx + rx, cy + ry), 200, 340, fill=(120, 60, 70, 255), width=4)
    return im


def ojos_cerrados(im):
    im = im.copy()
    arr = np.asarray(im)
    d = ImageDraw.Draw(im)
    for cx, cy, rx, ry in OJOS:
        piel = tuple(int(v) for v in arr[int(cy + ry * 1.9), int(cx)][:3]) + (255,)
        capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(capa).ellipse((cx - rx, cy - ry, cx + rx, cy + ry * 1.1), fill=piel)
        im.alpha_composite(capa.filter(ImageFilter.GaussianBlur(3)))
        d = ImageDraw.Draw(im)
        d.arc((cx - rx, cy - ry * 0.4, cx + rx, cy + ry * 1.2), 15, 165, fill=(60, 35, 50, 255), width=6)
    return im


def main():
    sal = BASE / "listas"
    sal.mkdir(exist_ok=True)
    for nombre, archivo in EXPRESIONES.items():
        if nombre != "seria" and (sal / f"{nombre}.png").exists():
            continue
        im = x4(archivo)
        if nombre == "seria":
            im.save(sal / "seria.png", optimize=True)
            boca_abierta(im).save(sal / "seria-habla.png", optimize=True)
            # sin parpadeo: el pelo cruza los ojos y el dibujo se notaba (se borran si existían)
            for n in ("seria-parpadeo.png", "seria-habla-parpadeo.png"):
                (sal / n).unlink(missing_ok=True)
        else:
            im.save(sal / f"{nombre}.png", optimize=True)
        print(nombre, flush=True)


if __name__ == "__main__":
    main()
