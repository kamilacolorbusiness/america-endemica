#!/usr/bin/env python3
"""Herramientas de crecimiento orgánico de América Endémica (solo lectura en cuentas ajenas).

Nada de este script da "me gusta", sigue, comenta ni escribe en cuentas ajenas: solo LEE
datos públicos de cuentas Business/Creador (business_discovery) para decidir con quién
interactuar a mano, y mide la calidad del crecimiento de nuestra propia cuenta.

Uso:
  python3 herramientas/crecimiento.py evaluar        # puntúa comunidad/cuentas-objetivo.csv
  python3 herramientas/crecimiento.py oportunidades  # posts recientes (<48 h) donde comentar a mano
  python3 herramientas/crecimiento.py salud          # foto diaria de nuestras métricas
"""
import csv
import datetime as dt
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ig_api  # noqa: E402

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
COM = os.path.join(RAIZ, "comunidad")
OBJETIVO = os.path.join(COM, "cuentas-objetivo.csv")
EVALUADAS = os.path.join(COM, "cuentas-evaluadas.csv")
OPORTUNIDADES = os.path.join(COM, "oportunidades-hoy.md")
METRICAS = os.path.join(COM, "metricas-crecimiento.csv")

# Tasa de interacción esperada según tamaño (referencias públicas del sector, aprox.).
def _referencia_er(seguidores):
    if seguidores < 10_000:
        return 0.03
    if seguidores < 100_000:
        return 0.015
    if seguidores < 1_000_000:
        return 0.01
    return 0.005


def _fecha(ts):
    return dt.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S%z")


def _leer_objetivo():
    if not os.path.exists(OBJETIVO):
        sys.exit(f"No existe {OBJETIVO}")
    with open(OBJETIVO, encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r.get("usuario", "").strip() and not r["usuario"].startswith("#")]


def evaluar_cuenta(usuario):
    d = ig_api.descubrir(usuario, 12)
    seg = d.get("followers_count") or 0
    media = d.get("media", {}).get("data", [])
    ahora = dt.datetime.now(dt.timezone.utc)
    con_likes = [m for m in media if m.get("like_count") is not None]
    inter = [(m.get("like_count", 0) + m.get("comments_count", 0)) for m in con_likes]
    er = statistics.mean(inter) / seg if inter and seg else 0.0
    likes = sum(m.get("like_count", 0) for m in con_likes)
    coments = sum(m.get("comments_count", 0) for m in media)
    conversacion = coments / likes if likes else 0.0
    fechas = [_fecha(m["timestamp"]) for m in media if m.get("timestamp")]
    ult = (ahora - max(fechas)).days if fechas else 999
    posts_30d = sum(1 for f in fechas if (ahora - f).days <= 30)

    ref = _referencia_er(seg)
    p_er = min(er / ref, 2) / 2 * 40                       # interacción real vs. su tamaño
    p_act = min(posts_30d / 8, 1) * 20 if ult <= 14 else 0  # cuenta viva
    p_conv = min(conversacion / 0.02, 1) * 20               # la gente comenta, no solo da like
    if 2_000 <= seg <= 500_000:                             # nuestros comentarios se ven
        p_tam = 20
    elif seg < 2_000:
        p_tam = 10
    else:
        p_tam = 8
    puntos = round(p_er + p_act + p_conv + p_tam)
    if ult > 30:                                            # cuenta dormida: no sirve para interactuar
        puntos = min(puntos, 30)

    alertas = []
    if seg >= 5_000 and er < ref * 0.25:
        alertas.append("interacción muy baja para su tamaño (posibles seguidores comprados o inactivos)")
    if ult > 30:
        alertas.append(f"sin publicar hace {ult} días")
    if len(con_likes) < len(media):
        alertas.append("oculta los me gusta en algunos posts")
    return {
        "usuario": d.get("username", usuario), "seguidores": seg, "posts": d.get("media_count"),
        "er_%": round(er * 100, 2), "er_ref_%": round(ref * 100, 2),
        "comentarios_por_like_%": round(conversacion * 100, 2), "posts_30d": posts_30d,
        "dias_desde_ultimo": ult, "puntuacion": puntos, "alertas": "; ".join(alertas),
        "_media": media,
    }


