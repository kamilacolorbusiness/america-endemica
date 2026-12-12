#!/usr/bin/env python3
"""Busca fotos de alta calidad y con licencia reutilizable de una especie.

Uso:
  python3 buscar_imagenes.py "Romerolagus diazi" contenido/mexico/conejo-zacatuche [--n 8]

Fuentes: iNaturalist (observaciones con licencia CC0/CC BY/CC BY-SA, ordenadas por
favoritos y fotos "original") y Wikimedia Commons (imágenes con licencia libre).
Descarga las mejores en <carpeta>/fotos/ y escribe <carpeta>/fotos/creditos.json
con autor, licencia, enlace y resolución de cada una.

Licencias NC (no comercial) se excluyen: la cuenta promocionará libros, así que
es uso comercial.
"""
import argparse
import glob
import html
import io
import time
import json
import os
import re
import sys
import urllib.parse

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calidad_foto  # noqa: E402

PERMITIR_NC = False
UA = {"User-Agent": "america-endemica-content/1.0"}
LIC_OK = {"cc0", "cc-by", "cc-by-sa", "pd"}
LIC_NC = {"cc-by-nc", "cc-by-nc-sa"}  # solo con --permitir-nc (ver SKILL.md)


def inaturalist(nombre, n):
    t = requests.get("https://api.inaturalist.org/v1/taxa", params={"q": nombre, "per_page": 1}, headers=UA, timeout=30).json()
    if not t.get("results"):
        return []
    taxon = t["results"][0]
    out = []
    # 1) Fotos destacadas de la especie (curadas por la comunidad: suelen ser las mejores)
    det = requests.get(f"https://api.inaturalist.org/v1/taxa/{taxon['id']}", headers=UA, timeout=30).json()
    for tp in (det.get("results") or [{}])[0].get("taxon_photos", []):
        p = tp.get("photo", {})
        lic = (p.get("license_code") or "").lower()
        if lic not in LIC_OK and not (PERMITIR_NC and lic in LIC_NC):
            continue
        dims = p.get("original_dimensions") or {}
        autor = re.sub(r"^\(c\)\s*", "", (p.get("attribution") or "").split(",")[0]).strip()
        out.append({
            "fuente": "iNaturalist", "url": (p.get("original_url") or p.get("url", "")).replace("square", "original"),
            "ancho": dims.get("width"), "alto": dims.get("height"), "autor": autor,
            "licencia": lic.upper().replace("CC-", "CC "), "enlace": f"https://www.inaturalist.org/photos/{p.get('id')}",
            "favoritos": 30, "destacada": True,
        })
    # 2) Observaciones de grado investigación más votadas
    obs = requests.get(
        "https://api.inaturalist.org/v1/observations",
        params={"taxon_id": taxon["id"], "photo_license": "cc0,cc-by,cc-by-sa" + (",cc-by-nc,cc-by-nc-sa" if PERMITIR_NC else ""), "quality_grade": "research",
                "order_by": "votes", "per_page": 60, "photos": "true"},
        headers=UA, timeout=30).json()
    for o in obs.get("results", []):
        for p in o.get("photos", [])[:2]:
            lic = (p.get("license_code") or "").lower()
            if lic not in LIC_OK and not (PERMITIR_NC and lic in LIC_NC):
                continue
            dims = p.get("original_dimensions") or {}
            out.append({
                "fuente": "iNaturalist",
                "url": p["url"].replace("square", "original"),
                "ancho": dims.get("width"), "alto": dims.get("height"),
                "autor": (o.get("user") or {}).get("name") or (o.get("user") or {}).get("login"),
                "licencia": lic.upper().replace("CC-", "CC "),
                "enlace": f"https://www.inaturalist.org/observations/{o['id']}",
                "favoritos": o.get("faves_count", 0),
                "lugar": o.get("place_guess"),
            })
    return out


