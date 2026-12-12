#!/usr/bin/env python3
"""Genera todas las combinaciones de carruseles con sentido a partir de datos/catalogo.csv.

Uso: python3 herramientas/combinaciones.py [--max-especies 7] [--min-especies 3]
Salida: contenido/plan/combinaciones.csv  y  contenido/plan/resumen.md

Formatos:
  ficha          1 especie (portada + dato + mapa + hogar + conservación + cierre)
  grupo-pais     un grupo en un país o isla            "Reptiles endémicos / de República Dominicana"
  grupo-region   un grupo en una región (≥2 países)      "Mamíferos endémicos / de Latinoamérica"
  serie          el mismo grupo, un carrusel por país    "Aves endémicas de… (parte 1: México, parte 2: RD…)"
  versus         el mismo grupo en 2 países              "Mamíferos únicos: / México vs La Hispaniola"
  mixto-pais     varias especies de distintos grupos     "Especies que solo viven / en México"
  mixto-region   ídem en una región (≥2 países)          "Joyas endémicas / del Caribe"
  acuatico       especies marinas o de agua dulce        "Animales acuáticos endémicos / de Norteamérica"
  simbolos       símbolos nacionales (flor/ave/árbol)    "Símbolos naturales / de Latinoamérica"
  amenazadas     CR/EN (cuando haya estado UICN)         "En peligro de extinción / en el Caribe"
Reglas de sentido:
  - "endémicos" en el título solo si TODAS las especies son endémicas y su distribución cabe en el ámbito;
    si no, "nativos" (silvestres) o "únicos/emblemáticos".
  - especies no silvestres (razas, cultivos) solo en "simbolos" o fichas culturales, nunca en "endémicos".
  - máximo 7 especies (portada + 7 + mapa + cierre = 10 slides, límite de Instagram).
  - selección equilibrada: se reparte entre países y grupos y se prefieren especies verificadas.
"""
import argparse
import csv
import itertools
import os
from collections import defaultdict

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
import sys  # noqa: E402
sys.path.insert(0, os.path.dirname(__file__))
from catalogo import PAISES, HOJA_ISO  # noqa: E402

# grupo → (plural, género)
GRUPOS = {
    "mamífero": ("Mamíferos", "m"), "ave": ("Aves", "f"), "reptil": ("Reptiles", "m"),
    "anfibio": ("Anfibios", "m"), "pez": ("Peces", "m"), "insecto": ("Insectos", "m"),
    "arácnido": ("Arácnidos", "m"), "cactus": ("Cactus", "m"), "flor": ("Flores", "f"),
    "árbol": ("Árboles", "m"), "palma": ("Palmas", "f"), "agave y suculenta": ("Agaves y suculentas", "m"),
}
SUPERGRUPOS = {  # agrupaciones con sentido para tener más combinaciones
    "herpetofauna": ({"reptil", "anfibio"}, "Reptiles y anfibios", "m"),
    "plantas": ({"cactus", "flor", "árbol", "palma", "agave y suculenta", "planta"}, "Plantas", "f"),
    "plantas del desierto": ({"cactus", "agave y suculenta"}, "Plantas del desierto", "f"),
    "fauna": ({"mamífero", "ave", "reptil", "anfibio", "pez", "insecto", "arácnido"}, "Animales", "m"),
}
REGIONES_ART = {"Caribe": "del Caribe", "Antillas Mayores": "de las Antillas Mayores", "La Hispaniola": "de República Dominicana/La Hispaniola",
                "Centroamérica": "de Centroamérica", "Mesoamérica": "de Mesoamérica", "Norteamérica": "de Norteamérica",
                "Suramérica": "de Suramérica", "Latinoamérica": "de Latinoamérica", "Andes": "de los Andes"}
NO_SILVESTRE = "no silvestre"


