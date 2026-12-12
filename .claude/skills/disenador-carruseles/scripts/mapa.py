#!/usr/bin/env python3
"""Mapa SVG con los países rellenos con los colores de su bandera + dónde vive cada especie.

Una especie (pin amarillo en el punto central de sus registros GBIF):
  python3 mapa.py MX salida.svg --especie "Romerolagus diazi"
Varias especies (un pin por especie, con su número para la leyenda):
  python3 mapa.py MX,DO,HT salida.svg --especie "Romerolagus diazi" --especie "Solenodon paradoxus" ...
Opciones:
  --solo-pais     descarta registros fuera de los países indicados (recomendado)
  --contexto ISO  países que se dibujan pero sin bandera (para dar contexto), p. ej. US,GT
  --encuadre "lon_min,lat_min,lon_max,lat_max"  fuerza el área visible

Datos: herramientas/paises_50m.geojson (Natural Earth, dominio público) y GBIF.org.
"""
import argparse
import json
import math
import os
import statistics

import requests

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
GEO = os.path.join(RAIZ, "herramientas", "paises_50m.geojson")

# Colores de la marca (logo)
CREMA, CREMA2, VERDE, AMARILLO, MARRON = "#FDF6ED", "#F1E4CC", "#2B691B", "#FEB316", "#37230E"

# Banderas simplificadas: v = franjas verticales, h = horizontales (con pesos opcionales),
# cruz = cuadrantes + cruz, rombo = Brasil; extras: triangulo, canton, escudo (círculo central).
B, W, R = "#002D62", "#FFFFFF", "#CE1126"
BANDERAS = {
    "MX": {"tipo": "v", "colores": ["#006847", W, "#CE1126"]},
    "DO": {"tipo": "cruz", "cuadrantes": [B, R, R, B], "cruz": W},
    "HT": {"tipo": "h", "colores": ["#00209F", "#D21034"]},
    "CU": {"tipo": "h", "colores": ["#002A8F", W, "#002A8F", W, "#002A8F"], "triangulo": "#CF142B"},
    "PR": {"tipo": "h", "colores": ["#ED0000", W, "#ED0000", W, "#ED0000"], "triangulo": "#0050F0"},
    "JM": {"tipo": "aspa", "colores": ["#009B3A", "#000000"], "aspa": "#FED100"},
    "BS": {"tipo": "h", "colores": ["#00778B", "#FFC72C", "#00778B"], "triangulo": "#000000"},
    "CO": {"tipo": "h", "colores": ["#FCD116", "#003893", "#CE1126"], "pesos": [2, 1, 1]},
    "EC": {"tipo": "h", "colores": ["#FFDD00", "#034EA2", "#ED1C24"], "pesos": [2, 1, 1]},
    "VE": {"tipo": "h", "colores": ["#FFCC00", "#00247D", "#CF142B"]},
    "PE": {"tipo": "v", "colores": ["#D91023", W, "#D91023"]},
    "BO": {"tipo": "h", "colores": ["#D52B1E", "#F9E300", "#007934"]},
    "CL": {"tipo": "h", "colores": [W, "#D52B1E"], "canton": "#0039A6"},
    "AR": {"tipo": "h", "colores": ["#74ACDF", W, "#74ACDF"]},
    "UY": {"tipo": "h", "colores": [W, "#0038A8"] * 4 + [W], "canton": W},
    "PY": {"tipo": "h", "colores": ["#D52B1E", W, "#0038A8"]},
    "BR": {"tipo": "rombo", "colores": ["#009C3B", "#FFDF00", "#002776"]},
    "GY": {"tipo": "h", "colores": ["#009E49"], "triangulo": "#FCD116"},
    "SR": {"tipo": "h", "colores": ["#377E3F", W, "#B40A2D", W, "#377E3F"], "pesos": [2, 1, 4, 1, 2]},
    "GF": {"tipo": "v", "colores": ["#002395", W, "#ED2939"]},
    "GT": {"tipo": "v", "colores": ["#4997D0", W, "#4997D0"]},
    "BZ": {"tipo": "h", "colores": ["#CE1126", "#003F87", "#CE1126"], "pesos": [1, 8, 1]},
    "HN": {"tipo": "h", "colores": ["#0073CF", W, "#0073CF"]},
    "SV": {"tipo": "h", "colores": ["#0F47AF", W, "#0F47AF"]},
    "NI": {"tipo": "h", "colores": ["#0067C6", W, "#0067C6"]},
    "CR": {"tipo": "h", "colores": ["#002B7F", W, "#CE1126", W, "#002B7F"], "pesos": [1, 1, 2, 1, 1]},
    "PA": {"tipo": "cruz", "cuadrantes": [W, "#DA121A", "#072357", W], "cruz": None},
    "US": {"tipo": "h", "colores": ["#B22234", W] * 6 + ["#B22234"], "canton": "#3C3B6E"},
    "CA": {"tipo": "v", "colores": ["#D80621", W, "#D80621"], "pesos": [1, 2, 1]},
    "TT": {"tipo": "h", "colores": ["#DA1A35"]},
    "BB": {"tipo": "v", "colores": ["#00267F", "#FFC726", "#00267F"]},
}


