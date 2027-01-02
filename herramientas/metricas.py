#!/usr/bin/env python3
"""Mide la cuenta: descarga las métricas de los últimos posts y resume qué funciona.

  python3 herramientas/metricas.py [n_posts]     (por defecto 50; solo lectura en Instagram)

Escribe:
  metricas/posts.csv     una fila por post (se actualiza; conserva los posts antiguos)
  metricas/cuenta.csv    una fila por día con seguidores y totales de los últimos 7 días
"""
import csv
import json
import os
import re
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ig_api  # noqa: E402

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MT = ZoneInfo("America/Denver")
CAMPOS = ["id", "fecha_mt", "hora", "tipo", "pais", "slug", "gancho", "alcance", "vistas", "me_gusta",
          "comentarios", "guardados", "compartidos", "seguidores_ganados", "visitas_perfil", "permalink"]
COMUNES = "reach,views,saved,shares"


def codigo(url):
    m = re.search(r"/(?:p|reel)/([^/]+)", url or "")
    return m.group(1) if m else ""


def medir(m, cola):
    # Los reels no admiten follows ni profile_visits: la celda queda vacía, no en 0.
    reel = m["media_type"] == "VIDEO"
    metricas = COMUNES + ("" if reel else ",follows,profile_visits")
    d = {x["name"]: x["values"][0]["value"]
         for x in ig_api._req("GET", f"{m['id']}/insights", metric=metricas)["data"]}
    f = datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(MT)
    c = cola.get(codigo(m["permalink"]), {})
    return {"id": m["id"], "fecha_mt": f"{f:%Y-%m-%d %H:%M}", "hora": f.hour,
            "tipo": {"VIDEO": "reel", "IMAGE": "imagen"}.get(m["media_type"], "carrusel"),
            "pais": c.get("pais", ""), "slug": c.get("slug", ""),
            "gancho": (m.get("caption") or "").split("\n")[0][:120],
            "alcance": d.get("reach", ""), "vistas": d.get("views", ""),
            "me_gusta": m.get("like_count", ""), "comentarios": m.get("comments_count", ""),
            "guardados": d.get("saved", ""), "compartidos": d.get("shares", ""),
            "seguidores_ganados": d.get("follows", ""), "visitas_perfil": d.get("profile_visits", ""),
            "permalink": m["permalink"]}


def leer(ruta):
    if not os.path.exists(ruta):
        return []
    with open(ruta, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def escribir(ruta, campos, filas):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, campos, lineterminator="\n")
        w.writeheader()
        w.writerows(filas)


def resumen(titulo, filas, clave):
    print(f"\n{titulo}")
    grupos = {}
    for r in filas:
        grupos.setdefault(clave(r), []).append(int(r["alcance"]))
    for k, v in sorted(grupos.items(), key=lambda kv: -statistics.median(kv[1])):
        print(f"  {str(k):<22} n={len(v):<3} alcance mediano={statistics.median(v):<6g} máx={max(v)}")


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    cola = {codigo(r["permalink"]): r for r in leer(f"{RAIZ}/publicacion/cola.csv") if r["permalink"]}
    filas, fallos = [], []

    def intento(m):
        try:
            return medir(m, cola), None
        except (ig_api.IGError, KeyError) as e:
            return None, f"{m['permalink']}: {e}"

    with ThreadPoolExecutor(6) as ex:
        for fila, err in ex.map(intento, ig_api.posts(n)):
            filas.append(fila) if fila else fallos.append(err)
    ruta = f"{RAIZ}/metricas/posts.csv"
    todo = {r["id"]: r for r in leer(ruta)}
    todo.update({r["id"]: r for r in filas})
    escribir(ruta, CAMPOS, sorted(todo.values(), key=lambda r: r["fecha_mt"], reverse=True))

    yo, ahora = ig_api.yo(), int(time.time())
    sem = {x["name"]: x["total_value"]["value"] for x in ig_api._req(
        "GET", f"{ig_api.user_id()}/insights", metric="reach,views,profile_views", period="day",
        metric_type="total_value", since=ahora - 7 * 86400, until=ahora)["data"]}
    hoy = f"{datetime.now(MT):%Y-%m-%d}"
    ruta = f"{RAIZ}/metricas/cuenta.csv"
    dias = {r["fecha"]: r for r in leer(ruta)}
    dias[hoy] = {"fecha": hoy, "seguidores": yo["followers_count"], "siguiendo": yo["follows_count"],
                 "posts": yo["media_count"], "alcance_7d": sem.get("reach", ""),
                 "vistas_7d": sem.get("views", ""), "visitas_perfil_7d": sem.get("profile_views", "")}
    escribir(ruta, list(dias[hoy]), [dias[k] for k in sorted(dias)])

    print(json.dumps(dias[hoy], ensure_ascii=False))
    resumen("Por tipo", filas, lambda r: r["tipo"])
    car = [r for r in filas if r["tipo"] == "carrusel"]
    resumen("Carruseles por compartidos", car, lambda r: "compartido 1+" if int(r["compartidos"]) else "sin compartir")
    resumen("Carruseles por país", car, lambda r: r["pais"] or "(fuera de la cola)")
    resumen("Carruseles por hora MT", car, lambda r: f"{r['hora']}:00")
    print("\nMayor alcance")
    for r in sorted(filas, key=lambda r: -int(r["alcance"]))[:8]:
        print(f"  {r['alcance']:>5}  comp={r['compartidos']} me_gusta={r['me_gusta']}  {r['fecha_mt']}  {r['slug'] or r['tipo']}")
    if fallos:
        print(f"\nAVISO: {len(fallos)} posts sin medir:", *fallos, sep="\n  ")
        sys.exit(1)


if __name__ == "__main__":
    main()