def adj(base, genero, plural=True):
    return {("endémic", "m"): "endémicos", ("endémic", "f"): "endémicas",
            ("nativ", "m"): "nativos", ("nativ", "f"): "nativas",
            ("únic", "m"): "únicos", ("únic", "f"): "únicas"}[(base, genero)]


def cargar():
    filas = list(csv.DictReader(open(os.path.join(RAIZ, "datos", "catalogo.csv"), encoding="utf-8")))
    for f in filas:
        f["paises"] = set(p for p in f["paises_iso"].split(",") if p)
        f["regs"] = set(r for r in f["regiones"].split(";") if r)
        f["silvestre"] = NO_SILVESTRE not in f["categoria"] and f["nombre_comun"] != "PENDIENTE" and f["categoria"] != "sin datos"
        f["endemica"] = f["categoria"].startswith("endémica")
        f["hoja_iso"] = HOJA_ISO.get(f["pais_hoja"], "")
    return [f for f in filas if f["nombre_comun"] != "PENDIENTE"]


def ambitos(filas):
    """Ámbitos geográficos: países investigados (con hoja en el Excel), islas y regiones."""
    out = {}
    investigados = {f["hoja_iso"] for f in filas}
    for iso, (nombre, _, _) in PAISES.items():
        if iso in investigados and iso not in ("DO", "HT"):
            out[f"pais:{iso}"] = ("país", nombre, {iso}, f"de {nombre}")
    paises_reg = defaultdict(set)
    for iso, (_, _, regs) in PAISES.items():
        for r in regs:
            paises_reg[r].add(iso)
    for r, isos in paises_reg.items():
        tipo = "isla" if r == "La Hispaniola" else "región"
        nombre = "República Dominicana/La Hispaniola" if r == "La Hispaniola" else r
        out[f"{tipo}:{r}"] = (tipo, nombre, isos, REGIONES_ART.get(r, f"de {r}"))
    return out


def elegir(especies, maxn):
    """Reparte entre países y grupos; prefiere verificadas y endémicas."""
    especies = sorted(especies, key=lambda f: (f["verificado"] != "sí", not f["endemica"], f["id"]))
    por_pais = defaultdict(list)
    for f in especies:
        por_pais[f["pais_hoja"]].append(f)
    elegidas, grupos_usados = [], defaultdict(int)
    while len(elegidas) < maxn and any(por_pais.values()):
        for p in list(por_pais):
            if not por_pais[p] or len(elegidas) >= maxn:
                continue
            por_pais[p].sort(key=lambda f: grupos_usados[f["grupo"]])  # variedad de grupos
            f = por_pais[p].pop(0)
            elegidas.append(f)
            grupos_usados[f["grupo"]] += 1
    return elegidas


