"""Portada (España): título claro, un bloque de texto y enlaces HTML reales (Google y las IAs no ejecutan
siempre el JavaScript de la lista), y el archivo llms.txt que explica la web a ChatGPT, Claude, Perplexity…"""
import re, os, html, collections

esc = lambda s: html.escape(str(s), quote=True)

TITULO = {
    "cartas": "Precios de cartas Pokémon, Magic y Lorcana · Pillao Cartas",
    "bloques": "Comparador de precios de LEGO en España · Pillao Bloques",
}
TITULO_PAIS = {
    "cartas": {"de": "Pillao Cartas · Preisvergleich für Sammelkarten", "fr": "Pillao Cartas · Comparateur de prix de cartes à collectionner",
               "nl": "Pillao Cartas · Prijsvergelijker voor verzamelkaarten"},
    "bloques": {"de": "Pillao Bloques · LEGO Preisvergleich", "fr": "Pillao Bloques · Comparateur de prix LEGO",
                "nl": "Pillao Bloques · LEGO prijsvergelijker"},
}

CSS = ('<style>.seo-port{max-width:1180px;margin:56px auto 8px;padding:0 20px;color:var(--tinta-2,inherit)}'
       '.seo-port h2{font-size:1.35rem;margin:0 0 12px}.seo-port h3{font-size:1.02rem;margin:26px 0 10px}'
       '.seo-port p{max-width:75ch;line-height:1.65;margin:0 0 12px;opacity:.9}'
       '.seo-port ul{list-style:none;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:8px}'
       '.seo-port li a{display:inline-block;padding:7px 12px;border:1px solid var(--linea,#8884);border-radius:999px;'
       'text-decoration:none;color:inherit;font-size:.9rem}.seo-port li a:hover{border-color:var(--acento,currentColor)}</style>')


def _temas(c, prods, urls, slug):
    carpeta = "juego" if c["sitio"] == "cartas" else "tema"
    n = collections.Counter(p["_tema"] for p in prods if p.get("_tema"))
    out = []
    for t, k in n.most_common():
        u = f"/{carpeta}/{slug(t)}/"
        if u in urls: out.append((t, u, k))
    return out


def bloque(c, prods, tiendas, urls, slug, mejor, eur):
    cartas = c["sitio"] == "cartas"
    temas = _temas(c, prods, urls, slug)
    nt = len({o["tienda"] for p in prods for o in p["ofertas"]})
    top = sorted(prods, key=lambda p: (-len({o["tienda"] for o in p["ofertas"]}), mejor(p)["total"]))[:24]
    nom_t = ", ".join(t for t, _, _ in temas[:6])
    if cartas:
        txt = (f'<h2>Comparador de precios de cartas coleccionables</h2>'
               f'<p>Pillao Cartas compara ahora mismo <b>{len(prods):,} productos sellados</b> de {nom_t} y más juegos en <b>{nt} tiendas</b>. '
               'Cada precio lleva el envío a España sumado, así que el más barato de la lista es de verdad el que menos pagas. '
               'En cajas, latas y colecciones te decimos también cuánto sale cada sobre, para comparar formatos distintos de un vistazo.</p>'
               '<p>Los precios se revisan varias veces al día. En cada ficha verás el historial de precios, el mínimo y el máximo que ha tenido, '
               'y puedes activar un aviso para que te escribamos cuando baje. Pillao no vende nada: te lleva a la tienda con la mejor oferta.</p>')
    else:
        txt = (f'<h2>Comparador de precios de LEGO en España</h2>'
               f'<p>Pillao Bloques compara ahora mismo <b>{len(prods):,} sets de LEGO</b> en <b>{nt} tiendas</b>, de la tienda oficial a jugueterías y grandes superficies. '
               f'Cada precio lleva el envío a España sumado, y lo comparamos con el precio oficial para que veas el descuento real. Hay sets de {nom_t} y muchos temas más.</p>'
               '<p>Los precios se revisan varias veces al día. En cada ficha verás el historial de precios, el mínimo y el máximo que ha tenido, '
               'y puedes activar un aviso para que te escribamos cuando baje. Pillao no vende nada: te lleva a la tienda con la mejor oferta.</p>')
    txt = re.sub(r"(\d),(\d{3})", r"\1.\2", txt)
    tit_t = "Precios por juego" if cartas else "Precios por tema"
    li_t = "".join(f'<li><a href="{u}">{esc(t)} ({k})</a></li>' for t, u, k in temas)
    li_p = "".join(f'<li><a href="{p["_url"]}">{esc(p["_titulo"])} · {eur(mejor(p)["total"])}</a></li>' for p in top)
    li_s = "".join(f'<li><a href="/tienda/{t}/">{esc(inf.get("nombre", t))}</a></li>' for t, inf in tiendas.items()
                   if f"/tienda/{t}/" in urls and any(o["tienda"] == t for p in prods for o in p["ofertas"]))
    extra = [("/chollos/", "Chollos de hoy"), ("/explorar/", "Explorar todo"), ("/comprar/", "Comprar en tu comunidad")]
    li_e = "".join(f'<li><a href="{u}">{t}</a></li>' for u, t in extra if any(x.startswith(u) for x in urls) or u == "/explorar/")
    return ('<!--seo--><section class="seo-port" aria-labelledby="seo-port-t">' + CSS + txt.replace("<h2>", '<h2 id="seo-port-t">', 1) +
            f'<h3>{tit_t}</h3><ul>{li_t}</ul>'
            f'<h3>{"Productos" if cartas else "Sets"} más comparados</h3><ul>{li_p}</ul>'
            f'<h3>Tiendas</h3><ul>{li_s}</ul><h3>Más</h3><ul>{li_e}</ul></section><!--/seo-->\n')


