CREATE TABLE IF NOT EXISTS eventos (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT DEFAULT (datetime('now')),
  ev TEXT NOT NULL,          -- visita, sobre, trailer, steam, fin
  visitante TEXT NOT NULL,   -- número al azar que vive solo en la pestaña, sin datos personales
  appid INTEGER,             -- juego (en trailer y steam)
  sobre INTEGER,             -- número de sobre abierto (en sobre)
  lugar TEXT,                -- visita: entrega o resultados; steam: tarjeta, trailer o resultados
  movil INTEGER,             -- 1 si es celular
  origen TEXT,               -- de dónde llegó (?de=... o el sitio que lo trajo)
  pais TEXT                  -- país según Cloudflare
);
CREATE INDEX IF NOT EXISTS ev_idx ON eventos(ev);
CREATE INDEX IF NOT EXISTS app_idx ON eventos(appid);
