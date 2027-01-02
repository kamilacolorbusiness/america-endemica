#!/usr/bin/env python3
"""Analiza qué se hace viral en cuentas similares con la API oficial (business_discovery).

Uso (desde la raíz del proyecto):
  viralidad.py comprobar usuario1 usuario2 ...   ¿existe, es profesional, sigue activa?
  viralidad.py descubrir                         cuentas mencionadas por las de referencia (usa la última descarga)
  viralidad.py descargar [--n 50]                posts de investigacion/cuentas.csv + los nuestros
  viralidad.py informe                           tablas en markdown con los últimos datos
  viralidad.py portadas DIR [--n 12] [--todos]   mosaicos de las portadas virales (carruseles; --todos = todo formato)

Viralidad = (likes + comentarios) / mediana de ESA cuenta. x1 = normal, x3 o más = viral.
Así una cuenta de 20 mil seguidores y otra de 15 millones son comparables.
Solo lee. No sigue, no comenta, no da "me gusta".
"""
import argparse
import csv
import datetime as dt
import glob
import io
import json
import os
import re
import statistics as st
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

import requests

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 4))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import ig_api  # noqa: E402

CUENTAS = os.path.join(RAIZ, "investigacion", "cuentas.csv")
DATOS = os.path.join(RAIZ, "investigacion", "datos")
TZ = ZoneInfo("America/Denver")
MAX_USO = 50      # % del límite de la API: se para aquí para no dejar sin cupo al publicador
DIAS_MIN = 3      # los posts más recientes aún están acumulando interacciones
MIN_POSTS = 8     # sin esta base la mediana de una cuenta no es fiable
VIRAL = 3
COLS = ["usuario", "grupo", "seguidores", "fecha", "formato", "slides", "likes", "comentarios",
        "vistas", "gancho", "largo_caption", "hashtags", "pregunta", "menciones", "enlace"]
COLS_PROPIAS = ["fecha", "gancho", "formato", "reach", "views", "likes", "comments", "saved",
                "shares", "follows", "enlace"]


class LimiteAPI(RuntimeError):
    pass


def get(path, **params):
    r = requests.get(f"{ig_api.BASE}/{path}", headers=ig_api._headers(), params=params, timeout=60)
    usos = [0]
    for cab in ("X-App-Usage", "X-Business-Use-Case-Usage"):
        usos += [int(x) for x in re.findall(r'"(?:call_count|total_cputime|total_time)":\s*(\d+)',
                                          r.headers.get(cab, ""))]
    d = r.json()
    if "error" in d:
        if d["error"].get("code") in (4, 17, 32, 613):
            raise LimiteAPI(d["error"]["message"])
        raise ig_api.IGError(d["error"].get("error_user_msg") or d["error"]["message"])
    return d, max(usos)


def proteger_publicacion():
    """El publicador comparte el cupo de la API: no gastar en la hora previa a cada publicación."""
    with open(ig_api.CONFIG, encoding="utf-8") as f:
        horas = json.load(f)["horarios"]
    ahora = dt.datetime.now(TZ)
    for h in horas:
        t = ahora.replace(hour=int(h[:2]), minute=int(h[3:]), second=0)
        if t - dt.timedelta(minutes=60) <= ahora <= t + dt.timedelta(minutes=20):
            sys.exit(f"Publicación de las {h} MT cerca: ejecutar desde {t + dt.timedelta(minutes=21):%H:%M} MT.")


def descubrir_cuenta(usuario, campos):
    if not re.fullmatch(r"[A-Za-z0-9._]+", usuario):
        raise ig_api.IGError("nombre de usuario no válido")
    d, uso = get(ig_api.user_id(), fields=f"business_discovery.username({usuario}){{{campos}}}")
    if uso >= MAX_USO:
        raise LimiteAPI(f"uso de la API al {uso} %")
    return d["business_discovery"]


def primera_linea(t):
    return next((x.strip() for x in (t or "").splitlines() if re.search(r"\w", x)), "")[:125]


def formato(m):
    if m.get("media_product_type") == "REELS" or m.get("media_type") == "VIDEO":
        return "reel"
    return "carrusel" if m.get("media_type") == "CAROUSEL_ALBUM" else "foto"


