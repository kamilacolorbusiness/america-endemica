# Cuentas para etiquetar y mencionar

Cuentas verificadas (existen y son públicas; comprobado con `ig_api.py descubrir` el 12-dic-2026).
En cada post: **etiquetar en la foto** (archivo `etiquetas.json` del post) y **mencionar en el caption** a 1–3 cuentas relacionadas con la especie. Instagram les avisa y a menudo lo comparten en historias.

| Cuenta | Quién es | Etiquetar en |
|---|---|---|
| @conabiomx | CONABIO (México) | todas las especies de México |
| @conanp_mx | Áreas Naturales Protegidas (México) | especies que viven en un ANP |
| @wwf_mexico | WWF México | especies amenazadas o emblemáticas de México (monarca, vaquita, ajolote…) |
| @profepa_mx | Procuraduría Federal de Protección al Ambiente | especies traficadas (reptiles, aves, cactus) |
| @inaturalistmx | Naturalista / iNaturalist México | cuando la foto viene de iNaturalist México |
| @ambienterd | Ministerio de Medio Ambiente (RD) | todas las especies de República Dominicana |
| @grupojaragua | Grupo Jaragua (ONG, RD) | reptiles, iguanas, aves y flora del suroeste de RD |
| @jardinbotanicord | Jardín Botánico Nacional (RD) | plantas, árboles y flores de RD |
| @birdscaribbean | BirdsCaribbean | aves del Caribe |

Reglas: máximo 3 etiquetas por slide y 5 por post; nunca etiquetar a fotógrafos sin su permiso (el crédito va escrito en la slide); no etiquetar cuentas que no tengan relación con la especie.
**Colaboraciones ("collab")**: el campo `colaboradores` de `etiquetas.json` envía una invitación a co-publicar. Usarlo solo con cuentas que hayan aceptado colaborar (la dueña lo confirma antes).

Formato de `etiquetas.json`:
```json
{"etiquetas": [{"slide": 1, "usuario": "conabiomx", "x": 0.5, "y": 0.85}], "colaboradores": []}
```
