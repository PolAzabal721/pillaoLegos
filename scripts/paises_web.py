"""Versiones de Alemania (/de/) y Francia (/fr/): portada, enlaces, idioma, hreflang y sitemap."""
import os, re, json
import traducciones

LANG = {"es": "es-ES", "de": "de-DE", "fr": "fr-FR", "nl": "nl-NL"}
LOCALE = {"es": "es_ES", "de": "de_DE", "fr": "fr_FR", "nl": "nl_NL"}
# Lo que no lleva el prefijo del país (ficheros comunes a todas las versiones)
COMUN = r"(?:estilos\.css|comun\.(?:css|js)|app\.js|idiomas\.js|fonts/|favicon|icono-|logos/|og\.png|datos/|legal\.html|robots\.txt|sitemap\.xml)"


def escribir_sitemap(c, d, urls):
    vistos, out = set(), []
    for u in urls:
        if u not in vistos: vistos.add(u); out.append(u)
    import datetime
    hoy = datetime.date.today().isoformat()
    open(d + "sitemap.xml", "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f'  <url>\n    <loc>https://{c["dominio"]}{u}</loc>\n    <lastmod>{hoy}</lastmod>\n  </url>\n' for u in out) + "</urlset>\n")


def _base(u, pais):
    return u[len(pais) + 1:] if pais != "es" and u.startswith(f"/{pais}/") else u


def hreflang_todo(c, d, por_pais):
    """Cada página dice a Google sus versiones en los otros países (solo las que existen)."""
    mapa = {}
    for pais, urls in por_pais.items():
        for u in urls:
            if u.endswith(".html") and u != "/": continue
            mapa.setdefault(_base(u, pais), {})[pais] = u
    for base, vers in mapa.items():
        if len(vers) < 2: continue
        tags = "".join(f'<link rel="alternate" hreflang="{LANG[p]}" href="https://{c["dominio"]}{u}">\n' for p, u in sorted(vers.items()))
        if "es" in vers: tags += f'<link rel="alternate" hreflang="x-default" href="https://{c["dominio"]}{vers["es"]}">\n'
        for p, u in vers.items():
            ruta = d + u.strip("/") + ("/index.html" if u.strip("/") else "index.html")
            if not os.path.isfile(ruta): continue
            h = open(ruta, encoding="utf-8").read()
            h2 = re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n?', "", h)
            h2 = re.sub(r'(<link rel="canonical" href="[^"]+">\n?)', lambda m: m.group(1) + ("" if m.group(1).endswith("\n") else "\n") + tags, h2, count=1)
            if h2 != h: open(ruta, "w", encoding="utf-8").write(h2)


def portada_pais(c, d, o, pais, tiendas, pie):
    """La portada del país: la de España con su pie, sus datos y las rutas absolutas (está en /de/ o /fr/)."""
    h = open(d + "index.html", encoding="utf-8").read()
    h = re.sub(r'<footer class="pie">.*?</footer>\n', lambda m: pie(c, tiendas, False), h, count=1, flags=re.S)
    h = re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n?', "", h)
    h = re.sub(r'((?:href|src)=")(?!https?:|/|#|data:|mailto:|javascript:)([^"]+")', r"\1/\2", h)
    h = h.replace('href="/datos/productos.json"', f'href="/datos/productos-{pais}.json"')
    h = h.replace("<body ", f'<body data-pais="{pais}" ', 1)
    import portada_seo; h = portada_seo.para_pais(c, h, pais)
    os.makedirs(o, exist_ok=True)
    open(o + "index.html", "w", encoding="utf-8").write(h)


def _prefijo(h, pais, dom):
    h = re.sub(r'((?:href|action)=")/(?!' + pais + r'/|' + COMUN + r')', r"\1/" + pais + "/", h)
    h = re.sub(r'(https://' + re.escape(dom) + r')/(?!' + pais + r'/|' + COMUN + r')', r"\1/" + pais + "/", h)
    return h


def traducir_carpeta(o, pais, c):
    for raiz, _, fs in os.walk(o):
        for f in fs:
            if not f.endswith(".html"): continue
            ruta = os.path.join(raiz, f)
            h = open(ruta, encoding="utf-8").read()
            h = _prefijo(h, pais, c["dominio"])
            h = re.sub(r'<html lang="[^"]*"', f'<html lang="{pais}"', h, count=1)
            h = h.replace('content="es_ES"', f'content="{LOCALE[pais]}"').replace('"inLanguage":"es-ES"', f'"inLanguage":"{LANG[pais]}"')
            h = re.sub(r'<a href="/' + pais + r'/comprar/">[^<]*</a>', "", h)   # «Comprar en tu comunidad» es solo de España
            h = re.sub(r'src="/(app|comun)\.js', r'src="/' + pais + r'/\1.js', h)
            if "data-pais=" not in h: h = h.replace("<body ", f'<body data-pais="{pais}" ', 1)
            h = traducciones.traducir_html(h, pais, c["sitio"])
            open(ruta, "w", encoding="utf-8").write(h)
    js_pais(c, o, pais)


TIPOS = ("Caja de sobres", "Sobre", "Sobre en cartón", "Baraja", "Colección", "Blíster", "Lata", "Bundle", "Elite Trainer Box")


def js_pais(c, o, pais):
    """/de/app.js y /de/comun.js (o /fr/): los de España con los textos en su idioma."""
    d = os.path.dirname(o.rstrip("/")) + "/"
    tt = {t: traducciones.frase(t, pais) or t for t in TIPOS}
    for f in ("app.js", "comun.js"):
        if not os.path.exists(d + f): continue
        js = traducciones.traducir_js(open(d + f, encoding="utf-8").read(), pais)
        if f == "app.js": js = "var _TT = " + json.dumps(tt, ensure_ascii=False) + "; function _t(s) { return _TT[s] || s; }\n" + js
        open(o + f, "w", encoding="utf-8").write(js)
