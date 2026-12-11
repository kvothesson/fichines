"""Arma el catalogo de juegos argentinos en Steam.

Fuentes (publicas):
  1. Directorio videojuegosargentinos.com.ar (indice de busqueda).
  2. Su curador de Steam (id 45013169).
Despues pide la ficha de cada juego a Steam y guarda todo en datos/fichas.json.
Se puede cortar y volver a correr: lo ya bajado no se vuelve a pedir.
"""
import json, re, sys, time, urllib.request
from pathlib import Path

AQUI = Path(__file__).parent
FICHAS = AQUI / "datos" / "fichas.json"
UA = {"User-Agent": "Mozilla/5.0"}


def bajar(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read().decode("utf-8")


def ids_directorio():
    d = json.loads(bajar("https://videojuegosargentinos.com.ar/search-index"))
    return {int(j["appId"]) for j in d["games"]}


def ids_curador():
    ids, inicio = set(), 0
    while True:
        d = json.loads(bajar(
            "https://store.steampowered.com/curator/45013169/ajaxgetfilteredrecommendations/render/"
            f"?query=&start={inicio}&count=50&sort=recent&reset=false"))
        nuevos = {int(x) for x in re.findall(r'data-ds-appid="(\d+)"', d["results_html"])}
        if not nuevos:
            break
        ids |= nuevos
        inicio += 50
        if inicio >= int(d["total_count"]):
            break
        time.sleep(1)
    return ids


def ficha(appid):
    d = json.loads(bajar(f"https://store.steampowered.com/api/appdetails?appids={appid}&l=english&cc=us"))
    d = d[str(appid)]
    if not d.get("success"):
        return {"ok": False}
    x = d["data"]
    return {
        "ok": True,
        "nombre": x.get("name"),
        "tipo": x.get("type"),
        "gratis": x.get("is_free"),
        "estudios": x.get("developers", []),
        "editores": x.get("publishers", []),
        "fecha": x.get("release_date", {}).get("date", ""),
        "por_salir": x.get("release_date", {}).get("coming_soon", False),
        "generos": [g["description"] for g in x.get("genres", [])],
        "imagen": x.get("header_image"),
        "trailer": next((m.get("hls_h264") or m.get("mp4", {}).get("max") or m.get("webm", {}).get("max")
                         for m in x.get("movies", [])), None),
    }


def main():
    a, b = ids_directorio(), ids_curador()
    ids = sorted(a | b)
    print(f"directorio {len(a)}, curador {len(b)}, union {len(ids)}", flush=True)
    fichas = json.loads(FICHAS.read_text(encoding="utf-8")) if FICHAS.exists() else {}
    for n, appid in enumerate(ids, 1):
        if str(appid) in fichas:
            continue
        for intento in range(5):
            try:
                fichas[str(appid)] = ficha(appid)
                break
            except Exception as e:
                print(f"  {appid}: {e}; espero", flush=True)
                time.sleep(60)
        if n % 25 == 0:
            FICHAS.write_text(json.dumps(fichas, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"{n}/{len(ids)}", flush=True)
        time.sleep(1.6)
    FICHAS.write_text(json.dumps(fichas, ensure_ascii=False, indent=1), encoding="utf-8")
    print("listo", len(fichas))


if __name__ == "__main__":
    main()
