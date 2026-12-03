"""Precios para otros países de Europa (Alemania y Francia): solo las tiendas que envían allí, con el envío a ese país.

Se parte de los productos de España (datos/productos.json) y por cada país se guarda datos/productos-<país>.json con el mismo formato.
  - Juguetilandia: misma tienda y mismo precio en juguetilandia.de / .fr; envío 9,99 € (gratis desde 90 €), comprobado en su web.
  - TCG Academy (cartas): resto de la UE 16,95 € por pedido; solo sobres (hasta 20 €) van por carta a 5,99 €.
  - Pokemillon (cartas): Europa 11,95 €.
  - eBay: se busca en eBay.de / eBay.fr (envío a ese país) con nuestro código de eBay Partner Network.
"""
import json, os, re, statistics, urllib.parse, urllib.error

PAISES = {
    "de": {"nombre": "Alemania", "ebay": "EBAY_DE", "jl": "https://www.juguetilandia.de/produkt/", "moneda": "EUR"},
    "fr": {"nombre": "Francia", "ebay": "EBAY_FR", "jl": "https://www.juguetilandia.fr/produit/", "moneda": "EUR"},
    # Países Bajos: Juguetilandia no tiene web de allí (solo .de, .fr, .be, .it…), así que no sale
    "nl": {"nombre": "Países Bajos", "ebay": "EBAY_NL", "jl": None, "moneda": "EUR"},
}


def envio(tienda, precio, tipo=None):
    """Envío a Alemania/Francia de cada tienda que envía allí (None = no envía)."""
    if tienda == "juguetilandia": return 0.0 if precio >= 90 else 9.99
    if tienda == "tcgacademy": return 5.99 if tipo in ("Sobre", "Sobre en cartón") and precio <= 20 else 16.95
    if tienda == "pokemillon": return 11.95
    return None


def url_pais(tienda, url, pais):
    if tienda == "juguetilandia":
        if not PAISES[pais]["jl"]: return None
        m = re.search(r"-(\d+)\.htm", url or "")
        return PAISES[pais]["jl"] + "x-" + m.group(1) + ".htm" if m else None
    return url


def ebay_buscar(pedir, tok, campid, ref, pais, consultas, filtro_q, limite=30):
    """Anuncios nuevos a precio fijo de eBay.de / eBay.fr que se envían a ese país."""
    out = []
    for q in consultas:
        u = "https://api.ebay.com/buy/browse/v1/item_summary/search?" + urllib.parse.urlencode(
            {"q": filtro_q(q), "limit": str(limite), "filter": f"conditions:{{NEW}},deliveryCountry:{pais.upper()},buyingOptions:{{FIXED_PRICE}},priceCurrency:EUR"})
        try:
            r = json.loads(pedir(u, cab={"Authorization": "Bearer " + tok, "X-EBAY-C-MARKETPLACE-ID": PAISES[pais]["ebay"],
                                        **({"X-EBAY-C-ENDUSERCTX": f"affiliateCampaignId={campid},affiliateReferenceId={ref}{pais}"} if campid else {})}))
        except urllib.error.HTTPError as e:
            if e.code == 429: print(f"eBay {pais}: nos frena (429), sigo con lo que hay"); break
            print(f"eBay {pais}: error {e.code} con «{q}»"); continue
        except Exception as e:
            print(f"eBay {pais}: falla «{q}»:", e); continue
        for it in r.get("itemSummaries", []):
            pr = (it.get("price") or {})
            if pr.get("currency") not in (None, "EUR"): continue
            out.append({"q": q, "titulo": it.get("title") or "", "precio": pr.get("value"), "url": it.get("itemAffiliateWebUrl") or it.get("itemWebUrl"),
                        "img": (it.get("image") or {}).get("imageUrl"), "envio": ((it.get("shippingOptions") or [{}])[0].get("shippingCost") or {}).get("value")})
    print(f"eBay {pais}: {len(out)} anuncios de {len(consultas)} búsquedas")
    return out


def nombres_jl(raiz, pais, datos, max_n=300):
    """Nombre de cada producto de Juguetilandia en el idioma del país (título de su página en juguetilandia.de / .fr).
    Se guarda en datos/nombres-<país>.json y solo se piden los nuevos (como mucho max_n por pasada)."""
    import urllib.request, html as H
    if not PAISES[pais]["jl"]: return {}
    ruta = os.path.join(raiz, "datos", f"nombres-{pais}.json")
    try: cache = json.load(open(ruta, encoding="utf-8"))
    except Exception: cache = {}
    faltan = []
    for p in datos["productos"]:
        for o in p["ofertas"]:
            m = re.search(r"-(\d+)\.htm", o.get("url") or "") if o["tienda"] == "juguetilandia" else None
            if m and m.group(1) not in cache: faltan.append(m.group(1))
    def uno(jid):
        try:
            req = urllib.request.Request(PAISES[pais]["jl"] + "x-" + jid + ".htm", headers={"User-Agent": "Mozilla/5.0 (compatible; PillaoBot/1.0)"})
            with urllib.request.urlopen(req, timeout=8) as rr: h = rr.read(200000).decode("utf-8", "replace")
            t = re.search(r"<title>([^<]+)</title>", h)
            if t:
                n = re.sub(r"\s*\|\s*Juguetilandia\s*$", "", H.unescape(t.group(1))).strip()
                return jid, re.sub(r"^lego\s+", "", n, flags=re.I).strip() or None
        except urllib.error.HTTPError as e:
            if e.code == 404: return jid, ""   # su página da error en ese país: no se enseña allí
        except Exception: pass
        return jid, None
    from concurrent.futures import ThreadPoolExecutor
    nuevos = 0
    with ThreadPoolExecutor(8) as ex:
        for jid, n in ex.map(uno, list(dict.fromkeys(faltan))[:max_n]):
            if n is not None: cache[jid] = n; nuevos += 1
    if nuevos: json.dump(cache, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"Nombres de Juguetilandia ({pais}): {nuevos} nuevos, {len(cache)} en total")
    return cache


