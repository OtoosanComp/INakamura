"""Miniatura del largo 06: Lucy contra Nyu (cosplay de Tsuki, sin sangre). python miniatura.py salida.jpg original.png"""
import sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[4]; sys.path.insert(0, str(RAIZ / "produccion"))
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from marca import texto_marca
W, H = 1280, 720
src = Image.open(sys.argv[2]).convert("RGB")
lucy = ImageEnhance.Contrast(src.crop((318, 0, 692, 330)).resize((816, 720), Image.LANCZOS)).enhance(1.12)
nyu = ImageEnhance.Brightness(src.crop((895, 0, 1390, 437)).resize((816, 720), Image.LANCZOS)).enhance(1.18)
f = Image.new("RGB", (W, H)); f.paste(nyu, (W - 760, 0))
m = Image.new("L", (816, H), 0); ImageDraw.Draw(m).polygon([(0, 0), (720, 0), (600, H), (0, H)], fill=255)
f.paste(lucy, (-20, 0), m)
f = f.convert("RGBA")
for w, c in ((26, (255, 40, 80, 120)), (8, (255, 255, 255, 255))):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).line([(700, -10), (580, H + 10)], fill=c, width=w)
    f.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)) if w > 10 else g)
s = Image.new("L", (1, H)); s.putdata([int(max(0, (y - 380) / 340) * 215) for y in range(H)])
f.paste((8, 4, 14), (0, 0, W, H), s.resize((W, H)))
A, B = "DelaGothicOne-Regular.ttf", "MochiyPopOne-Regular.ttf"
def ajusta(t, fnt, ancho, **k):
    tam = 200
    while True:
        im = texto_marca(t, fnt, tam, **k)
        if im.width <= ancho or tam < 30: return im
        tam -= 4
t1 = ajusta("ELFEN LIED", B, 620, destello=False)
t2 = ajusta("¿NACIÓ MONSTRUO?", A, 1330, degradado=[(255, 235, 240), (255, 90, 130), (220, 20, 60)], brillo=(255, 30, 80), destello=False)
f.alpha_composite(t2.crop((0, 0, min(t2.width, W), t2.height)), (max(0, (W - t2.width) // 2), H - t2.height + 25))
f.alpha_composite(t1, ((W - t1.width) // 2, 0))
f.convert("RGB").save(sys.argv[1], quality=92)
