"""Traducción de las páginas de Alemania (alemán) y Francia (francés) al generarlas.
Frases enteras en DIC; frases con números o nombres en REGLAS (expresión → texto). Lo que no está se queda igual
(SIN guarda lo que falta para ir completándolo)."""
import html, re, json, os

_aqui = os.path.dirname(os.path.abspath(__file__))
try: DIC = json.load(open(os.path.join(_aqui, "traducciones.json"), encoding="utf-8"))
except (OSError, ValueError): DIC = {"de": {}, "fr": {}, "nl": {}, "reglas": []}
SIN = {}


def _reglas(l):
    for r in DIC.get("reglas", []):
        if l in r: yield r["es"], r[l]


def frase(t, l):
    d = DIC.get(l, {})
    if t in d: return d[t]
    m = re.match(r"^(\s*)([\s\S]*?)(\s*)$", t); s = m.group(2)
    if not s: return t
    if s in d: return m.group(1) + d[s] + m.group(3)
    for rx, rep in _reglas(l):
        mm = re.fullmatch(rx, s)
        if mm:
            out = rep
            for i, g in enumerate(mm.groups(), 1):
                g = g or ""
                out = out.replace("{" + str(i) + "}", (frase(g, l) or g) if g and not re.search(r"\d", g) and len(g) > 3 else g)
            return m.group(1) + out + m.group(3)
    return None


def _trozos(f, l):
    """Una frase sin traducción entera: se prueba por partes separadas por « · »."""
    x = frase(f, l)
    if x is not None: return x
    if " · " in f:
        partes = f.split(" · "); res = [frase(p, l) for p in partes]
        if any(r is not None for r in res): return " · ".join(r if r is not None else p for r, p in zip(res, partes))
    return None


def traducir(t, l):
    if not t or not re.search(r"[A-Za-zÁÉÍÓÚáéíóúñÑ]", t): return t
    v = _trozos(t, l)
    if v is not None: return v
    if re.search(r"[.!?] \S", t):
        trozos = re.split(r"(?<=[.!?])\s+(?=\S)", t.strip()); cambia = False; res = []
        for f in trozos:
            x = _trozos(f, l)
            if x is not None and x != f: cambia = True; res.append(x)
            else: res.append(f); _falta(f)
        if cambia:
            m = re.match(r"^(\s*)[\s\S]*?(\s*)$", t); return m.group(1) + " ".join(res) + m.group(2)
        return t
    _falta(t)
    return t


def _falta(t):
    s = t.strip()
    if re.search(r"[a-záéíóúñ]{3}", s, re.I): SIN[s] = SIN.get(s, 0) + 1


ATTR = re.compile(r'\b(title|aria-label|placeholder|alt)="([^"]*)"')
META = re.compile(r'<meta (?:name|property)="(description|og:title|og:description|twitter:title|twitter:description)" content="([^"]*)"')


def traducir_html(h, l, sitio=""):
    partes = re.split(r"(<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->|<[^>]+>)", h, flags=re.S | re.I)
    out, saltar, en_title = [], False, False
    for p in partes:
        if not p: continue
        if p.startswith("<"):
            if p.startswith(("<script", "<style", "<!--", "<svg", "<path", "<polygon", "<rect", "<circle")): out.append(p); continue
            low = p[:12].lower()
            if low.startswith("<meta"):
                p = META.sub(lambda m: f'<meta {"name" if not m.group(1).startswith("og:") else "property"}="{m.group(1)}" content="{html.escape(traducir(html.unescape(m.group(2)), l), quote=True)}"', p)
            p = ATTR.sub(lambda m: f'{m.group(1)}="{html.escape(traducir(html.unescape(m.group(2)), l), quote=True)}"', p)
            saltar = 'translate="no"' in p and not p.startswith("</") and not p.endswith("/>")
            out.append(p); continue
        if saltar or not p.strip(): out.append(p); saltar = False; continue
        out.append(html.escape(traducir(html.unescape(p), l), quote=False))
    return "".join(out)


def traducir_js(js, l):
    """app.js y comun.js del país: cambia los trozos de texto que se ven (lista «js» de traducciones.json)."""
    import unicodedata
    js = unicodedata.normalize("NFC", js)   # algunas tildes vienen separadas (i + ´) y así no encajarían
    for r in DIC.get("js", []):
        if r["es"] in js and l in r: js = js.replace(r["es"], r[l])
    return js
