"""Fotos navideñas a cuerpo completo con los chibis de censura puestos encima (a la salida solo va la versión con letrero).
Uso: python fotos_cuerpo.py <carpeta con los originales del usuario>"""
import sys
from pathlib import Path
from PIL import Image

R = Path(__file__).resolve().parents[3]
O = R / "personajes" / "gemelas" / "cosplay"
TAP = R / "personajes/yami/chibi/tapate.png"
ENS = R / "personajes/tsuki/chibi/no-ensenes-de-mas.png"
# nombre: (original, caja, [(chibi, centro x, borde de arriba y, alto)] en coordenadas del original)
F = {
    "navidad-cuerpo-gemelas": ("9d4bac5d", (190, 0, 1024, 1536), [(TAP, 695, 240, 420), (ENS, 505, 780, 420)]),
    "navidad-cuerpo-santa": ("905c055d", (40, 0, 1024, 1536), [(ENS, 540, 800, 560)]),
    "navidad-cuerpo-reno": ("07ca862d", (0, 0, 1024, 1150), [(ENS, 440, 560, 480)]),
    # uniformes escolares: solo de la cintura para arriba
    "navidad-yami-haruhi": ("125c74a7", (60, 0, 1024, 1000), [(ENS, 660, 600, 390)]),
    "navidad-tsuki-nagato": ("520c66f4", (120, 0, 900, 1000), []),
    "navidad-gojo-yuji": ("7bf79318", (0, 0, 1536, 1024), []),
    "navidad-gojo-yuji-2": ("e6c24a31", (0, 0, 1454, 1000), []),
    "navidad-tsuki-gojo-lentes": ("51607ccf", (0, 0, 1024, 1300), []),
    "navidad-tsuki-gojo-silla": ("f9bbc6cb", (0, 0, 1024, 1300), []),
    "navidad-cuerpo-kirito": ("0bc7e9a1", (100, 0, 960, 1536), []),
    "navidad-cuerpo-espada": ("1b2ed949", (782, 0, 1536, 1024), []),
    "navidad-cuerpo-pareja": ("ea53b7d2", (330, 0, 1536, 860), []),
}
if __name__ == "__main__":
    for n, (o, caja, ch) in F.items():
        im = Image.open(next(Path(sys.argv[1]).glob(o + "*"))).convert("RGBA")
        for p, cx, y, alto in ch:
            c = Image.open(p).convert("RGBA")
            c = c.crop(c.getbbox())
            c = c.resize((int(c.width * alto / c.height), alto), Image.LANCZOS)
            im.alpha_composite(c, (max(cx - c.width // 2, 0), y))
        im.convert("RGB").crop(caja).save(O / f"{n}.jpg", quality=92)
