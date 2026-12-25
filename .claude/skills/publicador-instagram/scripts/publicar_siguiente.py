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


def _norm(t):
    import re, unicodedata
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def _clave(caption):
    """Primera línea del caption y primer nombre científico entre paréntesis."""
    import re
    primera = _norm(caption.strip().splitlines()[0] if caption.strip() else "")
    m = re.search(r"\(([A-Z][a-z]+ [a-z]+)\)", caption or "")
    return primera, (m.group(1).lower() if m else None)


def duplicado(post, filas, caption):
    """Regla de la dueña: nunca publicar carruseles duplicados.
    Devuelve el motivo si el post ya está publicado (en la cola o en la cuenta)."""
    for f in filas:
        if f is not post and f["slug"] == post["slug"] and f["estado"] == "publicado":
            return f"el slug {post['slug']} ya se publicó: {f['permalink']}"
    primera, cient = _clave(caption)
    publicados = ig_api.posts(50)
    for m in publicados:
        p1, c1 = _clave(m.get("caption", ""))
        if primera and p1 == primera:
            return f"ya hay un post con la misma primera línea: {m.get('permalink')}"
        if cient and c1 == cient:
            return f"ya hay un post de {cient}: {m.get('permalink')}"
    return None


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
        print("CARRUSEL", *urls, sep="\n  ")
        motivo = duplicado(post, filas, caption)
        if motivo:
            print("NO SE PUBLICA (duplicado):", motivo)
            if not a.simular:
                post["estado"], post["notas"] = "duplicado", motivo[:300]
                guardar(filas)
                open(LOG, "a").write(f"{ahora:%Y-%m-%d %H:%M} DUPLICADO id={post['id']} {motivo}\n")
            sys.exit(2)
        if a.simular:
            print("\n--- caption ---\n" + caption)
            return
        try:
            res = ig_api.publicar_imagen(urls[0], caption) if len(urls) == 1 else ig_api.publicar_carrusel(urls, caption)
        except ig_api.IGError as e:
            # A veces la API da error pero el post sí se publica: comprobarlo antes de marcar error
            # (y nunca reintentar a ciegas, para no duplicar).
            import time
            time.sleep(20)
            primera, _ = _clave(caption)
            hecho = next((m for m in ig_api.posts(5) if _clave(m.get("caption", ""))[0] == primera), None)
            if hecho:
                post["estado"], post["permalink"] = "publicado", hecho.get("permalink", "")
                post["notas"] = (post.get("notas", "") + f"; la API dio error ({str(e)[:80]}) pero se publicó").strip("; ")
                guardar(filas)
                open(LOG, "a").write(f"{ahora:%Y-%m-%d %H:%M} OK id={post['id']} {post['slug']} {post['permalink']} (tras error de la API)\n")
                print("Publicado (pese al error de la API):", post["permalink"])
                return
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
