"""Toma el pulso: cuantas resenias tiene hoy cada juego del anio.

Cada corrida agrega una fila por juego a datos/pulso.csv. Corriendolo una vez
por semana se ve si, despues de la entrega, los premiados y ternados suman
resenias (o sea, jugadores) mas rapido que antes y mas rapido que el resto.
Es un pedido liviano por juego: no vuelve a bajar todas las resenias.
"""
import csv, datetime, json, time
from pathlib import Path
from premiar import pedir

AQUI = Path(__file__).parent
CSV = AQUI / "datos" / "pulso.csv"
ranking = json.loads((AQUI / "datos" / "ranking.json").read_text(encoding="utf-8"))
ternas = json.loads((AQUI / "datos" / "ternas.json").read_text(encoding="utf-8"))
ganadores = {t["ternados"][0]["appid"] for t in ternas}
ternados = {x["appid"] for t in ternas for x in t["ternados"]} - ganadores

hoy = datetime.date.today().isoformat()
nuevo = not CSV.exists()
with CSV.open("a", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    if nuevo:
        w.writerow(["fecha", "appid", "nombre", "grupo", "resenas", "positivas"])
    for x in ranking:
        s = pedir({"appid": x["appid"], "languages": ["all"], "purchase_type": 0, "num_per_page": 1})["query_summary"]
        grupo = "ganador" if x["appid"] in ganadores else "ternado" if x["appid"] in ternados else "resto"
        w.writerow([hoy, x["appid"], x["nombre"], grupo, s.get("total_reviews", 0), s.get("total_positive", 0)])
        time.sleep(0.5)

# Resumen: total de resenias por grupo en cada fecha tomada
filas = list(csv.DictReader(CSV.open(encoding="utf-8")))
fechas = sorted({r["fecha"] for r in filas})
for g in ("ganador", "ternado", "resto"):
    print(g.ljust(8), " | ".join(f"{d}: {sum(int(r['resenas']) for r in filas if r['fecha'] == d and r['grupo'] == g)}" for d in fechas))
