"""Baja las etiquetas que los jugadores le ponen a cada juego del anio en Steam.

Sirven para ternas que los generos de Steam no cubren (terror, por ejemplo).
Guarda datos/etiquetas.json: por juego, la lista ordenada de mas a menos votada.
"""
import json, re, time, urllib.request
from pathlib import Path

AQUI = Path(__file__).parent
SALIDA = AQUI / "datos" / "etiquetas.json"
ranking = json.loads((AQUI / "datos" / "ranking.json").read_text(encoding="utf-8"))
etiquetas = json.loads(SALIDA.read_text(encoding="utf-8")) if SALIDA.exists() else {}

for x in ranking:
    a = str(x["appid"])
    if a in etiquetas:
        continue
    req = urllib.request.Request(f"https://store.steampowered.com/app/{a}/?l=english",
                                 headers={"User-Agent": "Mozilla/5.0", "Cookie": "birthtime=0; wants_mature_content=1; lastagecheckage=1-0-1990"})
    pagina = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    m = re.search(r"InitAppTagModal\(\s*\d+,\s*(\[.*?\]),", pagina, re.S)
    lista = sorted(json.loads(m.group(1)), key=lambda t: -t["count"]) if m else []
    etiquetas[a] = [t["name"] for t in lista]
    time.sleep(1)

SALIDA.write_text(json.dumps(etiquetas, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(etiquetas), "juegos;", sum(1 for v in etiquetas.values() if not v), "sin etiquetas")
