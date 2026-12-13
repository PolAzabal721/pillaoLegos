"""Pillao Bloques: baja los precios de las tiendas a las que ya tenemos acceso y deja datos/productos.json.

Fuentes (sin pedir permiso a nadie):
  - Todo Consolas: feed de Awin (afiliados aprobados).           Secreto: AWIN_TODOCONSOLAS_FEED
  - MediaMarkt: feed de Tradedoubler (afiliados aprobados).       Secreto: TRADEDOUBLER_TOKEN
  - Miravia: feed de Admitad (afiliados aprobados).              Secreto: ADMITAD_MIRAVIA_FEED
  - Toys"R"Us: feed de Tradedoubler (CSV en zip).                 Secreto: TD_TOYSRUS_FEED
  - eBay España: API Browse (solo artículos nuevos, precio fijo).  Secretos: EBAY_CLIENT_ID, EBAY_CLIENT_SECRET

Uso:  python3 scripts/actualizar.py                 (descarga y procesa)
      python3 scripts/actualizar.py --desde f.jsonl (procesa un volcado ya descargado)
"""
EBAY_FRENADO = []
EBAY_TOK = []   # token de eBay de esta ejecución (lo usan también Alemania y Francia)
import urllib.error
import base64, csv, io, json, os, re, statistics, sys, urllib.parse, urllib.request, zipfile, gzip
from datetime import datetime, timezone
EPN_CAMPID = (os.environ.get("EPN_CAMPID") or "").strip()  # afiliado de eBay Partner Network

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SALIDA = os.path.join(RAIZ, "datos", "productos.json")
TIENDAS = {
    "todoconsolas": {"nombre": "Todo Consolas", "afiliado": True},
    "mediamarkt": {"nombre": "MediaMarkt", "afiliado": True},
    "miravia": {"nombre": "Miravia", "afiliado": True},
    "toysrus": {"nombre": "Toys\"R\"Us", "afiliado": True},
    "ebay": {"nombre": "eBay", "afiliado": False},
    "game": {"nombre": "GAME", "afiliado": False},
    "juguetilandia": {"nombre": "Juguetilandia", "afiliado": False},
}
JUEGO = re.compile(r"\b(ps5|ps4|playstation|switch|xbox|nintendo|wii|3ds|vita|videojuego|monedas|coins)\b", re.I)
NO_SET = re.compile(r"minifig|figura|figur\b|\bled\b|iluminaci|light ?kit|luces|\bluz\b|\blights?\b|lighting|brickbling|briksmax|lightailing|vonado|game of bricks|instrucciones|instructions|piezas sueltas|compatible|adecuado|bolsa|polybag|sticker|pegatina|hojas? adhesivas?|sticker ?sheet|adhesive sheet|aufkleberbogen|calcoman|\d{4,6}stk\d|\d+stk\d+|vitrina|display|dvd|blu-?ray|pel[ií]cula|libro|book|funda|acr[ií]lic|expositor|soporte|plexigl|showcase|teca\b|kit de actualizaci|upgrade|cuerpo|torso|unbespielt|minifigura|personaje|\b(sw|op|sh|col|njo|hp|sp|lor)\d{3,4}\b|\d+pb\d+", re.I)
NUM = re.compile(r"\b(\d{4,6})\b")
# Lo mismo en alemán y francés (anuncios de eBay.de / eBay.fr)
NO_SET_EU = re.compile(r"beleuchtung|licht|leucht|éclairage|eclairage|lumi[eè]re|autocollant|aufkleber|minifigur|vitrine|bauanleitung|anleitung|notice|ohne ovp|ohne karton|sans bo[iî]te|gebraucht|occasion|teile|pi[eè]ces d[eé]tach|kompatibel|compatible|halterung|support|staubschutz|verlichting|handleiding|minifiguur|zonder doos|geen doos|onderdelen|gebruikt|houder|stofkap", re.I)


def pedir(url, datos=None, cab=None, tiempo=600):
    req = urllib.request.Request(url, data=datos, headers={"User-Agent": "PillaoBloques/1.0", **(cab or {})})
    with urllib.request.urlopen(req, timeout=tiempo) as r:
        return r.read()



def pedir_compartido(nombre, carpeta, tiempo=60):
    """Archivo que deja Pillao Juegos: primero en img.pillaojuegos.com/compartido (Cloudflare, sigue funcionando con el repo privado),
    y si falla, la copia del repositorio de GitHub (solo mientras sea público)."""
    try:
        return pedir("https://img.pillaojuegos.com/compartido/" + nombre, tiempo=tiempo)
    except Exception as e:
        print(f"{nombre}: falla img.pillaojuegos.com ({e}); pruebo GitHub")
        return pedir(f"https://raw.githubusercontent.com/PolAzabal721/GameCheaper/main/{carpeta}/{nombre}", tiempo=tiempo)

