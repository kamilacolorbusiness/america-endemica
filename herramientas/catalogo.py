#!/usr/bin/env python3
"""Construye datos/catalogo.csv: una fila por especie con las dimensiones para combinar carruseles.

Uso: python3 herramientas/catalogo.py [datos/especies_verificadas.xlsx|datos/especies.xlsx]

Columnas: id, nombre_comun, nombre_cientifico, pais_hoja, paises_iso, regiones, reino, grupo,
medio, categoria, categoria_fuente, estado_uicn, simbolo_nacional, dato, fun_fact, ecosistema, verificado, notas

- grupo/medio se deducen de la taxonomía de GBIF (datos/gbif_check.csv) + reglas.
- categoria (endémica / endémica de isla / nativa / emblemática no silvestre) se ESTIMA con la
  distribución de registros de GBIF en América; categoria_fuente dice "estimado-GBIF" hasta que
  la skill verificador-datos la confirme (columna "Endémica confirmada" del Excel verificado).
- Si existe datos/catalogo_manual.csv, sus valores (por nombre_cientifico) tienen prioridad.
"""
import csv
import os
import re
import sys

import openpyxl

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

PAISES = {  # ISO: (nombre, idioma(s) de publicación, regiones)
    "MX": ("México", "es", ["Norteamérica", "Mesoamérica", "Latinoamérica"]),
    "US": ("Estados Unidos", "es+en", ["Norteamérica"]),
    "CA": ("Canadá", "es+en", ["Norteamérica"]),
    "GT": ("Guatemala", "es", ["Centroamérica", "Mesoamérica", "Latinoamérica"]),
    "BZ": ("Belice", "es+en", ["Centroamérica", "Mesoamérica", "Latinoamérica"]),
    "HN": ("Honduras", "es", ["Centroamérica", "Mesoamérica", "Latinoamérica"]),
    "SV": ("El Salvador", "es", ["Centroamérica", "Mesoamérica", "Latinoamérica"]),
    "NI": ("Nicaragua", "es", ["Centroamérica", "Mesoamérica", "Latinoamérica"]),
    "CR": ("Costa Rica", "es", ["Centroamérica", "Mesoamérica", "Latinoamérica"]),
    "PA": ("Panamá", "es", ["Centroamérica", "Latinoamérica"]),
    "CU": ("Cuba", "es", ["Caribe", "Antillas Mayores", "Latinoamérica"]),
    "DO": ("República Dominicana", "es", ["Caribe", "Antillas Mayores", "La Hispaniola", "Latinoamérica"]),
    "HT": ("Haití", "es+en", ["Caribe", "Antillas Mayores", "La Hispaniola", "Latinoamérica"]),
    "PR": ("Puerto Rico", "es", ["Caribe", "Antillas Mayores", "Latinoamérica"]),
    "JM": ("Jamaica", "es+en", ["Caribe", "Antillas Mayores"]),
    "BS": ("Bahamas", "es+en", ["Caribe"]),
    "TT": ("Trinidad y Tobago", "es+en", ["Caribe"]),
    "BB": ("Barbados", "es+en", ["Caribe", "Antillas Menores"]),
    "CO": ("Colombia", "es", ["Suramérica", "Andes", "Latinoamérica"]),
    "VE": ("Venezuela", "es", ["Suramérica", "Latinoamérica"]),
    "EC": ("Ecuador", "es", ["Suramérica", "Andes", "Latinoamérica"]),
    "PE": ("Perú", "es", ["Suramérica", "Andes", "Latinoamérica"]),
    "BO": ("Bolivia", "es", ["Suramérica", "Andes", "Latinoamérica"]),
    "CL": ("Chile", "es", ["Suramérica", "Andes", "Latinoamérica"]),
    "AR": ("Argentina", "es", ["Suramérica", "Latinoamérica"]),
    "UY": ("Uruguay", "es", ["Suramérica", "Latinoamérica"]),
    "PY": ("Paraguay", "es", ["Suramérica", "Latinoamérica"]),
    "BR": ("Brasil", "pt+en", ["Suramérica", "Latinoamérica"]),
    "GY": ("Guyana", "es+en", ["Suramérica"]),
    "SR": ("Surinam", "es+en", ["Suramérica"]),
    "GF": ("Guayana Francesa", "es+en", ["Suramérica"]),
}
HOJA_ISO = {"México": "MX", "República Dominicana": "DO"}
ISLAS = {frozenset({"DO", "HT"}): "República Dominicana/La Hispaniola"}
NOMBRE_ISLA = "República Dominicana/La Hispaniola"  # forma única de referirse a La Española (decisión de la dueña)

