import sys
from pathlib import Path
RAIZ = Path("/home/user/INakamura"); sys.path.insert(0, str(RAIZ / "produccion"))
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from marca import texto_marca
W, H = 1280, 720
C = RAIZ / "personajes/gemelas/cosplay"
f = Image.open(RAIZ / "assets/fondos/a-gata-lluvia.jpg").convert("RGB")
base = ImageEnhance.Brightness(f.resize((W, int(W*f.height/f.width))).crop((0, 300, W, 300+H)).filter(ImageFilter.GaussianBlur(18))).enhance(0.45)
base = Image.blend(base, Image.new("RGB", (W, H), (25, 25, 110)), 0.4)
g = f.resize((600, int(600*f.height/f.width)), Image.LANCZOS)
g = ImageEnhance.Brightness(Image.blend(g, Image.new("RGB", g.size, (40, 50, 160)), 0.18)).enhance(1.1)
m = Image.new("L", g.size, 0); ImageDraw.Draw(m).rectangle((-60, 130, 520, g.height+60), fill=255)
base.paste(g, (-70, 40), m.filter(ImageFilter.GaussianBlur(40)))
fondo = base.convert("RGBA")
def foto(ruta, caja, alto, giro, borde=(255, 255, 255), halo=(186, 104, 255)):
    im = Image.open(ruta).convert("RGB"); im = im.crop(caja or (0, 0, *im.size))
    im = im.resize((int(im.width * alto / im.height), alto), Image.LANCZOS)
    g = 10
    m = Image.new("RGBA", (im.width + 2 * g, im.height + 2 * g), borde + (255,))
    m.paste(im, (g, g))
    pad = 40
    out = Image.new("RGBA", (m.width + 2 * pad, m.height + 2 * pad), (0, 0, 0, 0))
    sombra = Image.new("RGBA", out.size, halo + (0,))
    a = Image.new("L", out.size, 0); ImageDraw.Draw(a).rectangle((pad, pad, pad + m.width, pad + m.height), fill=230)
    sombra.putalpha(a.filter(ImageFilter.GaussianBlur(16)))
    out.alpha_composite(sombra); out.alpha_composite(m, (pad, pad))
    return out.rotate(giro, expand=True, resample=Image.BICUBIC)
ts = foto(C / "tsuki-ado-lila-bateria.jpg", (0, 0, 764, 900), 640, 4, halo=(80, 130, 255))
fondo.alpha_composite(ts, (W - ts.width + 45, 5))
ya = foto(RAIZ / "personajes/yami/irl/stickers/llora.jpg", None, 290, -5, halo=(255, 90, 160))
fondo.alpha_composite(ya, (470, H - ya.height + 30))
def ajusta(texto, fnt, ancho, **kw):
    tam = 200
    while True:
        t = texto_marca(texto, fnt, tam, **kw)
        if t.width - 2 * (max(6, tam // 11) * 3 + tam // 3) + 20 <= ancho or tam < 30: return t
        tam -= 4
D, M = "DelaGothicOne-Regular.ttf", "MochiyPopOne-Regular.ttf"
capas = [ajusta("ADO LLORÓ", D, 640, destello=False),
         ajusta("con la canción", M, 520, destello=False),
         ajusta("DE TU MAMÁ", D, 660, degradado=[(140, 220, 255), (90, 150, 255), (150, 100, 255)], brillo=(70, 120, 255))]
y = -20
for t, k in zip(capas, [0.42, 0.45, 0.4]):
    fondo.alpha_composite(t, (0, max(y, 0)) if y >= 0 else (0, 0)); y += t.height - int(t.height * k) + (0 if y >= 0 else 20)
et = texto_marca("cosplay de Tsuki", M, 34, degradado=[(255,255,255),(215,230,255)], brillo=(60,100,230), destello=False)
fondo.alpha_composite(et, (W - et.width + 5, H - et.height + 12))
fondo.convert("RGB").save(sys.argv[1], quality=92)
