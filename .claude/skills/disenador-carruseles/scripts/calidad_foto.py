"""Calidad de una foto: nitidez del animal y desenfoque del fondo (efecto "bokeh" de foto profesional).

Divide la foto en una cuadrícula y mide la nitidez de cada celda (energía del laplaciano).
- nitidez: lo nítida que está la zona más enfocada (el animal).
- fondo: cuánto más borroso está el resto que esa zona (relación entre celdas nítidas y borrosas).
Puntuación 0-100: alta = animal nítido sobre fondo borroso, ocupando buena parte de la foto. Es orientativa: siempre mirar la foto.
Límite conocido: un animal diminuto sobre cielo liso puntúa alto (el cielo cuenta como fondo borroso);
la revisión visual descarta esas fotos, y también las que tienen marca de agua.

Uso: python3 calidad_foto.py foto1.jpg foto2.jpg ...   (o una carpeta: .../fotos)
"""
import glob
import os
import sys

import numpy as np
from PIL import Image

LADO = 900   # se reduce la foto a este lado mayor para comparar fotos de distinto tamaño
CELDAS = 8


def medir(ruta):
    im = Image.open(ruta).convert("L")
    im.thumbnail((LADO, LADO))
    g = np.asarray(im, dtype=np.float32) / 255.0
    lap = (-4 * g + np.roll(g, 1, 0) + np.roll(g, -1, 0) + np.roll(g, 1, 1) + np.roll(g, -1, 1))[1:-1, 1:-1]
    h, w = lap.shape
    ch, cw = h // CELDAS, w // CELDAS
    e = np.array([[np.mean(lap[i * ch:(i + 1) * ch, j * cw:(j + 1) * cw] ** 2)
                   for j in range(CELDAS)] for i in range(CELDAS)]).ravel()
    nitido = np.percentile(e, 90)
    borroso = np.percentile(e, 30)
    nitidez = float(np.clip((np.log10(nitido + 1e-12) + 3.2) / 1.4, 0, 1))  # 0 = todo borroso, 1 = muy nítido
    fondo = float(np.clip((np.log10(nitido / (borroso + 1e-12)) - 0.4) / 1.6, 0, 1))  # 0 = todo igual de nítido, 1 = fondo muy borroso
    w0, h0 = Image.open(ruta).size
    resol = min(1.0, (w0 * h0) / (2048 * 1536))
    puntos = round(100 * (0.3 * nitidez + 0.55 * fondo + 0.15 * resol))
    return {"calidad": puntos, "nitidez": round(nitidez, 2), "fondo_borroso": round(fondo, 2)}


def etiqueta(m):
    if m["calidad"] >= 70:
        return "PRO"
    if m["calidad"] >= 50:
        return "buena"
    return "floja"


if __name__ == "__main__":
    rutas = []
    for a in sys.argv[1:]:
        rutas += sorted(glob.glob(os.path.join(a, "foto*"))) if os.path.isdir(a) else [a]
    filas = []
    for r in rutas:
        if r.endswith((".json", ".md")) or "hoja_contacto" in r:
            continue
        try:
            filas.append((r, medir(r)))
        except OSError:
            pass
    for r, m in sorted(filas, key=lambda x: -x[1]["calidad"]):
        print(f"{m['calidad']:3d} {etiqueta(m):5s}  nitidez {m['nitidez']:.2f}  fondo borroso {m['fondo_borroso']:.2f}  {r}")
