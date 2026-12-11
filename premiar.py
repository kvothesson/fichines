"""Calcula el ranking del anio con datos publicos de Steam.

LA FORMULA, en criollo:
  1. Entran los juegos del catalogo que salieron en Steam entre DESDE y HASTA.
     El anio va de diciembre a noviembre: asi el que sale en diciembre no
     compite con dos semanas de resenias, compite el anio siguiente.
     Solo cuentan las resenias escritas hasta CORTE.
  2. De cada uno se bajan TODAS sus resenias publicas. Solo cuentan las de
     gente que compro el juego en Steam, no lo recibio gratis y no pidio
     reembolso. (Comprar, reseniar y devolver no suma nada.)
  3. Puntaje = piso de Wilson al 95 %: "con estas resenias, estamos casi
     seguros de que al menos X % de los jugadores lo recomienda".
     Pocas resenias => piso bajo. No gana el mas vendido ni el que tiene
     10 de 10: gana el mas querido con evidencia suficiente.
  4. Para el ranking principal hacen falta MINIMO resenias validas.
     Entre MINIMO_JOYA y MINIMO compiten por "Joya escondida".
  5. Los datos crudos quedan guardados en datos/resenas/: cualquiera puede
     volver a correr esto y le tiene que dar lo mismo.
"""
import calendar, json, math, re, statistics, sys, time, urllib.parse, urllib.request
from pathlib import Path

ANIO = 2026
DESDE, HASTA = (ANIO - 1, 12, 1), (ANIO, 11, 30)   # fecha de salida del juego
CORTE = calendar.timegm((ANIO, 12, 10, 0, 0, 0))    # resenias hasta el 9/12 inclusive (hora universal)
MINIMO = 30
MINIMO_JOYA = 10
Z = 1.96  # 95 % de confianza

AQUI = Path(__file__).parent
FICHAS = AQUI / "datos" / "fichas.json"
RESENAS = AQUI / "datos" / "resenas"
API = "https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/"


def pedir(params):
    url = API + "?" + urllib.parse.urlencode({"input_json": json.dumps(params)})
    for intento in range(6):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))["response"]
        except Exception as e:
            print(f"   {e}; espero", flush=True)
            time.sleep(30 * (intento + 1))
    raise SystemExit("Steam no responde")


def bajar_resenas(appid):
    """Todas las resenias de compradores en Steam, en todos los idiomas."""
    archivo = RESENAS / f"{appid}.json"
    if archivo.exists():
        return json.loads(archivo.read_text(encoding="utf-8"))
    todas, vistos, cursor = [], set(), "*"
    while True:
        r = pedir({"appid": appid, "filter": 1, "languages": ["all"], "purchase_type": 0,
                   "num_per_page": 100, "cursor": cursor, "filter_offtopic_activity": True})
        pagina = r.get("reviews", [])
        nuevos = [x for x in pagina if x["recommendationid"] not in vistos]
        if not nuevos:
            break
        for x in nuevos:
            vistos.add(x["recommendationid"])
            a = x.get("author", {})
            todas.append({
                "id": x["recommendationid"],
                "positiva": bool(x.get("voted_up")),
                "creada": x.get("timestamp_created"),
                "gratis": bool(x.get("received_for_free")),
                "reembolso": bool(x.get("refunded")),
                "compra_steam": bool(x.get("steam_purchase", True)),
                "min_al_resenar": a.get("playtime_at_review", 0),
                "min_total": a.get("playtime_forever", 0),
            })
        cursor = r.get("cursor")
        if not cursor or len(pagina) < 100:
            break
        time.sleep(0.7)
    RESENAS.mkdir(parents=True, exist_ok=True)
    archivo.write_text(json.dumps(todas), encoding="utf-8")
    time.sleep(0.7)
    return todas


def wilson(pos, n):
    if n == 0:
        return 0.0
    p = pos / n
    return (p + Z*Z/(2*n) - Z*math.sqrt((p*(1-p) + Z*Z/(4*n)) / n)) / (1 + Z*Z/n)