def descomprimir(b):
    if b[:2] == b"PK":
        z = zipfile.ZipFile(io.BytesIO(b)); return z.read(z.namelist()[0])
    if b[:2] == b"\x1f\x8b":
        return gzip.decompress(b)
    return b


def es_lego(nombre, cat=""):
    t = f"{nombre} {cat}"
    return bool(re.search(r"\blego\b", nombre, re.I)) and not JUEGO.search(t) and not re.search(r"juegos? (>|&gt;)|^\s*juegos\b|videojueg", cat, re.I)


def descargar():
    filas = []
    f = (os.environ.get("AWIN_TODOCONSOLAS_FEED") or "").strip()
    if f:
        txt = descomprimir(pedir(f)).decode("utf-8", "replace")
        for r in csv.DictReader(io.StringIO(txt)):
            n, cat = r.get("product_name", ""), (r.get("merchant_category") or "") + " " + (r.get("category_name") or "")
            if es_lego(n, cat):
                filas.append({"tienda": "todoconsolas", "nombre": n, "precio": r.get("search_price"), "url": (r.get("aw_deep_link") or "") + ("&clickref=bloques" if r.get("aw_deep_link") else ""),
                              "img": r.get("merchant_image_url") or r.get("aw_image_url"), "ean": r.get("ean"), "stock": r.get("in_stock"), "cat": cat})
    # MediaMarkt (Tradedoubler): lo baja Pillao Juegos y deja los LEGO y las cartas en data/mediamarkt-otros.json
    # (Tradedoubler solo deja bajar el feed unas pocas veces al día; así no se pisan las tres webs)
    try:
        d = json.loads(pedir_compartido("mediamarkt-otros.json", "data", tiempo=120))
    except Exception as e:
        print("MediaMarkt (copia de Pillao Juegos) falla, sigo sin ella:", e); d = {}
    for p in d.get("productos", []):
        n = p.get("nombre", "")
        if not es_lego(n, p.get("cat", "")): continue
        filas.append({"tienda": "mediamarkt", "nombre": n, "precio": p.get("precio"), "url": (p.get("url") or "") + "&epi=bloques", "envio": 0, "img": p.get("img"), "ean": p.get("ean"),
                      "stock": "InStock" if p.get("stock") else "0", "cat": p.get("cat", "")})
    print("MediaMarkt:", sum(1 for x in filas if x["tienda"] == "mediamarkt"), "productos")
    m = (os.environ.get("ADMITAD_MIRAVIA_FEED") or "").strip()
    if m:
        # Feed enorme (casi 900.000 productos de todo tipo): se baja a disco y se lee línea a línea; solo sets de LEGO de la categoría de construcción
        try:
            import tempfile, shutil
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
            with urllib.request.urlopen(urllib.request.Request(m, headers={"User-Agent": "PillaoBloques/1.0"}), timeout=1200) as r: shutil.copyfileobj(r, tmp)
            tmp.close()
            with open(tmp.name, encoding="utf-8", errors="replace", newline="") as fh:
                d = csv.Sniffer().sniff(fh.read(5000)).delimiter; fh.seek(0)
                n0 = len(filas)
                for x in csv.DictReader(fh, delimiter=d):
                    n, cat = x.get("name") or "", x.get("category_name") or x.get("categoryId") or ""
                    if not re.search(r"building|construcci", cat, re.I) or not es_lego(n, cat): continue
                    filas.append({"tienda": "miravia", "nombre": n, "precio": x.get("price"), "url": x.get("url"), "img": x.get("picture"), "ean": None,
                                  "stock": "InStock" if (x.get("available") or "").lower() in ("available", "true", "1") else "0", "cat": cat})
            os.unlink(tmp.name)
            print(f"Miravia: {len(filas) - n0} sets de LEGO")
        except Exception as e:
            print("Miravia (Admitad) falla, sigo sin ella:", e)
    t = (os.environ.get("TD_TOYSRUS_FEED") or "").strip()
    if t:
        # Toys"R"Us España (Tradedoubler): CSV en zip; solo sets de LEGO. Envío según su feed («3.99 EUR»)
        try:
            txt = descomprimir(pedir(t)).decode("utf-8", "replace")
            n0 = len(filas)
            for x in csv.DictReader(io.StringIO(txt), delimiter=csv.Sniffer().sniff(txt[:5000]).delimiter):
                n, cat = x.get("name") or "", x.get("MerchantCategoryName") or x.get("categories") or ""
                if (x.get("brand") or "").upper() != "LEGO" or not es_lego(n, cat): continue
                try: env = float(re.sub(r"[^\d.]", "", (x.get("shippingCost") or "").replace(",", ".")) or 0)
                except ValueError: env = 0
                filas.append({"tienda": "toysrus", "nombre": n, "precio": x.get("price"), "url": x.get("productUrl"), "img": x.get("productImage"), "ean": x.get("ean") or None,
                              "envio": env, "stock": "InStock" if "in stock" in (x.get("availability") or "").lower() else "0", "cat": cat})
            print(f"Toys\"R\"Us: {len(filas) - n0} sets de LEGO")
        except Exception as e:
            print("Toys\"R\"Us (Tradedoubler) falla, sigo sin ella:", e)
    # GAME: sin feed, se leen sus fichas públicas de LEGO (su robots.txt lo permite)
    try:
        from tiendas_web import leer_todas
        web = leer_todas([("game", ["https://www.game.es/sitemap/sitemap_productos.xml"], lambda u: "/lego-" in u.lower()),
                          ("juguetilandia", ["https://www.juguetilandia.com/sitemap.xmls", "https://www.juguetilandia.com/sitemapES.xml"],
                           lambda u: "juguetilandia.com/producto/lego-" in u.lower())])
        n0 = len(filas)
        for x in web:
            # Si el nombre no lleva el número del set, se coge de la referencia de la ficha
            if not NUM.search(x["nombre"]) and re.fullmatch(r"\d{4,6}", x.get("mpn") or ""): x["nombre"] += " " + x["mpn"]
            if es_lego(x["nombre"]): filas.append(x)
        print("GAME y Juguetilandia:", len(filas) - n0, "LEGO (de", len(web), "fichas leídas)")
    except Exception as e:
        print("GAME falla, sigo sin ella:", e)
    cid, sec = (os.environ.get("EBAY_CLIENT_ID") or "").strip(), (os.environ.get("EBAY_CLIENT_SECRET") or "").strip()
    if cid and sec:
        tok = json.loads(pedir("https://api.ebay.com/identity/v1/oauth2/token",
                               ("grant_type=client_credentials&scope=" + urllib.parse.quote("https://api.ebay.com/oauth/api_scope")).encode(),
                               {"Authorization": "Basic " + base64.b64encode(f"{cid}:{sec}".encode()).decode(), "Content-Type": "application/x-www-form-urlencoded"}))["access_token"]
        EBAY_TOK.append(tok)
        # Los sets que ya tenemos en tiendas, más los más buscados
        nums = sorted({m.group(1) for x in filas if x["tienda"] not in ("game", "juguetilandia") for m in [NUM.search(x["nombre"] or "")] if m}) + ["10316", "42143", "75313", "10311", "21348", "10318"]
        for q in dict.fromkeys(nums):
            u = "https://api.ebay.com/buy/browse/v1/item_summary/search?" + urllib.parse.urlencode(
                {"q": f"lego {q}", "limit": "30", "filter": "conditions:{NEW},deliveryCountry:ES,buyingOptions:{FIXED_PRICE}"})
            try:
                r = json.loads(pedir(u, cab={"Authorization": "Bearer " + tok, "X-EBAY-C-MARKETPLACE-ID": "EBAY_ES", **({"X-EBAY-C-ENDUSERCTX": "affiliateCampaignId=" + EPN_CAMPID + ",affiliateReferenceId=bloques"} if EPN_CAMPID else {})}))
            except urllib.error.HTTPError as e:
                if e.code != 429: raise
                print("eBay nos frena (429): dejo sus ofertas de la última vez"); EBAY_FRENADO.append(1); filas[:] = [x for x in filas if x["tienda"] != "ebay"]; break
            for it in r.get("itemSummaries", []):
                filas.append({"tienda": "ebay", "nombre": it.get("title"), "precio": (it.get("price") or {}).get("value"), "url": it.get("itemAffiliateWebUrl") or it.get("itemWebUrl"),
                              "img": (it.get("image") or {}).get("imageUrl"), "ean": None, "stock": "InStock", "cat": "ebay: lego " + q,
                              "envio": ((it.get("shippingOptions") or [{}])[0].get("shippingCost") or {}).get("value")})
    return filas


