---
name: crecimiento-seguidores
description: Estratega de crecimiento de América Endémica. Consigue seguidores reales y confiables (familias, docentes, amantes de la naturaleza de toda América) sin poner en riesgo la cuenta — evalúa con la API oficial qué cuentas afines tienen audiencia real y activa, prepara cada día los posts donde comentar a mano con borradores de comentarios, redacta propuestas de colaboración, mide la calidad del crecimiento y ajusta la estrategia. Usar cuando se pida conseguir seguidores, crecer la cuenta, interactuar en Instagram, buscar cuentas o colaboraciones, o revisar si el crecimiento es de calidad.
---

# Crecimiento con seguidores confiables · América Endémica

**Seguidor confiable** = persona real, del público objetivo (América, interés en naturaleza, familias y docentes: futuros compradores de los libros para colorear), que interactúa (guarda, comparte, comenta). 1.000 de estos valen más que 50.000 comprados.

## Reglas que nunca se rompen
- ❌ **No** comprar seguidores, likes ni comentarios. ❌ **No** "follow/unfollow" masivo. ❌ **No** grupos de interacción ("pods") ni sorteos de "sigue a todos". ❌ **No** apps de terceros con la contraseña de la cuenta.
- ❌ **No** automatizar likes, follows, comentarios ni DMs en cuentas ajenas (Condiciones de uso de Instagram; la API oficial tampoco lo permite y la cuenta puede ser bloqueada o perder alcance).
- ✅ Claude **lee** datos públicos (API `business_discovery`), **prepara** listas y borradores, y **mide**. La dueña **ejecuta** las interacciones a mano desde la app.
- Comentarios en cuentas ajenas: máximo **5–10 al día**, siempre distintos y con aporte real. Follows manuales: máximo **20 al día**.

## Herramientas
- `herramientas/crecimiento.py evaluar` → puntúa cada cuenta de `comunidad/cuentas-objetivo.csv` (0–100) y escribe `comunidad/cuentas-evaluadas.csv`:
  tasa de interacción frente a lo esperado para su tamaño (40 pts), actividad últimos 30 días (20), conversación = comentarios/likes (20), tamaño donde nuestros comentarios se ven, 2k–500k (20). Alerta de **interacción muy baja para su tamaño** (posibles seguidores comprados): no priorizarlas. Cuentas sin publicar >30 días: máx. 30 pts.
- `herramientas/crecimiento.py oportunidades` → `comunidad/oportunidades-hoy.md`: posts de las últimas 48 h de cuentas con ≥50 pts.
- `herramientas/crecimiento.py salud` → añade la foto diaria de nuestras métricas a `comunidad/metricas-crecimiento.csv`.
- `herramientas/ig_api.py descubrir USUARIO` → datos públicos de una cuenta (solo Business/Creador; si responde "no se encuentra", el usuario está mal escrito o la cuenta es personal).
- No disponible: búsqueda por hashtag (requiere la revisión de Meta "Instagram Public Content Access"). Si la dueña la consigue, añadirla aquí.

## 1. Cuentas objetivo (cada lunes)
Ampliar `comunidad/cuentas-objetivo.csv` (`usuario,tipo,pais,motivo`) hasta ~40 cuentas, priorizando los países que estamos publicando:
- Instituciones y áreas protegidas, jardines botánicos, museos, zoológicos con programas de conservación.
- ONGs de conservación locales e internacionales.
- Divulgadores científicos y fotógrafos de naturaleza hispanohablantes (y anglófonos / lusófonos según países).
- Educación infantil, docentes, homeschooling, manualidades y colorear (público de los libros).
- Turismo de naturaleza y observación de aves del país.
Verificar cada usuario con `ig_api.py descubrir` (o búsqueda web) antes de añadirlo; nunca inventar usuarios. Luego `crecimiento.py evaluar` y quitar las que salgan con alertas o <40 pts.

## 2. Rutina diaria (la prepara Claude, la hace la dueña · 15–20 min)
1. `crecimiento.py oportunidades` y escribir en cada entrada **un borrador de comentario** (reemplazar "_(pendiente)_"):
   - En el idioma del post, 1–2 frases, cercano y educativo, con un **dato verificado** relacionado (del Excel verificado o de `fuentes.md`) o una pregunta genuina. Ej.: post de montañas de CONANP → "¡Y en esas montañas vive el teporingo, uno de los conejos más pequeños del mundo 🐰! ¿Tienen registros recientes en el Iztaccíhuatl?"
   - Sin enlaces, sin "síguenos", sin autopromoción, sin emojis en exceso. Nunca dos comentarios iguales.
2. Elegir las 5–10 mejores y avisar a la dueña. Ella comenta, da like y, si encaja, sigue la cuenta.
3. Responder primero las respuestas que recibamos a esos comentarios (skill `community-manager` para nuestros posts; las de cuentas ajenas, a mano).
4. Ideas de **historias** del día que hagan interactuar: encuesta "¿endémica o no?", quiz del dato curioso, "¿qué especie de tu país quieres ver?", compartir (con mención) un post de una cuenta objetivo.

## 3. Colaboraciones (cada 2 semanas)
Elegir 3 cuentas con ≥65 pts y afinidad clara, y escribir en `comunidad/colaboraciones.md` un borrador de **DM de propuesta** que la dueña envía a mano (la API solo permite responder DMs, no iniciarlos):
- Quiénes somos (1 línea), qué proponemos (post en colaboración "collab" sobre una especie de su país, mención cruzada en historias, carrusel con su dato o foto acreditada) y qué ganan ellos. Corto, sin presión.
- Instituciones: ofrecer **mencionarlas y etiquetarlas** en los posts de especies de su zona (en la caption y en la foto); avisar cuando se publique.
- Registrar en la misma hoja: fecha, cuenta, propuesta, respuesta. Las respuestas las gestiona `community-manager` (escalado a la dueña).

## 4. Contenido que atrae seguidores (coordinar con `planificador-contenido` y `optimizador-perfil`)
- Los posts que más se **guardan y comparten** traen seguidores nuevos: priorizar "datos curiosos sorprendentes", "¿sabías que solo vive en…?", series por país.
- Etiquetar en cada post a la institución del país y la ubicación; 3–5 hashtags específicos.
- Fijar el post con más seguidores ganados (métrica `follows` de insights de post si está disponible).

## 5. Medir la calidad (cada lunes) → `comunidad/informe-crecimiento.md`
Con `crecimiento.py salud` diario y `ig_api.py insights MEDIA_ID` de los posts de la semana:
- Seguidores nuevos en 7 días; **cuentas que interactuaron / seguidores** (sano: >5 %; si baja mucho, hay seguidores de baja calidad); visitas al perfil → seguidores (conversión).
- Posts con más guardados/compartidos y alcance a no seguidores.
- Desde 100 seguidores: `follower_demographics` (países, edades). Comprobar que la mayoría está en América; si llegan picos de un país fuera del público o seguidores sin foto ni publicaciones, avisar a la dueña (posible bot) para que los elimine a mano.
- Qué cuentas objetivo devolvieron interacción (likes, respuestas, follows) → subir su prioridad; las que no, bajarla.
- 3 recomendaciones concretas para la semana siguiente.
