---
name: investigador-formatos
description: Investiga qué formatos de carruseles funcionan mejor en Instagram en cuentas de naturaleza, biodiversidad, ciencia y datos curiosos (alto engagement), y los traduce a plantillas replicables para la cuenta de especies endémicas. Usar cuando se pida investigar referencias, analizar cuentas exitosas, buscar ideas de formato o actualizar el playbook de formatos.
---

# Investigador de formatos de Instagram

Objetivo: producir y mantener `investigacion/playbook-formatos.md`, un documento que el skill `disenador-carruseles` usa como base para diseñar.

## Limitación importante
Instagram no deja ver perfiles ni métricas sin iniciar sesión y prohíbe el scraping automatizado. Por eso la investigación combina:
1. **Búsqueda web** (WebSearch / web-fetch): artículos, estudios de engagement, rankings de cuentas de naturaleza, páginas públicas de las cuentas, notas de prensa, blogs de marketing de contenidos sobre carruseles.
2. **Material que aporta la dueña de la cuenta**: capturas de pantalla o enlaces de publicaciones en `marca/referencias/`. Leer cada imagen con la herramienta Read y analizarla.
3. **Métricas de nuestra propia cuenta** (cuando ya publiquemos): `python3 herramientas/ig_api.py posts 30` e `insights <media_id>` para ver qué formatos funcionan con nuestro público. Para cuentas ajenas, la skill `analista-viralidad` obtiene con la API oficial likes, comentarios, formato, nº de slides y vistas de reels: usar sus datos (`investigacion/datos/`) y su último informe.

Nunca inventar cifras de seguidores o likes. Si un dato no se pudo comprobar, escribir "sin verificar".

## Proceso
1. **Lista de cuentas de referencia** (15–25): mezcla de
   - grandes de naturaleza/ciencia (p. ej. National Geographic, NatGeo Wild, BBC Earth, WWF, Nature, ciencia divulgativa),
   - nicho especies/datos curiosos de animales (cuentas tipo "animal facts", "species of the day"),
   - latinoamericanas y caribeñas de biodiversidad (CONABIO, institutos de biodiversidad, ministerios de ambiente, ONGs locales, divulgadores científicos hispanohablantes).
   Para cada una registrar: usuario, tamaño aproximado (con fuente), idioma, tipo de contenido dominante.
2. **Analizar publicaciones top** (de cada cuenta o de las capturas): para cada formato anotar
   - tipo (carrusel / foto única), nº de slides,
   - estructura slide a slide (gancho → desarrollo → cierre/CTA),
   - texto del gancho de la portada (copiar literal),
   - tipografía (serif/sans, peso, mayúsculas), tamaño relativo del texto sobre la foto, uso de recuadros, degradados, etiquetas,
   - paleta de colores, posición del logo/usuario, presencia de crédito fotográfico,
   - estructura del caption (longitud, emojis, pregunta final, hashtags),
   - por qué crees que funciona (curiosidad, sorpresa, ranking, "¿sabías que…?", mito vs realidad, comparación de tamaño, mapa).
3. **Tendencias generales** de Instagram vigentes (proporción 4:5 de 1080×1350 px, número óptimo de slides, uso de "guardar"/"compartir" como métricas clave, SEO de captions). Citar fuente y fecha.
4. **Traducir a formatos propios**: proponer 5–8 plantillas para el nicho de especies endémicas, por ejemplo:
   - *Ficha de especie* (portada con foto + gancho → país/mapa → ecosistema → dato curioso → amenaza y estado UICN → por qué conservarla → CTA "guarda y comparte").
   - *¿Sabías que…?* (gancho = dato curioso).
   - *Solo vive aquí* (énfasis en el país y el mapa de distribución).
   - *Ranking / Top 5* endémicas de un país o ecosistema.
   - *Mito vs realidad* (ideal para especies temidas: boas, tarántulas, murciélagos).
   - *Adivina la especie* (slide 1 silueta/detalle, slide 2 respuesta).
   Para cada plantilla: estructura de slides, textos máximos por slide (nº de palabras), tipo de foto necesaria y ejemplo aplicado a una especie real del Excel.
5. **Calendario sugerido**: con 2 publicaciones al día, proponer rotación de formatos y alternancia de países.

## Entregable
Escribir `investigacion/playbook-formatos.md` con secciones: Resumen ejecutivo · Cuentas analizadas (tabla) · Patrones que funcionan · Plantillas propias (con slide a slide) · Captions y hashtags · Calendario · Fuentes (con enlaces y fecha de consulta).
Si ya existe, actualizarlo en lugar de reescribirlo y añadir al final un registro de cambios con la fecha.
