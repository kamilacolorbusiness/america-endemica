---
name: disenador-carruseles
description: Diseña carruseles de Instagram (solo carruseles, sin reels) para la cuenta América Endémica, tanto de una especie como de varias especies (por grupo, país o región, según contenido/plan/combinaciones.csv): busca fotos de alta calidad con licencia, genera el mapa de distribución, escribe los textos en el idioma del país (es / es+en / pt+en), renderiza las slides 1080x1350 con el estilo de marca y deja el caption listo. Usar cuando se pida crear, diseñar o rehacer una publicación, carrusel o post de una o varias especies.
---

# Diseñador de carruseles · América Endémica

Estilo: **editorial documental, inspirado en National Geographic** (foto a sangre, poco texto, título centrado en 2 líneas blanco + amarillo, tipografía Lato) con la **paleta del logo** (crema, verdes, amarillos) en fondos y elementos. Sin numeración de slides. Ver `marca/guia-estilo.md`. Leer `marca/guia-estilo.md` (si existe) y `investigacion/playbook-formatos.md` antes de diseñar; si chocan con esta skill, mandan esos archivos.

> Inspirarse no es copiar: **no usar el rectángulo amarillo de National Geographic, su logo ni su tipografía propietaria** (marcas registradas). Usamos fuentes libres de Google Fonts con un aire similar y el acento de color de la marca.

## Entradas
- Especie (fila de `datos/especies_verificadas.xlsx`; si no existe aún, `datos/especies.xlsx` + verificar con la skill `verificador-datos`).
- No diseñar una especie marcada ❌. Si está ⚠️, resolver la duda primero.

## Idiomas por país
| País | Slides | Caption |
|---|---|---|
| Hispanohablante (MX, RD, CO, PE…) | español | español (+ fun fact en inglés al final, opcional) |
| Anglófono (EE. UU., Canadá, Jamaica, Bahamas, Belice…) | español + inglés (`idiomas: ["es","en"]`) | español + inglés |
| Brasil | portugués + inglés (`idiomas: ["pt","en"]`) | portugués + inglés |
| Francófono / neerlandés (Haití, Guayana Francesa, Surinam…) | español + inglés | español + inglés |

En slides bilingües el segundo idioma aparece debajo, más pequeño (lo hace la plantilla con los campos `*_en` / `*_pt`).

## Proceso (carpeta `contenido/<pais>/<slug>/`)
1. **Fotos**
   `python3 .claude/skills/disenador-carruseles/scripts/buscar_imagenes.py "<nombre científico>" contenido/<pais>/<slug> --n 12 --min-ancho 1000`
   Abrir `fotos/hoja_contacto.jpg` con Read y **mirar** las fotos: descartar excrementos, huellas, ejemplares muertos o enjaulados, fotos borrosas, la especie diminuta, marcas de agua, y fotos que en realidad muestran otra especie. Elegir 5–6 distintas (no repetir la misma escena). Portada: el animal/planta grande, con espacio para el texto en la mitad inferior.
   - Licencias: por defecto solo CC0 / CC BY / CC BY-SA. Si no hay buenas, repetir con `--permitir-nc` (CC BY-NC): se admite **mientras la cuenta no venda nada**. Anotar `"no_comercial": true` en el post; antes de lanzar los libros esas publicaciones se revisan.
   - Fotos de Google Imágenes: solo si en la página de origen la licencia permite reutilizarla (filtro "Herramientas → Derechos de uso → Licencias Creative Commons") o con permiso escrito del autor. Nunca descargar fotos de bancos de pago, de medios ni de otras cuentas de Instagram.
   - Si no hay ninguna foto usable, avisar y proponer escribir al fotógrafo de iNaturalist para pedir permiso (dejar borrador del mensaje en `contenido/<pais>/<slug>/permiso.md`).
2. **Mapa** (fondo crema; cada país relleno con los **colores de su bandera**; **pin amarillo** en el punto central de los registros de la especie)
   `python3 .claude/skills/disenador-carruseles/scripts/mapa.py <ISO2[,ISO2…]> contenido/<post>/mapa.svg --especie "<nombre científico>" --solo-pais`
   Varias especies: repetir `--especie` (cada pin lleva su número, que coincide con la `leyenda` de la slide). Endémicas de La Hispaniola: `DO,HT`. Revisar que el pin quede en tierra y en el lugar correcto; si no, usar `--encuadre` o revisar los registros. Banderas definidas en `BANDERAS` dentro de `mapa.py` (añadir las de países nuevos).
3. **Textos**: escribir `carrusel.json` (formato abajo). Reglas:
   - Gancho de portada ≤ 8 palabras, que provoque curiosidad.
   - Máx. ~25 palabras por slide de texto. Frases cortas, tono cercano y educativo, sin tecnicismos (o explicados).
   - Cifras y afirmaciones solo si están verificadas (con fuente en `fuentes.md`).
   - Categoría correcta en la etiqueta de portada: "Especie endémica", "Especie nativa" o "Especie emblemática" (+ "flor/ave/árbol nacional" si aplica).