def comprobar(usuarios):
    for u in usuarios:
        try:
            d = descubrir_cuenta(u, "name,followers_count,media_count,biography,media.limit(1){timestamp}")
            ult = (d.get("media", {}).get("data") or [{}])[0].get("timestamp", "-")[:10]
            bio = " ".join(d.get("biography", "").split())[:100]
            print(f"OK  {u} | {d['followers_count']} seg. | {d['media_count']} posts | último {ult} | {d.get('name')} | {bio}")
        except ig_api.IGError as e:
            print(f"NO  {u} | {e}")


def filas_de(c, d):
    filas = []
    posts = d.get("media", {}).get("data", [])
    for m in posts:
        cap = m.get("caption") or ""
        filas.append({
            "usuario": c["usuario"], "grupo": c["grupo"], "seguidores": d["followers_count"],
            "fecha": m["timestamp"], "formato": formato(m),
            "slides": len(m.get("children", {}).get("data", [])) or "",
            # like_count no viene si la cuenta oculta los likes: se deja vacío, no 0
            "likes": m.get("like_count", ""), "comentarios": m.get("comments_count", ""),
            "vistas": m.get("view_count", ""), "gancho": primera_linea(cap),
            "largo_caption": len(cap), "hashtags": len(re.findall(r"#\w+", cap)),
            "pregunta": int("?" in cap), "enlace": m["permalink"],
            "menciones": " ".join(sorted({x.rstrip(".").lower() for x in re.findall(r"(?<!\w)@([\w.]+)", cap)})),
        })
    print(f"{c['usuario']}: {len(posts)} posts")
    return filas


def descargar(n):
    proteger_publicacion()
    hoy = dt.date.today().isoformat()
    with open(CUENTAS, encoding="utf-8") as f:
        cuentas = list(csv.DictReader(f))
    filas, parado = [], None
    campos = (f"username,followers_count,media.limit({n}){{caption,like_count,comments_count,view_count,"
              "media_type,media_product_type,timestamp,permalink,children{id}}")

    def bajar(c):
        try:
            return descubrir_cuenta(c["usuario"], campos)
        except (LimiteAPI, ig_api.IGError, requests.RequestException) as e:
            return e

    # De 4 en 4: mismo número de llamadas, menos espera, y el límite se comprueba en cada tanda
    for i in range(0, len(cuentas), 4):
        tanda = cuentas[i:i + 4]
        with ThreadPoolExecutor(4) as ex:
            res = list(ex.map(bajar, tanda))
        for c, d in zip(tanda, res):
            if isinstance(d, LimiteAPI):
                parado = f"{d}; sin datos de {c['usuario']} y posiblemente siguientes"
            elif isinstance(d, Exception):
                print(f"!! {c['usuario']}: {d}", file=sys.stderr)
            else:
                filas += filas_de(c, d)
        if parado:
            break
    guardar(f"posts_{hoy}.csv", COLS, filas)
    if parado:
        sys.exit(f"LÍMITE: {parado}. Lo descargado está guardado; repetir más tarde.")
    descargar_propias(hoy)


def descargar_propias(hoy):
    metricas = "reach,views,likes,comments,saved,shares,follows"
    d, _ = get(f"{ig_api.user_id()}/media", limit=50,
               fields=f"caption,media_type,media_product_type,timestamp,permalink,insights.metric({metricas})")
    filas = []
    for m in d["data"]:
        v = {i["name"]: i["values"][0]["value"] for i in m.get("insights", {}).get("data", [])}
        filas.append({"fecha": m["timestamp"], "gancho": primera_linea(m.get("caption")), "formato": formato(m),
                      "enlace": m["permalink"], **{k: v.get(k, "") for k in metricas.split(",")}})
    guardar(f"propias_{hoy}.csv", COLS_PROPIAS, filas)
    yo = ig_api.yo()
    ruta = os.path.join(DATOS, "seguidores.csv")
    previas = []
    if os.path.exists(ruta):
        with open(ruta, encoding="utf-8") as f:
            previas = [x for x in csv.DictReader(f) if x["fecha"] != hoy]
    guardar("seguidores.csv", ["fecha", "seguidores", "posts"],
            previas + [{"fecha": hoy, "seguidores": yo["followers_count"], "posts": yo["media_count"]}])


def guardar(nombre, cols, filas):
    os.makedirs(DATOS, exist_ok=True)
    ruta = os.path.join(DATOS, nombre)
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols)
        w.writeheader()
        w.writerows(filas)
    print(f"-> {os.path.relpath(ruta, RAIZ)} ({len(filas)} filas)")


