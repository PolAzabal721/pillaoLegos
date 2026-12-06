"""Páginas para buscadores de Pillao Bloques y Pillao Cartas (las llama generar.py).

Cada página tiene contenido propio sacado de los datos del día (precios, tiendas, piezas, fechas), nada de texto repetido
con otro nombre: Google castiga las páginas «puerta» que solo cambian una palabra.
  · Temas / juegos:      /tema/star-wars/            /juego/pokemon/
  · Tipos de producto:   /juego/pokemon/sobres/ …   (Cartas)
  · Colecciones:         /coleccion/corona-astral/    (Cartas)
  · Búsquedas típicas:   /ofertas/  /baratos/  /se-retiran/  /novedades/  /precio-por-pieza/  /precio-por-sobre/ …
  · Comunidades:         /comprar/galicia/ …  envío, impuestos y plazos reales de cada zona + las mejores ofertas
"""
import datetime, json, os, re

COMUNIDADES = [
  # (nombre, slug, zona fiscal, capitales y ciudades grandes, nota propia)
  ("Andalucía", "andalucia", "peninsula", "Sevilla, Málaga, Córdoba, Granada, Almería, Cádiz, Huelva y Jaén", ""),
  ("Aragón", "aragon", "peninsula", "Zaragoza, Huesca y Teruel", ""),
  ("Asturias", "asturias", "peninsula", "Oviedo, Gijón y Avilés", ""),
  ("Islas Baleares", "baleares", "baleares", "Palma, Ibiza, Maó y Ciutadella", "Las Baleares pagan IVA como la península, pero muchas tiendas cobran un envío más caro o tardan uno o dos días más por el barco o el avión."),
  ("Canarias", "canarias", "canarias", "Las Palmas de Gran Canaria, Santa Cruz de Tenerife, La Laguna y Arrecife", "Canarias no paga IVA sino IGIC, y los paquetes que llegan de la península pasan aduana (el DUA): algunas tiendas no envían, otras cobran la gestión aparte. Mira las condiciones de envío de cada tienda antes de pagar."),
  ("Cantabria", "cantabria", "peninsula", "Santander y Torrelavega", ""),
  ("Castilla y León", "castilla-y-leon", "peninsula", "Valladolid, Burgos, León, Salamanca, Palencia, Zamora, Ávila, Segovia y Soria", ""),
  ("Castilla-La Mancha", "castilla-la-mancha", "peninsula", "Toledo, Albacete, Ciudad Real, Guadalajara, Cuenca y Talavera de la Reina", ""),
  ("Cataluña", "cataluna", "peninsula", "Barcelona, L'Hospitalet, Badalona, Terrassa, Sabadell, Tarragona, Lleida y Girona", ""),
  ("Comunidad Valenciana", "comunidad-valenciana", "peninsula", "Valencia, Alicante, Elche, Castellón y Torrevieja", ""),
  ("Extremadura", "extremadura", "peninsula", "Badajoz, Cáceres, Mérida y Plasencia", ""),
  ("Galicia", "galicia", "peninsula", "A Coruña, Vigo, Santiago de Compostela, Ourense, Lugo, Pontevedra y Ferrol", "Todo Consolas tiene tiendas físicas en Galicia (A Coruña, Santiago, Narón, Lugo y Vigo): en su ficha de cada producto dice en cuál hay existencias, por si prefieres recogerlo."),
  ("Comunidad de Madrid", "madrid", "peninsula", "Madrid, Móstoles, Alcalá de Henares, Fuenlabrada, Leganés y Getafe", ""),
  ("Región de Murcia", "murcia", "peninsula", "Murcia, Cartagena y Lorca", ""),
  ("Navarra", "navarra", "peninsula", "Pamplona y Tudela", ""),
  ("País Vasco", "pais-vasco", "peninsula", "Bilbao, Vitoria-Gasteiz, San Sebastián y Barakaldo", ""),
  ("La Rioja", "la-rioja", "peninsula", "Logroño y Calahorra", ""),
  ("Ceuta", "ceuta", "ceuta", "Ceuta", "Ceuta no paga IVA sino IPSI, y los envíos desde la península pasan aduana: muchas tiendas online no envían o cobran aparte. Comprueba el envío en la tienda antes de pagar."),
  ("Melilla", "melilla", "ceuta", "Melilla", "Melilla no paga IVA sino IPSI, y los envíos desde la península pasan aduana: muchas tiendas online no envían o cobran aparte. Comprueba el envío en la tienda antes de pagar."),
]
ZONA_TXT = {
  "peninsula": "Los precios de Pillao ya incluyen el IVA y el envío a la península, así que lo que ves es lo que pagas.",
  "baleares": "Los precios de Pillao incluyen el IVA y el envío normal a la península; a Baleares el envío puede costar algo más.",
  "canarias": "Los precios de Pillao son con IVA y envío a la península: en Canarias el precio final cambia (sin IVA, con IGIC y la gestión de aduana).",
  "ceuta": "Los precios de Pillao son con IVA y envío a la península: en Ceuta y Melilla el precio final cambia (sin IVA, con IPSI y la aduana).",
}
TEMA_BONITO = {"DUPLO": "Duplo", "Marvel Super Heroes": "Marvel", "DC Comics Super Heroes": "DC", "Dreamzzz": "DREAMZzz", "Miscellaneous": None, "Education": None, "Powered Up": None}


