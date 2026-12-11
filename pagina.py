"""Arma las ternas y la pagina. Lee datos/ranking.json y datos/fichas.json.

Cada terna sale de una regla escrita aca abajo, sin jurado ni voto.
El primero de cada terna es el ganador.
"""
import html, json
from pathlib import Path
from premiar import cuando

AQUI = Path(__file__).parent
ANIO = 2026
MINIMO, MINIMO_JOYA = 30, 10

fichas = json.loads((AQUI / "datos" / "fichas.json").read_text(encoding="utf-8"))
ranking = json.loads((AQUI / "datos" / "ranking.json").read_text(encoding="utf-8"))
for x in ranking:
    f = fichas[str(x["appid"])]
    x["generos"], x["imagen"] = f["generos"], f["imagen"]

pagos = [x for x in ranking if not x["gratis"]]
principal = [x for x in pagos if x["validas"] >= MINIMO]          # ya viene ordenado por puntaje
joyas = [x for x in pagos if MINIMO_JOYA <= x["validas"] < MINIMO]


etiquetas = json.loads((AQUI / "datos" / "etiquetas.json").read_text(encoding="utf-8"))


def etiqueta(palabra, entre=5):
    """Juegos con esa palabra entre sus `entre` etiquetas mas votadas en Steam."""
    return [x for x in principal if any(palabra in e for e in etiquetas[str(x["appid"])][:entre])]


def es_debut(x):
    """Ningun estudio del juego tiene otro juego anterior en el catalogo."""
    mia = cuando(x["fecha"])
    for a, f in fichas.items():
        if int(a) == x["appid"] or not f.get("ok") or f.get("tipo") != "game" or f.get("por_salir"):
            continue
        if set(f["estudios"]) & set(fichas[str(x["appid"])]["estudios"]):
            otra = cuando(f["fecha"])
            if otra is None or mia is None or otra < mia:
                return False
    return True


def genero(g):
    return [x for x in principal if g in x["generos"]]


# (nombre, regla en una linea, lista ordenada, cuantos ternados, dato a mostrar)
TERNAS = [
    ("Juego del año", f"Los de mayor puntaje entre los que tienen {MINIMO} o más reseñas válidas.", principal, 5, "puntaje"),
    ("Joya escondida", f"Mayor puntaje entre los que tienen de {MINIMO_JOYA} a {MINIMO-1} reseñas: poca gente los jugó, casi todos los recomiendan.", joyas, 3, "puntaje"),
    ("Mejor debut", "Mayor puntaje entre los primeros juegos de un estudio: ninguno de sus autores tenía otro juego en Steam.", [x for x in principal if es_debut(x)], 3, "puntaje"),
    ("Mejor terror", "Mayor puntaje entre los que tienen Terror entre sus 5 etiquetas más votadas en Steam.", etiqueta("Horror"), 3, "puntaje"),
    ("Mejor aventura", "Mayor puntaje entre los que Steam clasifica como Aventura.", genero("Adventure"), 3, "puntaje"),
    ("Mejor simulación", "Mayor puntaje entre los que Steam clasifica como Simulación.", genero("Simulation"), 3, "puntaje"),
    ("Mejor rol", "Mayor puntaje entre los que Steam clasifica como Rol.", genero("RPG"), 3, "puntaje"),
    ("No lo podés soltar", "Más horas jugadas (mediana de quienes reseñaron), con 80 puntos o más.",
     sorted([x for x in principal if x["puntaje"] >= 80], key=lambda x: -x["horas_mediana"]), 3, "horas"),
    ("Cortito y al pie", "Mayor puntaje entre los que se juegan en menos de 3 horas.",
     [x for x in principal if x["horas_mediana"] < 3], 3, "puntaje"),
    ("El más jugado", "Más reseñas válidas de compradores, con 80 puntos o más.",
     sorted([x for x in principal if x["puntaje"] >= 80], key=lambda x: -x["validas"]), 3, "resenas"),
]

# La ceremonia va en este orden, de a un sobre, empezando por Juego del anio.
# Un premio por juego: el que ya gano un sobre no compite en los siguientes.
# Como cada terna aparece recien cuando se abrio el sobre anterior, al verla
# ya sabes quien gano antes: no hay nada que deducir.
ternas, ya_ganaron = [], set()
for n, r, l, k, d in TERNAS:
    l = [x for x in l if x["appid"] not in ya_ganaron]
    if len(l) >= 3:
        ternas.append({"nombre": n, "regla": r, "dato": d, "ternados": l[:k]})
        ya_ganaron.add(l[0]["appid"])
(AQUI / "datos" / "ternas.json").write_text(json.dumps(
    [{"nombre": t["nombre"], "regla": t["regla"],
      "ternados": [{k: x[k] for k in ("appid", "nombre", "estudio", "puntaje", "pct", "validas", "horas_mediana")} for x in t["ternados"]]}
     for t in ternas], ensure_ascii=False, indent=1), encoding="utf-8")