def portada(c, idx, prods, tiendas, urls, slug, mejor, eur, d=None):
    """El bloque de texto y enlaces va en /explorar/ (enlazada desde el pie), no en la portada."""
    t = TITULO[c["sitio"]]
    idx = re.sub(r"<title>[^<]*</title>", f"<title>{esc(t)}</title>", idx, count=1)
    idx = re.sub(r"<!--seo-->.*?<!--/seo-->\n?", "", idx, flags=re.S)
    f = os.path.join(d or "", "explorar", "index.html")
    if d and os.path.exists(f):
        b = bloque(c, prods, tiendas, urls, slug, mejor, eur)
        h = re.sub(r"<!--seo-->.*?<!--/seo-->\n?", "", open(f, encoding="utf-8").read(), flags=re.S)
        open(f, "w", encoding="utf-8").write(h.replace("</main>", b + "</main>", 1))
    return idx


def para_pais(c, h, pais):
    """Las portadas de otros países no llevan el bloque en español y tienen su título traducido."""
    h = re.sub(r"<!--seo-->.*?<!--/seo-->\n?", "", h, flags=re.S)
    t = TITULO_PAIS.get(c["sitio"], {}).get(pais)
    return re.sub(r"<title>[^<]*</title>", f"<title>{esc(t)}</title>", h, count=1) if t else h


def llms(c, d, prods, tiendas, urls, slug, mejor):
    cartas = c["sitio"] == "cartas"
    temas = _temas(c, prods, urls, slug)
    dom = f'https://{c["dominio"]}'
    nt = len({o["tienda"] for p in prods for o in p["ofertas"]})
    que = "cartas coleccionables selladas (sobres, cajas, Elite Trainer Box, blísteres, mazos)" if cartas else "sets de LEGO"
    L = [f'# {c["nombre"]}', "",
         f'> Comparador de precios de {que} en España. Compara {len(prods)} productos en {nt} tiendas online con el envío a España incluido, '
         'se actualiza varias veces al día y guarda el historial de precios de cada producto. No vende nada: enlaza a la tienda más barata.', "",
         "Datos útiles:",
         "- Todos los precios incluyen IVA y el envío a España; el precio válido es siempre el de la tienda.",
         ("- Para cajas y colecciones se calcula el precio por sobre." if cartas else "- Cada set se compara con su precio oficial (PVP) para ver el descuento real."),
         "- Algunos enlaces son de afiliado: la tienda puede pagar una comisión sin coste para el comprador.",
         ("- También hay versiones para Alemania (/de/), Francia (/fr/) y Países Bajos (/nl/)." if os.path.isdir(d + "de") else ""),
         "", "## Secciones principales", "",
         f"- [Portada y buscador]({dom}/): todos los productos con su mejor precio",
         f"- [Chollos de hoy]({dom}/chollos/): las mayores bajadas y los precios más bajos",
         f"- [Explorar]({dom}/explorar/): por {'juego' if cartas else 'tema'}, tipo y precio",
         "", f"## {'Juegos' if cartas else 'Temas'}", ""]
    L += [f"- [{t}]({dom}{u}): {k} productos" for t, u, k in temas]
    L += ["", "## Tiendas comparadas", ""]
    L += [f'- [{inf.get("nombre", t)}]({dom}/tienda/{t}/)' for t, inf in tiendas.items() if f"/tienda/{t}/" in urls]
    L += ["", "## Productos más comparados", ""]
    top = sorted(prods, key=lambda p: (-len({o["tienda"] for o in p["ofertas"]}), mejor(p)["total"]))[:40]
    L += [f'- [{p["_titulo"]}]({dom}{p["_url"]}): desde {mejor(p)["total"]:.2f} €' for p in top]
    L += ["", "## Optional", "", f"- [Mapa del sitio]({dom}/sitemap.xml)", f"- [Aviso legal y privacidad]({dom}/legal.html)", ""]
    open(d + "llms.txt", "w", encoding="utf-8").write("\n".join(x for x in L if x is not None).replace("\n\n\n", "\n\n"))
