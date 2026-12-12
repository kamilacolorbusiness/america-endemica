#!/usr/bin/env python3
"""Mosaico de todas las slides de un post: python3 herramientas/vista_previa.py contenido/<post>"""
import glob, os, sys
from PIL import Image
d = sys.argv[1]
fs = sorted(glob.glob(os.path.join(d, "slides", "*.jpg")))
W, H, cols = 432, 540, 4 if len(fs) > 6 else 3
filas = (len(fs) + cols - 1) // cols
s = Image.new("RGB", (cols * (W + 10) - 10, filas * (H + 10) - 10), "white")
for k, f in enumerate(fs):
    s.paste(Image.open(f).resize((W, H)), ((k % cols) * (W + 10), (k // cols) * (H + 10)))
s.save(os.path.join(d, "vista_previa.jpg"), quality=88)
print(os.path.join(d, "vista_previa.jpg"))