e = html.escape


def dato(x, d):
    if d == "horas":
        return f"{str(x['horas_mediana']).replace('.', ',')} h", "horas de juego"
    if d == "resenas":
        return f"{x['validas']:,}".replace(",", "."), "reseñas válidas"
    return str(x["puntaje"]).replace(".", ","), "puntos"


# ---------------------------------------------------------------- pagina
SITIO = "https://kvothesson.com/fichines/"      # donde va a vivir; sale en canonical, Open Graph y datos
METRICAS = "https://fichines-metricas.kvothesson.workers.dev"                                   # URL del Worker de metricas/ ; vacio = no se mide nada
NOMBRE = f"Los Fichines {ANIO}"
RESUMEN = (f"Premios a los videojuegos argentinos de {ANIO}, sin propagandas ni jurado: {len(ranking)} juegos, "
           f"{len(ternas)} ternas con tráiler y una fórmula abierta sobre reseñas de Steam.")
CRISTAL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M12 2.5 20.2 7.2v9.6L12 21.5l-8.2-4.7V7.2z"/><circle cx="12" cy="12" r="2.2" fill="currentColor" stroke="none"/></svg>'
FIRMA = f'<a class="kvo-firma" href="https://kvothesson.com/">{CRISTAL}hecho por Kvothesson</a>'
ICONO = "data:image/svg+xml," + "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M12 2.5 20.2 7.2v9.6L12 21.5l-8.2-4.7V7.2z' fill='%23ffb347'/%3E%3Ccircle cx='12' cy='12' r='3' fill='%2304080d'/%3E%3C/svg%3E"


def coma(n):
    return str(n).replace(".", ",")


def steam(x, lugar):
    return f"https://store.steampowered.com/app/{x['appid']}?utm_source=fichines&utm_campaign={ANIO}&utm_content={lugar}"


def tarjeta(x, d, gana):
    num, etiqueta = dato(x, d)
    detalle = f"{coma(x['pct'])} % positivas · {x['validas']} reseñas · {coma(x['horas_mediana'])} h"
    n = e(x["nombre"])
    return f"""<article class="juego{' gana' if gana else ''}" data-appid="{x['appid']}" data-nombre="{n}" data-estudio="{e(x['estudio'])}"
  data-trailer="{e(x['trailer'] or '')}" data-detalle="{num} {etiqueta} · {detalle}" data-anuncio="{n}, {num} {etiqueta}">
  <button class="foto" type="button" aria-label="Ver tráiler de {n}"><img src="{e(x['imagen'])}" alt="" width="460" height="215"><span class="play" aria-hidden="true">▶ Tráiler</span></button>
  <p class="premio">Ganador</p>
  <div class="ficha"><h3>{n}</h3><p class="estudio">{e(x['estudio'])}</p>
    <a class="steam" href="{steam(x, 'tarjeta')}" target="_blank" rel="noopener" aria-label="Ver {n} en Steam, se abre en otra pestaña">Ver en Steam</a></div>
  <p class="numeros"><b>{num}</b> <i>{etiqueta}</i><span>{detalle}</span></p>
</article>"""


def escena(t, i, total):
    orden = sorted(t["ternados"], key=lambda x: x["nombre"].lower())  # alfabetico: no se adivina el ganador
    gana = t["ternados"][0]
    cartas = "\n".join(tarjeta(x, t["dato"], x is gana) for x in orden)
    return f"""<section class="escena terna{' primera' if i == 1 else ''}" aria-labelledby="t{i}" data-sobre="{i}">
  <header><p class="paso">Sobre {i} de {total}</p><h2 id="t{i}">{e(t['nombre'])}</h2><p>{e(t['regla'])}</p></header>
  <div class="cuerpo"><div class="ternados n{len(orden)}" style="--n:{len(orden)}">{cartas}</div></div>
</section>"""


