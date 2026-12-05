#!/usr/bin/env python3
"""Prototipo: genera fichas de producto, páginas de tienda, historial de ejemplo y sitemap de Pillao Bloques / Pillao Cartas,
y engancha la campanita (junto al nombre) y el enlace a la ficha en app.js / index.html.  Uso: generar.py [--sin-ejemplo]"""
import json, re, os, sys, random, hashlib, unicodedata, html, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paises_web import escribir_sitemap, hreflang_todo, portada_pais, traducir_carpeta

RAIZ = "/home/claude/"
HOY = datetime.date.today()
EJEMPLO = "--sin-ejemplo" not in sys.argv
# En GitHub Actions: «--aqui cartas» o «--aqui bloques» genera solo ese sitio, en la carpeta del propio repo
AQUI = sys.argv[sys.argv.index("--aqui") + 1] if "--aqui" in sys.argv else None

def slug(t, n=80):
    t = unicodedata.normalize("NFD", str(t)); t = re.sub(r"[̀-ͯ]", "", t).lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:n].strip("-")
esc = lambda s: html.escape(str(s if s is not None else ""), quote=True)
def eur(n): return f"{n:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") + " €"

TEMAS = [("Star Wars", r"star wars"), ("Marvel", r"marvel|spider-?man|super heroes|vengadores|avengers"), ("Technic", r"technic"),
  ("Pokémon", r"pok[eé]mon"), ("Animal Crossing", r"animal crossing"), ("Super Mario", r"super mario"), ("Ninjago", r"ninjago"),
  ("Disney", r"disney"), ("Fórmula 1", r"f[oó]rmula 1|\bf1\b|mclaren|mercedes-amg"), ("Harry Potter", r"harry potter|hogwarts"),
  ("One Piece", r"one piece"), ("Icons", r"icons|e\.t\.|gremlins"), ("City", r"\bcity\b"), ("Friends", r"friends")]

DESC_TIENDA = {
  "todoconsolas": ("Todo Consolas", "Tienda online española de videojuegos, consolas y coleccionismo. Sus precios llegan a Pillao directamente de su catálogo, con el envío incluido cuando lo conocemos."),
  "mediamarkt": ("MediaMarkt", "Cadena de electrónica y tecnología con tiendas y venta online en España. Sus precios llegan a Pillao directamente de su catálogo."),
  "miravia": ("Miravia", "Marketplace online de España donde venden muchas tiendas. Sus precios llegan a Pillao directamente de su catálogo."),
  "toysrus": ("Toys\"R\"Us", "Cadena de jugueterías con tiendas y venta online en España. Sus precios llegan a Pillao directamente de su catálogo, con su envío sumado."),
  "game": ("GAME", "Cadena española de tiendas de videojuegos con venta online. Sus precios llegan a Pillao desde sus fichas de producto."),
  "tcgacademy": ("TCG Academy", "Tienda española especializada en juegos de cartas coleccionables. Sus precios llegan a Pillao desde sus fichas de producto."),
  "dracotienda": ("Draco Tienda", "Tienda española de juegos de mesa, rol y cartas. Sus precios llegan a Pillao desde sus fichas de producto."),
  "juguetilandia": ("Juguetilandia", "Juguetería online española con mucho catálogo de LEGO. Sus precios llegan a Pillao desde sus fichas de producto."),
  "ebay": ("eBay", "Mercado online donde venden tanto tiendas como particulares. En Pillao marcamos esas ofertas como «Particular o tienda» y sumamos el envío al precio para que la comparación sea justa."),
}

# Lo bueno y lo malo de cada tienda (como en «Tiendas que comparamos» de Pillao Juegos)
INFO_TIENDA = {
  "todoconsolas": (["Tienda española con envío rápido", "Precios con el envío incluido cuando lo conocemos"], ["Catálogo más corto que los grandes almacenes"]),
  "mediamarkt": (["Gran cadena con tiendas físicas y devolución fácil", "Recogida gratis en tienda"], ["Tiene pocas referencias en su catálogo online"]),
  "miravia": (["Muchas tiendas vendiendo en un solo sitio", "Cupones frecuentes en sus campañas"], ["Vende cada tienda: mira la valoración del vendedor antes de comprar"]),
  "ebay": (["Precios muy variados, a veces por debajo de las tiendas", "Protección al comprador de eBay"], ["Venden tiendas y particulares: revisa el estado y al vendedor", "El envío se paga aparte"]),
  "toysrus": (["Juguetería con tiendas físicas por toda España", "Mucho catálogo de LEGO"], ["El envío se paga aparte salvo en pedidos grandes"]),
  "game": (["Cadena con tiendas físicas por toda España", "Recogida en tienda"], ["El envío se paga aparte"]),
  "tcgacademy": (["Especialistas en cartas coleccionables", "Mucho producto en español"], ["El envío se paga aparte"]),
  "dracotienda": (["Tienda especializada con mucho catálogo", "Buena para Magic y Lorcana"], ["El envío se paga aparte"]),
  "juguetilandia": (["Mucho catálogo de LEGO y juguetes"], ["El envío se paga aparte"]),
  "lego": (["Tienda oficial: todos los sets y exclusivos", "Puntos LEGO Insiders en cada compra"], ["Casi siempre al precio oficial, sin descuento"]),
}
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
EXTRA = {"cupones": [], "conteo": {}}   # lo rellena main() con datos/productos.json

SITIOS = {
 "pillaolegos": dict(sitio="bloques", nombre="Pillao Bloques", dominio="pillaobloques.com", ruta="set", plural="sets", cosa="sets de construcción", marca="LEGO", cuerpo="Sets"),
 "pillaocartas": dict(sitio="cartas", nombre="Pillao Cartas", dominio="pillaocartas.com", ruta="producto", plural="productos", cosa="cartas coleccionables", marca="", cuerpo="Productos"),
}

def conStock(p):
    s = [o for o in p["ofertas"] if o["stock"]]; return s or p["ofertas"]
def mejor(p): return min(conStock(p), key=lambda o: o["total"])

