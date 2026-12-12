#!/usr/bin/env python3
"""Convierte las slides renderizadas a 2x (PNG) en JPEG 1080x1350 de alta calidad para Instagram.

- Reducción con Lanczos (texto y bordes nítidos).
- JPEG calidad 95, sin submuestreo de color (4:4:4): las letras de color no se emborronan.
- Perfil sRGB (el que usa Instagram).
Uso: python3 herramientas/calidad.py <carpeta_slides>
"""
import glob
import os
import sys

from PIL import Image, ImageCms

carpeta = sys.argv[1]
srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
for png in sorted(glob.glob(os.path.join(carpeta, "*.png"))):
    im = Image.open(png).convert("RGB")
    if im.size != (1080, 1350):
        im = im.resize((1080, 1350), Image.LANCZOS)
    jpg = png[:-4] + ".jpg"
    im.save(jpg, "JPEG", quality=95, subsampling=0, optimize=True, icc_profile=srgb)
    os.remove(png)
    print(jpg)