4. **Render**: `node .claude/skills/disenador-carruseles/scripts/render.mjs contenido/<post>` → `slides/01.jpg…`. Vista previa: `python3 herramientas/vista_previa.py contenido/<post>` y **revisarla visualmente** (abrir con Read): texto legible sobre la foto, nada tapado, sin cortes raros. Ajustar `encuadre` (p. ej. `"30% center"`) o `posicion` (`"arriba"`, `"centro"`) y volver a renderizar.
5. **Caption**: escribir `caption.md` con la skill `optimizador-perfil` (o siguiendo su guía): gancho, 2–4 párrafos cortos, pregunta para comentarios, fuentes y hashtags. **Nunca poner los créditos de las fotos en el caption**: van solo en cada slide.
6. **Etiquetas**: crear `etiquetas.json` con 1–3 instituciones relacionadas (lista en `marca/etiquetas.md`), etiquetadas en la portada, y mencionarlas también en el caption.
7. Dejar `fuentes.md` (fuentes de cada dato) y añadir el post a `publicacion/cola.csv` con estado `borrador` (ver skill `publicador-instagram`).

## Formatos
- **Una especie** (`ficha`): estructura estándar de 6 slides (abajo). Carpeta `contenido/<pais>/<slug>/`.
- **Varias especies** (grupo × país/región, mixto, acuático, símbolos, versus, series): toma la combinación de `contenido/plan/combinaciones.csv` (skill `planificador-contenido`). Carpeta `contenido/regional/<slug>/` con una subcarpeta de fotos por especie y `recortes/` con las especies sin fondo. Estructura:
  1. **Portada `portada-lista`** (mosaico de fotos, formato aprobado por la dueña; ejemplo: `contenido/regional/mamiferos-endemicos-latinoamerica/slides/01.jpg`): 2–6 fotos a sangre en mosaico (5 → 2 arriba y 3 abajo), velo verde abajo y título en 2 líneas (blanco + amarillo), logo en la esquina y créditos.
     Reglas de portada de varios países: **no mencionar cuántas especies ni territorios, ni nombres de países** (sin `etiqueta` de conteo y sin `paises`/chips). El título dice el grupo y la región ("Mamíferos endémicos de Latinoamérica").
     **Rostro centrado:** cada foto lleva `"cara": "x,y"` (posición del centro de la cabeza en % de la foto, medida mirando la foto con una cuadrícula). `render.mjs` coloca ese punto en el centro de la parte visible de su hueco (la que no tapa el título) y acerca la foto si hace falta, sin ampliarla por encima de su resolución real. Revisar que ninguna cabeza (orejas incluidas) quede cortada; si una oreja toca el borde, bajar el valor `y` de `cara`.
     (Los estilos `portada-collage` e `portada-infografia` se descartaron.)
  2. una slide `especie` por especie (máx. 8): `pais` (**solo si el carrusel mezcla territorios**; si todas las especies son del mismo país o isla, el país va únicamente en la portada y se omite `pais`), `titulo`, `cientifico`, `texto` (≤ 20 palabras), `estado` UICN. **Nunca numerar las especies.**
  3. `cierre`.
  **Sin slide de "Dónde viven"** cuando las especies son de varios países (el país va en la etiqueta `pais` de cada slide). Si todas son del mismo país, se puede añadir el mapa con un pin por especie, sin números.
  Series: mismo diseño y título en cada país, con "Parte 1/2/3…" en la portada. Versus: alternar especies de los dos territorios.

**Nombres:** las especies de La Española se presentan siempre como **"República Dominicana/La Hispaniola"** (y en nombres comunes "de La Hispaniola", p. ej. "Jutía de La Hispaniola").

**Calidad (obligatorio):** solo carruseles. `render.mjs` renderiza a 2x y `herramientas/calidad.py` reduce a 1080×1350 con Lanczos, JPEG 95 sin submuestreo de color y perfil sRGB. Si el render muestra `AVISO calidad`, cambiar esa foto por una que cubra 1080×1350 sin ampliarse (`buscar_imagenes.py` marca las pequeñas como `[PEQUEÑA]`). Nunca publicar slides con avisos.

