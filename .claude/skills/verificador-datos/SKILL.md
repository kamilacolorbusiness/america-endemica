---
name: verificador-datos
description: Verifica la información del Excel de especies endémicas (datos/especies.xlsx) contra fuentes científicas e institucionales — nombre científico vigente, que la especie sea realmente endémica del país, que el dato curioso sea correcto, ecosistema y estado de conservación UICN — y genera un Excel verificado con correcciones sugeridas. Usar cuando se pida revisar, validar, corroborar o hacer fact-checking de especies o datos curiosos, o antes de diseñar una publicación.
---

# Verificador de datos de especies

Entrada: `datos/especies.xlsx` (una hoja por país; columnas `Ecosistema | Especie | Dato curioso | Fun Fact (English) | Fuente | Validación externa | Validación documental`).
Salida: `datos/especies_verificadas.xlsx` + `datos/informe-verificacion.md`. **No modificar `datos/especies.xlsx`.**

## Qué comprobar en cada fila
1. **Nombre científico** (va entre paréntesis en `Especie`): ¿es el nombre aceptado hoy? Consultar GBIF Backbone (`https://api.gbif.org/v1/species/match?name=<nombre>`) y/o Catalogue of Life. Si es sinónimo, anotar el nombre aceptado.
2. **Endemismo**: ¿la especie vive *solo* en ese país (o isla)? Fuentes por orden de preferencia:
   - UICN Lista Roja (rango de distribución), Reptile Database, Amphibian Species of the World, Avibase/BirdLife, Plants of the World Online (POWO, campo "native to"), Mammal Diversity Database.
   - Instituciones nacionales: CONABIO / Enciclovida (México), Ministerio de Medio Ambiente y Recursos Naturales, Jardín Botánico Nacional o Museo Nacional de Historia Natural (República Dominicana), etc.
   - iNaturalist / GBIF ocurrencias como apoyo (no como prueba única).
   Casos a marcar: endémica de la isla La Hispaniola pero compartida con Haití → "endémica de República Dominicana/La Hispaniola"; endémica de una región que cruza fronteras → no es endémica del país.
3. **Dato curioso**: buscar al menos una fuente fiable que lo respalde. Revisar cifras (tamaños, pesos, velocidades) y absolutos ("el más grande", "el único"). Si la fuente original es prensa, blog o Wikipedia, intentar sustituirla por una fuente institucional o un artículo científico.
4. **Fun Fact (English)**: que sea traducción fiel del dato en español.
5. **Ecosistema**: coherente con la literatura.
6. **Estado de conservación**: categoría UICN (LC, NT, VU, EN, CR, DD, NE) y, si existe, la categoría nacional (p. ej. NOM-059-SEMARNAT en México). Esto alimenta la slide "por qué conservarla".
7. **Amenaza principal** y **por qué importa** (rol ecológico): 1 frase cada una, con fuente. Esto también se usa en el diseño.

## Método
- Trabajar por lotes de ~10 especies; usar WebSearch (modo standard) y web-fetch para leer páginas. Para muchas especies se puede lanzar subagentes en paralelo solo si la usuaria lo pide.
- Script auxiliar: `python3 .claude/skills/verificador-datos/gbif_check.py datos/especies.xlsx` hace la comprobación taxonómica automática con GBIF y deja `datos/gbif_check.csv` como punto de partida. La verificación de endemismo y del dato curioso se hace leyendo las fuentes.
- No dar nada por verificado sin una URL que lo respalde. No inventar referencias.

## Salida
`datos/especies_verificadas.xlsx` con las mismas hojas y columnas originales más:
`Nombre científico aceptado | Endémica confirmada (Sí/No/Parcial + alcance) | Estado UICN | Categoría nacional | Amenaza principal | Por qué conservarla | Dato curioso corregido (si aplica) | Fun fact corregido (si aplica) | Fuentes de verificación | Estado (✅ Listo / ⚠️ Revisar / ❌ No publicar) | Notas`.
Colorear la fila según el estado (verde/amarillo/rojo).

`datos/informe-verificacion.md`: resumen (cuántas ✅/⚠️/❌), lista de correcciones importantes con la evidencia, y especies que deberían reemplazarse.

Si la usuaria quiere, ofrecer subir el Excel verificado a Google Drive como archivo nuevo (no sobrescribir el original).
