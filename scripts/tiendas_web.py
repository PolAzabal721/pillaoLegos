"""Tiendas sin feed (GAME, TCG Academy, Draco Tienda): se leen sus fichas públicas desde su mapa del sitio.

Sus robots.txt permiten leer las fichas de producto. Se va despacio (una ficha cada poco por tienda) y cada tienda
en su propio hilo. De cada ficha se coge el bloque «Product» de schema.org (nombre, precio, stock, foto, EAN).
"""
import gzip, html, json, re, time, threading, urllib.error, urllib.request

NAV = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
       "Accept-Language": "es-ES,es;q=0.9", "Accept": "text/html,application/xhtml+xml,application/xml"}


def _get(url, tiempo=90):
    for i in range(3):
        try:
            cab = {**NAV, "Accept": "*/*"} if re.search(r"\.xml(\.gz)?($|\?)", url) else NAV  # GAME da 406 a los mapas si se pide HTML
            with urllib.request.urlopen(urllib.request.Request(url, headers=cab), timeout=tiempo) as r:
                b = r.read()
            return (gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 468:  # Dungeon Marvels responde 468 pero con la ficha entera
                b = e.read(); return (gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b).decode("utf-8", "replace")
            if e.code not in (429, 500, 502, 503, 504) or i == 2: raise
            time.sleep(20 * (i + 1))
        except Exception:
            if i == 2: raise
            time.sleep(10)


def _locs(xml):
    return [html.unescape(u.strip()) for u in re.findall(r"<loc>\s*(?:<!\[CDATA\[)?\s*([^<\]]+?)\s*(?:\]\]>)?\s*</loc>", xml)]


def _producto(h):
    for m in re.finditer(r"<script[^>]*application/ld\+json[^>]*>([\s\S]*?)</script>", h):
        try: d = json.loads(m.group(1))
        except ValueError: continue
        pila = d if isinstance(d, list) else [d]
        while pila:
            x = pila.pop()
            if isinstance(x, list): pila.extend(x); continue
            if not isinstance(x, dict): continue
            if "@graph" in x: pila.extend(x["@graph"])
            t = x.get("@type"); t = t if isinstance(t, list) else [t]
            if "Product" in t: return x
            if "ProductGroup" in t and x.get("hasVariant"):  # Shopify: el producto con sus variantes
                v = x["hasVariant"]; v = v[0] if isinstance(v, list) and v else v
                if isinstance(v, dict): return {**x, "offers": v.get("offers"), "gtin13": v.get("gtin13") or v.get("gtin"), "image": x.get("image") or v.get("image")}
    # Sin JSON-LD: microdatos y etiquetas Open Graph (PrestaShop y otros)
    pr = re.search(r'itemprop="price"[^>]*content="([\d.,]+)"', h) or re.search(r'property="product:price:amount"[^>]*content="([\d.,]+)"', h)
    nom = re.search(r'property="og:title"[^>]*content="([^"]+)"', h) or re.search(r"<h1[^>]*>([^<]+)</h1>", h)
    if pr and nom:
        img = re.search(r'property="og:image"[^>]*content="([^"]+)"', h)
        disp = re.search(r'itemprop="availability"[^>]*(?:content|href)="([^"]+)"', h) or re.search(r'(?:content|href)="([^"]*schema\.org/(?:InStock|OutOfStock|PreOrder)[^"]*)"[^>]*itemprop="availability"', h) or re.search(r'property="product:availability"[^>]*content="([^"]+)"', h)
        return {"name": nom.group(1), "image": img.group(1) if img else None, "offers": {"price": pr.group(1).replace(",", "."), "priceCurrency": "EUR",
                "availability": (disp.group(1) if disp else ("OutOfStock" if re.search(r"schema\.org/OutOfStock|>\s*agotado\s*<", h, re.I) else "InStock")).replace("instock", "InStock").replace("in stock", "InStock")}}
    return None


def _fila(tienda, url, p):
    of = p.get("offers") or {}
    of = of[0] if isinstance(of, list) and of else of
    if isinstance(of, dict) and of.get("@type") == "AggregateOffer": of = {**of, "price": of.get("lowPrice") or of.get("price")}
    precio = of.get("price") if isinstance(of, dict) else None
    if precio in (None, "") or (isinstance(of, dict) and of.get("priceCurrency") not in (None, "EUR")): return None
    img = p.get("image"); img = (img[0] if isinstance(img, list) and img else img)
    if isinstance(img, dict): img = img.get("url")
    disp = str(of.get("availability") or "")
    return {"tienda": tienda, "nombre": html.unescape(str(p.get("name") or "")).strip(), "precio": precio, "url": url, "img": img,
            "ean": p.get("gtin13") or p.get("gtin") or p.get("ean"), "stock": "1" if re.search(r"InStock|PreOrder|LimitedAvailability", disp, re.I) else "0",
            "envio": None, "cat": "web", "mpn": str(p.get("mpn") or p.get("sku") or "")}


# Enlaces de afiliado propios de cada tienda (se añaden a la ficha)
REFERIDOS = {"pokemillon": "invite_code=DpwJLmBk4UHU&referrer_name=70696c6c616f617669736f737242"}
SHOPIFY = {"todohits", "cardzone", "pokemillon"}


def _shopify(p):
    """Producto de Shopify desde /products/<handle>.js (precio en céntimos y si está disponible)."""
    vs = p.get("variants") or []
    v = next((x for x in vs if x.get("available")), vs[0] if vs else None)
    if not v or v.get("price") is None: return None
    img = p.get("featured_image") or ""
    if img.startswith("//"): img = "https:" + img
    return {"name": p.get("title"), "image": img or None, "gtin13": v.get("barcode"),
            "offers": {"price": round(v["price"] / 100, 2), "priceCurrency": "EUR", "availability": "InStock" if v.get("available") else "OutOfStock"}}


def leer_tienda(tienda, sitemaps, filtro, pausa=1.0, maximo=3000):
    """Fichas de una tienda: URLs de sus sitemaps que pasan `filtro(url)`, una a una."""
    urls = []
    for s in sitemaps:
        try:
            x = _get(s, 180)
        except Exception as e:
            print(f"{tienda}: no se pudo leer {s}: {e}"); continue
        hijos = [u for u in _locs(x) if ".xml" in u] if "<sitemapindex" in x else []
        for h in hijos:
            try: x2 = _get(h, 180)
            except Exception as e: print(f"{tienda}: no se pudo leer {h}: {e}"); continue
            urls += [u for u in _locs(x2) if filtro(u)]
        urls += [u for u in _locs(x) if filtro(u)]
    urls = list(dict.fromkeys(urls))[:maximo]
    filas, fallos = [], 0
    primero = True
    for u in urls:
        try:
            if "/products/" in u and tienda in SHOPIFY:  # Shopify: su JSON público de cada producto
                p = _shopify(json.loads(_get(u.split("?")[0] + ".js")))
            else:
                h = _get(u); p = _producto(h)
                if primero and not p: print(f"{tienda}: la primera ficha no trae producto; título de la página:", (re.search(r"<title>([^<]*)", h) or [None, "?"])[1][:120])
            primero = False
            f = p and _fila(tienda, u, p)
            if f and tienda in REFERIDOS: f["url"] = u.split("?")[0] + "?" + REFERIDOS[tienda]
            if f and f["nombre"]: filas.append(f)
        except Exception:
            fallos += 1
            if fallos > 40 and not filas: print(f"{tienda}: demasiados fallos, se deja"); break
        time.sleep(pausa)
    print(f"{tienda}: {len(urls)} fichas en el mapa, {len(filas)} leídas, {fallos} fallos")
    return filas


def leer_todas(conf):
    """conf: lista de (tienda, sitemaps, filtro). Cada tienda en su hilo (así tarda lo que la más lenta)."""
    res = {}
    def hilo(t, s, f):
        try: res[t] = leer_tienda(t, s, f)
        except Exception as e: print(f"{t} falla, sigo sin ella:", e); res[t] = []
    hs = [threading.Thread(target=hilo, args=c) for c in conf]
    for h in hs: h.start()
    for h in hs: h.join()
    return [f for t, *_ in conf for f in res.get(t, [])]