def ultimo(prefijo):
    rutas = sorted(glob.glob(os.path.join(DATOS, prefijo + "_*.csv")))
    if not rutas:
        sys.exit("No hay datos: ejecutar antes `viralidad.py descargar`")
    with open(rutas[-1], encoding="utf-8") as f:
        return list(csv.DictReader(f)), os.path.basename(rutas[-1])


def fecha(p):
    return dt.datetime.strptime(p["fecha"], "%Y-%m-%dT%H:%M:%S%z")


def cargar():
    """Posts maduros con su multiplicador `x` frente a la mediana de su cuenta."""
    filas, nombre = ultimo("posts")
    corte = dt.datetime.fromisoformat(nombre[6:16]).replace(tzinfo=dt.timezone.utc) - dt.timedelta(days=DIAS_MIN)
    por = defaultdict(list)
    for p in filas:
        if p["likes"] == "" or fecha(p) > corte:
            continue
        p["inter"] = int(p["likes"]) + int(p["comentarios"] or 0)
        por[p["usuario"]].append(p)
    buenas, fuera = {}, sorted({p["usuario"] for p in filas} - set(por))
    for u, ps in por.items():
        med = st.median(p["inter"] for p in ps)
        if len(ps) < MIN_POSTS or not med:
            fuera.append(u)
            continue
        for p in ps:
            p["x"], p["med"] = p["inter"] / med, med
        buenas[u] = ps
    return buenas, fuera, nombre


def comparar(por, clave, orden=None, minimo=3):
    """Mediana por cuenta y luego entre cuentas: ninguna cuenta grande domina el resultado."""
    g = defaultdict(lambda: defaultdict(list))
    for u, ps in por.items():
        for p in ps:
            k = clave(p)
            if k is not None:
                g[k][u].append(p["x"])
    res = []
    for k, cs in g.items():
        todos = [x for v in cs.values() for x in v]
        meds = [st.median(v) for v in cs.values() if len(v) >= minimo]
        if len(meds) >= 3:
            res.append((k, st.median(meds), 100 * sum(x >= VIRAL for x in todos) / len(todos), len(todos), len(meds)))
    return sorted(res, key=(lambda r: orden.index(r[0])) if orden else (lambda r: -r[1]))


def tabla(titulo, res):
    print(f"\n### {titulo}\n\n| Valor | Rendimiento típico | % virales (≥x{VIRAL}) | Posts | Cuentas |\n|---|---|---|---|---|")
    for k, m, v, n, c in res:
        print(f"| {k} | x{m:.2f} | {v:.0f} % | {n} | {c} |")


def tramo(v, cortes):
    for hasta, nombre in cortes:
        if v <= hasta:
            return nombre


def limpio(t):
    return t.replace("|", "/")


VACIAS = set("""para como este esta esto estos estas pero desde entre sobre cuando donde porque todo todos todas
tiene tienen puede pueden hasta también más muy sus con por los las una uno del que the and for with this that from
are our their they have has can you your will its was were been into more than about when what which these those
most some how all not but who nuestra nuestro nuestros nuestras hacer solo cada gracias parte años durante
fue son ser hay están está ese esa eso nos les qué cómo además través ante fotografía foto photo video""".split())


