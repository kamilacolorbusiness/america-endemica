# Guía de estilo · América Endémica

Referencias en `marca/referencias/` (capturas enviadas por la dueña, 10-dic-2026).

## Qué tomamos de cada referencia
| # | Referencia | Lo que copiamos | Uso en nuestra cuenta |
|---|---|---|---|
| 01 | NatGeo, lobo ("The Hidden Ways Wolves…") | Primer plano a sangre, degradado oscuro abajo, título centrado en 2 líneas: **blanco + amarillo**, sans humanista en negrita, sombra suave, logo abajo a la derecha | **Portada estándar** de cada carrusel de una especie |
| 02 | NatGeo, venado B/N ("Why Photography Matters…") | Igual que 01 pero con colores invertidos (**amarillo + blanco**) y foto en blanco y negro | Portada para temas de amenaza/extinción o historias serias (`"invertido": true`) |
| 03 | SEP / aprende.mx, "Flores endémicas de México" | Infografía con mapa del país y varias especies ilustradas, paleta cálida, títulos en sans condensada sobre cintas | Inspiración de paleta cálida (los estilos de portada collage/infografía se probaron y se **descartaron**) |
| 04 | @annagoezoutside, "The most critically endangered species" | Collage de animales recortados sobre fondo crema + título serif grande | Descartado como portada |
| 05 | @conservation_kate, "conservation terms you should know" | Foto + título serif grueso en crema, una palabra en cursiva subrayada, "part three" | **Series educativas** recurrentes (p. ej. "palabras de conservación que deberías conocer", "parte 2") |

## Sistema visual
- **Formato:** solo carruseles, 1080×1350 (4:5). Render a 2x y reducción Lanczos; JPEG calidad 95 sin submuestreo de color; fotos de fondo de al menos 1080×1350 reales (sin ampliar).
- **Tipografías (Google Fonts, gratuitas):**
  - Títulos y texto: **Lato** (700 títulos, 900 subtítulos, 400 texto). Equivalente libre del aire de National Geographic.
  - Series y listas (ref. 04 y 05): **Fraunces** 800, con una palabra en cursiva.
- **Colores de marca** (extraídos de `marca/logo.png`, el jaguar): se usan en **fondos y elementos** (velos sobre las fotos, líneas, etiquetas, chips, escala UICN, pins), nunca para cambiar el color de las letras.
  - Crema `#FDF6ED` (fondo principal de slides sin foto, p. ej. el mapa) · crema cálida `#FDE9B9` · crema oscura `#F1E4CC` (países vecinos en el mapa)
  - Verde `#2B691B` · verde oscuro `#17400F` · velo verde noche `rgb(14,36,10)` sobre las fotos
  - Amarillo `#FEB316` · ámbar `#F29F0D` (pins y elementos destacados) · marrón `#37230E` (contornos)
  - Rojo hibisco `#D8402A` solo para detalles puntuales
- **Letras:** blanco y amarillo de titular `#FFD100` (estilo National Geographic); sobre fondo crema, marrón `#37230E` para que se lea.
- **Mapa:** fondo crema, el país (o países) relleno con los **colores de su bandera**, contorno marrón, y un **pin amarillo** (`marca/icono-ubicacion.png`) en el punto exacto donde vive la especie. En mapas de varias especies, el pin lleva el número de la especie.
- **Sin numeración de slides.**
- **Logo:** `marca/logo.png`, en círculo crema con borde amarillo: abajo a la derecha en la portada y grande en la slide de cierre. En las demás slides, mini logo + usuario @ abajo a la izquierda.
- **Créditos de foto:** siempre visibles, pequeños, abajo.
- **No usar:** el rectángulo amarillo, el logo ni el nombre de National Geographic (son marcas registradas). Tomamos el estilo, no la identidad.

## Tono de voz
Cercano pero educativo. Frases cortas. Primero la sorpresa (dato curioso), luego la explicación y al final el porqué de la conservación, sin dramatismo excesivo. Tutear al lector. Vocabulario que entienda un niño de 10 años. Emojis solo en el caption, máximo 1 por párrafo.

## Fórmulas de título de portada (2 líneas: blanca + amarilla)
- "El conejo que solo vive / **entre volcanes**"
- "La serpiente más grande / **de La Hispaniola**"
- "Por qué este pájaro / **es clave para el bosque**"
- Portadas de varias especies: sin cantidades ni nombres de países: "Mamíferos endémicos de Latinoamérica"


## Fotos de animales
- La cabeza del animal siempre completa dentro de la slide (nunca cortada por el borde ni por el encuadre).
- Nunca animales muertos o que lo parezcan; tampoco excrementos, huellas o restos.
- Portadas de varias especies/países: mosaico de fotos (`portada-lista`) con el rostro de cada animal centrado, sin conteos ni nombres de países.
- La raya amarilla junto a las etiquetas ("DATO CURIOSO", "POR QUÉ CONSERVARLO"…) **solo va en las portadas** (una a cada lado de la etiqueta). Nunca en las demás slides.