MARINOS = {"Phocoenidae", "Otariidae", "Cheloniidae", "Dermochelyidae", "Sciaenidae", "Delphinidae", "Trichechidae"}
AGUA_DULCE = {"Ambystomatidae", "Emydidae", "Cichlidae", "Goodeidae", "Poeciliidae", "Atherinopsidae", "Crocodylidae"}
REPTILES = {"Squamata", "Testudines", "Crocodylia", "Reptilia"}
PECES = {"Actinopterygii", "Elasmobranchii", "Chondrichthyes", "Sarcopterygii"}
FLORES = {"Asteraceae", "Orchidaceae", "Euphorbiaceae", "Triuridaceae", "Bromeliaceae", "Malvaceae", "Asparagaceae_flor"}

# Símbolos nacionales conocidos (confirmar con verificador-datos)
SIMBOLOS = {
    "Aquila chrysaetos": "Ave nacional de México",
    "Dahlia": "Flor nacional de México",
    "Taxodium mucronatum": "Árbol nacional de México",
    "Dulus dominicus": "Ave nacional de República Dominicana",
    "Leuenbergeria quisqueyana": "Flor nacional de República Dominicana",
}
NO_SILVESTRES = {"Canis lupus familiaris", "Calupoh", "chiles"}


def grupo_de(reino, clase, familia, sci):
    if reino == "Plantae":
        if familia == "Cactaceae":
            return "cactus"
        if clase == "Pinopsida" or familia in {"Magnoliaceae", "Meliaceae"}:
            return "árbol"
        if familia == "Arecaceae":
            return "palma"
        if familia == "Asparagaceae":
            return "agave y suculenta"
        if familia in FLORES:
            return "flor"
        return "planta"
    if clase == "Mammalia":
        return "mamífero"
    if clase == "Aves":
        return "ave"
    if clase in REPTILES:
        return "reptil"
    if clase == "Amphibia":
        return "anfibio"
    if clase in PECES or familia == "Sciaenidae":
        return "pez"
    if clase == "Insecta":
        return "insecto"
    if clase == "Arachnida":
        return "arácnido"
    return "otro"


def medio_de(familia, grupo):
    if familia in MARINOS:
        return "marino"
    if familia in AGUA_DULCE:
        return "agua dulce"
    if grupo == "pez":
        return "acuático"
    return "terrestre"


def categoria_estimada(regs, iso_hoja):
    """regs: 'MX:378, GT:22' → (categoria, paises_iso)."""
    cuentas = {}
    for p in (regs or "").split(","):
        if ":" in p:
            k, v = p.strip().split(":")
            if k in PAISES:
                cuentas[k] = int(v)
    tot = sum(cuentas.values())
    if not tot:
        return "sin datos", iso_hoja
    for isla, nombre in ISLAS.items():
        if iso_hoja in isla and sum(cuentas.get(i, 0) for i in isla) / tot >= 0.97 and all(cuentas.get(i, 0) / tot > 0.03 for i in isla):
            return f"endémica de {nombre}", ",".join(sorted(isla))
    if cuentas.get(iso_hoja, 0) / tot >= 0.95:
        return "endémica", iso_hoja
    vive = [k for k, v in sorted(cuentas.items(), key=lambda x: -x[1]) if v / tot >= 0.02]
    if iso_hoja not in vive:
        vive.insert(0, iso_hoja)
    return "nativa", ",".join(vive)


