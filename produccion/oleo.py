"""Óleo por pinceladas (tipo Hertzmann): capas de trazos de grueso a fino, orientados con las formas,
más relieve de pintura y trama de lienzo. Uso: python oleo.py entrada.jpg salida.jpg [...]  (≈5 s por fondo)."""
import sys, numpy as np, cv2
def pintar(src, radios=(22, 12, 6, 3), semilla=1):
    rng = np.random.default_rng(semilla)
    h, w = src.shape[:2]
    lienzo = cv2.GaussianBlur(src, (0, 0), 25).astype(np.float32)
    altura = np.zeros((h, w), np.float32)              # "grosor" de pintura para el relieve
    g = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY).astype(np.float32)
    gs = cv2.GaussianBlur(g, (0, 0), 3)
    gx, gy = cv2.Sobel(gs, cv2.CV_32F, 1, 0), cv2.Sobel(gs, cv2.CV_32F, 0, 1)
    # orientación suave del trazo (perpendicular al gradiente), vía tensor de estructura
    jxx, jyy, jxy = [cv2.GaussianBlur(a, (0, 0), 8) for a in (gx * gx, gy * gy, gx * gy)]
    ang = 0.5 * np.arctan2(2 * jxy, jxx - jyy) + np.pi / 2
    for r in radios:
        ref = cv2.GaussianBlur(src, (0, 0), r * 0.5).astype(np.float32)
        dif = np.linalg.norm(ref - lienzo, axis=2)
        paso = max(2, int(r * 0.9))
        ys, xs = np.mgrid[0:h:paso, 0:w:paso]
        ys = (ys + rng.integers(0, paso, ys.shape)).clip(0, h - 1).ravel()
        xs = (xs + rng.integers(0, paso, xs.shape)).clip(0, w - 1).ravel()
        umbral = 0 if r == radios[0] else 18
        sel = dif[ys, xs] > umbral
        ys, xs = ys[sel], xs[sel]
        orden = rng.permutation(len(ys))
        capa = lienzo.copy(); alt = altura
        for i in orden:
            y, x = ys[i], xs[i]
            c = ref[y, x] * rng.uniform(0.94, 1.06)
            a = np.degrees(ang[y, x]) + rng.normal(0, 8)
            largo = r * rng.uniform(1.6, 2.6)
            cv2.ellipse(capa, (int(x), int(y)), (int(largo), max(1, int(r * 0.45))), a, 0, 360,
                        tuple(float(v) for v in c), -1, cv2.LINE_AA)
            cv2.ellipse(alt, (int(x), int(y)), (int(largo), max(1, int(r * 0.45))), a, 0, 360,
                        float(rng.uniform(0.3, 1.0)), -1, cv2.LINE_AA)
        lienzo, altura = capa, alt
    # relieve: luz rasante sobre la "altura" de la pintura + trama de lienzo
    alt = cv2.GaussianBlur(altura, (0, 0), 1.0)
    rel = cv2.Sobel(alt, cv2.CV_32F, 1, 0) * 0.7 + cv2.Sobel(alt, cv2.CV_32F, 0, 1) * 0.7
    xx = np.arange(w)[None, :]; yy = np.arange(h)[:, None]
    tela = (np.sin(xx * 1.3) * np.sin(yy * 1.3)) * 3
    out = lienzo + (rel * 9 + tela)[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    for a, b in zip(sys.argv[1::2], sys.argv[2::2]):
        cv2.imwrite(b, pintar(cv2.imread(a)), [cv2.IMWRITE_JPEG_QUALITY, 92])