def limpio(n):
    n = re.sub(r"^(Juego de construcci[oó]n|Juguete|Juego)\s*-?\s*", "", n or "", flags=re.I)
    n = re.sub(r",\s*Edad recomendada.*$", "", n, flags=re.I)
    return re.sub(r"\s+", " ", n).strip()


def procesar(filas):
    fichas = {}
    for x in filas:
        try: precio = round(float(str(x.get("precio")).replace(",", ".")), 2)
        except (TypeError, ValueError): continue
        nombre = limpio(x.get("nombre"))
        if not precio or NO_SET.search(nombre): continue
        if x["tienda"] != "ebay" and not es_lego(nombre, x.get("cat", "")): continue
        m = NUM.search(nombre)
        if x["tienda"] == "ebay":
            q = (x.get("cat") or "").split()[-1]
            if not m or m.group(1) != q: continue  # en eBay solo anuncios que dicen el número del set buscado
        clave = m.group(1) if m else "n:" + re.sub(r"[^a-z0-9]+", " ", nombre.lower()).strip()
        # Agotado: no sale (vuelve solo cuando la tienda tenga stock otra vez)
        if str(x.get("stock")).lower() in ("0", "false", "out of stock", "outofstock"): continue
        envio = float(x.get("envio") or 0)
        f = fichas.setdefault(clave, {"set": m.group(1) if m else None, "nombre": None, "img": None, "ofertas": []})
        if x["tienda"] != "ebay" and not f["nombre"]: f["nombre"] = re.sub(r"\s*\b\d{4,6}\b\s*$", "", re.sub(r"^LEGO\s*", "", nombre, flags=re.I)).strip()
        if x.get("img") and (not f["img"] or x["tienda"] != "ebay"): f["img"] = x["img"]
        f["ofertas"].append({"tienda": x["tienda"], "precio": precio, "envio": envio, "total": round(precio + envio, 2), "url": x.get("url"),
                             "stock": str(x.get("stock")).lower() not in ("0", "false", "out of stock", "outofstock"), "titulo": nombre if x["tienda"] == "ebay" else None})
    salida = []
    for clave, f in fichas.items():
        tiendas = [o for o in f["ofertas"] if o["tienda"] != "ebay"]
        if not tiendas and not f["nombre"]: continue  # solo eBay y sin tienda: no sabemos el nombre bueno
        eb = sorted([o for o in f["ofertas"] if o["tienda"] == "ebay"], key=lambda o: o["total"])
        if eb and tiendas:
            ref = statistics.median([o["total"] for o in tiendas])
            eb = [o for o in eb if o["total"] >= 0.45 * ref][:3]  # fuera piezas sueltas y anuncios raros
        # Una sola oferta por tienda (menos eBay, donde cada anuncio es de un vendedor distinto): la más barata con stock; si ninguna tiene, la más barata
        una = {}
        for o in sorted(tiendas, key=lambda o: (not o["stock"], o["total"])): una.setdefault(o["tienda"], o)
        tiendas = list(una.values())
        ofertas = sorted(tiendas + eb, key=lambda o: (not o["stock"], o["total"]))
        if not ofertas: continue
        salida.append({"id": clave, "set": f["set"], "nombre": f["nombre"] or clave, "img": f["img"], "ofertas": ofertas})
    salida.sort(key=lambda p: (-len({o["tienda"] for o in p["ofertas"]}), p["nombre"]))
    return {"actualizado": datetime.now(timezone.utc).isoformat(timespec="seconds"), "tiendas": TIENDAS, "productos": salida, "cupones": cupones()}