def main():
    xlsx = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, "datos", "especies.xlsx")
    gbif = {}
    ruta_gbif = os.path.join(RAIZ, "datos", "gbif_check.csv")
    if os.path.exists(ruta_gbif):
        for r in csv.DictReader(open(ruta_gbif, encoding="utf-8")):
            gbif[(r["pais_hoja"], r["especie"])] = r
    manual = {}
    ruta_manual = os.path.join(RAIZ, "datos", "catalogo_manual.csv")
    if os.path.exists(ruta_manual):
        for r in csv.DictReader(open(ruta_manual, encoding="utf-8")):
            manual[r.get("id") or r["nombre_cientifico"]] = {k: v for k, v in r.items() if v and k != "id"}

    filas = []
    wb = openpyxl.load_workbook(xlsx, read_only=True)
    for ws in wb.worksheets:
        iso = HOJA_ISO.get(ws.title)
        rows = list(ws.iter_rows(values_only=True))
        cab = [str(c).strip() if c else "" for c in rows[0]]
        col = {c: i for i, c in enumerate(cab)}
        for row in rows[1:]:
            esp = row[col["Especie"]]
            if not esp:
                continue
            esp = str(esp).strip()
            m = re.match(r"(.+?)\s*\(([^)]+)\)", esp)
            comun, sci = (m.group(1).strip(), m.group(2).strip()) if m else (esp, "")
            if not m and re.fullmatch(r"[A-Z][a-z]+ [a-z-]+", esp):  # solo nombre científico
                comun, sci = esp, esp
            notas = []
            if "\n" in esp or len(comun) > 70:
                notas.append("Fila mal formada: el nombre de la especie falta (el dato curioso está en la columna Especie). Posible Pinus maximartinezii (pino azul): confirmar.")
                comun, sci = "PENDIENTE", ""
            sci = re.sub(r",.*$", "", sci).strip()
            comun = re.sub(r"(de )?(la|La) (Española|Hispaniola)", "de La Hispaniola", comun).replace("de de ", "de ")  # "Anolis callainus, antes referido…" → "Anolis callainus"
            g = gbif.get((ws.title, row[col["Especie"]]), {})
            reino, clase, familia = g.get("reino", ""), g.get("clase", ""), g.get("familia", "")
            if not sci or g.get("match") in ("NONE", "HIGHERRANK", None, ""):
                reino = clase = familia = ""
            grupo = grupo_de(reino, clase, familia, sci)
            cat, paises = categoria_estimada(g.get("paises_registros", ""), iso)
            if any(k in esp for k in NO_SILVESTRES) and "piñones" not in esp:
                cat, grupo = "emblemática (no silvestre)", ("mamífero" if "Canis" in esp or "Calupoh" in esp else "planta")
            if "Dahlia" in esp:
                cat, grupo, paises = "endémica (género: 35 especies endémicas)", "flor", iso
            regiones = sorted({r for p in paises.split(",") if p in PAISES for r in PAISES[p][2]})
            simbolo = next((v for k, v in SIMBOLOS.items() if k in esp), "")
            f = {
                "id": f"{iso}-{len([x for x in filas if x['pais_hoja'] == ws.title]) + 1:03d}",
                "nombre_comun": comun, "nombre_cientifico": sci, "pais_hoja": ws.title,
                "paises_iso": paises, "regiones": ";".join(regiones), "reino": reino or ("Plantae" if grupo in ("flor", "planta") else ""),
                "grupo": grupo, "medio": medio_de(familia, grupo), "categoria": cat,
                "categoria_fuente": "estimado-GBIF" if g else "manual", "estado_uicn": "",
                "simbolo_nacional": simbolo, "dato": row[col["Dato curioso"]] or "",
                "fun_fact": row[col.get("Fun Fact (English)", 0)] if "Fun Fact (English)" in col else "",
                "ecosistema": row[col["Ecosistema"]] or "", "verificado": "no", "notas": " ".join(notas),
            }
            f.update(manual.get(f["id"], {}))  # correcciones por id (filas mal formadas)
            f.update(manual.get(f["nombre_cientifico"], {}))
            filas.append(f)
    out = os.path.join(RAIZ, "datos", "catalogo.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print(f"{len(filas)} especies -> {out}")
    from collections import Counter
    print("grupos:", dict(Counter(f["grupo"] for f in filas)))
    print("categorías:", dict(Counter(f["categoria"] for f in filas)))
    print("medio:", dict(Counter(f["medio"] for f in filas)))


if __name__ == "__main__":
    main()
