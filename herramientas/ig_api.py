#!/usr/bin/env python3
"""Cliente mínimo de la API de Instagram (inicio de sesión unificado de Meta).

Desde oct-2026 Meta ya no ofrece "Instagram Login" a apps nuevas: se usa el portafolio
comercial "América Endémica" + un usuario del sistema (claude-publicador) cuyo token
no caduca. La API está en graph.facebook.com y usa el id de la cuenta de Instagram.
No hace falta página de Facebook (ver docs/guia-conexion-instagram.md).

Credenciales: el token está guardado como secreto del entorno para graph.facebook.com
(el proxy lo inyecta como Authorization: Bearer). Nunca escribirlo en archivos.
Fuera de la nube se puede usar la variable IG_ACCESS_TOKEN.
  IG_USER_ID        id de la cuenta (por defecto, instagram_id de publicacion/config.json)
  IG_API_VERSION    por defecto v23.0

Uso por línea de comandos:
  python3 herramientas/ig_api.py yo
  python3 herramientas/ig_api.py permisos
  python3 herramientas/ig_api.py publicar-carrusel "<caption.txt>" URL1 URL2 ...
  python3 herramientas/ig_api.py posts [n]
  python3 herramientas/ig_api.py comentarios MEDIA_ID
  python3 herramientas/ig_api.py responder-comentario COMMENT_ID "texto"
  python3 herramientas/ig_api.py conversaciones
  python3 herramientas/ig_api.py mensajes CONVERSATION_ID
  python3 herramientas/ig_api.py enviar-dm IGSID "texto"
  python3 herramientas/ig_api.py limite
  python3 herramientas/ig_api.py insights MEDIA_ID
  python3 herramientas/ig_api.py descubrir USUARIO [n_posts]   (solo cuentas Business/Creador)
  python3 herramientas/ig_api.py insights-cuenta
"""
import json
import os
import sys
import time

import requests

VERSION = os.environ.get("IG_API_VERSION", "v23.0")
BASE = f"https://graph.facebook.com/{VERSION}"
CONFIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "publicacion", "config.json")


class IGError(RuntimeError):
    pass


def _headers():
    tok = os.environ.get("IG_ACCESS_TOKEN")
    # Si no hay token en el entorno se asume que el proxy de la sesión lo inyecta.
    return {"Authorization": f"Bearer {tok}"} if tok else {}


def _req(method, path, **params):
    url = path if path.startswith("http") else f"{BASE}/{path.lstrip('/')}"
    for intento in range(4):
        r = requests.request(method, url, headers=_headers(),
                             params=params if method == "GET" else None,
                             data=params if method != "GET" else None, timeout=60)
        if r.status_code in (429, 500, 502, 503) and intento < 3:
            time.sleep(5 * (intento + 1))
            continue
        try:
            data = r.json()
        except ValueError:
            raise IGError(f"{r.status_code}: {r.text[:300]}")
        if r.status_code >= 400 or "error" in data:
            raise IGError(json.dumps(data.get("error", data), ensure_ascii=False))
        return data
    raise IGError("demasiados reintentos")


def user_id():
    if os.environ.get("IG_USER_ID"):
        return os.environ["IG_USER_ID"]
    with open(CONFIG, encoding="utf-8") as f:
        return json.load(f)["instagram_id"]


def yo():
    return _req("GET", user_id(), fields="id,username,name,followers_count,follows_count,media_count,profile_picture_url")


def permisos():
    return _req("GET", "me/permissions")["data"]


# ---------- Publicación ----------

def _esperar_contenedor(cid, max_s=300):
    t0 = time.time()
    while time.time() - t0 < max_s:
        st = _req("GET", cid, fields="status_code,status")
        if st.get("status_code") == "FINISHED":
            return
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            raise IGError(f"contenedor {cid}: {st}")
        time.sleep(5)
    raise IGError(f"contenedor {cid} no terminó en {max_s}s")


def publicar_carrusel(urls, caption, etiquetas=None, colaboradores=None):
    """urls: 2-10 URLs públicas HTTPS de imágenes JPEG (1080x1350 recomendado).
    etiquetas: {indice_slide (0..n-1): [{"username": "...", "x": 0.5, "y": 0.9}, ...]}  (personas etiquetadas en la foto)
    colaboradores: ["usuario", ...] (máx. 3): invitación a post en colaboración; la otra cuenta debe aceptar."""
    if not 2 <= len(urls) <= 10:
        raise IGError("un carrusel necesita entre 2 y 10 imágenes")
    etiquetas = etiquetas or {}
    uid = user_id()
    hijos = []
    for i, u in enumerate(urls):
        extra = {}
        if etiquetas.get(i):
            extra["user_tags"] = json.dumps(etiquetas[i])
        c = _req("POST", f"{uid}/media", image_url=u, is_carousel_item="true", **extra)
        hijos.append(c["id"])
    for h in hijos:
        _esperar_contenedor(h)
    extra = {"collaborators": json.dumps(colaboradores[:3])} if colaboradores else {}
    car = _req("POST", f"{uid}/media", media_type="CAROUSEL", children=",".join(hijos), caption=caption, **extra)
    _esperar_contenedor(car["id"])
    pub = _req("POST", f"{uid}/media_publish", creation_id=car["id"])
    return _req("GET", pub["id"], fields="id,permalink,timestamp")