def cupones():
    """Cupones de Admitad de las tiendas de Bloques (Miravia): los baja cada día el workflow «Cupones de las tiendas» de Pillao Juegos."""
    try:
        todos = json.loads(pedir_compartido("cupones-auto.json", "config", tiempo=60))
    except Exception as e:
        print("Cupones: no se pudieron leer:", e); return []
    hoy, out = datetime.now(timezone.utc).date().isoformat(), []
    for c in todos:
        if c.get("t") not in TIENDAS or (c.get("hasta") and c["hasta"] < hoy): continue
        n = c.get("nombre") or ""
        m = re.search(r"€\s?(\d+(?:[.,]\d+)?)\s*discount[^€]*€\s?(\d+(?:[.,]\d+)?)", n, re.I)
        dto, minimo = (float(m.group(1).replace(",", ".")), float(m.group(2).replace(",", "."))) if m else (None, 0)
        out.append({"tienda": c["t"], "codigo": c["c"], "euros": dto, "minimo": minimo, "hasta": c.get("hasta"),
                    "txt": (f"{dto:g} € de descuento a partir de {minimo:g} €" if dto else "Descuento con código")})
    print(f"Cupones: {len(out)}")
    return out


def guardar_historial(datos, nombre="historial.json"):
    """Un punto al día por producto: [fecha, más barato, medio, más caro] entre las ofertas con stock. Alimenta el gráfico de la web."""
    ruta = os.path.join(RAIZ, "datos", nombre)
    try:
        h = json.load(open(ruta))
        if h.get("ejemplo"): h = {}
    except (OSError, ValueError): h = {}
    p = h.get("p", {})
    hoy = datetime.now(timezone.utc).date().isoformat()
    for prod in datos["productos"]:
        ofs = [o["total"] for o in prod["ofertas"] if o["stock"] and o["total"] > 0]
        if not ofs: continue
        clave = re.sub(r"[^a-z0-9]+", "-", re.sub(r"[\u0300-\u036f]", "", __import__("unicodedata").normalize("NFD", str(prod["id"])).lower())).strip("-")[:80].strip("-")
        pts = [q for q in p.get(clave, []) if q[0] != hoy]
        pts.append([hoy, min(ofs), round(sum(ofs) / len(ofs), 2), max(ofs)])
        p[clave] = pts[-400:]
    json.dump({"p": p}, open(ruta, "w"), separators=(",", ":"))


