"""Acorta las pausas largas de una voz (sin acelerarla): cada silencio > max_pausa se deja en max_pausa.
Uso: python pausas.py entrada.mp3 salida.wav [max_pausa=0.38]"""
import subprocess
import sys

import numpy as np

SR = 48000


def acortar(entrada, salida, max_pausa=0.38, umbral_db=-40, minimo=0.30):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", entrada, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(pcm, np.float32)
    ven = int(SR * 0.01)
    n = len(a) // ven
    rms = np.sqrt((a[:n * ven].reshape(n, ven) ** 2).mean(1) + 1e-12)
    silencio = 20 * np.log10(rms) < umbral_db
    trozos, i, quitado = [], 0, 0.0
    k = 0
    while k < n:
        if silencio[k]:
            j = k
            while j < n and silencio[j]:
                j += 1
            dur = (j - k) * 0.01
            if dur > minimo and dur > max_pausa and k > 0 and j < n:
                mitad = int((k + j) / 2 * ven)
                cortar = int((dur - max_pausa) * SR)
                ini = mitad - cortar // 2
                trozos.append(a[i:ini]); i = ini + cortar; quitado += cortar / SR
            k = j
        else:
            k += 1
    trozos.append(a[i:])
    out = np.concatenate(trozos)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", salida],
                   input=out.astype(np.float32).tobytes(), check=True)
    return len(a) / SR, len(out) / SR, quitado


if __name__ == "__main__":
    print("%.1f s → %.1f s (quitado %.1f s)" % acortar(sys.argv[1], sys.argv[2], *(map(float, sys.argv[3:4]))))
