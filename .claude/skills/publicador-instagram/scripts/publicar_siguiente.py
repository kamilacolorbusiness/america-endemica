#!/usr/bin/env python3
"""Publica en Instagram el siguiente post aprobado de publicacion/cola.csv.

Uso:
  python3 publicar_siguiente.py            # publica el siguiente post 'aprobado' cuya hora ya llegó
  python3 publicar_siguiente.py --simular  # muestra qué publicaría, sin publicar
  python3 publicar_siguiente.py --id 3     # publica ese post concreto (si está aprobado)

Columnas de cola.csv:
  id, fecha_hora (AAAA-MM-DD HH:MM, hora de publicacion/config.json), pais (carpeta: mexico, regional…), slug, formato (carrusel),
  estado (borrador|aprobado|publicado|error), permalink, notas

Las imágenes deben estar en una URL pública: IMG_BASE_URL + ruta del archivo dentro del proyecto
(p. ej. https://raw.githubusercontent.com/<usuario>/<repo>/main). Ver docs/guia-conexion-instagram.md.
"""
import argparse
import csv
import datetime as dt
import json
import os
import sys
import urllib.parse
import zoneinfo

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import ig_api  # noqa: E402

COLA = os.path.join(RAIZ, "publicacion", "cola.csv")
CONFIG = os.path.join(RAIZ, "publicacion", "config.json")
LOG = os.path.join(RAIZ, "publicacion", "registro.log")


def cargar():
    with open(COLA, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def guardar(filas):
    with open(COLA, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)


def url_publica(base, ruta_rel):
    return base.rstrip("/") + "/" + urllib.parse.quote(ruta_rel.replace(os.sep, "/"))


def caption_de(carpeta):
    txt = open(os.path.join(carpeta, "caption.md"), encoding="utf-8").read()
    # Se publica tal cual; las líneas que empiezan por "<!--" son notas internas y se quitan.
    return "\n".join(l for l in txt.splitlines() if not l.strip().startswith("<!--")).strip()


def etiquetas_de(carpeta):
    """Lee etiquetas.json del post (opcional):
    {"etiquetas": [{"slide": 1, "usuario": "conanp_mx", "x": 0.5, "y": 0.85}], "colaboradores": []}
    slide empieza en 1. x, y: posición de la etiqueta en la foto (0–1)."""
    ruta = os.path.join(carpeta, "etiquetas.json")
    if not os.path.exists(ruta):
        return {}, []
    d = json.load(open(ruta, encoding="utf-8"))
    tags = {}
    for e in d.get("etiquetas", []):
        tags.setdefault(int(e["slide"]) - 1, []).append(
            {"username": e["usuario"].lstrip("@"), "x": float(e.get("x", 0.5)), "y": float(e.get("y", 0.85))})
    return tags, [c.lstrip("@") for c in d.get("colaboradores", [])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--simular", action="store_true")
    ap.add_argument("--id")
    a = ap.parse_args()

    cfg = json.load(open(CONFIG))
    tz = zoneinfo.ZoneInfo(cfg.get("zona_horaria", "America/Denver"))
    ahora = dt.datetime.now(tz)
    base = os.environ.get("IMG_BASE_URL") or cfg.get("img_base_url")
    if not base:
        sys.exit("Falta IMG_BASE_URL (dónde están publicadas las imágenes).")

    filas = cargar()
    if a.id:
        cands = [f for f in filas if f["id"] == a.id and f["estado"] == "aprobado"]
    else:
        cands = [f for f in filas if f["estado"] == "aprobado"
                 and dt.datetime.strptime(f["fecha_hora"], "%Y-%m-%d %H:%M").replace(tzinfo=tz) <= ahora]
        cands.sort(key=lambda f: f["fecha_hora"])
    if not cands:
        print("Nada que publicar ahora.")
        pendientes = [f for f in filas if f["estado"] == "aprobado"]
        if len(pendientes) < 4:
            print(f"AVISO: solo quedan {len(pendientes)} posts aprobados en la cola.")
        return
    post = cands[0]
    rel = os.path.join("contenido", post["pais"], post["slug"])
    carpeta = os.path.join(RAIZ, rel)
    caption = caption_de(carpeta)

    if True:  # solo carruseles
        slides = sorted(x for x in os.listdir(os.path.join(carpeta, "slides")) if x.endswith(".jpg"))
        urls = [url_publica(base, os.path.join(rel, "slides", s)) for s in slides]
        tags, colabs = etiquetas_de(carpeta)
        print("CARRUSEL", *urls, sep="\n  ")
        for i, t in sorted(tags.items()):
            print(f"  etiquetas slide {i + 1}: " + ", ".join("@" + x["username"] for x in t))
        if colabs:
            print("  colaboradores invitados: " + ", ".join("@" + c for c in colabs))
        if a.simular:
            print("\n--- caption ---\n" + caption)
            return
        try:
            try:
                res = ig_api.publicar_carrusel(urls, caption, tags, colabs)
            except ig_api.IGError as e:
                if not (tags or colabs):
                    raise
                # Una etiqueta inválida no debe frenar la publicación: se reintenta sin etiquetas.
                open(LOG, "a").write(f"{ahora:%Y-%m-%d %H:%M} AVISO id={post['id']} etiquetas rechazadas: {e}\n")
                res = ig_api.publicar_carrusel(urls, caption)
        except ig_api.IGError as e:
            post["estado"], post["notas"] = "error", str(e)[:300]
            guardar(filas)
            open(LOG, "a").write(f"{ahora:%Y-%m-%d %H:%M} ERROR id={post['id']} {e}\n")
            raise
    post["estado"], post["permalink"] = "publicado", res.get("permalink", "")
    guardar(filas)
    open(LOG, "a").write(f"{ahora:%Y-%m-%d %H:%M} OK id={post['id']} {post['slug']} {post['permalink']}\n")
    print("Publicado:", post["permalink"])


if __name__ == "__main__":
    main()
