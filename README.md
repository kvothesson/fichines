# Los Fichines

Premios a los videojuegos argentinos del año. Sin propagandas, sin jurado y sin voto: cada ternado se muestra con su tráiler y los ganadores salen de una fórmula abierta que cualquiera puede revisar y volver a correr.

**La entrega:** https://kvothesson.com/fichines/ · **Todos los resultados:** https://kvothesson.com/fichines/resultados.html

## La fórmula

1. Compiten los juegos argentinos que salieron en Steam entre el 1 de diciembre del año anterior y el 30 de noviembre. El que sale en diciembre compite el año siguiente, con un año entero de reseñas.
2. De cada juego se bajan todas sus reseñas públicas. Solo cuentan las de gente que compró el juego en Steam, no lo recibió gratis y no pidió reembolso. Comprar, reseñar y devolver no suma nada.
3. El puntaje es el piso de Wilson al 95 %: con esas reseñas, casi seguro que al menos ese porcentaje de jugadores lo recomienda. Con pocas reseñas el piso baja, así que 10 de 10 no le gana a 480 de 500. No gana el más vendido: gana el más querido con evidencia suficiente.
4. Hacen falta 30 reseñas válidas para competir. Con 10 a 29 se compite por Joya escondida.
5. Cada juego gana un solo premio. Los sobres se abren en orden y el que ya ganó uno no compite en los siguientes, así suben al escenario más juegos distintos.

Las ternas y sus reglas están escritas en `pagina.py`, una línea por terna.

## Correrlo vos

Hace falta Python 3 y nada más (Pillow solo para la imagen de compartir).

```
python recolectar.py   # arma el catálogo: datos/fichas.json
python premiar.py      # baja las reseñas y calcula: datos/ranking.json y RANKING.md
python etiquetas.py    # baja las etiquetas de Steam: datos/etiquetas.json
python pagina.py       # arma las ternas y la página
```

Los datos crudos de esta edición están en `datos/`. Si los borrás y corrés todo de nuevo, las reseñas escritas hasta la fecha de corte tienen que dar el mismo resultado.

## Falta un juego o hay uno que no es argentino

El catálogo sale de [videojuegosargentinos.com.ar](https://videojuegosargentinos.com.ar) y de su curador en Steam. Si falta un juego o sobra uno, abrí un issue con el enlace de Steam.

Lo que la fórmula no cubre: los juegos gratis (Steam no cuenta sus reseñas como compra) y los que no están en Steam.

## Métricas

La página cuenta, sin cookies ni datos personales, cuántas veces se abre cada sobre, se mira cada tráiler y se sale a ver cada juego a Steam. El código está en `metricas/`. `pulso.py` anota una vez por semana cuántas reseñas tiene cada juego, para ver si después de la entrega los premiados crecen más rápido que el resto.

Los enlaces a Steam llevan `utm_source=fichines`: si sos de un estudio, en tu panel de Steamworks podés ver cuánta gente te llegó desde acá.

---

Los Fichines no tiene relación con ninguna otra entrega de premios. Datos públicos de Steam. Hecho por [Kvothesson](https://kvothesson.com/).