def idiomas(paises):
    langs = {PAISES[p][1] for p in paises if p in PAISES}
    if "pt+en" in langs:
        return "pt+en" if langs == {"pt+en"} else "es+pt+en (revisar)"
    return "es+en" if "es+en" in langs else "es"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-especies", type=int, default=7)
    ap.add_argument("--min-especies", type=int, default=3)
    a = ap.parse_args()
    filas = cargar()
    amb = ambitos(filas)
    combos, huecos = [], []

    def dentro(f, isos):
        return f["paises"] and f["paises"] <= isos

    def tiene(f, isos):
        return bool(f["paises"] & isos)

    def titulo_grupo(plural, genero, especies, isos, prep):
        if all(f["endemica"] and dentro(f, isos) for f in especies):
            return f"{plural} {adj('endémic', genero)}", prep
        if all(f["silvestre"] for f in especies):
            return f"{plural} {adj('nativ', genero)}", prep
        return f"{plural} {adj('únic', genero)}", prep

    def add(formato, l1, l2, ambito, grupo, disponibles, nota=""):
        sel = elegir(disponibles, a.max_especies)
        paises = sorted({p for f in sel for p in f["paises"] if p in PAISES})
        combos.append({
            "id": f"C{len(combos) + 1:03d}", "formato": formato, "titulo_l1": l1, "titulo_l2": l2,
            "ambito": ambito, "grupo": grupo, "n_disponibles": len(disponibles), "n_slides": len(sel) + 3,
            "paises": ",".join(paises), "idiomas": idiomas(paises),
            "especies": "; ".join(f"{f['id']} {f['nombre_comun']}" for f in sel),
            "verificadas": f"{sum(f['verificado'] == 'sí' for f in sel)}/{len(sel)}", "estado": "propuesta", "nota": nota,
        })

    todos_grupos = {g: ({g}, *GRUPOS[g]) for g in GRUPOS}
    todos_grupos.update(SUPERGRUPOS)

    def candidatas(isos, tipo, cond):
        """Especies del ámbito: en países, solo las investigadas para ese país (hoja del Excel);
        en islas/regiones, las de hojas de países del ámbito cuya distribución cabe en él."""
        out = [f for f in filas if cond(f) and f["hoja_iso"] in isos]
        if tipo != "país":
            out = [f for f in out if dentro(f, isos)]
        return out

    # 1) grupo × ámbito: versión "endémicos" y versión "emblemáticos" (nativos no endémicos)
    for (gkey, (gset, plural, genero)), (akey, (tipo, nombre, isos, prep)) in itertools.product(todos_grupos.items(), amb.items()):
        base = candidatas(isos, tipo, lambda f: f["grupo"] in gset and f["silvestre"])
        if tipo == "región" and len({f["pais_hoja"] for f in base}) < 2:
            continue
        formato = "grupo-pais" if tipo in ("país", "isla") else "grupo-region"
        endem = [f for f in base if f["endemica"] and dentro(f, isos)]
        nativ = [f for f in base if not f["endemica"]]
        if len(endem) >= a.min_especies:
            add(formato, f"{plural} {adj('endémic', genero)}", prep, nombre, gkey, endem)
        elif endem and tipo != "país":
            huecos.append(f"{plural} endémic@s {prep}: hay {len(endem)}; faltan {a.min_especies - len(endem)}")
        elif endem:
            huecos.append(f"{plural} endémic@s {prep}: hay {len(endem)}; faltan {a.min_especies - len(endem)}")
        if len(nativ) >= a.min_especies:
            add(formato, f"{plural} emblemátic{'os' if genero == 'm' else 'as'}", prep, nombre, gkey, nativ,
                "Nativos no exclusivos: no decir 'endémicos'")
        elif len(base) >= a.min_especies and len(endem) < a.min_especies:
            add(formato, f"{plural} {adj('nativ', genero)}", prep, nombre, gkey, base, "Mezcla endémicas + nativas")

    # 2) mixto × ámbito (≥4 especies de ≥3 grupos)
    for akey, (tipo, nombre, isos, prep) in amb.items():
        esp = [f for f in candidatas(isos, tipo, lambda f: f["silvestre"] and f["endemica"]) if dentro(f, isos)]
        if len({f["grupo"] for f in esp}) >= 3 and len(esp) >= 4 and (tipo != "región" or len({f["pais_hoja"] for f in esp}) >= 2):
            if tipo in ("país", "isla"):
                add("mixto-pais", "Especies que solo viven", prep.replace("de ", "en ", 1).replace("del ", "en el ", 1), nombre, "mixto", esp)
            else:
                add("mixto-region", "Joyas endémicas", prep, nombre, "mixto", esp)

    # 3) acuáticos
    for akey, (tipo, nombre, isos, prep) in amb.items():
        esp = candidatas(isos, tipo, lambda f: f["medio"] != "terrestre" and f["silvestre"])
        if tipo == "región" and len({f["pais_hoja"] for f in esp}) < 2:
            continue
        if len(esp) >= a.min_especies:
            l1, l2 = titulo_grupo("Animales acuáticos", "m", esp, isos, prep)
            add("acuatico", l1, l2, nombre, "acuático", esp, "medio: " + ", ".join(sorted({f['medio'] for f in esp})))

    # 4) símbolos nacionales
    for akey, (tipo, nombre, isos, prep) in amb.items():
        esp = [f for f in filas if f["simbolo_nacional"] and f["hoja_iso"] in isos]
        if len(esp) >= 3 and (tipo != "región" or len({f["pais_hoja"] for f in esp}) >= 2):
            add("simbolos", "Símbolos naturales", prep, nombre, "símbolos", esp)

    # 5) amenazadas (requiere estado_uicn)
    for akey, (tipo, nombre, isos, prep) in amb.items():
        esp = candidatas(isos, tipo, lambda f: f["estado_uicn"] in ("CR", "EN"))
        if len(esp) >= a.min_especies:
            add("amenazadas", "En peligro de extinción", prep.replace("de ", "en ", 1).replace("del ", "en el ", 1), nombre, "amenazadas", esp)

    # 6) series y versus: el mismo grupo en varios países/islas
    unidades = {}
    for iso in sorted({f["hoja_iso"] for f in filas}):
        isla = "República Dominicana/La Hispaniola" if iso in ("DO", "HT") else None
        unidades[iso] = (isla, {"DO", "HT"}) if isla else (PAISES[iso][0], {iso})
    for gkey, (gset, plural, genero) in todos_grupos.items():
        partes = []
        for u, (nombre, isos) in unidades.items():
            esp = [f for f in filas if f["grupo"] in gset and f["silvestre"] and f["endemica"] and dentro(f, isos)
                   and f["hoja_iso"] in isos]
            if len(esp) >= 2:
                partes.append((nombre, esp))
        if len(partes) >= 2:
            combos.append({"id": f"C{len(combos) + 1:03d}", "formato": "serie", "titulo_l1": f"{plural} {adj('endémic', genero)}",
                           "titulo_l2": "de… (serie por país)", "ambito": " | ".join(p for p, _ in partes), "grupo": gkey,
                           "n_disponibles": sum(len(e) for _, e in partes), "n_slides": "", "paises": "", "idiomas": "",
                           "especies": " | ".join(f"{p}: {len(e)}" for p, e in partes), "verificadas": "",
                           "estado": "propuesta", "nota": "Un carrusel por país con el mismo diseño y título; numerar 'parte 1, 2…'"})
            for (p1, e1), (p2, e2) in itertools.combinations(partes, 2):
                add("versus", f"{plural} {adj('únic', genero)}:", f"{p1} vs {p2}", f"{p1} + {p2}", gkey,
                    elegir(e1, 3) + elegir(e2, 3), "3 especies por lado")

    # 7) fichas individuales
    n_fichas = sum(f["silvestre"] or "emblemática" in f["categoria"] for f in filas)

    os.makedirs(os.path.join(RAIZ, "contenido", "plan"), exist_ok=True)
    out = os.path.join(RAIZ, "contenido", "plan", "combinaciones.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(combos[0]))
        w.writeheader()
        w.writerows(combos)
    from collections import Counter
    cnt = Counter(c["formato"] for c in combos)
    md = ["# Plan de combinaciones", "",
          f"Catálogo: {len(filas)} especies. Fichas individuales posibles: **{n_fichas}**.",
          f"Carruseles de varias especies posibles: **{len(combos)}** → ver `combinaciones.csv`.", "",
          "| Formato | Nº |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(cnt.items())] + [
          "", f"Total de publicaciones posibles con el catálogo actual: **{n_fichas + len(combos)}** "
              f"(≈ {(n_fichas + len(combos)) // 2} días a 2 posts/día).", "",
          "## Huecos: con 1–2 especies más se abren estas combinaciones", ""] + [f"- {h}" for h in sorted(set(huecos))[:60]]
    open(os.path.join(RAIZ, "contenido", "plan", "resumen.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md[:12 + len(cnt)]))


if __name__ == "__main__":
    main()
