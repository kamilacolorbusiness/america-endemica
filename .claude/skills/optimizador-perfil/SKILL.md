---
name: optimizador-perfil
description: Optimiza la cuenta de Instagram América Endémica para crecer — nombre y bio, enlace, destacados, fijados, captions de cada post, hashtags y SEO de Instagram — tomando como referencia cuentas exitosas del nicho de naturaleza y biodiversidad. Usar cuando se pida mejorar el perfil o la bio, escribir o revisar captions, elegir hashtags, o analizar qué está funcionando en la cuenta.
---

# Optimizador de perfil y captions · América Endémica

Objetivo de negocio: crecer con público general de toda América para, más adelante, vender **libros para colorear para niños** sobre especies de cada país. Todo lo que se escriba debe construir confianza (datos verificados) y comunidad (familias, docentes, amantes de la naturaleza).

## 1. Perfil (`marca/perfil.md`)
Investigar 10–15 cuentas de referencia (ver `investigacion/playbook-formatos.md`) y proponer:
- **Nombre visible** (campo "Nombre", cuenta para la búsqueda): p. ej. `América Endémica | Especies de América` (palabras clave: especies, fauna, flora, naturaleza, biodiversidad).
- **Bio** (≤150 caracteres), 3–4 opciones. Debe decir qué es, para quién y qué gana el que sigue. Bilingüe corta si cabe. Ejemplo: `🌎 Especies únicas de cada país de América` / `🦎 Una especie nueva cada día · ES/EN` / `🎨 Pronto: libros para colorear`.
- **Enlace**: al principio, lista de espera de los libros para colorear (formulario gratuito) o un link-in-bio; nunca dejarlo vacío una vez exista algo.
- **Destacados** (historias destacadas) por país con portada de bandera/silueta: México, Rep. Dominicana, … + "Conservación" + "Libros".
- **3 publicaciones fijadas**: presentación de la cuenta, el post con mejor rendimiento y (cuando exista) el de los libros.
- Categoría de la cuenta Business: "Educación" o "Ciencia, tecnología e ingeniería"; activar botón de contacto por email.

Los cambios de perfil los hace la dueña en la app (la API no permite editar la bio): entregar el texto listo para copiar.

## 2. Captions (`contenido/<pais>/<slug>/caption.md`)
Estructura:
1. **Gancho** (1 línea, ≤ 125 caracteres, es lo que se ve sin "más"): pregunta o dato sorprendente + 1 emoji del animal.
2. 2–4 párrafos cortos: dato curioso → dónde vive → amenaza → por qué conservarla. Lenguaje claro, que un niño de 10 años entienda y un adulto disfrute.
3. **Pregunta para comentar** ("¿Lo conocías?", "¿Qué otra especie de tu país quieres ver?").
4. **Una sola CTA, concreta y distinta en cada post**: "Envíaselo a alguien de Bayahibe 💚". No repetir "Guárdalo y compártelo con alguien que ame la naturaleza" (ver `investigacion/playbook-formatos.md`).
5. Bilingüe según el país (ver tabla de idiomas en `disenador-carruseles`): bloque en español, línea separadora `—`, bloque 🇺🇸/EN o 🇧🇷/PT.
6. **Sin créditos de fotos en el caption** (decisión de la dueña): el autor y la licencia de cada foto van solo en la slide donde aparece la foto (y en `fuentes.md`).
7. **Fuentes**: `📚 Fuentes: UICN, CONANP` (cortas).
8. **Hashtags**: 3–5 al final, específicos y relevantes (Instagram recomienda pocos y relevantes): 1 de la especie (#teporingo), 1 del país (#faunamexicana / #faunadominicana), 1–2 del nicho (#especiesendemicas #biodiversidad), 1 de marca (#AmericaEndemica). Rotar; no repetir el mismo bloque en todos los posts.
9. SEO: incluir nombre común, nombre científico y país en texto normal (Instagram indexa el caption).

## 3. Revisión de rendimiento (semanal)
Con `python3 herramientas/ig_api.py posts 30` e `insights <media_id>` (requiere la conexión de `docs/guia-conexion-instagram.md`): tabla de alcance, guardados, compartidos, comentarios por post; identificar qué formato, país, tipo de especie y hora funcionan mejor; proponer 3 cambios concretos y actualizar `investigacion/playbook-formatos.md` (registro de cambios).