def ebay_guardado(raiz, pais, buscar, horas=12):
    """Los anuncios de eBay de cada país se guardan 12 horas (datos/ebay-<país>.json) para no pasar del límite diario
    de búsquedas de eBay; si eBay frena (429) o falla, se usan los últimos guardados (hasta 3 días)."""
    from datetime import datetime, timezone
    ruta = os.path.join(raiz, "datos", f"ebay-{pais}.json")
    try: g = json.load(open(ruta, encoding="utf-8"))
    except Exception: g = {}
    edad = (datetime.now(timezone.utc) - datetime.fromisoformat(g["t"])).total_seconds() / 3600 if g.get("t") else 1e9
    if edad < horas:
        print(f"eBay {pais}: uso los anuncios guardados hace {edad:.1f} h"); return g.get("eb", {})
    eb = buscar()
    if eb:
        json.dump({"t": datetime.now(timezone.utc).isoformat(timespec="seconds"), "eb": eb}, open(ruta, "w", encoding="utf-8"), ensure_ascii=False)
        return eb
    if edad < 72:
        print(f"eBay {pais}: sin anuncios nuevos, uso los guardados hace {edad:.1f} h"); return g.get("eb", {})
    return {}


def datos_pais(datos, pais, ebay_por_producto, nombres=None):
    """Copia de datos de España con solo las tiendas que envían a ese país y su envío; eBay del país en vez del de España.
    ebay_por_producto: {id de producto: [ofertas de eBay del país]}."""
    prods = []
    for p in datos["productos"]:
        ofs = []
        for o in p["ofertas"]:
            if o["tienda"] == "ebay": continue
            e = envio(o["tienda"], o["precio"], p.get("tipo"))
            u = url_pais(o["tienda"], o.get("url"), pais)
            if e is None or not u: continue
            mj = re.search(r"-(\d+)\.htm", u) if o["tienda"] == "juguetilandia" else None
            if mj and (nombres or {}).get(mj.group(1)) == "": continue   # en la web de ese país su página no existe
            ofs.append({**o, "envio": e, "total": round(o["precio"] + e, 2), "url": u})
        tiendas = ofs[:]
        eb = sorted(ebay_por_producto.get(p["id"], []), key=lambda o: o["total"])
        # referencia de precio: las tiendas que envían allí; si no hay, las de España (sin esto se colaban anuncios falsos de eBay a 9 €)
        base = tiendas or [o for o in p["ofertas"] if o["tienda"] != "ebay"] or p["ofertas"]
        if eb and base:
            ref = statistics.median([o.get("total") or o["precio"] for o in base])
            eb = [o for o in eb if 0.45 * ref <= o["total"] <= 2.5 * ref]
        ofs = sorted(tiendas + eb[:3], key=lambda o: (not o["stock"], o["total"]))
        if not ofs: continue
        q = {k: v for k, v in p.items() if k not in ("ofertas", "u")}
        q["ofertas"] = ofs
        if q.get("idioma") == "?": q["idioma"] = ""
        for o in ofs:   # nombre en el idioma del país (de la página de Juguetilandia de ese país)
            m = re.search(r"-(\d+)\.htm", o.get("url") or "") if o["tienda"] == "juguetilandia" else None
            if m and (nombres or {}).get(m.group(1)): q["nombre_pais"] = nombres[m.group(1)]; break   # idioma de las cartas desconocido: mejor no enseñar «?»
        prods.append(q)
    usadas = {o["tienda"] for p in prods for o in p["ofertas"]}
    return {"actualizado": datos["actualizado"], "pais": pais, "tiendas": {k: v for k, v in datos["tiendas"].items() if k in usadas},
            "productos": prods, "cupones": []}   # los cupones son de las tiendas españolas: fuera no valen


def guardar(raiz, pais, d):
    ruta = os.path.join(raiz, "datos", f"productos-{pais}.json")
    try: antes = len(json.load(open(ruta, encoding="utf-8"))["productos"])
    except Exception: antes = 0
    if len(d["productos"]) < 20:
        print(f"{pais}: solo {len(d['productos'])} productos; no se publica"); return
    if len(d["productos"]) < antes // 2:
        print(f"{pais}: solo {len(d['productos'])} productos (antes {antes}); no lo piso"); return
    json.dump(d, open(ruta, "w"), ensure_ascii=False, indent=1)
    print(f"{PAISES[pais]['nombre']}: {len(d['productos'])} productos ·", {t: sum(1 for p in d['productos'] for o in p['ofertas'] if o['tienda'] == t) for t in d["tiendas"]})
    return True