def ocurrencias(nombre, isos=None, maxn=600):
    m = requests.get("https://api.gbif.org/v1/species/match", params={"name": nombre}, timeout=30).json()
    key = m.get("acceptedUsageKey") or m.get("usageKey")
    if not key:
        print(f"  aviso: {nombre} no encontrado en GBIF")
        return []
    pts = []
    for off in range(0, maxn, 300):
        r = requests.get("https://api.gbif.org/v1/occurrence/search", timeout=60, params={
            "taxonKey": key, "hasCoordinate": "true", "hasGeospatialIssue": "false",
            "occurrenceStatus": "PRESENT", "limit": 300, "offset": off}).json()
        pts += [(o["decimalLongitude"], o["decimalLatitude"], (o.get("countryCode") or "").upper())
                for o in r.get("results", [])]
        if r.get("endOfRecords"):
            break
    if isos:
        pts = [p for p in pts if p[2] in isos]
    return pts


def anillos(geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    for p in polys:
        yield p[0]


def iso_de(f):
    p = f["properties"]
    return p.get("ISO_A2_EH") if p.get("ISO_A2_EH") not in (None, "-99") else p.get("ISO_A2")


def bandera_svg(iso, x0, y0, x1, y1):
    """Dibuja la bandera simplificada ocupando el rectángulo del país."""
    b = BANDERAS.get(iso, {"tipo": "h", "colores": [VERDE]})
    w, h = x1 - x0, y1 - y0
    out = []
    rect = lambda x, y, ww, hh, c: out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{ww + .5:.1f}" height="{hh + .5:.1f}" fill="{c}"/>')  # noqa: E731
    if b["tipo"] in ("v", "h"):
        cols = b["colores"]
        pesos = b.get("pesos", [1] * len(cols))
        tot, acc = sum(pesos), 0
        for c, p in zip(cols, pesos):
            if b["tipo"] == "v":
                rect(x0 + w * acc / tot, y0, w * p / tot, h, c)
            else:
                rect(x0, y0 + h * acc / tot, w, h * p / tot, c)
            acc += p
    elif b["tipo"] == "cruz":
        cx, cy = x0 + w / 2, y0 + h / 2
        for (x, y), c in zip([(x0, y0), (cx, y0), (x0, cy), (cx, cy)], b["cuadrantes"]):
            rect(x, y, w / 2, h / 2, c)
        if b.get("cruz"):
            g = min(w, h) * 0.16
            rect(cx - g / 2, y0, g, h, b["cruz"])
            rect(x0, cy - g / 2, w, g, b["cruz"])
    elif b["tipo"] == "aspa":
        c1, c2 = b["colores"]
        cx, cy = x0 + w / 2, y0 + h / 2
        out.append(f'<polygon points="{x0},{y0} {x1},{y0} {cx},{cy}" fill="{c1}"/><polygon points="{x0},{y1} {x1},{y1} {cx},{cy}" fill="{c1}"/>')
        out.append(f'<polygon points="{x0},{y0} {x0},{y1} {cx},{cy}" fill="{c2}"/><polygon points="{x1},{y0} {x1},{y1} {cx},{cy}" fill="{c2}"/>')
        g = min(w, h) * 0.12
        out.append(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="{b["aspa"]}" stroke-width="{g:.1f}"/><line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y0}" stroke="{b["aspa"]}" stroke-width="{g:.1f}"/>')
    elif b["tipo"] == "rombo":
        verde, amarillo, azul = b["colores"]
        rect(x0, y0, w, h, verde)
        cx, cy = x0 + w / 2, y0 + h / 2
        out.append(f'<polygon points="{cx},{y0 + h * .08} {x1 - w * .06},{cy} {cx},{y1 - h * .08} {x0 + w * .06},{cy}" fill="{amarillo}"/>')
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{min(w, h) * .2:.1f}" fill="{azul}"/>')
    if b.get("triangulo"):
        out.append(f'<polygon points="{x0},{y0} {x0 + w * .42},{y0 + h / 2} {x0},{y1}" fill="{b["triangulo"]}"/>')
    if b.get("canton"):
        rect(x0, y0, w * .4, h * .5 if iso != "US" else h * 7 / 13, b["canton"])
    return "".join(out)


def pin(px, py, idx, alto=96, numero=None):
    """Icono de ubicación amarillo (dos tonos, como marca/icono-ubicacion.png). La punta toca (px, py)."""
    r = alto * 0.33
    cy = py - alto * 0.64
    d = (f"M{px:.1f},{py:.1f} L{px - r * 0.82:.1f},{cy + r * 0.57:.1f} "
         f"A{r:.1f},{r:.1f} 0 1 1 {px + r * 0.82:.1f},{cy + r * 0.57:.1f} Z")
    out = [f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{r * .55:.1f}" ry="{r * .18:.1f}" fill="#000" opacity=".18"/>',
           f'<clipPath id="pd{idx}"><rect x="{px:.1f}" y="{cy - r - 2:.1f}" width="{r + 4:.1f}" height="{alto + 4:.1f}"/></clipPath>',
           f'<path d="{d}" fill="#FEB316"/>',
           f'<path d="{d}" fill="#F29F0D" clip-path="url(#pd{idx})"/>',
           f'<circle cx="{px:.1f}" cy="{cy:.1f}" r="{r * .42:.1f}" fill="#FFFFFF"/>']
    if numero is not None:
        out.append(f'<text x="{px:.1f}" y="{cy + r * .17:.1f}" font-family="Lato, sans-serif" font-weight="900" '
                   f'font-size="{r * .62:.0f}" text-anchor="middle" fill="{MARRON}">{numero}</text>')
    return "".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paises", help="ISO2 separados por coma: MX o DO,HT o MX,DO,HT,CU")
    ap.add_argument("salida")
    ap.add_argument("--especie", action="append", default=[], help="nombre científico (repetible)")
    ap.add_argument("--solo-pais", action="store_true")
    ap.add_argument("--contexto", default="")
    ap.add_argument("--encuadre", default="")
    ap.add_argument("--ancho", type=int, default=1080)
    ap.add_argument("--alto", type=int, default=860)
    a = ap.parse_args()
    isos = [i.strip().upper() for i in a.paises.split(",") if i.strip()]

    feats = json.load(open(GEO))["features"]
    sel = [f for f in feats if iso_de(f) in isos]
    if not sel:
        raise SystemExit(f"país no encontrado: {a.paises}")

    especies = []
    for n in a.especie:
        especies.append((n, ocurrencias(n, set(isos) if a.solo_pais else None)))
    multi = len(especies) > 1

    if a.encuadre:
        minx, miny, maxx, maxy = map(float, a.encuadre.split(","))
    else:
        xs = [x for f in sel for r in anillos(f["geometry"]) for x, _ in r]
        ys = [y for f in sel for r in anillos(f["geometry"]) for _, y in r]
        for _, pts in especies:
            xs += [p[0] for p in pts]
            ys += [p[1] for p in pts]
        minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
        padx, pady = (maxx - minx) * 0.05 + 0.3, (maxy - miny) * 0.05 + 0.3
        minx, maxx, miny, maxy = minx - padx, maxx + padx, miny - pady, maxy + pady
    k = math.cos(math.radians((miny + maxy) / 2))
    escala = min(a.ancho / ((maxx - minx) * k), a.alto / (maxy - miny))
    ox = (a.ancho - (maxx - minx) * k * escala) / 2
    oy = (a.alto - (maxy - miny) * escala) / 2

    def P(x, y):
        return ox + (x - minx) * k * escala, oy + (maxy - y) * escala

    def path(f):
        return "".join("M" + "L".join(f"{P(x, y)[0]:.1f},{P(x, y)[1]:.1f}" for x, y in r) + "Z"
                       for r in anillos(f["geometry"]))

    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {a.ancho} {a.alto}" width="{a.ancho}" height="{a.alto}">', "<defs>"]
    for i, f in enumerate(sel):
        svg.append(f'<clipPath id="c{i}"><path d="{path(f)}"/></clipPath>')
    svg.append("</defs>")
    # Países vecinos: tono crema más oscuro
    for f in feats:
        if f in sel:
            continue
        bx = [x for r in anillos(f["geometry"]) for x, _ in r]
        by = [y for r in anillos(f["geometry"]) for _, y in r]
        if max(bx) < minx or min(bx) > maxx or max(by) < miny or min(by) > maxy:
            continue
        svg.append(f'<path d="{path(f)}" fill="{CREMA2}" stroke="#D8C7A6" stroke-width="1.2"/>')
    # Países seleccionados: bandera recortada con la forma del país
    for i, f in enumerate(sel):
        bx = [P(x, y)[0] for r in anillos(f["geometry"]) for x, y in r]
        by = [P(x, y)[1] for r in anillos(f["geometry"]) for x, y in r]
        svg.append(f'<g clip-path="url(#c{i})">{bandera_svg(iso_de(f), min(bx), min(by), max(bx), max(by))}</g>')
        svg.append(f'<path d="{path(f)}" fill="none" stroke="{MARRON}" stroke-width="2.2" stroke-linejoin="round"/>')
    # Especies: un pin en el punto central (mediana) de sus registros; si dos pins se pisan, se separan
    puestos = []
    for n, (nombre, pts) in enumerate(especies, 1):
        if not pts:
            continue
        px, py = P(statistics.median(p[0] for p in pts), statistics.median(p[1] for p in pts))
        alto = 120 if multi else 104
        while any(abs(px - qx) < alto * 0.62 and abs(py - qy) < alto * 0.9 for qx, qy in puestos):
            px += alto * 0.66
        puestos.append((px, py))
        svg.append(pin(px, py, n, alto=alto, numero=n if multi else None))
    svg.append("</svg>")
    os.makedirs(os.path.dirname(os.path.abspath(a.salida)), exist_ok=True)
    open(a.salida, "w").write("".join(svg))
    print(f"{a.salida}: " + ", ".join(f"{n}={len(p)} registros" for n, p in especies))


if __name__ == "__main__":
    main()
