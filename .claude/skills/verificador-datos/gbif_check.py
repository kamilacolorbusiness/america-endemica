#!/usr/bin/env python3
"""Comprobación taxonómica automática con GBIF.

Uso: python3 gbif_check.py datos/especies.xlsx [salida.csv]

Para cada especie del Excel extrae el nombre científico (entre paréntesis),
lo busca en GBIF Backbone y anota: nombre aceptado, estado taxonómico,
grupo (reino/clase/familia) y los países con más registros de ocurrencia
(una pista de posible NO endemismo que luego hay que comprobar a mano).
"""
import csv
import json
import re
import sys
import time
import urllib.parse
import urllib.request

import openpyxl

GBIF = "https://api.gbif.org/v1"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "especies-endemicas-check/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def nombre_cientifico(especie):
    m = re.search(r"\(([^)]+)\)", especie or "")
    return m.group(1).strip() if m else (especie or "").strip()


def paises_ocurrencia(key):
    url = f"{GBIF}/occurrence/search?taxonKey={key}&limit=0&facet=country&facetLimit=8"
    data = get(url)
    facets = data.get("facets") or []
    if not facets:
        return ""
    return ", ".join(f"{c['name']}:{c['count']}" for c in facets[0].get("counts", []))


def main():
    xlsx = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "datos/gbif_check.csv"
    wb = openpyxl.load_workbook(xlsx, read_only=True)
    filas = []
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            continue
        cab = [str(c).strip() if c else "" for c in rows[0]]
        i_esp = cab.index("Especie")
        for row in rows[1:]:
            esp = row[i_esp]
            if not esp:
                continue
            sci = nombre_cientifico(str(esp))
            res = {"pais_hoja": ws.title, "especie": esp, "nombre_excel": sci}
            try:
                m = get(f"{GBIF}/species/match?verbose=false&name={urllib.parse.quote(sci)}")
                res.update(
                    match=m.get("matchType"),
                    confianza=m.get("confidence"),
                    estado=m.get("status"),
                    nombre_gbif=m.get("canonicalName"),
                    nombre_aceptado=m.get("species") if m.get("status") != "ACCEPTED" else m.get("canonicalName"),
                    reino=m.get("kingdom"), clase=m.get("class"), familia=m.get("family"),
                    gbif_key=m.get("usageKey"),
                )
                key = m.get("acceptedUsageKey") or m.get("usageKey")
                res["paises_registros"] = paises_ocurrencia(key) if key else ""
            except Exception as e:  # noqa: BLE001
                res["error"] = str(e)
            filas.append(res)
            print(f"[{ws.title}] {sci}: {res.get('match')} {res.get('estado')} -> {res.get('paises_registros', '')}")
            time.sleep(0.2)
    campos = sorted({k for f in filas for k in f}, key=lambda k: list(filas[0]).index(k) if k in filas[0] else 99)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)
    print(f"\n{len(filas)} especies -> {out}")


if __name__ == "__main__":
    main()