def generar(c, d, prods, tiendas, FS, cartas, cabecera, pie, mejor, esc, eur, slug, HOY):
    urls = []
    marca = "" if cartas else "LEGO "
    frase = "cartas coleccionables" if cartas else "sets de LEGO"

    def escribir(ruta, titulo, desc, cuerpo, ld):
        os.makedirs(d + ruta.strip("/"), exist_ok=True)
        tag = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(",", ":")) + "</script>\n"
        open(d + ruta.strip("/") + "/index.html", "w", encoding="utf-8").write(cabecera(c, titulo, desc, ruta, tag) + cuerpo + pie(c, tiendas) + "</body></html>\n")
        urls.append(ruta)

    def tarjetas(lista, extra=lambda p: ""):
        return '<ul class="rel">' + "".join(
            f'<li><a href="{p["_url"]}"><img src="{esc(p["img"])}" alt="{esc(p["_titulo"])}" loading="lazy" referrerpolicy="no-referrer"><span><b>{esc(p["_titulo"])}</b>'
            f'<small>desde {eur(mejor(p)["total"])}{extra(p)}</small></span></a></li>' for p in lista) + "</ul>"

    def faq(preguntas):
        if not preguntas: return "", None
        html = '<section class="panel"><h2>Preguntas frecuentes</h2>' + "".join(f"<h3>{esc(q)}</h3><p>{r}</p>" for q, r in preguntas) + "</section>"
        ld = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", r)}} for q, r in preguntas]}
        return html, ld

    def pagina(ruta, h1, titulo, desc, intro, lista, migas, preguntas=(), extra=lambda p: "", mas=""):
        if not lista: return
        f_html, f_ld = faq(list(preguntas))
        items = {"@type": "ItemList", "name": h1, "numberOfItems": len(lista),
                 "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f'https://{c["dominio"]}{p["_url"]}', "name": p["_titulo"]} for i, p in enumerate(lista[:60])]}
        miga = [{"@type": "ListItem", "position": 1, "name": c["nombre"], "item": f'https://{c["dominio"]}/'}] + \
               [{"@type": "ListItem", "position": i + 2, "name": n, **({"item": f'https://{c["dominio"]}{u}'} if u else {})} for i, (n, u) in enumerate(migas)]
        ld = {"@context": "https://schema.org", "@graph": [items, {"@type": "BreadcrumbList", "itemListElement": miga}] + ([f_ld] if f_ld else [])}
        nav = "".join(f'<span aria-hidden="true">›</span>' + (f'<a href="{u}">{esc(n)}</a>' if u else f"<span>{esc(n)}</span>") for n, u in migas)
        cuerpo = f'''<main class="ficha">
<nav class="migas" aria-label="Migas"><a href="/">{c['nombre']}</a>{nav}</nav>
<section class="tienda-cab"><h1>{esc(h1)}</h1>{intro}<p class="fuente">Precios con envío incluido, comprobados el {HOY.day}/{HOY.month}/{HOY.year}.</p></section>
<section class="panel"><h2>{len(lista)} {c['plural']}, del más barato al más caro</h2>{tarjetas(lista, extra)}</section>
{mas}{f_html}
</main>
'''
        escribir(ruta, titulo, desc, cuerpo, ld)

    con_stock = [p for p in prods if any(o["stock"] for o in p["ofertas"])]
    por_precio = lambda l: sorted(l, key=lambda p: mejor(p)["total"])
    nt = lambda l: len({o["tienda"] for p in l for o in p["ofertas"]})

    # ---------- Temas (Bloques) / juegos, tipos y colecciones (Cartas)
    grupos = {}
    if cartas:
        for p in prods: grupos.setdefault(p["juego"], []).append(p)
    else:
        for p in prods:
            fs = FS.get(str(p.get("set") or "")) or {}
            t = fs.get("tema") or p.get("tema") or p["_tema"]
            t = TEMA_BONITO.get(t, t)
            if t and t != "Otros": grupos.setdefault(t, []).append(p)
    enlaces_temas = []
    for t, lista in sorted(grupos.items(), key=lambda x: -len(x[1])):
        if len(lista) < 2: continue
        lista = por_precio(lista); b = lista[0]; caro = lista[-1]
        ruta = f'/{"juego" if cartas else "tema"}/{slug(t)}/'
        enlaces_temas.append((t, ruta, len(lista)))
        nombre = f'{t}' if cartas else f'LEGO {t}'
        preg = [(f"¿Cuál es el {('producto' if cartas else 'set')} de {nombre} más barato?",
                 f'Hoy es <a href="{b["_url"]}">{esc(b["_titulo"])}</a>, desde {eur(mejor(b)["total"])} con el envío incluido.'),
                (f"¿Cuántas tiendas comparáis para {nombre}?", f"Comparamos {nt(lista)} tiendas que envían a España y actualizamos los precios varias veces al día.")]
        if not cartas:
            piezas = [(p, (FS.get(str(p.get("set") or "")) or {}).get("piezas")) for p in lista]
            piezas = [(p, n) for p, n in piezas if n and n >= 50]
            if piezas:
                pp, n = min(piezas, key=lambda x: mejor(x[0])["total"] / x[1])
                preg.append((f"¿Qué set de {nombre} sale más barato por pieza?", f'<a href="{pp["_url"]}">{esc(pp["_titulo"])}</a>: {n} piezas a {mejor(pp)["total"] / n * 100:.1f} céntimos cada una.'.replace(".", ",", 1)))
        intro = f'<p>Comparamos <b>{len(lista)} {c["plural"]}</b> de {esc(nombre)} en {nt(lista)} tiendas. El más barato cuesta <b>{eur(mejor(b)["total"])}</b> y el más caro {eur(mejor(caro)["total"])}.</p>'
        pagina(ruta, f'{nombre}: precios y ofertas en España', f'{nombre} más barato: {len(lista)} {c["plural"]} comparados · {c["nombre"]}',
               f'Compara {len(lista)} {c["plural"]} de {nombre} en {nt(lista)} tiendas de España. Desde {eur(mejor(b)["total"])} con envío. Precios actualizados cada día.',
               intro, lista, [(nombre, None)], preg)
        if cartas:
            # tipos dentro del juego: /juego/pokemon/sobres/
            tipos = {}
            for p in lista: tipos.setdefault(p["tipo"], []).append(p)
            for tp, l2 in tipos.items():
                if len(l2) < 2: continue
                l2 = por_precio(l2); b2 = l2[0]
                plural = {"Sobre": "Sobres", "Sobre en cartón": "Sobres en cartón", "Caja de sobres": "Cajas de sobres", "Elite Trainer Box": "Elite Trainer Box", "Blíster": "Blísters",
                          "Lata": "Latas", "Bundle": "Bundles", "Colección": "Colecciones", "Baraja": "Barajas"}.get(tp, tp)
                pps = [(p, mejor(p)["total"] / p["sobres"]) for p in l2 if (p.get("sobres") or 0) > 1]
                mas = ""
                if pps:
                    pm, v = min(pps, key=lambda x: x[1])
                    mas = f'<section class="panel"><h2>Lo más barato por sobre</h2><p><a href="{pm["_url"]}">{esc(pm["_titulo"])}</a> sale a <b>{eur(v)}</b> cada sobre.</p></section>'
                pagina(f'{ruta}{slug(plural)}/', f'{plural} de {t} baratos', f'{plural} de {t} baratos: {len(l2)} comparados · {c["nombre"]}',
                       f'{plural} de {t} desde {eur(mejor(b2)["total"])} con envío. Comparamos {len(l2)} en {nt(l2)} tiendas de España.',
                       f'<p>{len(l2)} {plural.lower()} de {esc(t)} en {nt(l2)} tiendas. Hoy el más barato es <a href="{b2["_url"]}">{esc(b2["_titulo"])}</a> por <b>{eur(mejor(b2)["total"])}</b>.</p>',
                       l2, [(t, ruta), (plural, None)], mas=mas)
    if cartas:
        cols = {}
        for p in prods:
            if p.get("coleccion"): cols.setdefault((p["juego"], p["coleccion"].strip().title()), []).append(p)
        for (jg, col), l3 in cols.items():
            if len(l3) < 2: continue
            l3 = por_precio(l3); b3 = l3[0]
            idiomas = sorted({p["idioma"] for p in l3 if p.get("idioma")})
            tipos = sorted({p["tipo"] for p in l3})
            pagina(f'/coleccion/{slug(jg + "-" + col)}/', f'{col} ({jg}): todos sus productos', f'{col} de {jg}: precio de sobres, cajas y ETB · {c["nombre"]}',
                   f'{col} de {jg}: {", ".join(tipos).lower()} desde {eur(mejor(b3)["total"])}. Comparamos {len(l3)} productos en {nt(l3)} tiendas de España.',
                   f'<p>De la colección <b>{esc(col)}</b> de {esc(jg)} comparamos {", ".join(t.lower() for t in tipos)} en {", ".join(idiomas) or "varios idiomas"}. Lo más barato: <a href="{b3["_url"]}">{esc(b3["_titulo"])}</a>, {eur(mejor(b3)["total"])}.</p>',
                   l3, [(jg, f'/juego/{slug(jg)}/'), (col, None)])

    # ---------- Más páginas para Google: cada tema/juego por precio, por tienda e idioma; LEGO por edad, tamaño y año
    MAS = []   # (sección, texto, ruta) para enlazarlas desde «Explorar»
    def mas_pagina(seccion, ruta, h1, titulo, desc, intro, lista, migas):
        if len(lista) < 3: return
        lista = por_precio(lista)
        pagina(ruta, h1, titulo, desc, intro, lista, migas); MAS.append((seccion, h1, ruta))
    for t, lista in sorted(grupos.items(), key=lambda x: -len(x[1])):
        if len(lista) < 3: continue
        base = f'/{"juego" if cartas else "tema"}/{slug(t)}/'; nombre = t if cartas else f"LEGO {t}"
        for tope in ((10, 30, 60) if cartas else (20, 50, 100)):
            l = [p for p in lista if any(o["stock"] for o in p["ofertas"]) and mejor(p)["total"] <= tope]
            if len(l) == len([p for p in lista if any(o["stock"] for o in p["ofertas"])]): continue
            mas_pagina(nombre, f"{base}menos-de-{tope}-euros/", f"{nombre} por menos de {tope} €", f"{nombre} por menos de {tope} €: {len(l)} {c['plural']} baratos · {c['nombre']}",
                       f"{len(l)} {c['plural']} de {nombre} por menos de {tope} € con el envío incluido, comparados en tiendas de España.",
                       f"<p>Todos los {c['plural']} de {esc(nombre)} que hoy cuestan {tope} € o menos con el envío incluido, del más barato al más caro.</p>",
                       l, [(nombre, base), (f"Menos de {tope} €", None)])
        for tid, inf in tiendas.items():
            l = [p for p in lista if any(o["tienda"] == tid and o["stock"] for o in p["ofertas"])]
            tn = inf.get("nombre", tid)
            mas_pagina(nombre, f"{base}{slug(tid)}/", f"{nombre} en {tn}", f"{nombre} en {tn}: precios y ofertas · {c['nombre']}",
                       f"{len(l)} {c['plural']} de {nombre} en {tn}, con su precio de hoy y si es la tienda más barata.",
                       f"<p>Los {c['plural']} de {esc(nombre)} que vende {esc(tn)}. En cada uno ves si {esc(tn)} es la más barata o dónde está mejor.</p>",
                       l, [(nombre, base), (tn, None)])
        if cartas:
            for idi, nom_i in (("ES", "en español"), ("EN", "en inglés"), ("JP", "en japonés")):
                l = [p for p in lista if p.get("idioma") == idi]
                if len(l) == len(lista): continue
                mas_pagina(nombre, f"{base}{slug(nom_i)}/", f"{nombre} {nom_i}", f"{nombre} {nom_i}: sobres, cajas y ETB baratos · {c['nombre']}",
                           f"{len(l)} productos sellados de {nombre} {nom_i}, comparados en tiendas de España con el envío incluido.",
                           f"<p>Solo producto sellado de {esc(nombre)} {nom_i}.</p>", l, [(nombre, base), (nom_i.capitalize(), None)])
    if not cartas:
        fsd = lambda p: FS.get(str(p.get("set") or "")) or {}
        for a, b_, txt, sl in ((1, 3, "de 1 a 3 años", "1-a-3-anos"), (4, 5, "de 4 y 5 años", "4-y-5-anos"), (6, 7, "de 6 y 7 años", "6-y-7-anos"), (8, 9, "de 8 y 9 años", "8-y-9-anos"),
                               (10, 11, "de 10 y 11 años", "10-y-11-anos"), (12, 17, "de 12 años o más", "12-anos-o-mas"), (18, 99, "para adultos (18+)", "adultos")):
            l = [p for p in con_stock if fsd(p).get("edad") and a <= fsd(p)["edad"] <= b_]
            h1 = f"LEGO para niños {txt}" if a < 18 else "LEGO para adultos (18+)"
            mas_pagina("Por edad", f"/edad/{sl}/", h1, f"{h1}: {len(l)} sets al mejor precio · {c['nombre']}",
                       f"{len(l)} sets de LEGO recomendados {txt if a < 18 else 'para adultos'}, con el precio más barato de hoy en España.",
                       f"<p>Sets cuya edad recomendada por LEGO es {txt if a < 18 else '18 años o más'}, del más barato al más caro.</p>", l, [("Por edad", None), (h1, None)])
        for a, b_, txt, sl in ((1, 99, "de menos de 100 piezas", "menos-de-100"), (100, 299, "de 100 a 299 piezas", "100-a-299"), (300, 499, "de 300 a 499 piezas", "300-a-499"),
                               (500, 999, "de 500 a 999 piezas", "500-a-999"), (1000, 1999, "de 1.000 a 1.999 piezas", "1000-a-1999"), (2000, 99999, "de 2.000 piezas o más", "2000-o-mas")):
            l = [p for p in con_stock if fsd(p).get("piezas") and a <= fsd(p)["piezas"] <= b_]
            mas_pagina("Por tamaño", f"/piezas/{sl}/", f"Sets de LEGO {txt}", f"Sets de LEGO {txt}: {len(l)} al mejor precio · {c['nombre']}",
                       f"{len(l)} sets de LEGO {txt}, comparados en tiendas de España con el envío incluido.",
                       f"<p>Sets de LEGO {txt}, del más barato al más caro.</p>", l, [("Por tamaño", None), (txt.capitalize(), None)])
        for anio in sorted({fsd(p).get("anio") for p in con_stock if fsd(p).get("anio")}, reverse=True)[:8]:
            l = [p for p in con_stock if fsd(p).get("anio") == anio]
            mas_pagina("Por año", f"/ano/{anio}/", f"Sets de LEGO de {anio}", f"Sets de LEGO de {anio}: {len(l)} al mejor precio · {c['nombre']}",
                       f"Los {len(l)} sets de LEGO que salieron en {anio}, con el precio más barato de hoy en España.",
                       f"<p>Sets que LEGO sacó en {anio}, del más barato al más caro.</p>", l, [("Por año", None), (str(anio), None)])

    # ---------- Búsquedas típicas
    intenciones = []; LISTAS = {}
    def intencion(ruta, h1, titulo, desc, intro, lista, extra=lambda p: "", preguntas=()):
        if len(lista) >= 3:
            pagina(ruta, h1, titulo, desc, intro, lista, [(h1, None)], preguntas, extra); intenciones.append((h1, ruta)); LISTAS[ruta] = lista
    baratos = por_precio(con_stock)
    tope = 20 if not cartas else 10
    l = [p for p in baratos if mejor(p)["total"] <= tope]
    intencion("/baratos/", f'{c["cuerpo"]} por menos de {tope} €', f'{frase.capitalize()} baratos por menos de {tope} € · {c["nombre"]}',
              f'{len(l)} {c["plural"]} por menos de {tope} € con el envío incluido, de tiendas de España.', f'<p>Todo lo que cuesta {tope} € o menos con el envío incluido. Ideal para regalar o empezar colección.</p>', l)
    if not cartas:
        pvp = lambda p: ((FS.get(str(p.get("set") or "")) or {}).get("pvp") or {}).get("DE")
        desc_ = [(p, 1 - mejor(p)["total"] / pvp(p)) for p in con_stock if pvp(p) and mejor(p)["tienda"] != "lego"]
        l = [p for p, x in sorted(desc_, key=lambda x: -x[1]) if x >= .15]
        intencion("/ofertas/", "Ofertas de LEGO: los sets más rebajados", f"Ofertas LEGO hoy: {len(l)} sets rebajados · {c['nombre']}",
                  f"Los {len(l)} sets de LEGO con más descuento sobre el precio oficial, en tiendas de España. Actualizado cada día.",
                  "<p>Sets que hoy están al menos un 15 % por debajo del precio oficial de LEGO, ordenados por descuento.</p>", l,
                  extra=lambda p: f' · −{round((1 - mejor(p)["total"] / pvp(p)) * 100)} %')
        ret = []
        for p in con_stock:
            r = (FS.get(str(p.get("set") or "")) or {}).get("retirada")
            if r and 0 <= (datetime.date.fromisoformat(r) - HOY).days <= 365: ret.append((p, r))
        ret.sort(key=lambda x: x[1])
        intencion("/se-retiran/", f"Sets de LEGO que se retiran en {HOY.year}-{HOY.year + 1}", f"LEGO que se retiran pronto: {len(ret)} sets · {c['nombre']}",
                  f"{len(ret)} sets de LEGO que dejan de fabricarse en los próximos 12 meses, con su fecha y el precio más barato hoy.",
                  "<p>Cuando LEGO retira un set, su precio suele subir en segunda mano. Estos dejan de fabricarse en los próximos 12 meses: la fecha va al lado del precio.</p>",
                  [p for p, _ in ret], extra=lambda p: f' · se retira {(FS.get(str(p.get("set") or "")) or {}).get("retirada", "")[:7]}')
        nov = []
        for p in con_stock:
            s = (FS.get(str(p.get("set") or "")) or {}).get("salida")
            if s and 0 <= (HOY - datetime.date.fromisoformat(s)).days <= 120: nov.append((p, s))
        nov.sort(key=lambda x: x[1], reverse=True)
        intencion("/novedades/", "Novedades de LEGO", f"Novedades LEGO {HOY.year}: los últimos sets al mejor precio · {c['nombre']}",
                  f"Los {len(nov)} sets de LEGO que han salido en los últimos 4 meses, con el precio más barato en España.",
                  "<p>Los sets que han salido a la venta en los últimos cuatro meses, del más nuevo al más antiguo.</p>", [p for p, _ in nov])
        pz = [(p, mejor(p)["total"] / n) for p in con_stock for n in [(FS.get(str(p.get("set") or "")) or {}).get("piezas")] if n and n >= 200]
        pz.sort(key=lambda x: x[1])
        intencion("/precio-por-pieza/", "LEGO más barato por pieza", f"LEGO más barato por pieza: ranking de sets · {c['nombre']}",
                  "Los sets de LEGO de más de 200 piezas que salen más baratos por pieza hoy en España.",
                  "<p>Ranking de sets de más de 200 piezas por lo que cuesta cada pieza al mejor precio de hoy. Útil si buscas piezas para construir lo tuyo.</p>",
                  [p for p, _ in pz[:80]], extra=lambda p: f' · {mejor(p)["total"] / (FS.get(str(p.get("set") or "")) or {})["piezas"] * 100:.1f} cts/pieza'.replace(".", ","))
        for tope_r in (30, 50, 100):
            l = [p for p in baratos if tope_r / 2 < mejor(p)["total"] <= tope_r] if tope_r > 30 else [p for p in baratos if 15 <= mejor(p)["total"] <= 30]
            intencion(f"/regalos-menos-de-{tope_r}-euros/", f"Regalos LEGO por menos de {tope_r} €", f"Regalos LEGO por menos de {tope_r} € · {c['nombre']}",
                      f"{len(l)} sets de LEGO para regalar por menos de {tope_r} € con envío incluido.", f"<p>Sets para regalar en esta franja de precio, del más barato al más caro.</p>", l)
    else:
        pps = [(p, mejor(p)["total"] / p["sobres"]) for p in con_stock if (p.get("sobres") or 0) >= 1]
        pps.sort(key=lambda x: x[1])
        intencion("/precio-por-sobre/", "Sobres más baratos: precio por sobre", f"Precio por sobre: dónde sale más barato cada sobre · {c['nombre']}",
                  "Ranking de cajas, ETB, blísters y sobres por lo que cuesta cada sobre, en tiendas de España.",
                  "<p>Una caja de 36 sobres y un sobre suelto no se pueden comparar por el precio total: aquí van ordenados por lo que te sale <b>cada sobre</b>.</p>",
                  [p for p, _ in pps[:80]], extra=lambda p: f' · {eur(mejor(p)["total"] / p["sobres"])}/sobre')
        for idi, nom_i in (("ES", "en español"), ("EN", "en inglés"), ("JP", "en japonés")):
            l = [p for p in baratos if p.get("idioma") == idi]
            intencion(f"/{slug('cartas ' + nom_i)}/", f"Cartas {nom_i}: sobres y cajas", f"Sobres y cajas {nom_i} baratos · {c['nombre']}",
                      f"{len(l)} productos sellados {nom_i} (Pokémon, One Piece, Magic…) comparados en tiendas de España.", f"<p>Solo producto sellado {nom_i}.</p>", l)
        etb = [p for p in baratos if p["tipo"] == "Elite Trainer Box"]
        intencion("/elite-trainer-box-baratas/", "Elite Trainer Box más baratas", f"Elite Trainer Box baratas: {len(etb)} comparadas · {c['nombre']}",
                  f"Las {len(etb)} Elite Trainer Box que comparamos, ordenadas por precio con envío.", "<p>Cada ETB trae 9 sobres, fundas, dados y una caja para guardar las cartas.</p>", etb)

    # ---------- En su mínimo histórico (con al menos una semana de historial)
    try: HIST = json.load(open(d + "datos/historial.json", encoding="utf-8")).get("p", {})
    except Exception: HIST = {}
    mins = []
    for p in con_stock:
        h = HIST.get(slug(p["id"]), [])
        if len(h) >= 7:
            ahora = mejor(p)["total"]; antes = min(q[1] for q in h[:-1])
            if ahora <= antes + 0.01 and max(q[1] for q in h) > ahora + 0.5: mins.append(p)
    intencion("/minimo-historico/", f'{c["cuerpo"]} en su mínimo histórico', f'{frase.capitalize()} en su mínimo histórico hoy · {c["nombre"]}',
              f'{len(mins)} {c["plural"]} que hoy están al precio más bajo que hemos visto, con el envío incluido, en tiendas de España.',
              f'<p>{c["cuerpo"]} que hoy cuestan lo menos que hemos visto desde que los seguimos. Buen momento para comprarlos.</p>', por_precio(mins))

    # ---------- Comunidades autónomas
    top = por_precio(con_stock)[:12]
    for nom, sl, zona, ciudades, nota in COMUNIDADES:
        preg = [(f"¿Los precios incluyen el envío a {nom}?", ZONA_TXT[zona]),
                (f"¿Qué tiendas envían a {nom}?", "Todas las tiendas que comparamos venden online en España: " + ", ".join(sorted({tiendas.get(o["tienda"], {}).get("nombre", o["tienda"]) for p in prods for o in p["ofertas"]})) + "." +
                 (" A Canarias, Ceuta y Melilla no todas envían: compruébalo en cada tienda." if zona in ("canarias", "ceuta") else ""))]
        intro = f'<p>Si vives en {esc(ciudades)} o en cualquier otro sitio de {esc(nom)}, aquí tienes los {c["plural"]} más baratos de hoy en tiendas online que envían a casa. {esc(ZONA_TXT[zona])}</p>' + (f"<p>{esc(nota)}</p>" if nota else "")
        temas_html = '<section class="panel"><h2>Buscar por ' + ("juego" if cartas else "tema") + '</h2><p>' + " · ".join(f'<a href="{r}">{esc(t)}</a>' for t, r, n in enlaces_temas[:20]) + "</p></section>"
        pagina(f"/comprar/{sl}/", f'Comprar {frase} en {nom}', f'{frase.capitalize()} {"baratas" if frase.startswith("cartas") else "baratos"} en {nom}: precios · {c["nombre"]}',
               f'Dónde comprar {frase} más {"baratas" if frase.startswith("cartas") else "baratos"} en {nom}: precios con envío de tiendas online, gastos de envío e impuestos de la zona.',
               intro, top, [("Comprar en tu comunidad", "/comprar/"), (nom, None)], preg, mas=temas_html)
    # índice de comunidades
    lista_c = "".join(f'<li><a href="/comprar/{sl}/"><span><b>{esc(n)}</b><small>{esc(ci)}</small></span></a></li>' for n, sl, z, ci, _ in COMUNIDADES)
    escribir("/comprar/", f'Comprar {frase} en tu comunidad autónoma · {c["nombre"]}', f'Precios, envío e impuestos de {frase} en cada comunidad autónoma de España.',
             f'<main class="ficha"><nav class="migas" aria-label="Migas"><a href="/">{c["nombre"]}</a><span aria-hidden="true">›</span><span>Comprar en tu comunidad</span></nav>'
             f'<section class="tienda-cab"><h1>Comprar {frase} en tu comunidad</h1><p>Elige tu comunidad: te decimos qué cambia en el envío y los impuestos, y los {c["plural"]} más baratos de hoy.</p></section>'
             f'<section class="panel"><ul class="rel">{lista_c}</ul></section></main>\n',
             {"@context": "https://schema.org", "@type": "CollectionPage", "name": f"Comprar {marca}{c['plural']} en tu comunidad"})
    # índice general «Explorar» (temas + búsquedas): enlazado desde el pie de todas las páginas
    ex = '<section class="panel"><h2>' + ("Juegos" if cartas else "Temas") + '</h2><ul class="rel">' + "".join(f'<li><a href="{r}"><span><b>{esc(t)}</b><small>{n} {c["plural"]}</small></span></a></li>' for t, r, n in enlaces_temas) + "</ul></section>"
    ex += '<section class="panel"><h2>Búsquedas populares</h2><ul class="rel">' + "".join(f'<li><a href="{r}"><span><b>{esc(t)}</b></span></a></li>' for t, r in intenciones) + '<li><a href="/comprar/"><span><b>Comprar en tu comunidad</b></span></a></li></ul></section>'
    secs = {}
    for sec, t, r in MAS: secs.setdefault(sec, []).append((t, r))
    for sec, ls in secs.items():
        ex += f'<section class="panel"><h2>{esc(sec)}</h2><p>' + " · ".join(f'<a href="{r}">{esc(t)}</a>' for t, r in ls) + "</p></section>"
    escribir("/explorar/", f'Explorar {c["plural"]} por {"juego" if cartas else "tema"} · {c["nombre"]}', f'Todos los {"juegos" if cartas else "temas"} y búsquedas de {c["nombre"]}.',
             f'<main class="ficha"><nav class="migas" aria-label="Migas"><a href="/">{c["nombre"]}</a><span aria-hidden="true">›</span><span>Explorar</span></nav>'
             f'<section class="tienda-cab"><h1>Explorar {c["plural"]}</h1></section>{ex}</main>\n',
             {"@context": "https://schema.org", "@type": "CollectionPage", "name": f"Explorar {c['plural']}"})
    # ---------- Chollos de hoy (/chollos/): una tarjeta por búsqueda y por tienda, con el diseño de Pillao Juegos
    LOGOS_T = {"lego": "lego.com", "miravia": "miravia.es", "toysrus": "toysrus.es", "todoconsolas": "todoconsolas.com", "ebay": "ebay.com", "mediamarkt": "mediamarkt.es", "game": "game.es", "juguetilandia": "juguetilandia.com", "tcgacademy": "tcgacademy.es", "dracotienda": "dracotienda.com", "nipponstore": "nipponstore.es", "tcgfactory": "tcgfactory.com", "todohits": "todohits.com", "cardzone": "cardzone.es", "dungeonmarvels": "dungeonmarvels.com", "pokemillon": "pokemillon.com", "zacatrus": "zacatrus.es", "elcorteingles": "elcorteingles.es"}
    def cov(l): return [p for p in l if p.get("img")][:3]
    BAN = [("/baratos/", "#b45309", "#7c2d12", "💶", "Los más baratos de hoy"), ("/minimo-historico/", "#0f766e", "#134e4a", "📉", "Nunca habían estado tan baratos"),
           ("/ofertas/", "#c2410c", "#7c2d12", "🏷️", "Al menos un 15 % por debajo del precio oficial"), ("/se-retiran/", "#7c3aed", "#4c1d95", "⏳", "Píllalos antes de que LEGO los retire"),
           ("/novedades/", "#0891b2", "#164e63", "✨", "Los últimos sets al mejor precio"), ("/precio-por-pieza/", "#0369a1", "#0c4a6e", "🧱", "Ranking de céntimos por pieza"),
           ("/regalos-menos-de-30-euros/", "#be123c", "#881337", "🎁", "Ideas para regalar"), ("/regalos-menos-de-50-euros/", "#9d174d", "#500724", "🎁", "Ideas para regalar"),
           ("/precio-por-sobre/", "#0369a1", "#0c4a6e", "🃏", "Dónde sale más barato cada sobre"), ("/elite-trainer-box-baratas/", "#7c3aed", "#4c1d95", "📦", "Todas las ETB ordenadas por precio"),
           ("/cartas-en-espanol/", "#c2410c", "#7c2d12", "🇪🇸", "Producto sellado en español"), ("/cartas-en-ingles/", "#1d4ed8", "#1e3a8a", "🇬🇧", "Producto sellado en inglés"),
           ("/cartas-en-japones/", "#be123c", "#881337", "🇯🇵", "Producto sellado en japonés")]
    nom_i = dict((r, t) for t, r in intenciones)
    tarjetas_b = []
    def tarjeta_b(href, tit, sub, c1, c2, ico, l):
        des = min(mejor(p)["total"] for p in l)
        return (f'<a class="banner" href="{href}" style="--c1:{c1};--c2:{c2}"><span class="b-logo">{ico}</span><span class="b-txt"><b>{esc(tit)}</b>'
                f'<small>{esc(sub)}<span class="b-cnt"> · {len(l)} chollos hoy, desde {eur(des)}</span></small><span class="b-num">{len(l)} chollos<small>desde {eur(des)}</small></span>'
                f'<span class="b-ir">Ver chollos →</span></span><span class="b-covs">' + "".join(f'<img src="{esc(p["img"])}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">' for p in cov(l)) + "</span></a>")
    for r, c1, c2, emo, sub in BAN:
        if r in LISTAS: tarjetas_b.append(tarjeta_b(r, nom_i[r], sub, c1, c2, f'<span class="b-emo">{emo}</span>', LISTAS[r]))
    for t, inf in tiendas.items():
        l = por_precio([p for p in con_stock if mejor(p)["tienda"] == t])
        if len(l) < 3: continue
        ico = f'<img src="/logos/{LOGOS_T[t]}.png" alt="Logo de {esc(inf.get("nombre", t))}">' if t in LOGOS_T else f'<span class="b-emo">{esc(inf.get("nombre", t)[:1])}</span>'
        tarjetas_b.append(tarjeta_b(f"/tienda/{t}/", f'Chollos de {inf.get("nombre", t)}', "Donde es la tienda más barata", "#1f2937", "#111827" if t not in LOGOS_T else "#374151", ico, l))
    if tarjetas_b:
        qu = "sets de LEGO" if not cartas else "cartas coleccionables (sobres, cajas y ETB)"
        escribir("/chollos/", f'Chollos de {"LEGO" if not cartas else "cartas"} hoy: ofertas por precio y por tienda · {c["nombre"]}',
                 f'Los mejores chollos de {qu} de hoy en tiendas de España: por menos de {tope} €, en su mínimo histórico y por tienda. Se actualizan varias veces al día.',
                 f'<main class="ficha"><section class="tienda-cab"><h1>🔥 Chollos de {"LEGO" if not cartas else "cartas"} de hoy</h1><p>Las mejores ofertas de {qu} de hoy, por precio y por tienda. Se actualizan solas varias veces al día.</p></section>'
                 f'<div class="banners">{"".join(tarjetas_b)}</div></main>\n',
                 {"@context": "https://schema.org", "@type": "CollectionPage", "name": f"Chollos de {'LEGO' if not cartas else 'cartas'} de hoy",
                  "hasPart": [{"@type": "WebPage", "url": f'https://{c["dominio"]}{r}', "name": nom_i[r]} for r, *_ in BAN if r in LISTAS]})
    return urls