def puntuar(resenas):
    validas = [r for r in resenas if r["compra_steam"] and not r["gratis"] and not r["reembolso"] and r["creada"] < CORTE]
    n = len(validas)
    pos = sum(r["positiva"] for r in validas)
    return {
        "resenas_bajadas": len(resenas),
        "validas": n,
        "positivas": pos,
        "pct": round(100 * pos / n, 1) if n else None,
        "puntaje": round(100 * wilson(pos, n), 1),
        "horas_mediana": round(statistics.median(r["min_total"] for r in validas) / 60, 1) if n else None,
    }


MESES = {m: i for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}


def cuando(fecha):
    """'Feb 18, 2026' o '18 Feb, 2026' -> (2026, 2, 18). Sin fecha clara: None."""
    p = fecha.replace(",", "").split()
    try:
        mes = next(MESES[x] for x in p if x in MESES)
        dia, anio = sorted(int(x) for x in p if x.isdigit())
        return (anio, mes, dia)
    except Exception:
        return None


def del_anio(f):
    if not (f.get("ok") and f.get("tipo") == "game" and not f.get("por_salir")):
        return False
    d = cuando(f.get("fecha", ""))
    return d is not None and DESDE <= d <= HASTA


def main():
    fichas = json.loads(FICHAS.read_text(encoding="utf-8"))
    juegos = {a: f for a, f in fichas.items() if del_anio(f)}
    print(f"{len(fichas)} fichas, {len(juegos)} juegos salidos en la edicion {ANIO}", flush=True)
    filas = []
    for n, (appid, f) in enumerate(sorted(juegos.items(), key=lambda kv: int(kv[0])), 1):
        p = puntuar(bajar_resenas(int(appid)))
        filas.append({"appid": int(appid), "nombre": f["nombre"], "estudio": ", ".join(f["estudios"]),
                      "fecha": f["fecha"], "gratis": f["gratis"], "trailer": f["trailer"], **p})
        print(f"{n}/{len(juegos)} {f['nombre']}: {p['validas']} validas", flush=True)
    filas.sort(key=lambda x: -x["puntaje"])
    (AQUI / "datos" / "ranking.json").write_text(json.dumps(filas, ensure_ascii=False, indent=1), encoding="utf-8")

    def tabla(fs):
        out = ["| # | Juego | Estudio | Puntaje | Positivas | Resenias validas | Horas (mediana) |", "|---|---|---|---|---|---|---|"]
        for i, x in enumerate(fs, 1):
            out.append(f"| {i} | [{x['nombre']}](https://store.steampowered.com/app/{x['appid']}) | {x['estudio']} | "
                       f"**{x['puntaje']}** | {x['pct']} % | {x['validas']} | {x['horas_mediana']} |")
        return "\n".join(out)

    pagos = [x for x in filas if not x["gratis"]]
    md = [f"# Ranking {ANIO} (prueba)", "",
          f"Juegos argentinos salidos en Steam del 1/12/{ANIO-1} al 30/11/{ANIO}: {len(filas)}. Formula en `premiar.py`.", "",
          f"## Principal (pagos, {MINIMO}+ resenias validas)", "", tabla([x for x in pagos if x["validas"] >= MINIMO]), "",
          f"## Joya escondida (pagos, {MINIMO_JOYA} a {MINIMO-1})", "", tabla([x for x in pagos if MINIMO_JOYA <= x["validas"] < MINIMO]), "",
          "## Gratis (aparte: sin compra no hay costo para inflar)", "", tabla([x for x in filas if x["gratis"] and x["validas"] >= MINIMO_JOYA]), "",
          f"## Sin datos suficientes (menos de {MINIMO_JOYA})", "",
          ", ".join(f"{x['nombre']} ({x['validas']})" for x in filas if x["validas"] < MINIMO_JOYA)]
    (AQUI / "RANKING.md").write_text("\n".join(md), encoding="utf-8")
    print("listo: RANKING.md")


if __name__ == "__main__":
    main()
