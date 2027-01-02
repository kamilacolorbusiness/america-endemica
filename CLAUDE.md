# Proyecto: cuenta de Instagram de especies endémicas de América

Cuenta de divulgación sobre **especies endémicas** de países de América (prioridad: Latinoamérica y el Caribe).
Cada publicación muestra: la especie, el país, su ecosistema, un dato curioso y por qué es importante conservarla.

## Decisiones de la dueña (11-dic-2026)
- **Contenido:** especies endémicas, nativas y emblemáticas (flores, aves y árboles nacionales). La portada indica la categoría correcta. Se pueden añadir especies nuevas.
- **Objetivo:** proyecto personal; con una comunidad grande se venderán **libros para colorear para niños** sobre las especies de cada país. Por eso se cuida la licencia de las fotos (futuro uso comercial).
- **Público:** público general de todo el continente americano.
- **Idiomas:** países hispanohablantes → español; países anglófonos → español + inglés (slides y caption); Brasil → portugués + inglés. Idioma principal de la cuenta: español, luego inglés.
- **Países:** ahora México y República Dominicana. Después, el resto de Latinoamérica por riqueza de especies endémicas y emblemáticas. Al final, Norteamérica.
- **Estilo:** inspirado en National Geographic (ver `marca/guia-estilo.md`), simple y entretenido. Tono cercano y educativo. Incluir siempre el estado de conservación y el mapa.
- **Formatos:** además de una especie de un país, carruseles que combinan varias especies por grupo (mamíferos, reptiles, acuáticos, flores…), país y región (Caribe, Centroamérica, Latinoamérica…), con todas las combinaciones que tengan sentido.
- **Diseño:** paleta del logo (crema, verdes, amarillos) en fondos y elementos; las letras mantienen su color. En el mapa, el país va con los colores de su bandera y un pin amarillo marca dónde vive la especie. Sin numeración de slides. La raya amarilla de las etiquetas solo va en las portadas. **Nunca cortar la cabeza de los animales** y **nunca usar fotos de animales muertos** (ni que lo parezcan). Portadas de varios países: mosaico de fotos con el rostro de cada animal centrado, sin cantidad de especies/territorios ni nombres de países.
- **Solo carruseles** (los reels se descartaron). Calidad máxima de letras e imágenes: render a 2x, JPEG 95 sin submuestreo de color, y ninguna foto ampliada para cubrir la slide.
- **Publicación:** 10:00 y 18:00 (hora MT, America/Denver). **Los carruseles se generan siempre con 2 días de antelación** y se envía una notificación a la dueña para revisarlos; solo se publican los que estén aprobados. **Nunca publicar carruseles duplicados** (el publicador lo comprueba contra la cola y contra los posts de la cuenta antes de publicar; una sola tarea de publicación, desde la rama `main`). **Recordatorio 1 hora antes** de cada publicación (≈8:42 y 16:42 MT) con la vista previa y el caption de los posts pendientes de aprobar, para no perder ninguna hora pautada. Los **5 primeros posts los aprueba la dueña**; después, publicación automática solo cuando ella dé el visto bueno.
- **Comunidad:** responder automáticamente comentarios propios y DMs. Nada de interacción automática en cuentas ajenas; Claude sugiere a quién seguir y cómo interactuar a mano.
- **Cuenta:** @americaendemica (id 17841471364333355), cuenta Business, sin página de Facebook. **Conectada el 12-dic-2026** con el inicio de sesión unificado de Meta: portafolio comercial "América Endémica" + usuario del sistema `claude-publicador`; API en `graph.facebook.com`, token guardado como secreto del entorno (no caduca). Ver `docs/guia-conexion-instagram.md`.

## Fuente de datos
- `datos/especies.xlsx` — una hoja por país (hoy: `México`, `República Dominicana`).
  Columnas: `Ecosistema | Especie | Dato curioso | Fun Fact (English) | Fuente | Validación externa | Validación documental`.
  La columna `Especie` tiene el formato `Nombre común (Nombre científico)`.
- Original en Google Drive: "Final_Especies_Endemicas_Mexico_RD (2).xlsx". **Nunca sobrescribir el original**; los resultados de verificación van a `datos/especies_verificadas.xlsx`.

## Flujo de trabajo (skills en `.claude/skills/`)
0. `equipo-contenido` → dirige el ciclo semanal (medir → decidir → planificar → producir → difundir) y coordina las demás skills y los agentes de `.claude/agents/`: `analista-crecimiento`, `guionista-ganchos`, `editor-calidad` y `difusion-comunidad`. Métricas con `python3 herramientas/metricas.py` → `metricas/`
1. `investigador-formatos` → investiga formatos que funcionan en Instagram → `investigacion/playbook-formatos.md`
2. `verificador-datos` → comprueba endemismo, nombre científico, dato curioso y estado UICN → `datos/especies_verificadas.xlsx`
3. `planificador-contenido` → catálogo de especies + combinaciones (especie, grupo, país, región) + calendario → `datos/catalogo.csv`, `contenido/plan/`
4. `disenador-carruseles` → diseña carruseles de una especie (`contenido/<pais>/<slug>/`) o de varias especies (`contenido/regional/<slug>/`). Solo especies verificadas
5. `optimizador-perfil` → bio, destacados, captions y hashtags → `marca/perfil.md`, `caption.md` de cada post
6. `publicador-instagram` → publica 2 veces al día desde `publicacion/cola.csv`
7. `community-manager` → responde comentarios y DMs, prepara la interacción con otras cuentas

## Archivos de marca
- `marca/guia-estilo.md` — tipografías, colores, tono de voz (la escribe el diseñador a partir de las referencias).
- `marca/referencias/` — capturas de publicaciones que a la dueña de la cuenta le gustan como referencia visual.
- `marca/perfil.md` — bio, nombre, destacados, hashtags base.

## Reglas del proyecto
- **Fotos:** preferir CC0 / CC BY / CC BY-SA (iNaturalist, Wikimedia Commons, GBIF). Se admite CC BY-NC mientras la cuenta no venda nada (marcar el post). Fotos de Google solo si la página de origen indica una licencia reutilizable o hay permiso del autor. Siempre acreditar al autor en la slide donde aparece su foto (y en `fuentes.md`). **Nunca poner los créditos de las fotos en el caption.**
- **Datos:** no publicar una especie cuyo endemismo o dato curioso no esté verificado con al menos una fuente institucional o científica.
- **Idioma:** español como idioma principal; el `Fun Fact (English)` puede ir en el caption para alcance internacional.
- **Credenciales:** los tokens de Instagram/Meta van en variables de entorno o en los secretos del entorno, nunca en archivos del proyecto.
- **Instagram:** respetar las Condiciones de uso de Instagram. No automatizar "me gusta", follows ni comentarios en cuentas ajenas (riesgo de bloqueo de la cuenta); eso se prepara como borrador y lo hace una persona.