if __name__ == "__main__":
    if "--desde" in sys.argv:
        filas = [json.loads(l) for l in open(sys.argv[sys.argv.index("--desde") + 1]) if l.strip()]
    else:
        filas = descargar()
    datos = procesar(filas)
    # Si eBay nos ha frenado, se quedan sus ofertas de la última vez (no desaparecen de la web)
    if EBAY_FRENADO:
        try:
            ant = json.load(open(SALIDA, encoding="utf-8"))["productos"]
            viejo = {p["id"]: [o for o in p["ofertas"] if o["tienda"] == "ebay"] for p in ant}
            ids = set()
            for p in datos["productos"]:
                ids.add(p["id"])
                if not any(o["tienda"] == "ebay" for o in p["ofertas"]): p["ofertas"] += viejo.get(p["id"], [])
            for p in ant:   # los que solo tenían eBay
                if p["id"] not in ids and viejo.get(p["id"]) and not p.get("catalogo"):
                    p["ofertas"] = viejo[p["id"]]; datos["productos"].append(p)
        except Exception as e: print("No pude recuperar las ofertas de eBay:", e)
    # Seguro: si esta vez salen muchos menos productos que antes (una tienda o un secreto que falla), no se pisa la web
    try: antes = len([p for p in json.load(open(SALIDA, encoding="utf-8"))["productos"] if not p.get("catalogo")])
    except Exception: antes = 0
    if len(datos["productos"]) < max(1, antes // 2):
        sys.exit(f"Solo salen {len(datos['productos'])} productos (antes {antes}): no guardo nada para no vaciar la web.")
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    json.dump(datos, open(SALIDA, "w"), ensure_ascii=False, indent=1)
    guardar_historial(datos)
    # Alemania y Francia: solo tiendas que envían allí (con su envío) y eBay de cada país
    try:
        import paises
        # eBay del país: los sets que más tiendas tienen (no se pueden buscar todos: eBay limita las consultas diarias)
        top = [p["set"] for p in sorted(datos["productos"], key=lambda p: -len({o["tienda"] for o in p["ofertas"]})) if p.get("set")][:250]
        for pais in paises.PAISES:
            def _buscar(pais=pais):
                eb = {}
                if EBAY_TOK:
                    for a in paises.ebay_buscar(pedir, EBAY_TOK[0], EPN_CAMPID, "bloques", pais, top, lambda q: f"lego {q}"):
                        m = NUM.search(a["titulo"])
                        if not m or m.group(1) != a["q"] or NO_SET.search(a["titulo"]) or NO_SET_EU.search(a["titulo"]): continue
                        try: pr, en = round(float(a["precio"]), 2), round(float(a["envio"] or 0), 2)
                        except (TypeError, ValueError): continue
                        eb.setdefault(a["q"], []).append({"tienda": "ebay", "precio": pr, "envio": en, "total": round(pr + en, 2), "url": a["url"], "stock": True, "titulo": a["titulo"]})
                return eb
            eb = paises.ebay_guardado(RAIZ, pais, _buscar)
            dp = paises.datos_pais(datos, pais, eb, paises.nombres_jl(RAIZ, pais, datos))
            if paises.guardar(RAIZ, pais, dp): guardar_historial(dp, f"historial-{pais}.json")   # gráfico de precios de ese país
    except Exception as e:
        print("Alemania/Francia fallan, sigo sin ellos:", e)
    print(f"{len(datos['productos'])} productos ·", {t: sum(1 for p in datos['productos'] for o in p['ofertas'] if o['tienda'] == t) for t in TIENDAS})