def tema_b(p):
    for t, rx in TEMAS:
        if re.search(rx, p["nombre"], re.I): return t
    return "Otros"
def limpio_b(p):
    n = re.sub(r"^(%s|Super Heroes Marvel|Super Heroes|Pokemon|Formula 1)[:\s]+" % re.escape(tema_b(p)), "", p["nombre"], flags=re.I)
    n = re.sub(r"^[\s®™]*(LEGO[®™]?\s*)?", "", n, flags=re.I)
    if p.get("set"):
        sn = re.escape(str(p["set"]))
        m = re.search(r"\b%s\b" % sn, n)
        if m:
            antes, despues = n[:m.start()].strip(" :·-–,"), n[m.end():].strip(" :·-–,")
            basura = r"^[a-záéíóúñ\s,]{0,40}$"
            if despues and (not antes or len(antes.split()) <= 3 and not re.search(r"[a-záéíóú]{4}", antes)): n = despues
            elif antes and (not despues or re.match(basura, despues) or re.search(r"\blego\b", despues, flags=re.I) and len(despues) < 40): n = antes
            elif antes and despues: n = antes + " " + despues
    n = re.sub(r"(\s+(juguetes\s+)?lego(\s+[\w/+]+){0,3}?)?(\s+(lego|años)[®™]?)*$", "", n, flags=re.I) if re.search(r"\s(juguetes\s+)?lego\b(\s+[\w/+]+){0,3}$", n, flags=re.I) and len(n) > 20 else n
    n = re.sub(r"\s+LEGO[®™]?$", "", n)
    n = re.sub(r"^\d{4,7}:\s*", "", n)
    n = re.sub(r"^(%s|Super Heroes Marvel|Super Heroes|Pokemon|Formula 1|Ninjago|Technic|Star Wars)\s*[:\-–]?\s+" % re.escape(tema_b(p)), "", n, flags=re.I)
    n = re.sub(r"^[\s\-–:]+|[\s\-–:]+$", "", n)
    n = n[:1].upper() + n[1:]
    return n.strip() if len(n.strip()) > 3 else p["nombre"]
def limpio_c(p):
    n = re.sub(r"\bTcg\b", "", re.sub(r"^Coleccion\s+", "", str(p.get("coleccion") or p["nombre"]), flags=re.I), flags=re.I).strip()
    return f'{p["tipo"]} {n}'

ACC = []
def acc_li(x):
    return (f'<li><a href="{esc(x["url"])}" rel="nofollow noopener sponsored" target="_blank"><img src="{esc(x["img"] or "")}" alt="{esc(x["nombre"])}" loading="lazy" referrerpolicy="no-referrer">'
            f'<span><b>{esc(x["nombre"])}</b><small>{eur(x["precio"])} en Toypro (envío aparte)</small></span></a></li>')
def acc_set(p):
    xs = sorted([x for x in ACC if x["set"] == p.get("set")], key=lambda x: (x["tipo"], x["precio"]))
    if not xs: return ""
    return f'<section class="panel"><h2>Luces y pegatinas para este set</h2><ul class="rel">{"".join(acc_li(x) for x in xs)}</ul></section>'
def historial_ejemplo(prods):
    """Historial inventado (90 días) que acaba exactamente en los precios de hoy. Solo para el prototipo."""
    out = {}
    for p in prods:
        rnd = random.Random(int(hashlib.md5(str(p["id"]).encode()).hexdigest()[:8], 16))
        ofs = [o for o in p["ofertas"] if o["stock"]] or p["ofertas"]
        mn, mx = min(o["total"] for o in ofs), max(o["total"] for o in ofs)
        md = round(sum(o["total"] for o in ofs) / len(ofs), 2)
        f, pts = 1.0 + rnd.uniform(0.05, 0.22), []
        for d in range(89, -1, -1):
            if rnd.random() < 0.08: f = 1.0 + rnd.uniform(-0.02, 0.2)
            f += (1.0 - f) * 0.04 + rnd.uniform(-0.01, 0.01)
            fecha = (HOY - datetime.timedelta(days=d)).isoformat()
            a = round(mn * (f if d else 1), 2); b = round(md * (f if d else 1), 2); c = round(mx * (f if d else 1), 2)
            if len(ofs) == 1: b = c = a
            pts.append([fecha, a, min(max(b, a), c), max(c, a)])
        out[slug(p["id"])] = pts
    return out

def titulo_corto(base, nombre, maxi=65):
    """Título de la ficha para Google: corto (≤65 letras) para que no salga cortado en los resultados."""
    base = re.sub(r"\s*\([^)]{20,}\)", "", base).strip()          # fuera los paréntesis largos de descripción
    for t in (f"{base}: precio y ofertas · {nombre}", f"{base}: precio · {nombre}", f"{base} · {nombre}", f"{base}: precio y ofertas", base):
        if len(t) <= maxi: return t
    return base[:maxi - 1].rsplit(" ", 1)[0].rstrip(" ,:·-–(") + "…"

def acortar(t, nombre, maxi=65):
    """Cualquier título de página: si pasa de 65 letras, fuera « · Pillao …» y luego la coletilla tras «:»."""
    if len(t) <= maxi: return t
    t = t[:-len(" · " + nombre)] if t.endswith(" · " + nombre) else t
    if len(t) <= maxi: return t
    if ":" in t and len(t.split(":")[0]) >= 20: t = t.split(":")[0]
    return t if len(t) <= maxi else t[:maxi - 1].rsplit(" ", 1)[0].rstrip(" ,:·-–(") + "…"

def cabecera(c, titulo, desc, canon, extra=""):
    d = c["dominio"]; titulo = acortar(titulo, c["nombre"])
    return f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(titulo)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#eef0f5" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0e1120" media="(prefers-color-scheme: dark)">
