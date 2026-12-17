---
name: publicador-instagram
description: Gestiona la cola de publicación de América Endémica y publica carruseles en Instagram mediante la API oficial, dos veces al día (10:00 y 18:00). Controla las aprobaciones, sube las imágenes a una URL pública y registra cada publicación. Usar cuando se pida publicar, programar, aprobar posts, revisar la cola o configurar la publicación automática.
---

# Publicador de Instagram · América Endémica

Archivos:
- `publicacion/cola.csv` — `id, fecha_hora, pais, slug, formato, estado, permalink, notas`
- `publicacion/config.json` — zona horaria, horarios (`10:00`, `18:00`), modo de aprobación, `img_base_url`
- `publicacion/registro.log` — historial
- Script: `.claude/skills/publicador-instagram/scripts/publicar_siguiente.py` (usa `herramientas/ig_api.py`)
- Requisitos de conexión: `docs/guia-conexion-instagram.md`

## Calendario y antelación (regla de la dueña)
- Cada día, una tarea programada genera los **2 carruseles de dentro de 2 días** (10:00 y 18:00 MT), los deja en `borrador` en la cola y envía a la dueña una notificación (SendUserFile con `status: proactive`) con la vista previa de cada uno y su caption, para que los apruebe o pida cambios.
- Las tareas de las 10:00 y 18:00 MT publican solo posts `aprobado` cuya hora ya llegó. Si a esa hora el post sigue en `borrador`, no se publica y se le recuerda a la dueña que está pendiente de revisión.

## Estados
`borrador` → (aprobación) → `aprobado` → `publicado` | `error`

## Regla de aprobación
- Mientras `config.json` tenga `"aprobacion_manual": true`, **solo la dueña de la cuenta** pasa un post a `aprobado`, diciéndolo explícitamente en el chat ("apruebo el post 3"). Antes de pedir aprobación, enseñarle las slides (mosaico de vista previa) y el caption completo.
- Al aprobar, sumar 1 a `posts_aprobados_manualmente`. Cuando llegue a `posts_para_autonomia` (5), **preguntar** si quiere activar la publicación automática; solo con su "sí" explícito cambiar `aprobacion_manual` a `false`.
- Con `aprobacion_manual: false`, los posts que el diseñador termina y revisa visualmente pasan directamente a `aprobado`. Aun así, **nunca** aprobar automáticamente: posts con dudas de verificación (⚠️), fotos sin licencia clara o temas sensibles.

## Programar
- Asignar `fecha_hora` a los posts en orden, rellenando los huecos de 10:00 y 18:00 (zona de `config.json`).
- Alternar países y formatos según `investigacion/playbook-formatos.md`. No poner dos posts seguidos del mismo país si hay alternativa.
- Mantener al menos **6 posts aprobados** (3 días) por delante. Si quedan menos, avisar y pedir al diseñador más contenido.

## Publicar
1. Las imágenes tienen que estar accesibles por HTTPS público: hacer commit y push de `contenido/<pais>/<slug>/slides/` al repositorio público de medios configurado en `img_base_url`, y comprobar con `curl -I` que una URL responde 200 antes de publicar.
2. Ensayo: `python3 .claude/skills/publicador-instagram/scripts/publicar_siguiente.py --simular`
3. Publicar: el mismo comando sin `--simular`. Muestra el enlace al post.
4. Si falla: el post queda en `error` con el mensaje. Errores típicos: token revocado o sin permisos (comprobar con `python3 herramientas/ig_api.py permisos`; si falla, la dueña genera otro en Usuarios del sistema → claude-publicador), URL de imagen no pública, imagen no JPEG o con proporción fuera de 4:5–1.91:1, límite diario de la API (`ig_api.py limite`).
5. Después de publicar, hacer commit de `cola.csv` y `registro.log`.

## Automatización 2 veces al día
Una tarea programada de Claude (scheduled task) a las 10:00 y a las 18:00 abre una sesión nueva en la nube con el repositorio del proyecto y ejecuta esta skill: publicar el siguiente post aprobado, hacer commit y, si la cola está baja, avisar. El token de Instagram se guarda como secreto del entorno para `graph.facebook.com` (token de usuario del sistema del portafolio "América Endémica", no caduca), nunca en el repositorio.

## Nunca publicar duplicados (regla de la dueña, 15-dic-2026)
- `publicar_siguiente.py` comprueba antes de publicar que el slug no esté ya `publicado` en la cola y que en los últimos 50 posts de la cuenta no haya uno con la misma primera línea del caption ni con el mismo nombre científico. Si lo hay, no publica, marca el post como `duplicado` y sale con código 2: avisar a la dueña.
- Solo debe existir **una** tarea programada de publicación, que trabaja en la rama `main`. Antes de crear otra, revisar las existentes (list_triggers).
- Al planificar (`planificador-contenido`), no elegir especies o combinaciones que ya estén publicadas.

## Recordatorio antes de cada publicación (regla de la dueña, 17-dic-2026)
- Una tarea programada avisa a la dueña ~1 hora antes de las 10:00 y de las 18:00 (MT) con la vista previa y el caption del post de esa franja si sigue en `borrador`, más la lista de los demás pendientes.
