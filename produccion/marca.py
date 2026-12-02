"""Estilo tipográfico de marca (Yami / Tsuki): texto con degradado, doble contorno, brillo de neón y destello ✦.

texto_marca(texto, fuente, tam, degradado=[(r,g,b),...], contorno=(r,g,b), brillo=(r,g,b), destello=True) → RGBA
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
FUENTES = RAIZ / "assets" / "fuentes"
YAMI = [(255, 150, 90), (255, 95, 140), (186, 104, 255)]      # cobre → rosa → morado (cabello/acentos de Yami)
TSUKI = [(150, 220, 255), (150, 140, 255), (200, 120, 255)]    # azul hielo → lavanda (Tsuki)


def fuente(nombre, tam):
    return ImageFont.truetype(str(FUENTES / nombre), tam)


def _destello(d, cx, cy, r, color):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.28
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=color)


def texto_marca(texto, nombre_fuente, tam, degradado=YAMI, contorno=(40, 10, 60), brillo=(186, 104, 255),
                destello=True, grosor=None):
    f = fuente(nombre_fuente, tam)
    g = grosor or max(6, tam // 11)
    x0, y0, x1, y1 = f.getbbox(texto)
    pad = g * 3 + tam // 3
    w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    org = (pad - x0, pad - y0)
    # máscara del texto
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).text(org, texto, font=f, fill=255)
    m_c = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m_c).text(org, texto, font=f, fill=255, stroke_width=g, stroke_fill=255)
    m_n = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m_n).text(org, texto, font=f, fill=255, stroke_width=g + max(3, g // 2), stroke_fill=255)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if brillo:   # halo de neón
        halo = Image.new("RGBA", (w, h), brillo + (0,))
        halo.putalpha(m_n.filter(ImageFilter.GaussianBlur(tam // 7)).point(lambda v: int(v * 0.9)))
        out.alpha_composite(halo)
    negro = Image.new("RGBA", (w, h), (0, 0, 0, 255)); negro.putalpha(m_n); out.alpha_composite(negro)
    cont = Image.new("RGBA", (w, h), contorno + (255,)); cont.putalpha(m_c); out.alpha_composite(cont)
    # relleno con degradado vertical
    ys = np.linspace(0, 1, h)[:, None]
    cols = np.array(degradado, float)
    seg = np.clip(ys * (len(cols) - 1), 0, len(cols) - 1 - 1e-6)
    i = seg.astype(int); t = seg - i
    rgb = cols[i[:, 0]] * (1 - t) + cols[i[:, 0] + 1] * t
    relleno = np.repeat(rgb[:, None, :], w, axis=1).astype(np.uint8)
    rel = Image.fromarray(relleno, "RGB").convert("RGBA"); rel.putalpha(m)
    out.alpha_composite(rel)
    # brillo superior (reflejo)
    ref = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    a = np.zeros((h, w), np.uint8); a[: int(pad + (y1 - y0) * 0.42), :] = 70
    ref.putalpha(Image.fromarray(np.minimum(a, np.asarray(m)), "L")); out.alpha_composite(ref)
    if destello:
        d = ImageDraw.Draw(out)
        _destello(d, w - pad * 0.55, pad * 0.75, tam * 0.16, (255, 255, 255, 255))
        _destello(d, pad * 0.45, h - pad * 0.7, tam * 0.09, (255, 230, 255, 230))
    return out
