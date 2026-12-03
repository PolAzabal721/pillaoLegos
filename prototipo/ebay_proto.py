# Prototipo: datos de cada país con eBay (como en «Actualizar precios»), sin tocar la web de verdad
import json, os, sys, re, base64, urllib.parse
sys.path.insert(0, "scripts")
import actualizar as A, paises
cid, sec = os.environ.get("EBAY_CLIENT_ID", "").strip(), os.environ.get("EBAY_CLIENT_SECRET", "").strip()
if cid and sec:
    tok = json.loads(A.pedir("https://api.ebay.com/identity/v1/oauth2/token", ("grant_type=client_credentials&scope=" + urllib.parse.quote("https://api.ebay.com/oauth/api_scope")).encode(),
                             {"Authorization": "Basic " + base64.b64encode(f"{cid}:{sec}".encode()).decode(), "Content-Type": "application/x-www-form-urlencoded"}))["access_token"]
    A.EBAY_TOK.append(tok)
datos = json.load(open("datos/productos.json", encoding="utf-8"))
if hasattr(A, "paises_eu"):
    A.paises_eu(datos)
else:
    top = [p["set"] for p in sorted(datos["productos"], key=lambda p: -len({o["tienda"] for o in p["ofertas"]})) if p.get("set")][:250]
    for pais in paises.PAISES:
        eb = {}
        if A.EBAY_TOK:
            for a in paises.ebay_buscar(A.pedir, A.EBAY_TOK[0], A.EPN_CAMPID, "bloques", pais, top, lambda q: f"lego {q}"):
                m = A.NUM.search(a["titulo"])
                if not m or m.group(1) != a["q"] or A.NO_SET.search(a["titulo"]) or A.NO_SET_EU.search(a["titulo"]): continue
                try: pr, en = round(float(a["precio"]), 2), round(float(a["envio"] or 0), 2)
                except (TypeError, ValueError): continue
                eb.setdefault(a["q"], []).append({"tienda": "ebay", "precio": pr, "envio": en, "total": round(pr + en, 2), "url": a["url"], "stock": True, "titulo": a["titulo"]})
        paises.guardar(".", pais, paises.datos_pais(datos, pais, eb, paises.nombres_jl(".", pais, datos)))