def publicar_imagen(url, caption):
    uid = user_id()
    c = _req("POST", f"{uid}/media", image_url=url, caption=caption)
    _esperar_contenedor(c["id"])
    pub = _req("POST", f"{uid}/media_publish", creation_id=c["id"])
    return _req("GET", pub["id"], fields="id,permalink,timestamp")


def limite_publicacion():
    return _req("GET", f"{user_id()}/content_publishing_limit", fields="quota_usage,config")


# ---------- Comentarios ----------

def posts(n=10):
    return _req("GET", f"{user_id()}/media", limit=n,
                fields="id,caption,media_type,permalink,timestamp,like_count,comments_count")["data"]


def comentarios(media_id):
    return _req("GET", f"{media_id}/comments", limit=50,
                fields="id,text,username,timestamp,like_count,replies{id,text,username,timestamp}")["data"]


def responder_comentario(comment_id, texto):
    return _req("POST", f"{comment_id}/replies", message=texto)


def ocultar_comentario(comment_id, ocultar=True):
    return _req("POST", comment_id, hide="true" if ocultar else "false")


# ---------- Mensajes directos ----------

def conversaciones(n=20):
    return _req("GET", f"{user_id()}/conversations", platform="instagram", limit=n,
                fields="id,updated_time,participants")["data"]


def mensajes(conversation_id, n=20):
    return _req("GET", conversation_id, fields=f"messages.limit({n}){{id,message,from,created_time}}")


def enviar_dm(igsid, texto):
    """Solo se puede responder dentro de las 24 h siguientes al último mensaje de la persona."""
    return _req("POST", f"{user_id()}/messages",
                recipient=json.dumps({"id": igsid}), message=json.dumps({"text": texto}))


# ---------- Investigación ----------

def insights_post(media_id):
    return _req("GET", f"{media_id}/insights", metric="reach,likes,comments,saved,shares,total_interactions")


def descubrir(usuario, n=12):
    """Datos públicos de otra cuenta Business/Creador (business_discovery). Solo lectura."""
    usuario = usuario.lstrip("@")
    campos = (f"business_discovery.username({usuario}){{username,name,biography,website,followers_count,"
              f"follows_count,media_count,media.limit({n}){{id,caption,media_type,permalink,timestamp,"
              f"like_count,comments_count}}}}")
    return _req("GET", user_id(), fields=campos)["business_discovery"]


def insights_cuenta():
    """Métricas diarias de nuestra cuenta (últimas 24 h) + totales actuales."""
    out = {k: v for k, v in yo().items() if k in ("followers_count", "follows_count", "media_count")}
    for m in ("reach", "profile_views", "accounts_engaged", "follows_and_unfollows", "website_clicks"):
        try:
            d = _req("GET", f"{user_id()}/insights", metric=m, period="day", metric_type="total_value")
            for item in d.get("data", []):
                tv = item.get("total_value", {})
                if tv.get("breakdowns"):
                    for b in tv["breakdowns"]:
                        for r in b.get("results", []):
                            out[f"{m}_{'_'.join(r.get('dimension_values', []))}".lower()] = r.get("value")
                out[m] = tv.get("value")
        except IGError:
            out[m] = None
    return out


def _cli():
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return
    cmd, args = a[0], a[1:]
    leer = lambda p: open(p, encoding="utf-8").read() if os.path.exists(p) else p  # noqa: E731
    acciones = {
        "yo": lambda: yo(),
        "permisos": lambda: permisos(),
        "publicar-carrusel": lambda: publicar_carrusel(args[1:], leer(args[0])),
        "publicar-imagen": lambda: publicar_imagen(args[1], leer(args[0])),
        "posts": lambda: posts(int(args[0]) if args else 10),
        "comentarios": lambda: comentarios(args[0]),
        "responder-comentario": lambda: responder_comentario(args[0], args[1]),
        "conversaciones": lambda: conversaciones(),
        "mensajes": lambda: mensajes(args[0]),
        "enviar-dm": lambda: enviar_dm(args[0], args[1]),
        "limite": lambda: limite_publicacion(),
        "insights": lambda: insights_post(args[0]),
        "descubrir": lambda: descubrir(args[0], int(args[1]) if len(args) > 1 else 12),
        "insights-cuenta": lambda: insights_cuenta(),
    }
    if cmd not in acciones:
        sys.exit(f"comando desconocido: {cmd}\n{__doc__}")
    print(json.dumps(acciones[cmd](), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    _cli()