def informe():
    por, fuera, nombre = cargar()
    todos = [p for ps in por.values() for p in ps]
    print(f"Datos: {nombre} · {len(por)} cuentas · {len(todos)} posts con más de {DIAS_MIN} días")
    if fuera:
        print(f"Excluidas (likes ocultos o pocos posts): {', '.join(fuera)}")
    print("\n### Cuentas\n\n| Cuenta | Seguidores | Posts/semana | Interacciones medianas | % de seguidores | Formatos |\n|---|---|---|---|---|---|")
    for u, ps in sorted(por.items(), key=lambda k: -int(k[1][0]["seguidores"])):
        fs, seg = [fecha(p) for p in ps], int(ps[0]["seguidores"])
        semanas = (max(fs) - min(fs)).total_seconds() / (7 * 86400)
        mezcla = ", ".join(f"{k} {100 * v // len(ps)}%" for k, v in Counter(p["formato"] for p in ps).most_common())
        print(f"| @{u} | {seg:,} | {len(fs) / semanas if semanas else 0:.0f} | {ps[0]['med']:.0f} | {100 * ps[0]['med'] / seg:.2f} % | {mezcla} |")

    tabla("Formato", comparar(por, lambda p: p["formato"]))
    # El resto de comparaciones, solo entre carruseles: es nuestro formato y evita confundir efectos
    car = {}
    for u, ps in por.items():
        cs = [dict(p) for p in ps if p["formato"] == "carrusel"]
        med = st.median(p["inter"] for p in cs) if len(cs) >= 6 else 0
        if med:
            for p in cs:
                p["x"] = p["inter"] / med
            car[u] = cs
    print(f"\n**Solo carruseles** ({sum(map(len, car.values()))} posts de {len(car)} cuentas; x1 = carrusel normal de esa cuenta)")
    t = [(3, "2–3"), (6, "4–6"), (9, "7–9"), (99, "10 o más")]
    tabla("Número de slides", comparar(car, lambda p: tramo(int(p["slides"]), t) if p["slides"] else None, [x[1] for x in t]))
    t = [(300, "hasta 300 car."), (800, "301–800"), (1500, "801–1500"), (9999, "más de 1500")]
    tabla("Largo del caption", comparar(car, lambda p: tramo(int(p["largo_caption"]), t), [x[1] for x in t]))
    tabla("Pregunta en la primera línea", comparar(car, lambda p: "sí" if "?" in p["gancho"] else "no"))
    t = [(0, "0"), (2, "1–2"), (5, "3–5"), (99, "6 o más")]
    tabla("Hashtags", comparar(car, lambda p: tramo(int(p["hashtags"]), t), [x[1] for x in t]))
    t = [(5, "0–5 h"), (9, "6–9 h"), (12, "10–12 h"), (16, "13–16 h"), (20, "17–20 h"), (23, "21–23 h")]
    tabla("Hora de publicación (MT)", comparar(car, lambda p: tramo(fecha(p).astimezone(TZ).hour, t), [x[1] for x in t]))
    dias = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
    tabla("Día (MT)", comparar(car, lambda p: dias[fecha(p).astimezone(TZ).weekday()], dias))

    print("\n### Palabras del gancho que más aparecen en posts por encima de lo normal (≥3 cuentas, ≥6 posts)\n")
    pal = defaultdict(list)
    for p in todos:
        for w in set(re.findall(r"[^\W\d_]{4,}", p["gancho"].lower())) - VACIAS:
            pal[w].append(p)
    ok = []
    for w, ps in pal.items():
        cs = defaultdict(list)
        for p in ps:
            cs[p["usuario"]].append(p["x"])
        ok.append((w, st.median(st.median(v) for v in cs.values()), len(ps), len(cs)))
    ok = sorted((x for x in ok if x[2] >= 6 and x[3] >= 3), key=lambda x: -x[1])
    print("Arriba: " + ", ".join(f"{w} (x{m:.1f}, {n})" for w, m, n, _ in ok[:15]))
    print("\nAbajo: " + ", ".join(f"{w} (x{m:.1f}, {n})" for w, m, n, _ in ok[::-1][:15]))

    for titulo, sel in (("Carruseles y fotos más virales", ("carrusel", "foto")), ("Reels más virales", ("reel",))):
        print(f"\n### {titulo} (máx. 2 por cuenta)\n\n| x | Cuenta | Formato | Likes | Coment. | Vistas | Fecha | Gancho | Enlace |\n|---|---|---|---|---|---|---|---|---|")
        for p in top(todos, sel, 20 if "reel" not in sel else 10):
            fmt = p["formato"] + (f" {p['slides']}" if p["slides"] else "")
            print(f"| {p['x']:.1f} | @{p['usuario']} | {fmt} | {p['likes']} | {p['comentarios']} | {p['vistas'] or '–'} | {p['fecha'][:10]} | {limpio(p['gancho'])} | {p['enlace']} |")
    informe_propias()


def top(todos, formatos, n, por_cuenta=2):
    cuenta, res = Counter(), []
    for p in sorted(todos, key=lambda p: -p["x"]):
        if p["formato"] in formatos and cuenta[p["usuario"]] < por_cuenta:
            cuenta[p["usuario"]] += 1
            res.append(p)
    return res[:n]


