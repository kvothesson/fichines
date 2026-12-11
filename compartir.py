"""Arma ganadores.png: una sola imagen con los ganadores, para compartir.

Lee datos/ternas.json y datos/fichas.json. Necesita Pillow.
"""
import io, json, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).parent
ANIO = 2026
FONDO, PANEL, LINEA, TINTA, GRIS, AMBAR = "#04080d", "#0b1219", "#16303f", "#d8f3ff", "#7f9fb3", "#ffb347"
ANCHO, MARGEN, HUECO = 1200, 40, 20

ternas = json.loads((AQUI / "datos" / "ternas.json").read_text(encoding="utf-8"))
fichas = json.loads((AQUI / "datos" / "fichas.json").read_text(encoding="utf-8"))


def letra(t, archivo="segoeuib.ttf"):
    try:
        return ImageFont.truetype(f"C:/Windows/Fonts/{archivo}", t)
    except OSError:
        return ImageFont.load_default(t)


def foto(appid, ancho, alto):
    url = fichas[str(appid)]["imagen"]
    datos = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
    im = Image.open(io.BytesIO(datos)).convert("RGB")
    # recorta al centro para llenar el hueco sin deformar
    escala = max(ancho / im.width, alto / im.height)
    im = im.resize((round(im.width * escala), round(im.height * escala)), Image.LANCZOS)
    x, y = (im.width - ancho) // 2, (im.height - alto) // 2
    return im.crop((x, y, x + ancho, y + alto))


def partir(lapiz, texto, fuente, ancho, renglones=2):
    """Corta el texto en renglones que entren en el ancho."""
    salida, actual = [], ""
    for palabra in texto.split():
        prueba = (actual + " " + palabra).strip()
        if lapiz.textlength(prueba, font=fuente) <= ancho or not actual:
            actual = prueba
        else:
            salida.append(actual)
            actual = palabra
    salida.append(actual)
    if len(salida) > renglones:
        salida = salida[:renglones]
        while lapiz.textlength(salida[-1] + "…", font=fuente) > ancho:
            salida[-1] = salida[-1][:-1]
        salida[-1] += "…"
    return salida


def chapa(lapiz, x, y, texto, fuente):
    w = lapiz.textlength(texto, font=fuente)
    lapiz.rounded_rectangle((x, y, x + w + 20, y + fuente.size + 12), 8, fill=AMBAR)
    lapiz.text((x + 10, y + 4), texto, font=fuente, fill=FONDO)


def coma(n):
    return str(n).replace(".", ",")


principal, resto = ternas[0], ternas[1:]
celda = (ANCHO - 2 * MARGEN - 2 * HUECO) // 3
alto_foto = round(celda * 215 / 460)
alto_celda = alto_foto + 100
filas = -(-len(resto) // 3)
ALTO = 150 + 300 + filas * (alto_celda + HUECO) + 90

im = Image.new("RGB", (ANCHO, ALTO), FONDO)
lapiz = ImageDraw.Draw(im)

# Titulo
t = letra(76)
lapiz.text((MARGEN, 26), "Los ", font=t, fill=TINTA)
x = MARGEN + lapiz.textlength("Los ", font=t)
lapiz.text((x, 26), "Fichines", font=t, fill=AMBAR)
x += lapiz.textlength("Fichines ", font=t)
lapiz.text((x, 26), str(ANIO), font=t, fill=TINTA)
lapiz.text((MARGEN + 2, 120), "Premios a los videojuegos argentinos · sin propagandas · sin jurado · fórmula abierta",
           font=letra(22, "segoeui.ttf"), fill=GRIS)

# Juego del anio, en grande
y = 160
g = principal["ternados"][0]
w, h = 560, round(560 * 215 / 460)
lapiz.rounded_rectangle((MARGEN - 1, y - 1, ANCHO - MARGEN, y + h), 14, fill=PANEL, outline=AMBAR, width=2)
im.paste(foto(g["appid"], w, h - 2), (MARGEN + 1, y + 1))
tx = MARGEN + w + 32
chapa(lapiz, tx, y + 20, principal["nombre"].upper(), letra(20, "consolab.ttf"))
ty = y + 64
for renglon in partir(lapiz, g["nombre"], letra(40), ANCHO - MARGEN - tx - 24):
    lapiz.text((tx, ty), renglon, font=letra(40), fill=TINTA)
    ty += 46
lapiz.text((tx, ty + 4), g["estudio"], font=letra(24, "segoeui.ttf"), fill=GRIS)
lapiz.text((tx, y + h - 46), f"{coma(g['puntaje'])} puntos · {coma(g['pct'])} % positivas · {g['validas']} reseñas",
           font=letra(20, "consola.ttf"), fill=AMBAR)

# El resto de las ternas
y0 = y + h + 34
for i, t in enumerate(resto):
    g = t["ternados"][0]
    cx = MARGEN + (i % 3) * (celda + HUECO)
    cy = y0 + (i // 3) * (alto_celda + HUECO)
    lapiz.rounded_rectangle((cx, cy, cx + celda, cy + alto_celda), 14, fill=PANEL, outline=LINEA)
    im.paste(foto(g["appid"], celda - 2, alto_foto), (cx + 1, cy + 1))
    chapa(lapiz, cx + 10, cy + 10, t["nombre"].upper(), letra(15, "consolab.ttf"))
    ty = cy + alto_foto + 12
    for renglon in partir(lapiz, g["nombre"], letra(23), celda - 28, 2):
        lapiz.text((cx + 14, ty), renglon, font=letra(23), fill=TINTA)
        ty += 28
    estudio = partir(lapiz, g["estudio"], letra(17, "segoeui.ttf"), celda - 28, 1)[0]
    lapiz.text((cx + 14, cy + alto_celda - 30), estudio, font=letra(17, "segoeui.ttf"), fill=GRIS)

# Pie: de donde sale y donde verlo
py = ALTO - 70
lapiz.line((MARGEN, py - 14, ANCHO - MARGEN, py - 14), fill=LINEA)
lapiz.text((MARGEN, py), "Los tráilers de los ternados y la fórmula:", font=letra(22, "segoeui.ttf"), fill=GRIS)
enlace = "kvothesson.com/fichines"
lapiz.text((ANCHO - MARGEN - lapiz.textlength(enlace, font=letra(26, "consolab.ttf")), py - 2), enlace, font=letra(26, "consolab.ttf"), fill=AMBAR)

im.save(AQUI / "ganadores.png")
print("ganadores.png", im.size)