BASE = r"""
*{box-sizing:border-box}
html{background:var(--ground)}
body{margin:0;background:var(--ground);color:var(--ink);font:400 15px/1.4 var(--font-sans)}
button{font:inherit;color:inherit}
a{color:var(--ink)}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
h1,h2{font-family:var(--font-display);font-weight:800;line-height:1.05;margin:0}
.kvo-firma{display:inline-flex;align-items:center;gap:var(--space-2);color:var(--muted);font:400 12px/1.45 var(--font-mono);text-decoration:none}
.kvo-firma svg{width:16px;height:16px;flex:none}
.solo-lector{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""

ESTILO = BASE + r"""
/* Sin JavaScript la pagina es un documento comun: todo a la vista, con scroll. */
.escena{padding:var(--space-4) var(--space-3);max-width:1240px;margin:0 auto}
.tapa{text-align:center;padding-top:var(--space-5)}
.tapa h1{font-size:clamp(44px,11vw,104px);letter-spacing:-2px}
.tapa h1 span{color:var(--accent)}
.tapa p{color:var(--muted);max-width:600px;margin:var(--space-3) auto 0;font-size:clamp(15px,2.2vw,18px)}
.tapa .chapa{font:400 12px/1.45 var(--font-mono);border:1px solid var(--line);border-radius:var(--radius-full);padding:6px 16px;display:inline-block;margin-top:var(--space-4)}
.paso{margin:0;color:var(--accent);font:400 12px/1.45 var(--font-mono);letter-spacing:2px;text-transform:uppercase}
.terna h2{font-size:clamp(26px,4.4vw,40px)}
.terna header p:last-child{margin:6px 0 0;color:var(--muted);font-size:clamp(13px,1.7vw,16px)}
.cuerpo{padding:14px 0}
.ternados{display:grid;gap:14px;grid-template-columns:repeat(var(--n),minmax(0,1fr))}
.juego{position:relative;display:flex;flex-direction:column;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius-m);overflow:hidden}
.foto{position:relative;display:block;width:100%;aspect-ratio:460/215;padding:0;border:0;background:#000;cursor:pointer}
.foto:focus-visible{outline-offset:-4px}
.foto img{width:100%;height:100%;object-fit:cover;display:block}
.play{position:absolute;left:8px;bottom:8px;background:#04080dd9;border-radius:var(--radius-full);padding:3px 10px;font-size:12px}
.foto:hover .play{background:var(--accent);color:var(--on-accent)}
.premio{position:absolute;top:8px;left:8px;margin:0;background:var(--accent);color:var(--on-accent);font:700 11px/1.45 var(--font-mono);border-radius:6px;padding:1px 8px;text-transform:uppercase;letter-spacing:1px;pointer-events:none}
.juego:not(.gana) .premio{display:none}
.ficha{padding:10px 14px 0}
.ficha h3{margin:0;font-size:clamp(15px,1.5vw,19px);line-height:1.2}
.estudio{margin:2px 0 0;color:var(--muted);font-size:13px}
.steam{display:inline-block;padding:6px 0;font-size:13px;color:var(--muted);text-underline-offset:3px}
.steam:hover{color:var(--accent)}
.numeros{margin:auto 0 0;padding:4px 14px 12px}
.numeros b{font:400 26px/1.2 var(--font-mono);color:var(--accent)}.numeros i{font-style:normal}
.numeros span{display:block;color:var(--muted);font:400 12px/1.45 var(--font-mono)}
.gana{border-color:var(--accent);outline:1px solid var(--accent)}
.formula h2{font-size:clamp(24px,4vw,36px);margin-bottom:var(--space-2)}
.formula p,.formula li{font-size:clamp(13px,1.6vw,16px);margin:6px 0}
.formula ol{padding-left:20px;margin:4px 0}
.formula .cierre{display:flex;flex-wrap:wrap;gap:var(--space-2) var(--space-4);align-items:center;margin-top:var(--space-3)}
.pie,.cine{display:none}

/* Con JavaScript: una pantalla por parte, nada se desplaza. */
.js,.js body{height:100%;overflow:hidden}
.js .escena{position:fixed;inset:0 0 76px 0;display:none;flex-direction:column;padding:20px 24px 0}
.js .escena.activa{display:flex;animation:entra .18s ease-out}
@keyframes entra{from{opacity:0}}
.js .tapa{justify-content:center;align-items:center}
.js .terna.primera h2{color:var(--accent)}
.js .cuerpo{flex:1;min-height:0;display:flex;align-items:center;justify-content:center;overflow:auto}
/* el ancho de las tarjetas se achica si la ventana es baja, para que entren sin scroll */
.js .ternados{--alto:calc(100dvh - 430px);width:100%;
  max-width:min(100%,max(calc(var(--n)*150px),calc(var(--n)*var(--alto)*2.14 + (var(--n) - 1)*14px)))}
.js .terna:not(.abierta) .numeros{visibility:hidden}
.js .terna:not(.abierta) .premio{display:none}
.js .terna:not(.abierta) .gana{border-color:var(--line);outline:0}
.js .abierta .juego:not(.gana) .foto img{opacity:.45}
.js .formula{overflow:auto;justify-content:center}
.js .pie{position:fixed;left:0;right:0;bottom:0;height:76px;display:flex;align-items:center;justify-content:center;gap:var(--space-2);padding:0 var(--space-3)}
.pie button{min-height:48px;border-radius:var(--radius-full);padding:0 26px;font-size:16px;font-weight:600;cursor:pointer;border:1px solid var(--line-strong);background:none}
#accion{background:var(--accent);color:var(--on-accent);border-color:var(--accent)}
#atras{padding:0 18px}#atras[hidden]{display:none}
/* Trailer en grande, encima de todo */
.js .cine[open]{display:flex}
.cine{flex-direction:column;align-items:center;justify-content:center;gap:var(--space-2);width:100%;height:100%;max-width:none;max-height:none;margin:0;padding:var(--space-3);border:0;background:#04080df2;color:var(--ink)}
.cine::backdrop{background:#04080d}
.cine video{width:min(1100px,100%);max-height:60dvh;aspect-ratio:16/9;background:#000;border-radius:var(--radius-s)}
.cine h2{font-size:22px;text-align:center}.cine p{margin:0;color:var(--muted);font-size:13px;text-align:center}
.cine .datos{font-family:var(--font-mono);font-size:12px}
.cine:not(.revelado) .datos{visibility:hidden}
.cine .steam{background:var(--accent);color:var(--on-accent);font-weight:600;font-size:15px;text-decoration:none;border-radius:var(--radius-full);padding:12px 24px}
.cine .cerrar{position:absolute;top:8px;right:8px;width:48px;height:48px;background:none;border:0;font-size:32px;line-height:1;cursor:pointer;border-radius:var(--radius-full)}

@media(max-width:760px){
  .ternados{grid-template-columns:1fr}
  .js .escena{padding:14px 14px 0}
  .js .cuerpo{padding:10px 0}
  /* los renglones se reparten el alto libre, con un tope para que no queden estirados */
  .js .ternados{--renglon:116px;gap:8px;max-width:100%;grid-auto-rows:minmax(0,1fr);height:min(100%,calc(var(--n)*var(--renglon)))}
  .js .ternados.n3{--renglon:214px}
  .js .juego{display:grid;grid-template-columns:36% minmax(0,1fr) auto;align-items:center;border-radius:12px}
  .js .foto{aspect-ratio:auto;height:100%;min-height:56px}
  .js .foto img{position:absolute;inset:0}
  .js .play{font-size:0;padding:0;left:6px;bottom:6px}.js .play::before{content:"▶";font-size:11px;padding:3px 7px;display:block}
  .js .premio{font-size:10px;top:5px;left:5px;padding:0 6px}
  .js .ficha{padding:4px 10px}
  .js .ficha h3{font-size:15px}.js .estudio{font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .js .steam{padding:4px 0 2px}
  .js .numeros{margin:0;padding:6px 10px 6px 0;text-align:right}
  .js .numeros b{display:block;font-size:20px}.js .numeros i{font-size:11px;color:var(--muted)}.js .numeros span{display:none}
  /* con tres ternados hay lugar: foto arriba a lo ancho, datos abajo */
  .js .n3 .juego{grid-template-columns:minmax(0,1fr) auto;grid-template-rows:minmax(0,1fr) auto}
  .js .n3 .foto{grid-column:1/-1}
  .js .n3 .ficha{padding:6px 12px}.js .n3 .ficha h3{font-size:17px}
  .js .n3 .numeros{padding:6px 12px 6px 0}
}
"""

GUION = r"""
const METRICAS=document.documentElement.dataset.metricas;
// Metricas anonimas: que sobre se abre, que trailer se mira y que juego se va a ver a Steam.
// Sin cookies ni datos personales: un numero al azar que vive solo en esta pestaña.
function medir(ev,datos){
  if(!METRICAS)return;
  try{
    let id=sessionStorage.getItem('fichin'); if(!id){id=Math.random().toString(36).slice(2,12);sessionStorage.setItem('fichin',id);}
    const de=new URLSearchParams(location.search).get('de')||(document.referrer?new URL(document.referrer).hostname:'');
    navigator.sendBeacon(METRICAS+'/evento',JSON.stringify(Object.assign({ev,id,movil:matchMedia('(max-width:760px)').matches?1:0,origen:de},datos)));
  }catch(e){}
}
document.addEventListener('click',e=>{
  const a=e.target.closest('a.steam'); if(!a)return;
  const j=a.closest('[data-appid]'); medir('steam',{appid:+(j?j.dataset.appid:a.dataset.appid),lugar:a.dataset.lugar||'tarjeta'});
});
medir('visita',{lugar:document.body.dataset.pagina});
if(document.body.dataset.pagina==='entrega'){
const escenas=[...document.querySelectorAll('.escena')], accion=document.getElementById('accion'), atras=document.getElementById('atras'), voz=document.getElementById('voz');
let actual=0;
// Mientras mirás una terna, baja el arranque de cada trailer en 480p (unos 700 KB por juego).
// Queda en la memoria del navegador, asi al tocarlo empieza casi al instante.
// Con ahorro de datos activado no se precarga nada.
async function precargar(u){
  const txt=async x=>(await fetch(x)).text(), m=await txt(u), L=m.split('\n');
  let i=L.findIndex(l=>/RESOLUTION=\d+x480/.test(l)); if(i<0)i=L.findIndex(l=>l.startsWith('#EXT-X-STREAM-INF'));
  const listas=i<0?[]:[new URL(L[i+1].trim(),u).href], a=m.match(/TYPE=AUDIO[^\n]*URI="([^"]+)"/);
  if(a)listas.push(new URL(a[1],u).href);
  await Promise.all(listas.map(async l=>{
    const p=await txt(l), mapa=p.match(/#EXT-X-MAP:URI="([^"]+)"/), seg=p.split('\n').find(x=>x&&!x.startsWith('#'));
    for(const x of [mapa&&mapa[1],seg]) if(x) await (await fetch(new URL(x.trim(),l).href)).arrayBuffer();
  }));
}
async function precargarEscena(s){
  if(navigator.connection&&navigator.connection.saveData)return;
  for(const j of s.querySelectorAll('.juego')){
    if(!j.dataset.trailer||j.dataset.listo)continue;
    j.dataset.listo=1; try{await precargar(j.dataset.trailer);}catch(e){}
  }
}
function mostrar(i,callado){
  actual=i;
  escenas.forEach((s,k)=>s.classList.toggle('activa',k===i));
  const s=escenas[i], terna=s.classList.contains('terna'); atras.hidden=i===0;
  precargarEscena(s);
  accion.textContent = i===0 ? 'Empezar la entrega'
    : terna ? (!s.classList.contains('abierta') ? 'Abrir el sobre' : escenas[i+1].classList.contains('terna') ? 'Siguiente sobre' : 'Cómo se elige')
    : 'Volver al principio';
  // El foco queda en el boton; el cambio de pantalla se le cuenta al lector de pantalla.
  if(!callado) voz.textContent = terna
    ? s.querySelector('.paso').textContent+': '+s.querySelector('h2').textContent+'. Ternados: '+[...s.querySelectorAll('.juego')].map(j=>j.dataset.nombre).join(', ')+'.'
    : s.querySelector('h1,h2').textContent;
  if(s.classList.contains('formula'))medir('fin',{});
}
accion.onclick=()=>{
  const s=escenas[actual];
  if(s.classList.contains('terna')&&!s.classList.contains('abierta')){
    s.classList.add('abierta'); mostrar(actual,true);
    voz.textContent='Ganador de '+s.querySelector('h2').textContent+': '+s.querySelector('.gana').dataset.anuncio+'.';
    medir('sobre',{sobre:+s.dataset.sobre});
  } else mostrar(actual+1<escenas.length?actual+1:0);
};
atras.onclick=()=>mostrar(actual-1);
const cine=document.querySelector('.cine'), video=cine.querySelector('video'); let hls=null;
document.querySelectorAll('.juego .foto').forEach(b=>b.onclick=()=>{
  const j=b.closest('.juego'), u=j.dataset.trailer, a=cine.querySelector('a');
  cine.querySelector('h2').textContent=j.dataset.nombre;
  cine.querySelector('.estudio').textContent=j.dataset.estudio;
  cine.querySelector('.datos').textContent=j.dataset.detalle;
  a.href=j.querySelector('.steam').href.replace('utm_content=tarjeta','utm_content=trailer'); a.dataset.appid=j.dataset.appid;
  a.setAttribute('aria-label','Ver '+j.dataset.nombre+' en Steam, se abre en otra pestaña');
  cine.classList.toggle('revelado',j.closest('.terna').classList.contains('abierta'));
  cine.showModal();   // el navegador encierra el foco adentro, cierra con Escape y lo devuelve al salir
  medir('trailer',{appid:+j.dataset.appid});
  if(!u)return;
  // Primero el reproductor propio, que deja elegir la calidad; el del navegador queda para iPhone.
  if(window.Hls&&Hls.isSupported()){
    // Arranca en 480p (liviano, empieza rapido) y sube solo si la conexion da, con tope en 720p.
    hls=new Hls({autoStartLoad:false,capLevelToPlayerSize:true,maxBufferLength:12});
    hls.on(Hls.Events.MANIFEST_PARSED,()=>{
      const por=a=>hls.levels.findIndex(l=>l.height===a), i=por(480), tope=por(720);
      if(tope>=0)hls.autoLevelCapping=tope;
      hls.startLoad(-1); hls.nextLoadLevel=i<0?0:i;
    });
    hls.loadSource(u);hls.attachMedia(video);
  } else if(video.canPlayType('application/vnd.apple.mpegurl')) video.src=u;
  video.play().catch(()=>{});
});
cine.addEventListener('close',()=>{video.pause();if(hls){hls.destroy();hls=null;}video.removeAttribute('src');video.load();});
cine.querySelector('.cerrar').onclick=()=>cine.close();
cine.onclick=e=>{if(e.target===cine)cine.close();};
addEventListener('keydown',e=>{
  if(cine.open||e.target.closest('a,video'))return;
  if(e.key==='ArrowRight'){e.preventDefault();accion.click();}
  else if(e.key==='ArrowLeft'&&actual>0)mostrar(actual-1);
});
mostrar(0,true);
}
"""


def cabeza(titulo, descripcion, url, extra=""):
    return f"""<!doctype html>
<html lang="es-AR" data-metricas="{METRICAS}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(descripcion)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:locale" content="es_AR"><meta property="og:site_name" content="Los Fichines">
<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(descripcion)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITIO}tapa.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#04080d">
<link rel="icon" href="{ICONO}">
<link rel="alternate" type="application/json" href="{SITIO}datos/ternas.json" title="Ternas y ganadores">
<link rel="alternate" type="application/json" href="{SITIO}datos/ranking.json" title="Ranking completo">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,800&family=JetBrains+Mono:wght@400;700&display=swap">
<link rel="stylesheet" href="marca.css">
{extra}"""


def juego_ld(x, premio=None):
    j = {"@type": "VideoGame", "name": x["nombre"], "url": f"https://store.steampowered.com/app/{x['appid']}",
         "image": x["imagen"], "gamePlatform": "PC", "author": [{"@type": "Organization", "name": s.strip()} for s in x["estudio"].split(",")],
         "countryOfOrigin": {"@type": "Country", "name": "Argentina"}}
    if premio:
        j["award"] = f"{NOMBRE}: {premio}"
    return j


DATOS_LD = {
    "@context": "https://schema.org", "@type": "WebPage", "name": NOMBRE, "description": RESUMEN, "url": SITIO, "inLanguage": "es-AR",
    "datePublished": f"{ANIO}-12-10", "isAccessibleForFree": True,
    "publisher": {"@type": "Organization", "name": "Kvothesson", "url": "https://kvothesson.com/"},
    "mainEntity": {"@type": "ItemList", "name": f"Ganadores de {NOMBRE}", "numberOfItems": len(ternas),
                   "itemListElement": [{"@type": "ListItem", "position": i, "name": f"{t['nombre']}: {t['ternados'][0]['nombre']}",
                                        "item": juego_ld(t["ternados"][0], t["nombre"])} for i, t in enumerate(ternas, 1)]},
}
LD = '<script type="application/ld+json">' + json.dumps(DATOS_LD, ensure_ascii=False).replace("</", "<\\/") + "</script>"

REGLAS = f"""<ol>
    <li>Entran los juegos argentinos que salieron en Steam entre el 1 de diciembre de {ANIO-1} y el 30 de noviembre de {ANIO}. El que sale en diciembre compite el año siguiente.</li>
    <li>Solo cuentan las reseñas de gente que compró el juego en Steam, no lo recibió gratis y no pidió reembolso, escritas hasta el 9 de diciembre.</li>
    <li>El puntaje es un piso: con esas reseñas, casi seguro que al menos ese porcentaje de jugadores lo recomienda. Con pocas reseñas el piso baja: 10 de 10 no le gana a 480 de 500.</li>
    <li>Hacen falta {MINIMO} reseñas válidas para competir. Con {MINIMO_JOYA} a {MINIMO-1} se compite por Joya escondida.</li>
    <li>Cada juego gana un solo premio: el que ya ganó un sobre no compite en los siguientes. Así suben al escenario más juegos distintos.</li>
  </ol>"""

PAGINA = cabeza(f"{NOMBRE} · premios a los videojuegos argentinos", RESUMEN, SITIO, f"""<link rel="preconnect" href="https://video.akamai.steamstatic.com" crossorigin>
<script>document.documentElement.classList.add('js')</script>
<style>{ESTILO}</style>
{LD}""") + f"""</head><body data-pagina="entrega">
<main>
<section class="escena tapa" aria-labelledby="t0">
  <h1 id="t0">Los <span>Fichines</span> {ANIO}</h1>
  <p>Los premios a los videojuegos argentinos del año. Acá lo único que se muestra son los juegos: cada ternado con su tráiler.</p>
  <p class="chapa">{len(ranking)} juegos compiten · 0 propagandas · fórmula abierta</p>
</section>
{chr(10).join(escena(t, i, len(ternas)) for i, t in enumerate(ternas, 1))}
<section class="escena formula" aria-labelledby="tf">
  <h2 id="tf">Cómo se elige</h2>
  <p>No hay jurado ni voto. Los ganadores salen de una cuenta que cualquiera puede revisar y volver a correr.</p>
  {REGLAS}
  <p class="cierre"><a href="resultados.html">Todos los resultados y los {len(ranking)} juegos</a>{FIRMA}</p>
</section>
</main>
<p id="voz" class="solo-lector" role="status" aria-live="polite"></p>
<nav class="pie" aria-label="Entrega"><button id="atras" type="button" aria-label="Sobre anterior">‹</button><button id="accion" type="button"></button></nav>
<dialog class="cine" aria-labelledby="cine-t"><button class="cerrar" type="button" aria-label="Cerrar el tráiler">×</button>
  <video controls playsinline aria-label="Tráiler"></video>
  <h2 id="cine-t"></h2><p class="estudio"></p><p class="datos"></p><a class="steam" data-lugar="trailer" target="_blank" rel="noopener">Ver en Steam</a></dialog>
<script src="https://cdn.jsdelivr.net/npm/hls.js@1"></script>
<script>{GUION}</script>
</body></html>"""

# ---------------------------------------------------------------- resultados: todo en un documento comun
ESTILO_DOC = BASE + r"""
main{max-width:980px;margin:0 auto;padding:var(--space-4) var(--space-3) var(--space-5)}
h1{font-size:clamp(34px,7vw,64px)}h1 span{color:var(--accent)}
h2{font-size:clamp(22px,3.6vw,30px);margin-top:var(--space-5)}
p,li{max-width:70ch}.bajada{color:var(--muted);font-size:17px}
table{border-collapse:collapse;width:100%;margin-top:var(--space-2)}
caption{text-align:left;color:var(--muted);font-size:13px;padding-bottom:var(--space-1)}
th,td{text-align:left;padding:8px 10px 8px 0;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--muted);font-weight:400;font-size:13px}
td.n,th.n{text-align:right;font-family:var(--font-mono);white-space:nowrap}
tr.gana td{color:var(--accent)}tr.gana a{color:var(--accent)}
.rollo{overflow-x:auto}
footer{margin-top:var(--space-5);display:flex;flex-wrap:wrap;gap:var(--space-2) var(--space-4);align-items:center}
"""


def enlace(x):
    return f'<a class="steam" data-appid="{x["appid"]}" data-lugar="resultados" href="{steam(x, "resultados")}">{e(x["nombre"])}</a>'


def tabla_terna(t):
    filas = "".join(
        f'<tr{" class=gana" if i == 0 else ""}><td>{"Ganador" if i == 0 else "Ternado"}</td><td>{enlace(x)}</td><td>{e(x["estudio"])}</td>'
        f'<td class="n">{" ".join(dato(x, t["dato"]))}</td></tr>' for i, x in enumerate(t["ternados"]))
    return (f'<h3>{e(t["nombre"])}</h3><div class="rollo"><table><caption>{e(t["regla"])}</caption>'
            f'<thead><tr><th scope="col">Resultado</th><th scope="col">Juego</th><th scope="col">Estudio</th><th scope="col" class="n">Dato</th></tr></thead>'
            f'<tbody>{filas}</tbody></table></div>')


def tabla_ranking(lista, titulo):
    filas = "".join(f'<tr><td class="n">{i}</td><td>{enlace(x)}</td><td>{e(x["estudio"])}</td><td class="n">{coma(x["puntaje"])}</td>'
                    f'<td class="n">{coma(x["pct"])} %</td><td class="n">{x["validas"]}</td><td class="n">{coma(x["horas_mediana"])}</td></tr>'
                    for i, x in enumerate(lista, 1))
    return (f'<div class="rollo"><table><caption>{titulo}</caption><thead><tr><th scope="col" class="n">#</th><th scope="col">Juego</th><th scope="col">Estudio</th>'
            f'<th scope="col" class="n">Puntaje</th><th scope="col" class="n">Positivas</th><th scope="col" class="n">Reseñas válidas</th><th scope="col" class="n">Horas (mediana)</th></tr></thead>'
            f'<tbody>{filas}</tbody></table></div>')


pocos = [x for x in ranking if x not in principal and x not in joyas]
gano = ternas[0]["ternados"][0]
RESULTADOS = cabeza(f"Resultados de {NOMBRE}: ganadores, ternados y los {len(ranking)} juegos",
                    f"Todos los ganadores y ternados de {NOMBRE} y el ranking completo de los {len(ranking)} videojuegos argentinos que salieron en Steam.",
                    SITIO + "resultados.html", f"<style>{ESTILO_DOC}</style>") + f"""</head><body data-pagina="resultados">
<main>
<p><a href="./">Ver la entrega, sobre por sobre</a></p>
<h1>Resultados de Los <span>Fichines</span> {ANIO}</h1>
<p class="bajada">{e(gano['nombre'])}, de {e(gano['estudio'])}, es el Juego del año de {NOMBRE}, los premios a los videojuegos argentinos.
Compitieron {len(ranking)} juegos que salieron en Steam entre el 1 de diciembre de {ANIO-1} y el 30 de noviembre de {ANIO}. No hay jurado, voto ni propagandas: gana el que mejor puntaje saca en una fórmula abierta sobre reseñas de Steam.</p>
<h2>Ganadores y ternados</h2>
{chr(10).join(tabla_terna(t) for t in ternas)}
<h2>Cómo se elige</h2>
{REGLAS}
<p>Los datos están para bajar y revisar: <a href="datos/ternas.json">ternas y ganadores</a> y <a href="datos/ranking.json">ranking completo</a>, en JSON.</p>
<h2>Ranking completo</h2>
{tabla_ranking(principal, f"Juegos con {MINIMO} o más reseñas válidas, de mayor a menor puntaje.")}
{tabla_ranking(joyas, f"Juegos con {MINIMO_JOYA} a {MINIMO-1} reseñas válidas: compiten por Joya escondida.")}
<h2>También salieron este año</h2>
<p>Estos {len(pocos)} juegos todavía no tienen reseñas suficientes para competir, o son gratis y Steam no cuenta sus reseñas como compra.</p>
<p>{", ".join(enlace(x) for x in sorted(pocos, key=lambda x: x["nombre"].lower()))}</p>
<footer><span>Los Fichines no tiene relación con ninguna otra entrega de premios. Datos públicos de Steam.</span>{FIRMA}</footer>
</main>
<script>{GUION}</script>
</body></html>"""

# ---------------------------------------------------------------- archivos
WEB = AQUI   # la pagina vive en la raiz del repo: GitHub Pages la sirve desde ahi, junto a los datos crudos
(WEB / "index.html").write_text(PAGINA, encoding="utf-8")
(WEB / "resultados.html").write_text(RESULTADOS, encoding="utf-8")
# Para los buscadores con IA: lo mismo, en texto plano y sin vueltas.
lineas = [f"# {NOMBRE}", "", f"> {RESUMEN}", "",
          f"Sitio: {SITIO}", f"Resultados completos: {SITIO}resultados.html",
          f"Datos: {SITIO}datos/ternas.json y {SITIO}datos/ranking.json", "",
          "## Ganadores", ""]
for t in ternas:
    g = t["ternados"][0]
    lineas.append(f"- {t['nombre']}: {g['nombre']} ({g['estudio']}), {' '.join(dato(g, t['dato']))}. "
                  f"Ternados: {', '.join(x['nombre'] for x in t['ternados'][1:])}.")
lineas += ["", "## Cómo se elige", "",
           f"- Compiten los juegos argentinos que salieron en Steam entre el 1 de diciembre de {ANIO-1} y el 30 de noviembre de {ANIO}.",
           "- Solo cuentan reseñas de quienes compraron el juego en Steam, sin las recibidas gratis ni las reembolsadas.",
           "- El puntaje es el piso de Wilson al 95 % sobre el porcentaje de reseñas positivas.",
           f"- Hacen falta {MINIMO} reseñas válidas; con {MINIMO_JOYA} a {MINIMO-1} se compite por Joya escondida.",
           "- Cada juego gana un solo premio. No hay jurado, voto ni propagandas.",
           "- Los Fichines no tiene relación con ninguna otra entrega de premios.", ""]
(WEB / "llms.txt").write_text("\n".join(lineas), encoding="utf-8")
(WEB / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{SITIO}{p}</loc><lastmod>{ANIO}-12-10</lastmod></url>\n" for p in ("", "resultados.html")) + "</urlset>\n", encoding="utf-8")

# Imagen para cuando se comparte el enlace
try:
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (1200, 630), "#04080d")
    lapiz = ImageDraw.Draw(im)

    def letra(t, archivo="segoeuib.ttf"):
        try:
            return ImageFont.truetype(f"C:/Windows/Fonts/{archivo}", t)
        except OSError:
            return ImageFont.load_default(t)

    lapiz.text((80, 190), "Los ", font=letra(150), fill="#d8f3ff")
    lapiz.text((80 + lapiz.textlength("Los ", font=letra(150)), 190), "Fichines", font=letra(150), fill="#ffb347")
    lapiz.text((84, 370), str(ANIO), font=letra(84), fill="#d8f3ff")
    lapiz.text((84, 500), "Premios a los videojuegos argentinos · sin propagandas · fórmula abierta", font=letra(30, "segoeui.ttf"), fill="#7f9fb3")
    im.save(WEB / "tapa.png")
except ImportError:
    print("sin PIL: no se genero tapa.png")

for t in ternas:
    print(f"{t['nombre']}: " + " | ".join(("* " if i == 0 else "") + x["nombre"] for i, x in enumerate(t["ternados"])))
