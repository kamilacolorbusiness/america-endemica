# Guía: conectar @americaendemica con Claude (hecho el 12-dic-2026)

Desde octubre de 2026 Meta ya no ofrece "API con inicio de sesión de Instagram" a las apps nuevas: ahora se usa el
**inicio de sesión unificado**, que exige un **portafolio comercial**. No hace falta página de Facebook.
Estos son los pasos que funcionaron (por si hay que repetirlos o generar otro token).

## Datos de la conexión (no son secretos)
- Cuenta de Instagram: @americaendemica · id `17841471364333355`
- Portafolio comercial: "América Endémica" · id `1742072034275980`
- App de Meta: "America Endemica Publisher" · id `1739574077869933`
- Usuario del sistema: `claude-publicador` (Administrador)
- API: `https://graph.facebook.com/v23.0` (también en `publicacion/config.json`)

## Pasos
1. **Instagram**: cuenta profesional (Empresa). En *Mensajes y respuestas a historias → Controles de mensajes → Herramientas conectadas*, activar **Permitir el acceso a los mensajes**.
2. **Cuenta de desarrolladora** en developers.facebook.com (requiere verificar el celular; si el SMS no llega, agregar primero el número en *Centro de cuentas → Información de contacto*).
3. **App** en *Mis apps → Crear app*, caso de uso **"Administrar mensajes y contenido en Instagram"**. No usar "Agregar a la revisión de la app".
4. **Portafolio comercial**: desde la app (*Configuración de la app → Básica*) o business.facebook.com. Nombre "América Endémica".
5. **Instagram en el portafolio**: business.facebook.com/settings → *Cuentas → Cuentas de Instagram → Agregar*. No vincular a la página Studyingwithkam.
6. **App en el portafolio**: *Cuentas → Apps → Agregar → Conectar un identificador de app* → `1739574077869933`.
7. **Usuario del sistema**: *Usuarios → Usuarios del sistema → Agregar* (`claude-publicador`, Administrador) → *Asignar activos*: la app y @americaendemica con **control total**.
8. **Token**: en el usuario del sistema → *Generar token* → app America Endemica Publisher, caducidad **Nunca**, permisos:
   `instagram_basic`, `instagram_content_publish`, `instagram_manage_comments`, `instagram_manage_messages`, `instagram_manage_insights`, `business_management`.
9. **Guardar el token**: Claude abre un formulario seguro y lo guarda como secreto del entorno para `graph.facebook.com`.
   ⚠️ Nunca pegar el token en el chat, en el Excel ni en archivos.

## Comprobar
`python3 herramientas/ig_api.py yo` (usuario y seguidores) · `python3 herramientas/ig_api.py permisos` · `python3 herramientas/ig_api.py limite`

## Problemas frecuentes
- *Error de permisos o token inválido*: generar otro token (paso 8) y guardarlo de nuevo con el formulario seguro.
- *Error de imagen al publicar*: la imagen debe estar en una URL pública HTTPS y ser JPEG.
- *DMs que no llegan*: con el inicio de sesión unificado, Meta todavía tiene fallos con los avisos de mensajes nuevos en apps recientes; si pasa, usar respuestas automáticas de Meta Business Suite.
