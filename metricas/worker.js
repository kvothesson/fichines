// Métricas de Los Fichines: recibe eventos anónimos de la página y los guarda en D1.
// Eventos: visita, sobre {n}, trailer {appid}, steam {appid, lugar}, fin (llegó al último sobre).
// La pregunta que contesta: ¿cuánta gente mandamos a ver cada juego a Steam?
// GET /resumen?clave=  → JSON con los totales. El tablero se arma en la PC (taller: tablero/).
// Las fechas se muestran en hora argentina (UTC-3); D1 guarda en UTC.
const EVENTOS = ['visita', 'sobre', 'trailer', 'steam', 'fin'];

export default {
  async fetch(req, env) {
    const cors = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'POST, OPTIONS', 'Access-Control-Allow-Headers': 'content-type' };
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors });
    const url = new URL(req.url);
    if (req.method === 'POST' && url.pathname === '/evento') {
      let d;
      try { d = JSON.parse((await req.text()).slice(0, 400)); } catch { return new Response('mal', { status: 400, headers: cors }); }
      if (!EVENTOS.includes(d.ev) || typeof d.id !== 'string' || d.id.length > 40) return new Response('mal', { status: 400, headers: cors });
      await env.DB.prepare('INSERT INTO eventos (ev, visitante, appid, sobre, lugar, movil, origen, pais) VALUES (?,?,?,?,?,?,?,?)')
        .bind(d.ev, d.id, Math.max(d.appid | 0, 0), Math.min(Math.max(d.sobre | 0, 0), 30), String(d.lugar ?? '').slice(0, 20),
          d.movil ? 1 : 0, String(d.origen ?? '').slice(0, 40), req.cf?.country || '')
        .run();
      return new Response('ok', { headers: cors });
    }
    const conClave = env.CLAVE && url.searchParams.get('clave') === env.CLAVE;
    if (url.pathname === '/resumen' && conClave) {
      return new Response(JSON.stringify(await resumen(env), null, 2), { headers: { 'content-type': 'application/json; charset=utf-8' } });
    }
    return new Response('Los Fichines · métricas', { headers: cors });
  },
};

const AR = "'-3 hours'";
async function resumen(env) {
  const q = (s) => env.DB.prepare(s).all().then((r) => r.results);
  return {
    visitantes: await q("SELECT COUNT(DISTINCT visitante) n FROM eventos WHERE ev='visita'"),
    por_dia: await q(`SELECT date(ts, ${AR}) dia, COUNT(DISTINCT visitante) visitantes, COUNT(CASE WHEN ev='trailer' THEN 1 END) trailers, COUNT(CASE WHEN ev='steam' THEN 1 END) a_steam FROM eventos GROUP BY dia ORDER BY dia DESC LIMIT 30`),
    // el embudo: de los que entran, cuántos abren un sobre, miran un tráiler, salen a Steam y llegan al final
    embudo: await q("SELECT ev, COUNT(DISTINCT visitante) visitantes, COUNT(*) veces FROM eventos GROUP BY ev"),
    sobres: await q("SELECT sobre, COUNT(DISTINCT visitante) visitantes FROM eventos WHERE ev='sobre' GROUP BY sobre ORDER BY sobre"),
    // por juego: lo que importa para saber si esto le sirve a cada estudio
    juegos: await q("SELECT appid, COUNT(CASE WHEN ev='trailer' THEN 1 END) trailers, COUNT(CASE WHEN ev='steam' THEN 1 END) a_steam, COUNT(DISTINCT CASE WHEN ev='steam' THEN visitante END) personas_a_steam FROM eventos WHERE appid>0 GROUP BY appid ORDER BY a_steam DESC, trailers DESC LIMIT 120"),
    steam_desde: await q("SELECT lugar, COUNT(*) n FROM eventos WHERE ev='steam' GROUP BY lugar ORDER BY n DESC"),
    paginas: await q("SELECT lugar, COUNT(DISTINCT visitante) visitantes FROM eventos WHERE ev='visita' GROUP BY lugar"),
    origen: await q("SELECT origen, COUNT(DISTINCT visitante) visitantes FROM eventos WHERE origen!='' GROUP BY origen ORDER BY visitantes DESC LIMIT 15"),
    celular: await q("SELECT movil, COUNT(DISTINCT visitante) visitantes FROM eventos GROUP BY movil"),
    paises: await q("SELECT pais, COUNT(DISTINCT visitante) visitantes FROM eventos GROUP BY pais ORDER BY visitantes DESC LIMIT 10"),
    ultimo: await q(`SELECT datetime(MAX(ts), ${AR}) ts FROM eventos`),
  };
}