def evaluar():
    filas = []
    for r in _leer_objetivo():
        u = r["usuario"].strip().lstrip("@")
        try:
            e = evaluar_cuenta(u)
        except ig_api.IGError as ex:
            msg = "no encontrada o cuenta personal" if "2207013" in str(ex) else str(ex)[:120]
            e = {"usuario": u, "puntuacion": 0, "alertas": f"no evaluable: {msg}"}
        e.pop("_media", None)
        e.update({"tipo": r.get("tipo", ""), "pais": r.get("pais", ""), "motivo": r.get("motivo", ""),
                  "evaluada": dt.date.today().isoformat()})
        filas.append(e)
        print(f"{e['puntuacion']:>3}  @{u}  {e.get('alertas', '')}")
    filas.sort(key=lambda x: -x["puntuacion"])
    campos = ["usuario", "tipo", "pais", "puntuacion", "seguidores", "posts", "er_%", "er_ref_%",
              "comentarios_por_like_%", "posts_30d", "dias_desde_ultimo", "alertas", "motivo", "evaluada"]
    with open(EVALUADAS, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        w.writerows(filas)
    print(f"\n→ {EVALUADAS}")


def oportunidades(horas=48, minimo=50):
    ahora = dt.datetime.now(dt.timezone.utc)
    lineas = [f"# Oportunidades para interactuar a mano · {dt.date.today().isoformat()}", "",
              "Posts recientes de cuentas afines. **Comentar desde la app, a mano**, con un aporte real",
              "(dato extra, pregunta genuina). Máximo 5–10 comentarios al día. Nada de copiar y pegar.", ""]
    n = 0
    for r in _leer_objetivo():
        u = r["usuario"].strip().lstrip("@")
        try:
            e = evaluar_cuenta(u)
        except ig_api.IGError:
            continue
        if e["puntuacion"] < minimo:
            continue
        for m in e["_media"]:
            if (ahora - _fecha(m["timestamp"])).total_seconds() > horas * 3600:
                continue
            cap = (m.get("caption") or "").replace("\n", " ")[:220]
            lineas += [f"## @{u} · {e['puntuacion']} pts · {r.get('tipo', '')}",
                       f"- Post: {m['permalink']} ({m.get('like_count', '?')} ❤ · {m.get('comments_count', 0)} 💬)",
                       f"- Texto: {cap}", "- Borrador de comentario: _(pendiente)_", ""]
            n += 1
    if not n:
        lineas.append("_No hay posts recientes de cuentas con buena puntuación. Ampliar `cuentas-objetivo.csv`._")
    with open(OPORTUNIDADES, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    print(f"{n} oportunidades → {OPORTUNIDADES}")


def salud():
    m = ig_api.insights_cuenta()
    m = {"fecha": dt.date.today().isoformat(), **m}
    campos = ["fecha", "followers_count", "follows_count", "media_count", "reach", "profile_views",
              "accounts_engaged", "website_clicks", "follows_and_unfollows"]
    nuevo = not os.path.exists(METRICAS)
    filas = []
    if not nuevo:
        with open(METRICAS, encoding="utf-8") as f:
            filas = [r for r in csv.DictReader(f) if r["fecha"] != m["fecha"]]
    filas.append(m)
    with open(METRICAS, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        w.writerows(filas)
    seg = m.get("followers_count") or 0
    print(f"Seguidores: {seg} · siguiendo: {m.get('follows_count')} · alcance 24 h: {m.get('reach')} · "
          f"interactuaron: {m.get('accounts_engaged')} · visitas al perfil: {m.get('profile_views')}")
    if seg >= 100 and m.get("accounts_engaged") is not None:
        print(f"Cuentas que interactuaron / seguidores: {m['accounts_engaged'] / seg:.1%}")
    if len(filas) >= 8:
        try:
            antes = int(filas[-8]["followers_count"])
            print(f"Seguidores nuevos en 7 días: {seg - antes:+d}")
        except (ValueError, KeyError):
            pass
    print(f"→ {METRICAS}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"evaluar": evaluar, "oportunidades": oportunidades, "salud": salud}.get(
        cmd, lambda: sys.exit(__doc__))()
