import sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[4]; sys.path.insert(0, str(RAIZ / "produccion"))
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from marca import texto_marca
W, H = 1280, 720
im = Image.open(RAIZ / "personajes/gemelas/cosplay/navidad-asuna-kirito-2.jpg").convert("RGB")   # 1200x700
im = im.resize((int(im.width * H / im.height * 1.03), int(H * 1.03)), Image.LANCZOS)
f = Image.new("RGB", (W, H))
fondo = im.resize((W, int(im.height * W / im.width))).filter(ImageFilter.GaussianBlur(25)).crop((0, 0, W, H))
f.paste(ImageEnhance.Brightness(fondo).enhance(0.4), (0, 0))
f.paste(im, (W - im.width + 320, 0))
f = f.convert("RGBA")
g = Image.new("L", (W, 1)); g.putdata([int(255 * max(0, min(1, (650 - x) / 280))) for x in range(W)])
osc = Image.new("RGBA", (W, H), (22, 6, 26, 0)); osc.putalpha(g.resize((W, H))); f.alpha_composite(osc)
def ajusta(texto, fnt, ancho, **kw):
    tam = 200
    while True:
        t = texto_marca(texto, fnt, tam, **kw)
        if t.width - 2 * (max(6, tam // 11) * 3 + tam // 3) + 20 <= ancho or tam < 30: return t
        tam -= 4
D, M = "DelaGothicOne-Regular.ttf", "MochiyPopOne-Regular.ttf"
capas = [ajusta("EL ANIME", D, 520, destello=False), ajusta("te arruinó", M, 430, destello=False),
         ajusta("LA NAVIDAD", D, 590, degradado=[(255, 225, 150), (255, 90, 90), (225, 40, 90)], brillo=(255, 60, 90))]
y = 150
for t in capas:
    f.alpha_composite(t, (-5, y)); y += int(t.height * 0.6)
f.convert("RGB").save(sys.argv[1], quality=92)