def commons(nombre, n):
    r = requests.get("https://commons.wikimedia.org/w/api.php", headers=UA, timeout=30, params={
        "action": "query", "format": "json", "generator": "search", "gsrsearch": f"{nombre} filetype:bitmap",
        "gsrnamespace": 6, "gsrlimit": 30, "prop": "imageinfo", "iiprop": "url|size|extmetadata",
        "iiurlwidth": 3000}).json()
    out = []
    for pg in (r.get("query", {}).get("pages") or {}).values():
        ii = pg["imageinfo"][0]
        md = ii.get("extmetadata", {})
        lic = (md.get("LicenseShortName", {}).get("value") or "").lower()
        if ii.get("thumbwidth"):
            ii["width"], ii["height"] = ii["thumbwidth"], ii["thumbheight"]
        if "nc" in lic or not any(k in lic for k in ("cc0", "cc by", "public domain", "pd")):
            continue
        autor = html.unescape(re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", ""))).strip()
        out.append({
            # Miniatura grande (≤3000 px): Wikimedia limita mucho la descarga de originales (error 429).
            "fuente": "Wikimedia Commons", "url": ii.get("thumburl") or ii["url"], "ancho": ii.get("width"), "alto": ii.get("height"),
            "autor": autor or "desconocido", "licencia": md.get("LicenseShortName", {}).get("value"),
            "enlace": ii.get("descriptionurl"), "favoritos": 0, "titulo": pg.get("title"),
        })
    return out


def puntuar(c):
    w, h = c.get("ancho") or 0, c.get("alto") or 0
    mp = w * h / 1e6
    vertical = 1.2 if h >= w * 0.9 else 1.0  # el formato 4:5 recorta mejor fotos casi cuadradas o verticales
    return (min(mp, 12) + c.get("favoritos", 0) * 0.3) * vertical


def hoja_contacto(elegidas, salida, w=360):
    """Miniaturas numeradas para revisar visualmente las fotos antes de elegir."""
    from PIL import Image, ImageDraw
    ims, elegidas_ok = [], []
    for c in elegidas:
        try:
            im = Image.open(c["archivo"]).convert("RGB")
            im.thumbnail((w, w))
            ims.append(im)
            elegidas_ok.append(c)
        except OSError:
            pass
    if not ims:
        return
    cols = 4
    filas = (len(ims) + cols - 1) // cols
    hoja = Image.new("RGB", (cols * w, filas * w), "white")
    d = ImageDraw.Draw(hoja)
    for i, im in enumerate(ims):
        x, y = (i % cols) * w, (i // cols) * w
        hoja.paste(im, (x, y))
        d.rectangle([x, y, x + 44, y + 30], fill="black")
        d.text((x + 8, y + 8), os.path.basename(elegidas_ok[i]["archivo"])[4:6], fill="white")
        if "calidad" in elegidas_ok[i]:
            d.rectangle([x, y + 30, x + 70, y + 54], fill="black")
            d.text((x + 6, y + 36), f"Q {elegidas_ok[i]['calidad']}", fill="yellow")
    hoja.save(salida, quality=85)
    print("hoja de contacto:", salida)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("nombre")
    ap.add_argument("carpeta")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--min-ancho", type=int, default=1080)
    ap.add_argument("--permitir-nc", action="store_true", help="incluye fotos CC BY-NC (uso no comercial)")
    a = ap.parse_args()
    global PERMITIR_NC
    PERMITIR_NC = a.permitir_nc

    cands = []
    for fuente in (inaturalist, commons):
        try:
            cands += fuente(a.nombre, a.n)
        except (requests.RequestException, ValueError, KeyError) as e:
            print(f"  aviso: {fuente.__name__} no respondió ({e.__class__.__name__}); se sigue con las demás fuentes")
    cands = [c for c in cands if (c.get("ancho") or 0) >= a.min_ancho]
    for c in cands:  # ¿cubre una slide 1080x1350 sin ampliarse? (si no, se pixela)
        c["apta_fondo"] = max(1080 / (c.get("ancho") or 1), 1350 / (c.get("alto") or 1)) <= 1.05
    cands.sort(key=lambda c: (c["apta_fondo"], puntuar(c)), reverse=True)
    dest = os.path.join(a.carpeta, "fotos")
    os.makedirs(dest, exist_ok=True)
    for viejo in glob.glob(os.path.join(dest, "foto*")):  # no mezclar con búsquedas anteriores
        os.remove(viejo)
    from PIL import Image
    elegidas = []
    i = 0
    bloqueadas = set()  # fuentes que responden 429: no insistir
    for c in cands:
        if len(elegidas) >= a.n * 2:  # se bajan el doble y se quedan las de mejor calidad
            break
        if c["fuente"] in bloqueadas:
            continue
        ext = os.path.splitext(urllib.parse.urlparse(c["url"]).path)[1].lower() or ".jpg"
        data = None
        r = None
        for espera in (0, 5):
            time.sleep(espera)
            try:
                r = requests.get(c["url"], headers=UA, timeout=60)
            except requests.RequestException:
                continue
            if r.status_code == 200:
                data = r.content
                break
            if r.status_code != 429:
                break
        else:
            if r is not None and r.status_code == 429:
                bloqueadas.add(c["fuente"])
                print(f"  {c['fuente']} limita las descargas (429): se omite en esta búsqueda")
        try:
            Image.open(io.BytesIO(data or b"")).verify()  # descarta páginas de error guardadas como .jpg
        except Exception:
            print("  no se pudo descargar (o no es imagen):", c["url"][:100])
            continue
        i += 1
        f = os.path.join(dest, f"foto{i:02d}{ext}")
        open(f, "wb").write(data)
        c["archivo"] = f
        c["credito"] = f"Foto: {c['autor']} / {c['fuente']} ({c['licencia']})"
        c["no_comercial"] = "NC" in (c["licencia"] or "").upper()
        try:
            c.update(calidad_foto.medir(f))
        except Exception:
            c.update(calidad=0, nitidez=0, fondo_borroso=0)
        elegidas.append(c)
    # Prioridad: fotos profesionales (animal nítido, fondo borroso) que cubren la slide sin ampliarse
    elegidas.sort(key=lambda c: (c["apta_fondo"], c["calidad"]), reverse=True)
    for c in elegidas[a.n:]:
        os.remove(c["archivo"])
    elegidas = elegidas[:a.n]
    for k, c in enumerate(elegidas, start=1):  # renumerar: foto01 = la mejor
        nuevo = os.path.join(dest, f"tmp{k:02d}{os.path.splitext(c['archivo'])[1]}")
        os.rename(c["archivo"], nuevo)
        c["archivo"] = nuevo
    for c in elegidas:
        final = os.path.join(dest, "foto" + os.path.basename(c["archivo"])[3:])
        os.rename(c["archivo"], final)
        c["archivo"] = final
        print(f"{final}  {c['ancho']}x{c['alto']}  calidad {c['calidad']} ({calidad_foto.etiqueta(c)})  {c['credito']}{'  [NC]' if c['no_comercial'] else ''}{'' if c['apta_fondo'] else '  [PEQUEÑA: solo para recorte o mosaico]'}")
    hoja_contacto(elegidas, os.path.join(dest, "hoja_contacto.jpg"))
    json.dump(elegidas, open(os.path.join(dest, "creditos.json"), "w"), ensure_ascii=False, indent=2)
    if not elegidas:
        print("Sin fotos con licencia reutilizable y resolución suficiente. Ver SKILL.md, sección Fotos.")


if __name__ == "__main__":
    main()
