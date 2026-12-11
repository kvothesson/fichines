# Métricas de Los Fichines

Cuenta, sin cookies ni datos personales, cuánta gente abre cada sobre, mira cada tráiler y sale a ver cada juego a Steam.

- `worker.js`: recibe los eventos de la página y los guarda en una base D1 de Cloudflare.
- `esquema.sql`: la tabla.
- `GET /resumen?clave=...`: los totales en JSON. La clave no está en el repo.

Desplegar: `npm ci` y `npm run deploy`, con la clave en `.secretos.json` (`{"CLAVE": "..."}`), que no se sube.
