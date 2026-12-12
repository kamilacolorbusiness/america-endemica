#!/usr/bin/env python3
"""Recorta la especie de una foto (quita el fondo) para portadas tipo collage o infografía.

Uso: python3 recortar.py <foto> <salida.png> [--modelo isnet-general-use]
Requiere: pip install "rembg[cpu]" (descarga el modelo la primera vez, ~180 MB).
Limpia el halo semitransparente, recorta al contorno y guarda PNG con transparencia.
Revisar SIEMPRE el resultado: si la especie queda cortada o con restos del fondo, probar otra foto
(mejor: animal completo, nítido y con fondo poco recargado).
"""
import argparse

from PIL import Image, ImageFilter


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("foto")
    ap.add_argument("salida")
    ap.add_argument("--modelo", default="isnet-general-use")
    ap.add_argument("--max", type=int, default=1400)
    a = ap.parse_args()
    from rembg import new_session, remove

    im = Image.open(a.foto).convert("RGB")
    im.thumbnail((a.max, a.max))
    out = remove(im, session=new_session(a.modelo)).convert("RGBA")
    r, g, b, al = out.split()
    # quita restos casi transparentes (halo blanco) y suaviza el borde
    al = al.point(lambda v: 0 if v < 90 else (255 if v > 200 else v))
    al = al.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    out.putalpha(al)
    caja = al.getbbox()
    if caja:
        out = out.crop(caja)
    out.save(a.salida)
    print(a.salida, out.size)


if __name__ == "__main__":
    main()