**Animales (obligatorio, revisar cada slide a ojo):**
- **Animales de frente:** priorizar siempre fotos con el animal de frente o de tres cuartos, con la cara y los ojos visibles. **Nunca usar planos cenitales** (foto tomada desde arriba, el animal visto por el lomo). Perfil solo si no hay foto de frente y la cara se reconoce. Decisión de la dueña, 12-dic-2026.
- **Fotos profesionales:** priorizar fotos de calidad profesional, con el animal nítido y el fondo desenfocado (bokeh), y evitar fondos recargados donde el animal se pierde. `buscar_imagenes.py` baja el doble de candidatas, mide cada una con `scripts/calidad_foto.py` (nitidez del sujeto + desenfoque del fondo, 0–100, `PRO` ≥ 70) y se queda con las mejores; la hoja de contacto muestra `Q` = calidad. Para revisar fotos ya elegidas: `python3 .claude/skills/disenador-carruseles/scripts/calidad_foto.py contenido/<post>/fotos`. La puntuación orienta pero no decide: un ave diminuta sobre cielo liso puntúa alto, así que mirar siempre la foto (y descartar marcas de agua). Decisión de la dueña, 12-dic-2026.
- **La especie siempre en la foto:** cada slide con foto muestra al animal o la planta del post. Nunca usar paisajes ni fotos del hábitat sin la especie (decisión de la dueña, 12-dic-2026).
- **Excepciones al hábitat:** solo las que apruebe la dueña (fotos propias que ella aporte, como la del ajolote; el teporingo ya publicado). Si la foto propia muestra un animal de acuario con colores que no son silvestres, el texto lo aclara.
- **Portada con la cabeza en la parte baja de la foto:** usar `"posicion": "arriba"` en la portada (título arriba y velo superior) para que la cabeza se vea completa sin texto encima.
- **Portadas: la cabeza del animal (ojos y hocico incluidos) se ve completa y por encima del texto**, en la mitad superior de la slide; nunca detrás del título, la etiqueta o el velo oscuro. Si la foto no lo permite, cambiar de foto (en fotos verticales, `encuadre: "center 100%"` sube al animal). Decisión de la dueña, 12-dic-2026.
- **Nunca cortar la cabeza** de un animal: la cabeza entera (hocico, ojos y orejas) debe verse dentro de la slide, en fotos a sangre y en cada hueco del mosaico de portada. En slides de una foto también se puede usar `cara` en lugar de `encuadre`. Una foto 3:2 o 4:3 recortada a 4:5 solo deja ver ~53–60 % del ancho: ajustar `encuadre` (p. ej. `"12% center"` si la cabeza está a la izquierda). Si la cabeza ocupa más ancho del que cabe (primer plano lateral), cambiar de foto.
- **Solo animales en su hábitat natural**: nunca fotos de animales en la mano de una persona, en laboratorio, acuario, terrario, jaula o zoológico. Si no hay fotos silvestres con licencia, no se publica la especie (o se pide permiso a un fotógrafo, ver Fotos). Decisión de la dueña, 12-dic-2026.
- **Nunca usar fotos de animales muertos**, atropellados, inertes o con aspecto de estarlo (tendidos sin postura natural, ojos cerrados, cuerpo flácido), ni de excrementos, huellas o restos. Ante la duda, descartar la foto.
- Después de renderizar, mirar el mosaico (`herramientas/vista_previa.py`) comprobando ambas reglas antes de pasar el post a la cola.

## Estructura estándar de una especie (6 slides)
1. `portada` — foto + país/categoría + nombre común + nombre científico + gancho + "Desliza →"
2. `texto` "Dato curioso"
3. `mapa` "Dónde vive"
4. `texto` "Su hogar" (ecosistema)
5. `conservacion` — estado UICN con la escala LC→EX + amenaza principal
6. `cierre` "Por qué conservarla" + llamadas a la acción (guardar, compartir, seguir)
Otras plantillas del playbook (Mito vs realidad, Top 5, Adivina la especie) se arman con los mismos tipos de slide.

## Formato de `carrusel.json`
```json
{
  "especie": "Teporingo", "pais": "México", "idiomas": ["es"], "handle": "@americaendemica",
  "logo": "marca/logo.png",
  "slides": [
    {"tipo": "portada", "foto": "fotos/foto03.jpeg", "encuadre": "70% center",
     "etiqueta": "México · Especie endémica", "titulo": "El conejo que solo vive", "titulo2": "entre volcanes",
     "cientifico": "Teporingo · Romerolagus diazi", "credito": "Foto: … / iNaturalist (CC BY-NC)"},
    {"tipo": "texto", "foto": "…", "etiqueta": "Dato curioso", "texto": "…", "texto_en": "… (si es bilingüe)", "credito": "…"},
    {"tipo": "mapa", "mapa": "mapa.svg", "etiqueta": "Dónde vive", "titulo": "…", "texto": "…", "credito": "Ubicación según registros de GBIF.org"},
    {"tipo": "conservacion", "foto": "…", "estado": "EN", "etiqueta": "Estado de conservación", "texto": "…", "credito": "…"},
    {"tipo": "cierre", "foto": "…", "etiqueta": "Por qué conservarlo", "texto": "…", "cta": ["Guarda este post", "…"], "credito": "…"}
  ]
}
```
Portada de una especie: usar `titulo` (línea blanca) + `titulo2` (línea amarilla); `"invertido": true` cambia el orden de colores (ref. 02).
Campos traducibles: `etiqueta`, `titulo`, `titulo2`, `pais`, `texto`, `cta` → añadir `_en` o `_pt`. Con `idiomas: ["pt","en"]` el texto principal va en `*_pt` y la traducción en `*_en`.
Colores y tipografías: `plantillas/estilo.css` (variables `--acento`, `--f-titulo`, `--f-cuerpo`). Ejemplo completo: `contenido/mexico/conejo-zacatuche/`.