def informe_propias():
    filas, nombre = ultimo("propias")
    num = lambda p, k: int(p[k] or 0)  # noqa: E731
    con = [p for p in filas if p["reach"] != ""]
    print(f"\n### Nuestra cuenta ({nombre}, {len(con)} posts)\n")
    if con:
        print("Totales: " + " · ".join(f"{k} {sum(num(p, k) for p in con)}" for k in COLS_PROPIAS[3:10])
              + f" · alcance mediano por post {st.median(num(p, 'reach') for p in con):.0f}")
        for nombre_g, g in (("con algún compartido", [p for p in con if num(p, "shares")]),
                            ("sin compartidos", [p for p in con if not num(p, "shares")])):
            if g:
                al = [num(p, "reach") for p in g]
                print(f"- Posts {nombre_g}: {len(g)} · alcance mediano {st.median(al):.0f} (de {min(al)} a {max(al)})")
        print("\n| Alcance | Vistas | Likes | Coment. | Guard. | Compart. | Segs. | Fecha | Gancho |\n|---|---|---|---|---|---|---|---|---|")
        for p in sorted(con, key=lambda p: -num(p, "reach"))[:10]:
            print("| " + " | ".join(str(num(p, k)) for k in COLS_PROPIAS[3:10]) + f" | {p['fecha'][:10]} | {limpio(p['gancho'])} |")
    with open(os.path.join(DATOS, "seguidores.csv"), encoding="utf-8") as f:
        print("\nSeguidores: " + " → ".join(f"{x['seguidores']} ({x['fecha']})" for x in list(csv.DictReader(f))[-8:]))


def descubrir():
    proteger_publicacion()
    filas, _ = ultimo("posts")
    with open(CUENTAS, encoding="utf-8") as f:
        ya = {c["usuario"] for c in csv.DictReader(f)}
    quien = defaultdict(set)
    for p in filas:
        for m in p["menciones"].split():
            quien[m].add(p["usuario"])
    cand = sorted((m for m in quien if m not in ya), key=lambda m: -len(quien[m]))[:20]
    print("Mencionadas por las cuentas de referencia (revisar y añadir a mano a cuentas.csv):")
    comprobar(cand)


def portadas(carpeta, n, todos_formatos):
    """Las imágenes son de terceros: guardar solo en la carpeta temporal, nunca en el repositorio."""
    proteger_publicacion()
    from PIL import Image, ImageDraw
    if os.path.abspath(carpeta).startswith(RAIZ + os.sep):
        sys.exit("Usar una carpeta fuera del proyecto: son imágenes con derechos de autor y el repositorio es público.")
    os.makedirs(carpeta, exist_ok=True)
    por, _, _ = cargar()
    sel = top([p for ps in por.values() for p in ps], ("carrusel", "foto", "reel") if todos_formatos else ("carrusel",), n)
    urls = {}
    for u in {p["usuario"] for p in sel}:
        d = descubrir_cuenta(u, "media.limit(50){permalink,media_url,thumbnail_url}")
        urls.update({m["permalink"]: m.get("thumbnail_url") or m.get("media_url") for m in d["media"]["data"]})
    celdas = []
    for p in sel:
        if not urls.get(p["enlace"]):
            print("sin imagen:", p["enlace"])
            continue
        r = requests.get(urls[p["enlace"]], timeout=60)
        r.raise_for_status()
        im = Image.open(io.BytesIO(r.content)).convert("RGB")
        im.thumbnail((400, 500))
        c = Image.new("RGB", (410, 530), "white")
        c.paste(im, (5, 25))
        ImageDraw.Draw(c).text((6, 6), f"x{p['x']:.1f}  @{p['usuario']}  {p['formato']} {p['slides']}", fill="black")
        celdas.append(c)
    for i in range(0, len(celdas), 6):
        m = Image.new("RGB", (410 * 3, 530 * 2), "white")
        for j, c in enumerate(celdas[i:i + 6]):
            m.paste(c, (410 * (j % 3), 530 * (j // 3)))
        ruta = os.path.join(carpeta, f"portadas_{i // 6 + 1}.jpg")
        m.save(ruta, quality=88)
        print(ruta)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest="cmd", required=True)
    s.add_parser("comprobar").add_argument("usuarios", nargs="+")
    s.add_parser("descubrir")
    s.add_parser("descargar").add_argument("--n", type=int, default=50)
    s.add_parser("informe")
    p = s.add_parser("portadas")
    p.add_argument("carpeta")
    p.add_argument("--n", type=int, default=12)
    p.add_argument("--todos", action="store_true")
    o = a.parse_args()
    try:
        {"comprobar": lambda: comprobar(o.usuarios), "descubrir": descubrir, "descargar": lambda: descargar(o.n),
         "informe": informe, "portadas": lambda: portadas(o.carpeta, o.n, o.todos)}[o.cmd]()
    except LimiteAPI as e:
        sys.exit(f"LÍMITE de la API: {e}. Parar y repetir más tarde (el publicador usa el mismo cupo).")


if __name__ == "__main__":
    main()
