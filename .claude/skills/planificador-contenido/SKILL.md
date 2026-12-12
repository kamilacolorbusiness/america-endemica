---
name: planificador-contenido
description: Planifica qué publicar en América Endémica combinando especies, grupos (mamíferos, aves, reptiles, anfibios, acuáticos, flores, cactus…), países y regiones (Caribe, Centroamérica, Suramérica, Norteamérica, Latinoamérica, La Hispaniola…) para crear la mayor variedad de carruseles con sentido. Mantiene el catálogo de especies, genera las combinaciones posibles, detecta qué especies faltan para abrir nuevas combinaciones y arma el calendario de publicaciones. Usar cuando se pida planificar contenido, ideas de carruseles, combinaciones, series, calendario, o añadir especies o países.
---

# Planificador de contenido · América Endémica

La cuenta publica **dos tipos** de carruseles y los alterna:
1. **Una especie de un país** (ficha).
2. **Varias especies** combinando dimensiones:
   - grupo × país: "Reptiles endémicos de República Dominicana"
   - grupo × región: "Mamíferos endémicos de Latinoamérica", "Flores endémicas del Caribe"
   - mixto × país/región: "Especies que solo viven en México", "Joyas endémicas del Caribe"
   - medio: "Animales acuáticos endémicos de Centroamérica"
   - símbolos nacionales: "Flores nacionales del Caribe", "Aves nacionales de Latinoamérica"
   - amenazadas: "En peligro crítico en Suramérica" (cuando el catálogo tenga estado UICN)
   - series: el mismo tema, un carrusel por país ("Aves endémicas de… Parte 1: México, Parte 2: RD…")
   - versus: el mismo grupo en dos territorios ("Reptiles únicos: México vs La Hispaniola")

## Archivos
- `datos/catalogo.csv`: una fila por especie (grupo, medio, países, regiones, categoría, UICN, símbolo nacional…). Se genera con `python3 herramientas/catalogo.py` a partir del Excel (`datos/especies_verificadas.xlsx` si existe) + `datos/gbif_check.csv` + correcciones manuales de `datos/catalogo_manual.csv`.
- `contenido/plan/combinaciones.csv` + `contenido/plan/resumen.md`: se generan con `python3 herramientas/combinaciones.py`.
- `contenido/plan/calendario.md`: lo que se publica cada día (10:00 y 18:00).

## Reglas de sentido (obligatorias)
- **"Endémicos"** en el título solo si todas las especies son endémicas y viven solo dentro del ámbito del título. Si no: "nativos" (silvestres, no exclusivos) o "emblemáticos". Una especie endémica de México es también endémica de Norteamérica y de Latinoamérica.
- Las especies de La Hispaniola se presentan como **"República Dominicana/La Hispaniola"**, nunca como exclusivas de RD, salvo que sean endémicas solo de RD.
- Una combinación por país solo usa especies investigadas para ese país (hoja del Excel). Las regionales necesitan especies de al menos 2 países.
- Las razas y los cultivos (xoloitzcuintle, calupoh, chiles) no entran en listas de "endémicos" ni de silvestres. Sí en "símbolos", "orgullo nacional" o fichas culturales.
- De 3 a 7 especies por carrusel (portada + especies + mapa + cierre ≤ 10 slides).
- Variedad: reparte entre países y grupos y evita repetir la misma especie en menos de 14 días.
- Las combinaciones con especies no verificadas pueden planificarse, pero no diseñarse hasta que el `verificador-datos` las confirme.

## Proceso
1. Actualizar el catálogo y las combinaciones (los dos scripts de arriba).
2. Leer `contenido/plan/resumen.md` y, en la sección "Huecos", ver qué combinaciones se abren con 1–2 especies más. Proponer a la dueña qué especies añadir.
3. **Añadir especies o países**: buscar candidatas en fuentes fiables (UICN, GBIF, iNaturalist, instituciones nacionales). Priorizar especies con fotos de calidad disponibles, que sean llamativas y con un dato curioso fuerte. Añadirlas al Excel en una hoja por país con las mismas columnas y pasar el `verificador-datos`.
   Orden sugerido de países por riqueza de endémicas: Colombia, Ecuador (con Galápagos), Perú, Cuba, Costa Rica, Brasil (pt+en), Venezuela, Chile, Jamaica (es+en), Puerto Rico, Guatemala, Bolivia, Argentina. Después Norteamérica (EE. UU., Canadá).
4. **Calendario** (`contenido/plan/calendario.md`), 2 posts al día:
   - De cada 4 posts: 2 fichas de una especie, 1 carrusel de grupo × país o región y 1 de otro formato (mixto, acuático, símbolos, versus, serie).
   - Alternar países y regiones: nunca dos posts seguidos del mismo país si hay alternativa.
   - Una serie se reparte en días distintos (p. ej. un capítulo cada martes).
   - Fechas especiales: Día de la Tierra, Día Mundial de la Vida Silvestre (3 de marzo), Día de los Océanos (8 de junio), fiestas nacionales de cada país (símbolos patrios), Día de Muertos (cempasúchil).
5. Entregar al diseñador la combinación elegida (fila de `combinaciones.csv`) y marcarla `en diseño` → `publicada`.