<link rel="canonical" href="https://{d}{canon}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="alternate icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/icono-180.png">
<meta property="og:type" content="website"><meta property="og:site_name" content="{c['nombre']}"><meta property="og:locale" content="es_ES">
<meta property="og:title" content="{esc(titulo)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="https://{d}{canon}">
<meta property="og:image" content="https://{d}/og.png"><meta name="twitter:card" content="summary_large_image">
{extra}<link rel="stylesheet" href="/fonts/fuentes.css">
<link rel="stylesheet" href="/estilos.css">
<link rel="stylesheet" href="/comun.css">
<script>try{{var t=localStorage.getItem("tema");if(t==="auto")t=matchMedia("(prefers-color-scheme: light)").matches?"light":"dark";if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
</head>
<body data-sitio="{c['sitio']}" data-nombre="{c['nombre']}">
<header class="cab"><div class="cab__in">
  <a class="marca" href="/" translate="no" aria-label="{c['nombre']}, inicio">{c['logo']}<span>Pillao <b>{c['nombre'].split()[1]}</b></span></a>
  <a class="boton boton--sec" href="/">← Todos los {c['plural']}</a>
</div></header>
'''

TIENDA_ICO = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 9l1.5-5h15L21 9"/><path d="M4 9v11h16V9"/><path d="M3 9h18"/><path d="M9 20v-6h6v6"/></svg>'
ICO_HERMANAS = {
 "juegos": '<svg class="pie-tg-ico" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2.5" y="7" width="19" height="11" rx="5.5"/><path d="M7.5 10.5v4M5.5 12.5h4"/><circle cx="15.5" cy="11.5" r=".6" fill="currentColor"/><circle cx="18" cy="13.5" r=".6" fill="currentColor"/></svg>',
 "bloques": '<svg class="pie-tg-ico" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2.5" y="10" width="19" height="10" rx="2"/><rect x="5.5" y="6" width="5" height="4" rx="1"/><rect x="13.5" y="6" width="5" height="4" rx="1"/></svg>',
 "cartas": '<svg class="pie-tg-ico" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="11" height="15" rx="2" transform="rotate(-8 8.5 12.5)"/><rect x="10" y="4" width="11" height="15" rx="2" transform="rotate(8 15.5 11.5)"/></svg>',
}
HERMANAS = {
 "juegos": ("Pillao Juegos", "Comparador de precios de videojuegos.", "https://pillaojuegos.com/"),
 "bloques": ("Pillao Bloques", "Comparador de precios de sets de construcción.", "https://pillaobloques.com/"),
 "cartas": ("Pillao Cartas", "Comparador de precios de cartas coleccionables.", "https://pillaocartas.com/"),
}
TEXTO_PIE = {
 "bloques": "LEGO es una marca de LEGO Group, que no patrocina ni respalda esta web. Los precios incluyen IVA y envío a España.",
 "cartas": "Pokémon, Lorcana, Magic, Dragon Ball y el resto de marcas son de sus respectivos dueños, que no patrocinan ni respaldan esta web. Los precios incluyen IVA y envío a España.",
}
TELEGRAM = '<a class="pie-tg" href="https://t.me/pillaobloques" target="_blank" rel="noopener" aria-label="Telegram de ofertas: Pillao Bloques" title="Telegram de ofertas: Pillao Bloques"><svg class="pie-tg-ico" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 2 11 13"/><path d="M22 2 15 22l-4-9-9-4 20-7z"/></svg><span><b>Telegram de ofertas: Pillao Bloques</b>Te avisamos de los chollos de sets de LEGO en cuanto aparecen. Gratis y sin spam.</span><span class="pie-tg-btn">Unirme →</span></a>'
# TikTok: con el enlace vacío el botón queda oculto (hidden) hasta que exista la cuenta
TIKTOK = '<a class="pie-tg" href="https://www.tiktok.com/@pillao_bloques" target="_blank" rel="noopener" aria-label="TikTok: @pillao_bloques" title="TikTok: @pillao_bloques"><svg class="pie-tg-ico" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg><span><b>TikTok: @pillao_bloques</b>Vídeos de los mejores chollos y novedades de LEGO, cada día.</span><span class="pie-tg-btn">Seguir →</span></a>'
def pie(c, tiendas, script=True):
    LOGOS_T = {"lego": "lego.com", "miravia": "miravia.es", "toysrus": "toysrus.es", "todoconsolas": "todoconsolas.com", "ebay": "ebay.com", "mediamarkt": "mediamarkt.es", "game": "game.es", "juguetilandia": "juguetilandia.com", "tcgacademy": "tcgacademy.es", "dracotienda": "dracotienda.com"}
    def logo_tienda(t, nom):
        d = LOGOS_T.get(t)
        if d and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logos", d + ".png")):
            return f'<img class="ti-logo" src="/logos/{d}.png" alt="Logo de {esc(nom)}" width="38" height="38" loading="lazy">'
        return f'<span class="ti-ini" aria-hidden="true">{esc(nom[:1])}</span>'
    def tarjeta(t):
        nom, desc = DESC_TIENDA.get(t, (tiendas[t]["nombre"], ""))
        si, no = INFO_TIENDA.get(t, ([], []))
        cus = [x for x in EXTRA["cupones"] if x.get("tienda") == t]
        n = EXTRA["conteo"].get(t, 0)
        cu = ""
        if cus:
            cu = f'<details class="ti-cupones"><summary><b>🎟️ Cupones activos ({len(cus)})</b><span aria-hidden="true">▾</span></summary><ul>' + "".join(
                f'<li><code>{esc(x["codigo"])}</code>' + (f'<span class="ti-dto">−{x["euros"]:g} €</span>' if x.get("euros") else "") +
                f'<button type="button" class="ti-copiar" data-cod="{esc(x["codigo"])}">Copiar</button><span class="ti-que">{esc(x["txt"])}</span>' +
                (f'<span class="ti-cond">Hasta el {int(x["hasta"][8:10])} de {MESES[int(x["hasta"][5:7]) - 1]}</span>' if x.get("hasta") else "") + "</li>" for x in cus) + "</ul></details>"
        return (f'<li class="ti" data-n="{esc(nom.lower())}" data-cu="{1 if cus else 0}"><div class="ti-cab">{logo_tienda(t, nom)}<div class="ti-nom"><b>{esc(nom)}</b>'
                f'<small>{"Tienda oficial" if t == "lego" else ("Particulares y tiendas" if t == "ebay" else "Tienda online")}</small></div></div>'
                + (f'<p>{esc(desc)}</p>' if desc else "") + ('<ul class="si">' + "".join(f"<li>{esc(x)}</li>" for x in si) + "</ul>" if si else "")
                + ('<ul class="no">' + "".join(f"<li>{esc(x)}</li>" for x in no) + "</ul>" if no else "") + cu
                + f'<div class="ti-pie"><span>{f"{n:,}".replace(",", ".") + " " + c["plural"] + " ahora" if n else ""}</span><a href="/tienda/{t}/">Ver {c["plural"]} →</a></div></li>')
    # solo las tiendas que tienen algún producto ahora mismo (una tienda sin productos no se enseña)
    lista = "".join(tarjeta(t) for t in tiendas if not EXTRA["conteo"] or EXTRA["conteo"].get(t, 0) > 0)
    otras = [k for k in ("juegos", "bloques", "cartas") if k != c["sitio"]]
    que = "de LEGO" if c["sitio"] == "bloques" else "de cartas"
    redes = (f'<a class="pie-tg" href="/chollos/"><span class="pie-tg-ico pie-fuego" aria-hidden="true">🔥</span><span><b>Chollos</b>Los mejores chollos {que} de hoy, por precio y por tienda.</span><span class="pie-tg-btn">Ver →</span></a>'
             + '<button type="button" class="pie-tg" id="pie-tiendas">' + TIENDA_ICO.replace("<svg ", '<svg class="pie-tg-ico" ', 1) + '<span><b>Tiendas que comparamos</b>Qué es cada una, lo bueno, lo malo y sus cupones.</span><span class="pie-tg-btn">Ver →</span></button>'
             + TELEGRAM + TIKTOK)
    return f'''<footer class="pie"><div class="pie-in">
    <div class="pie-izq">
      <p><strong>{c['nombre']}</strong> compara precios de {c['cosa']} y no vende productos. Los precios son orientativos y se actualizan varias veces al día: el precio válido es siempre el de cada tienda. Algunos enlaces son de afiliado: si compras tras pulsarlos, la tienda puede pagarnos una pequeña comisión, sin coste para ti.</p>
      <p class="pie-marcas">{TEXTO_PIE[c['sitio']]}</p>
      <nav aria-label="Explorar"><a href="/explorar/">Explorar por {'juego' if c['sitio'] == 'cartas' else 'tema'}</a><a href="/comprar/">Comprar en tu comunidad</a></nav>
      <nav aria-label="Información legal"><a href="/legal.html#aviso-legal">Aviso legal</a><a href="/legal.html#condiciones">Condiciones de uso</a><a href="/legal.html#privacidad">Privacidad</a><a href="/legal.html#cookies">Cookies</a><button type="button" data-cookies>Configurar cookies</button></nav>
    </div>
    <div class="pie-redes">{redes}</div>
  </div>
  <div id="pie-tiendas-lista" hidden><ul class="tl ti-lista">{lista}</ul></div>
</footer>
''' + ('<script src="/comun.js"></script>\n' if script else "")

def ofertas_html(p, tiendas, cartas):
    ofs = sorted(p["ofertas"], key=lambda o: (not o["stock"], o["total"]))
    li = []
    for k, o in enumerate(ofs):
        top = k == 0 and o["stock"]
        ps = p["total"] if False else None
        sobres = p.get("sobres") or 0
        pps = f'<span class="of__ps">{eur(o["total"]/sobres)} por sobre</span>' if cartas and sobres > 1 else ""
        nom = tiendas.get(o["tienda"], {}).get("nombre", o["tienda"])
        li.append(f'''<li class="of{' of--top' if top else ''}{'' if o['stock'] else ' of--agot'}"><div class="of__t"><b translate="no">{esc(nom)}</b>{'<span class="etq">Más barato</span>' if top else ''}{'<span class="etq etq--gris">Particular o tienda</span>' if o['tienda']=='ebay' else ''}{'<span class="etq etq--gris">Tienda oficial</span>' if o.get('oficial') else ''}<small>{'Precio oficial de LEGO · comprueba la disponibilidad en su web' if o.get('oficial') else ('En stock' if o['stock'] else 'Agotado') + ' · ' + (eur(o['precio'])+' + '+eur(o['envio'])+' de envío' if o['envio'] else 'Envío incluido')}</small>{'<small class="of__titulo">'+esc(o['titulo'])+'</small>' if o.get('titulo') else ''}</div><strong class="of__p">{eur(o['total'])}{pps}</strong><a class="boton{'' if top else ' boton--sec'}" href="{esc(o['url'])}" data-t="{esc(o['tienda'])}" data-j="{esc(str(p['id']))}" target="_blank" rel="nofollow sponsored noopener">Ir a la tienda<span class="sr"> {esc(nom)}</span></a></li>''')
    return '<ol class="ofertas">' + "".join(li) + "</ol>"

def main():
    prods_all = {}
    for repo, c in SITIOS.items():
        if AQUI and c["sitio"] != AQUI: continue
        d = (os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/") if AQUI else RAIZ + repo + "/"
        PAISES_D = [None] + [x for x in ("de", "fr", "nl") if os.path.exists(d + f"datos/productos-{x}.json")]
        URLS_TODAS, POR_PAIS = [], {}
        if len(PAISES_D) > 1:
            import region; region.poner(d + "index.html", "var(--ama)")   # selector «Región e idioma» en la portada
        for pais in PAISES_D:
            pre = f"/{pais}" if pais else ""
            o = d + (pais + "/" if pais else "")
            idx = open(d + "index.html", encoding="utf-8").read()
            m_logo = re.search(r'<svg class="marca__ico".*?</svg>', idx, re.S); c["logo"] = m_logo.group(0) if m_logo else ""
            DF = d + ("datos/productos.json" if not pais else f"datos/productos-{pais}.json")
            datos = json.load(open(DF, encoding="utf-8"))
            prods, tiendas = datos["productos"], datos["tiendas"]
            hoy = datetime.date.today().isoformat()
            EXTRA["cupones"] = [x for x in datos.get("cupones", []) if not x.get("hasta") or x["hasta"] >= hoy]
            EXTRA["conteo"] = {}
            for pr in prods:
                for t in {o["tienda"] for o in pr["ofertas"]}: EXTRA["conteo"][t] = EXTRA["conteo"].get(t, 0) + 1
            cartas = c["sitio"] == "cartas"
            try: NOMBRES_EN = {k: v["nombre"] for k, v in json.load(open(d + "datos/sets.json", encoding="utf-8")).items() if v.get("nombre")} if pais and not cartas else {}
            except Exception: NOMBRES_EN = {}
            ACC[:] = []
            if not cartas:
                try: ACC.extend(json.load(open(d + "datos/accesorios.json", encoding="utf-8"))["items"])
                except (OSError, ValueError, KeyError): pass
            for i, p in enumerate(prods):
                p["_i"] = i
                p["_limpio"] = limpio_c(p) if cartas else limpio_b(p)
                sid = str(p.get("set") or (p["id"] if re.fullmatch(r"\d{4,6}", str(p["id"])) else ""))
                if pais and not cartas and NOMBRES_EN.get(sid): p["_limpio"] = NOMBRES_EN[sid]   # fuera de España, el nombre oficial en inglés
                elif pais and p.get("nombre_pais"): p["_limpio"] = re.sub(r"\s+\d{4,6}$", "", p["nombre_pais"]).strip() or p["nombre_pais"]   # o el de la tienda en su idioma
                p["_tema"] = p["juego"] if cartas else tema_b(p)
                p["_url"] = pre + f'/{c["ruta"]}/' + (slug(p["id"]) if cartas else slug(f'{p["id"]}-{limpio_b(p).replace(p["id"], "")}', 70)) + "/"
                p["_titulo"] = p["_limpio"] + (f' ({p["idioma"]})' if cartas and p.get("idioma") else "") if cartas else ((p["set"] + " · " if p.get("set") else "") + p["_limpio"])
            # La web (app.js) enlaza a cada ficha con la misma dirección que se genera aquí: así nunca da 404
            try:
                rp = DF; bruto = json.load(open(rp, encoding="utf-8")); us = {q["id"]: q["_url"] for q in prods}; ns_ = {q["id"]: q["_limpio"] for q in prods}
                for q in bruto["productos"]:
                    if q["id"] in us: q["u"] = us[q["id"]]
                    if not cartas and q["id"] in ns_: q["n"] = ns_[q["id"]]
                json.dump(bruto, open(rp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            except Exception as e: print("No pude guardar las direcciones de las fichas:", e)
            # historial
            try: hist = historial_ejemplo(prods) if EJEMPLO else json.load(open(d + ("datos/historial.json" if not pais else f"datos/historial-{pais}.json")))["p"]
            except (OSError, ValueError): hist = {}
            if EJEMPLO and not pais:
                json.dump({"ejemplo": True, "p": hist}, open(d + "datos/historial.json", "w"), separators=(",", ":"))
            try: FS = {} if cartas else json.load(open(d + "datos/sets.json", encoding="utf-8"))
            except Exception: FS = {}
            if pais and FS:
                for p in prods:
                    t0 = (FS.get(str(p.get("set") or "")) or {}).get("tema")
                    if p["_tema"] == "Otros" and t0: p["_tema"] = t0
            # fichas
            if FS:
                tiendas.setdefault("lego", {"nombre": "LEGO (tienda oficial)" if not pais else {"de": "LEGO (offizieller Shop)", "fr": "LEGO (boutique officielle)", "nl": "LEGO (officiële winkel)"}[pais]})
                for p in prods:
                    fs0 = FS.get(str(p.get("set") or "")) or {}
                    pvp0 = (fs0.get("pvp") or {}).get("DE")
                    hoy_ok = not fs0.get("retirada") or datetime.date.fromisoformat(fs0["retirada"]) >= HOY
                    if pvp0 and hoy_ok and not any(o["tienda"] == "lego" for o in p["ofertas"]):
                        p["ofertas"].append({"tienda": "lego", "precio": pvp0, "envio": 0.0, "total": pvp0, "stock": True, "titulo": None, "oficial": True,
                                             "url": f'https://www.lego.com/{ {"de": "de-de", "fr": "fr-fr", "nl": "nl-nl"}.get(pais, "es-es")}/search?q={p["set"]}'})
            for p in prods:
                b = mejor(p); ofs = p["ofertas"]; nt = len({o["tienda"] for o in ofs}); h = hist.get(slug(p["id"]), [])
                mn = min([q[1] for q in h] + [b["total"]]); mx = max([q[1] for q in h] + [b["total"]])
                term = ""
                if mx > mn + 0.5:
                    pos = max(0, min(100, (b["total"] - mn) / (mx - mn) * 100))
                    term = f'<div class="barra"><div class="linea"><span class="punto" style="left:{pos:.1f}%"></span></div><div class="eti"><span>Mínimo <b>{eur(mn)}</b></span><span class="ya">Ahora {eur(b["total"])}</span><span>Máximo <b>{eur(mx)}</b></span></div></div>'
                hermanos = [q for q in prods if q is not p and q["_tema"] == p["_tema"]]
                hermanos = sorted(hermanos, key=lambda q: abs(mejor(q)["total"] - b["total"]))[:6]
                rel = "".join(f'<li><a href="{q["_url"]}"><img src="{esc(q["img"])}" alt="{esc(q["_titulo"])}" loading="lazy" referrerpolicy="no-referrer"><span><b>{esc(q["_titulo"])}</b><small>desde {eur(mejor(q)["total"])}</small></span></a></li>' for q in hermanos)
                nombre_h1 = p["_titulo"]
                fs = FS.get(str(p.get("set") or "")) or {}
                pvp = (fs.get("pvp") or {}).get("DE")
                oficial = ""
                if pvp:
                    ah = pvp - b["total"]
                    oficial = f'<p class="oficial">Precio oficial de LEGO <b>{eur(pvp)}</b>' + (f' · <span class="ahorro">Ahorras {eur(ah)} (−{round(ah / pvp * 100)} %)</span>' if ah >= 0.5 else (f' · <span class="caro">{eur(-ah)} más caro</span>' if ah <= -0.5 else "")) + "</p>"
                avisos = ""
                if fs.get("retirada"):
                    dias = (datetime.date.fromisoformat(fs["retirada"]) - HOY).days
                    if 0 <= dias <= 180: avisos += f'<span class="chipx chipx--aviso">Se retira pronto</span>'
                if fs.get("salida"):
                    dias = (HOY - datetime.date.fromisoformat(fs["salida"])).days
                    if 0 <= dias <= 90: avisos += '<span class="chipx chipx--nuevo">Novedad</span>'
                filas = []
                def fila(k, v):
                    if v not in (None, "", 0): filas.append(f"<tr><th>{k}</th><td>{v}</td></tr>")
                if fs:
                    fila("Número de set", f'<span translate="no">{esc(p.get("set"))}</span>')
                    fila("Tema", esc(fs.get("tema") or "") + (f' · {esc(fs["subtema"])}' if fs.get("subtema") else ""))
                    fila("Año", fs.get("anio")); fila("Piezas", f'{fs["piezas"]:,}'.replace(",", ".") if fs.get("piezas") else None)
                    fila("Minifiguras", fs.get("minifigs")); fila("Edad recomendada", f'{fs["edad"]}+' if fs.get("edad") else None)
                    if pvp: fila("Precio oficial de LEGO", eur(pvp))
                    if pvp and fs.get("piezas"): fila("Precio por pieza (al mejor precio)", f'{b["total"] / fs["piezas"] * 100:.1f} céntimos'.replace(".", ","))
                    fmt = lambda f: f"{int(f[8:])}/{int(f[5:7])}/{f[:4]}"
                    if fs.get("salida"): fila("A la venta desde", fmt(fs["salida"]))
                    if fs.get("retirada"): fila("Retirada prevista", fmt(fs["retirada"]))
                    if fs.get("nota"): fila("Valoración de los fans", f'{str(fs["nota"]).replace(".", ",")} / 5')
                    if fs.get("ean"): fila("Código de barras (EAN)", f'<span translate="no">{esc(fs["ean"])}</span>')
                tabla = f'<section class="panel"><h2>Ficha del set</h2><table class="ficha-tec">{"".join(filas)}</table><p class="fuente">Datos del set: <a href="https://brickset.com/sets/{esc(p.get("set"))}-1" rel="nofollow noopener" target="_blank">Brickset</a></p></section>' if filas else ""
                if cartas: desc_corta = f'{p["_limpio"]} ({p["idioma"]}) de {p["juego"]}'
                else: desc_corta = f'LEGO {p["_titulo"]}'
                titulo = titulo_corto(desc_corta, c["nombre"])
                desc = f'Compara {nt} oferta{"s" if nt != 1 else ""} de {desc_corta}. Desde {eur(b["total"])} con el envío incluido. Precio actualizado y aviso por email cuando baje.'
                ld = {"@context": "https://schema.org", "@graph": [
                  {"@type": "Product", "name": desc_corta, "image": p["img"], "category": p["_tema"],
                   "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "lowPrice": f'{b["total"]:.2f}', "highPrice": f'{max(o["total"] for o in ofs):.2f}', "offerCount": len(ofs)}},
                  {"@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": c["nombre"], "item": f'https://{c["dominio"]}/'},
                    {"@type": "ListItem", "position": 2, "name": c["cuerpo"], "item": f'https://{c["dominio"]}/'},
                    {"@type": "ListItem", "position": 3, "name": desc_corta}]}]}
                if p.get("set"): ld["@graph"][0]["sku"] = p["set"]
                if not cartas: ld["@graph"][0]["brand"] = {"@type": "Brand", "name": "LEGO"}
                if fs.get("ean"): ld["@graph"][0]["gtin13"] = fs["ean"]
                meta = avisos + f'<span class="chipx">{esc(p["_tema"])}</span>' + (f'<span class="num">{esc(p["idioma"])}</span>' if cartas else (f'<span class="num" translate="no">{esc(p["set"])}</span>' if p.get("set") else ""))
                if cartas and (p.get("sobres") or 0) > 1: meta += f'<span class="chipx">{p["sobres"]} sobres</span>'
                pj = json.dumps({"id": p["id"], "ofertas": [{"total": o["total"], "stock": o["stock"]} for o in ofs], "_t": p["_titulo"]}, ensure_ascii=False).replace("</", "<\\/")
                cuerpo = f'''<main class="ficha">

    <section class="poster"><div class="poster__img"><img src="{esc(p['img'])}" alt="{esc(desc_corta)}" width="600" height="600" referrerpolicy="no-referrer" fetchpriority="high"></div>
    <div><div class="poster__meta">{meta}</div><h1>{esc(nombre_h1)}</h1>
    <p class="poster__res">Comparamos <b>{len(ofs)} oferta{'s' if len(ofs)!=1 else ''}</b> de <b>{nt} tienda{'s' if nt!=1 else ''}</b> · Actualizado el {HOY.day}/{HOY.month}/{HOY.year}</p>
    <div class="precio-fila"><div class="etiqueta"><small>Mejor precio</small><b>{eur(b['total'])}</b><span>{esc(tiendas.get(b['tienda'],{}).get('nombre',b['tienda']))} · {'En stock' if b['stock'] else 'Agotado'}</span></div><span id="campana"></span></div>{oficial}{term}</div></section>
    <section class="panel"><h2>Historial de precios</h2><div id="grafico"></div></section>
    <section class="panel"><h2>Dónde comprarlo</h2>{ofertas_html(p, tiendas, cartas)}</section>
    {tabla}
    {acc_set(p) if not cartas else ''}
    {f'<section class="panel"><h2>Otros {c["plural"]} de {esc(p["_tema"])}</h2><ul class="rel">{rel}</ul></section>' if rel else ''}
    </main>
    {pie(c, tiendas)}<script>
    (function(){{var P={pj};
    window.PILLAO={{producto:function(){{return P}},mejor:function(p){{var s=p.ofertas.filter(function(o){{return o.stock}});return s.length?s.slice().sort(function(a,b){{return a.total-b.total}})[0]:null}},titulo:function(){{return P._t}}}};
    var c=document.getElementById("campana");c.outerHTML=window.pillaoCampana(0,P,false);
    window.pillaoHistorial(P).then(function(h){{window.pillaoGrafico(document.getElementById("grafico"),h)}});}})();
    </script>
    </body></html>
    '''
                os.makedirs(d + p["_url"].strip("/"), exist_ok=True)
                ldtag = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(",", ":")) + "</script>\n"
                open(d + p["_url"].strip("/") + "/index.html", "w", encoding="utf-8").write(cabecera(c, titulo, desc, p["_url"], ldtag) + cuerpo)
            # tiendas
            urls = [pre + "/"] + ([] if pais else ["/legal.html"])
            for tid, t in tiendas.items():
                nom, texto = DESC_TIENDA.get(tid, (t["nombre"], ""))
                mios = []
                for p in prods:
                    os_ = [o for o in p["ofertas"] if o["tienda"] == tid]
                    if os_:
                        ok = [o for o in os_ if o["stock"]]; mios.append((min(ok or os_, key=lambda o: o["total"]), p, bool(ok)))
                mios.sort(key=lambda x: (not x[2], x[0]["total"]))
                afil = "Esta tienda es afiliada: si compras desde Pillao, nos paga una comisión y a ti no te cuesta más." if t.get("afiliado") else "Pillao no cobra comisión por las ofertas de esta tienda."
                lista = "".join(f'<li><a href="{p["_url"]}"><img src="{esc(p["img"])}" alt="{esc(p["_titulo"])}" loading="lazy" referrerpolicy="no-referrer"><span><b>{esc(p["_titulo"])}</b><small>{eur(o["total"])}{"" if ok else " · agotado"}</small></span></a></li>' for o, p, ok in mios)
                titulo = f'{c["cosa"].capitalize()} en {nom}: precios y ofertas · {c["nombre"]}'
                desc = f'Compara los precios de {len(mios)} {c["plural"]} de {nom} y mira si hay una tienda más barata. Precios con envío incluido, actualizados cada pocas horas.'
                ld = {"@context": "https://schema.org", "@type": "ItemList", "name": f'{c["cuerpo"]} en {nom}', "numberOfItems": len(mios),
                      "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f'https://{c["dominio"]}{p["_url"]}', "name": p["_titulo"]} for i, (o, p, ok) in enumerate(mios[:50])]}
                ldtag = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(",", ":")) + "</script>\n"
                cuerpo = f'''<main class="ficha">
    <nav class="migas" aria-label="Migas"><a href="/">{c['nombre']}</a><span aria-hidden="true">›</span><span>Tiendas</span><span aria-hidden="true">›</span><span>{esc(nom)}</span></nav>
    <section class="tienda-cab"><h1>{c['cuerpo']} en {esc(nom)}</h1><p>{esc(texto)}</p><p>Ahora comparamos <b>{len(mios)} {c['plural']}</b> de esta tienda. {afil}</p></section>
    <section class="panel"><h2>Todos los {c['plural']} de {esc(nom)}</h2><ul class="rel">{lista}</ul></section>
    </main>
    {pie(c, tiendas)}</body></html>
    '''
                os.makedirs(o + f"tienda/{tid}", exist_ok=True)
                open(o + f"tienda/{tid}/index.html", "w", encoding="utf-8").write(cabecera(c, titulo, desc, f"/tienda/{tid}/", ldtag) + cuerpo)
                urls.append(pre + f"/tienda/{tid}/")
            urls += [p["_url"] for p in prods]
            if not cartas and ACC:
                urls.append(pre + "/luces-y-pegatinas/")
                nl, npg = sum(x["tipo"] == "luces" for x in ACC), sum(x["tipo"] == "pegatinas" for x in ACC)
                def bloque(t, tit):
                    xs = sorted([x for x in ACC if x["tipo"] == t], key=lambda x: (-int(x["set"]), x["precio"]))
                    return f'<section class="panel"><h2>{tit}</h2><ul class="rel">{"".join(acc_li(x) for x in xs)}</ul></section>' if xs else ""
                titulo = "Kits de luces y pegatinas para LEGO: precios · Pillao Bloques"
                desc = f"{nl} kits de luces y {npg} hojas de pegatinas de repuesto para sets de LEGO, con su precio actualizado."
                cuerpo = (f'<main class="ficha"><section class="tienda-cab"><h1>Kits de luces y pegatinas para LEGO</h1><p>Tenemos <b>{nl} kits de luces</b> y <b>{npg} hojas de pegatinas</b> '
                          f'para sets de LEGO. En la ficha de cada set verás los suyos.</p><p class="fuente">Precio de la tienda, el envío va aparte. Comprobado el {HOY.day}/{HOY.month}/{HOY.year}.</p></section>'
                          + bloque("luces", "Kits de luces") + bloque("pegatinas", "Pegatinas de repuesto") + "</main>\n" + pie(c, tiendas) + "</body></html>\n")
                os.makedirs(o + "luces-y-pegatinas", exist_ok=True)
                open(o + "luces-y-pegatinas/index.html", "w", encoding="utf-8").write(cabecera(c, titulo, desc, "/luces-y-pegatinas/") + cuerpo)
            # Fichas viejas (direcciones de antes): redirigen a la ficha actual del mismo set, sin precios caducados
            if not cartas and not pais and os.path.isdir(d + c["ruta"]):
                vivas = {p["_url"].strip("/").split("/")[-1]: p for p in prods}
                por_id = {p["id"]: p["_url"] for p in prods}
                for dn in os.listdir(d + c["ruta"]):
                    if dn in vivas or not os.path.isfile(d + f'{c["ruta"]}/{dn}/index.html'): continue
                    dest = por_id.get(dn.split("-")[0], "/")
                    open(d + f'{c["ruta"]}/{dn}/index.html', "w", encoding="utf-8").write(
                        f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Pillao Bloques</title>'
                        f'<meta name="robots" content="noindex"><link rel="canonical" href="https://{c["dominio"]}{dest}">'
                        f'<meta http-equiv="refresh" content="0; url={dest}"></head><body><a href="{dest}">Ver el set</a></body></html>\n')
            import seo
            if pais:
                import seo_pais
                urls += seo_pais.generar(c, o, pais, prods, tiendas, FS, cartas, cabecera, pie, mejor, esc, eur, HOY, slug)
            else:
                urls += seo.generar(c, o, prods, tiendas, FS, cartas, cabecera, pie, mejor, esc, eur, slug, HOY)
            URLS_TODAS.extend(urls); POR_PAIS[pais or "es"] = urls
            # Fichas viejas (productos que ya no están en ninguna tienda): fuera, para que Google no enseñe precios caducados.
            # Solo si el catálogo es normal (si una descarga falla y vienen pocos productos, no se borra nada).
            if len(prods) >= 100:
                import shutil
                vivas = {u.strip("/") for u in urls}
                for carpeta in {c["ruta"], "coleccion", "tienda", "juego", "tema", "ano", "edad", "piezas"}:
                    for raiz, dirs, fs in sorted(os.walk(o + carpeta), key=lambda x: -x[0].count("/")):
                        if "index.html" not in fs or not os.path.isdir(raiz): continue
                        rel = os.path.relpath(raiz, d).replace(os.sep, "/")
                        if rel not in vivas and not any(v.startswith(rel + "/") for v in vivas): shutil.rmtree(raiz)

            if pais:
                portada_pais(c, d, o, pais, tiendas, pie)
                traducir_carpeta(o, pais, c)
                continue
            # ---- engancharlo en la lista (app.js) y el pie (index.html)
            js = open(d + "app.js", encoding="utf-8").read()
            if "set__fila" not in js:
                js = js.replace("(window.pillaoCampana ? window.pillaoCampana(D.productos.indexOf(p), p) : \"\") + ", "", 1)
                js = js.replace("""return '<li class="set"><button class="set__btn\"""", """return '<li class="set"><div class="set__fila"><button class="set__btn\"""", 1)
                js = js.replace("""</svg></button>' +\n      '<div class="set__ofertas\"""", """</svg></button>' + (window.pillaoCampana ? window.pillaoCampana(D.productos.indexOf(p), p, true) : "") + '</div>' +\n      '<div class="set__ofertas\"""", 1)
                js = js.replace("b.parentNode.classList.toggle", "b.closest(\".set\").classList.toggle", 1)
                assert "set__fila" in js and "closest(\".set\")" in js, repo
            if "if (p.n) return p.n;" not in js:
                js = js.replace("  function nombreLimpio(p) {\n", "  function nombreLimpio(p) {\n    if (p.n) return p.n;\n", 1)
                assert "if (p.n) return p.n;" in js, repo
            # enlace a la ficha al abrir
            if "set__ficha" not in js:
                fn = ('  function slug(t, n) { t = String(t).normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, ""); return n ? t.slice(0, n).replace(/-+$/, "") : t; }\n'
                      '  function fichaUrl(p) { return "' + c["ruta"] + '/" + ' + ('slug(p.id, 80)' if cartas else 'slug(p.id + "-" + nombreLimpio(p).replace(p.id, ""), 70)') + ' + "/"; }\n')
                js = js.replace("  function ofertasHtml(p) {", fn + "  function ofertasHtml(p) {", 1)
                js = js.replace("return '<ol class=\"ofertas\">' + ofs.map(", "return '<a class=\"set__ficha\" href=\"' + fichaUrl(p) + '\">Ver ficha, gráfico de precios y aviso<svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><path d=\"m9 6 6 6-6 6\"/></svg></a>' + '<ol class=\"ofertas\">' + ofs.map(", 1)
                assert "fichaUrl(p)" in js, repo
            open(d + "app.js", "w", encoding="utf-8").write(js)
            idx = open(d + "index.html", encoding="utf-8").read()
            idx = re.sub(r'<footer class="pie">.*?</footer>\n', lambda m: pie(c, tiendas, False), idx, count=1, flags=re.S)
            idx = idx.replace("Ver más sets</button>", f"Ver más {c['plural']}</button>")
            import portada_seo   # título, texto y enlaces HTML en la portada + llms.txt para las IAs
            idx = portada_seo.portada(c, idx, prods, tiendas, set(urls), slug, mejor, eur, d)
            portada_seo.llms(c, d, prods, tiendas, set(urls), slug, mejor)
            open(d + "index.html", "w", encoding="utf-8").write(idx)
        escribir_sitemap(c, d, URLS_TODAS)
        if len(PAISES_D) > 1: hreflang_todo(c, d, POR_PAIS)
        # Versión en los CSS/JS (?v=…): así los móviles no se quedan con estilos o iconos antiguos en caché
        ver = hashlib.md5(b"".join(open(d + f, "rb").read() for f in ("estilos.css", "comun.css", "comun.js", "app.js") if os.path.exists(d + f))).hexdigest()[:8]
        for raiz, _, fs in os.walk(d):
            if "/." in raiz or "/scripts" in raiz or "/datos" in raiz: continue
            for f in fs:
                if not f.endswith(".html"): continue
                ruta = os.path.join(raiz, f); h = open(ruta, encoding="utf-8").read()
                h2 = re.sub(r'((?:href|src)="(?:/(?:de|fr|nl))?/?(?:estilos|comun)\.(?:css|js)|src="(?:/(?:de|fr|nl))?/?app\.js)(?:\?v=\w+)?"', lambda m: m.group(1) + "?v=" + ver + '"', h)
                h2 = re.sub(r'<nav class="migas"[^>]*>.*?</nav>', "", h2, flags=re.S)
                h2 = re.sub(r"<title>([^<]*)</title>", lambda m: "<title>" + esc(acortar(html.unescape(m.group(1)), c["nombre"])) + "</title>", h2, count=1)   # sin migas: solo el botón «Todos los …» para volver
                if h2 != h: open(ruta, "w", encoding="utf-8").write(h2)
        print(repo, len(prods), "fichas,", len(tiendas), "tiendas,", len(urls), "urls")

main()
