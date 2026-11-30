# Ficha técnica de cada set (Brickset y, si falta, Rebrickable) → datos/sets.json
# Brickset: precio oficial de LEGO (DE en euros, US, UK), EAN, piezas, minifiguras, edad, medidas, tema, fechas de salida y retirada, nota.
# Rebrickable: nombre, año, piezas, tema y foto, para los sets que Brickset no tenga.
# Necesita BRICKSET_API_KEY y REBRICKABLE_API_KEY. Guarda lo ya bajado y solo vuelve a pedir lo que tenga más de 7 días.
import json, os, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BK, RB = os.environ.get("BRICKSET_API_KEY", "").strip(), os.environ.get("REBRICKABLE_API_KEY", "").strip()
DESTINO = os.path.join(RAIZ, "datos", "sets.json")
AHORA = time.time()

def pedir(url, cab=None):
    r = urllib.request.Request(url, headers={"User-Agent": "PillaoBloques/1.0 (+https://pillaobloques.com)", **(cab or {})})
    with urllib.request.urlopen(r, timeout=60) as f:
        return json.load(f)

def fecha(s): return (s or "")[:10] or None

def brickset(nums):
    params = json.dumps({"setNumber": ",".join(nums), "pageSize": 500, "extendedData": 0})
    d = pedir("https://brickset.com/api/v3.asmx/getSets?" + urllib.parse.urlencode({"apiKey": BK, "userHash": "", "params": params}))
    if d.get("status") != "success": raise RuntimeError(str(d)[:200])
    out = {}
    for s in d.get("sets", []):
        lc = s.get("LEGOCom") or {}
        pvp = {k: (lc.get(k) or {}).get("retailPrice") for k in ("DE", "US", "UK") if (lc.get(k) or {}).get("retailPrice")}
        de = lc.get("DE") or {}
        dim = s.get("dimensions") or {}
        out[str(s["number"])] = {
            "nombre": s.get("name"), "anio": s.get("year"), "tema": s.get("theme"), "subtema": s.get("subtheme"),
            "piezas": s.get("pieces"), "minifigs": s.get("minifigs"), "edad": (s.get("ageRange") or {}).get("min"),
            "pvp": pvp, "ean": (s.get("barcode") or {}).get("EAN"),
            "salida": fecha(de.get("dateFirstAvailable") or s.get("launchDate")), "retirada": fecha(s.get("exitDate")),
            "medidas": [dim.get(k) for k in ("height", "width", "depth")] if dim.get("height") else None,
            "nota": s.get("rating") or None, "img": (s.get("image") or {}).get("imageURL"),
            "fuente": "brickset", "_t": AHORA}
    return out

def rebrickable(num):
    s = pedir(f"https://rebrickable.com/api/v3/lego/sets/{num}-1/", {"Authorization": "key " + RB})
    tema = None
    try: tema = pedir(f"https://rebrickable.com/api/v3/lego/themes/{s['theme_id']}/", {"Authorization": "key " + RB}).get("name")
    except Exception: pass
    return {"nombre": s.get("name"), "anio": s.get("year"), "tema": tema, "piezas": s.get("num_parts") or None,
            "img": s.get("set_img_url"), "pvp": {}, "fuente": "rebrickable", "_t": AHORA}


# ---------- Catálogo: todos los sets a la venta en LEGO, aunque ninguna tienda nuestra los tenga ----------
# Se piden a Brickset una vez al día (años en curso y anterior), solo los «Normal» con precio oficial en euros y sin retirar.
# Cada uno entra en productos.json con una sola oferta: «LEGO (tienda oficial)». Cuando otra tienda lo tenga, se suma sola.
CATALOGO = os.path.join(RAIZ, "datos", "catalogo.json")
def catalogo():
    try: c = json.load(open(CATALOGO, encoding="utf-8"))
    except Exception: c = {"_t": 0, "sets": {}}
    if BK and AHORA - c.get("_t", 0) > 86400:
        anio = datetime.now(timezone.utc).year
        nuevos = {}
        try:
            for a in (anio - 1, anio):
                for pag in range(1, 8):
                    params = json.dumps({"year": str(a), "pageSize": 500, "pageNumber": pag, "extendedData": 0})
                    d = pedir("https://brickset.com/api/v3.asmx/getSets?" + urllib.parse.urlencode({"apiKey": BK, "userHash": "", "params": params}))
                    if d.get("status") != "success": raise RuntimeError(str(d)[:200])
                    for st in d.get("sets", []):
                        if st.get("category") != "Normal" or (st.get("numberVariant") or 1) != 1: continue
                        de = ((st.get("LEGOCom") or {}).get("DE") or {})
                        if not de.get("retailPrice"): continue
                        nuevos[str(st["number"])] = {"nombre": st.get("name"), "tema": st.get("theme"), "pvp": de["retailPrice"],
                                                     "img": (st.get("image") or {}).get("imageURL"), "retirada": fecha(st.get("exitDate")),
                                                     "piezas": st.get("pieces"), "edad": (st.get("ageRange") or {}).get("min"), "anio": st.get("year")}
                    if len(d.get("sets", [])) < 500: break
            if nuevos: c = {"_t": AHORA, "sets": nuevos}
        except Exception as e: print("Catálogo Brickset:", e)
        json.dump(c, open(CATALOGO, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    return c["sets"]

def anadir_catalogo(fichas):
    ruta = os.path.join(RAIZ, "datos", "productos.json")
    datos = json.load(open(ruta, encoding="utf-8"))
    hoy = datetime.now(timezone.utc).date().isoformat()
    ya = {str(p.get("set")) for p in datos["productos"]}
    datos["tiendas"].setdefault("lego", {"nombre": "LEGO (tienda oficial)"})
    # Todo set que LEGO aún vende lleva su precio oficial como oferta de «LEGO (tienda oficial)», aunque lo tengan otras tiendas
    m = 0
    for p in datos["productos"]:
        f = fichas.get(str(p.get("set") or "")) or {}
        pvp = (f.get("pvp") or {}).get("DE")
        if not pvp or (f.get("retirada") and f["retirada"] < hoy) or any(o["tienda"] == "lego" for o in p["ofertas"]): continue
        p["ofertas"].append({"tienda": "lego", "precio": pvp, "envio": 0.0, "total": pvp, "stock": True, "titulo": None, "oficial": True,
                             "url": f'https://www.lego.com/es-es/search?q={p["set"]}'})
        m += 1
    print(f"Precio oficial de LEGO añadido a {m} sets que ya tenían otras tiendas")
    n = 0
    for num, s in catalogo().items():
        if num in ya or (s.get("retirada") and s["retirada"] < hoy): continue
        datos["productos"].append({"id": num, "set": num, "nombre": s["nombre"], "img": s.get("img"), "tema": s.get("tema"), "catalogo": True,
            "ofertas": [{"tienda": "lego", "precio": s["pvp"], "envio": 0.0, "total": s["pvp"], "stock": True, "titulo": None, "oficial": True,
                         "url": f"https://www.lego.com/es-es/search?q={num}"}]})
        fichas.setdefault(num, {"nombre": s["nombre"], "anio": s.get("anio"), "tema": s.get("tema"), "piezas": s.get("piezas"), "edad": s.get("edad"),
                                "pvp": {"DE": s["pvp"]}, "retirada": s.get("retirada"), "img": s.get("img"), "fuente": "brickset", "_t": AHORA})
        n += 1
    json.dump(datos, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Catálogo: {n} sets añadidos solo con la tienda oficial de LEGO")

def main():
    try: viejo = json.load(open(DESTINO, encoding="utf-8"))
    except Exception: viejo = {}
    prods = json.load(open(os.path.join(RAIZ, "datos", "productos.json"), encoding="utf-8"))["productos"]
    nums = sorted({str(p["set"]) for p in prods if p.get("set")})
    faltan = [n for n in nums if AHORA - (viejo.get(n) or {}).get("_t", 0) > 7 * 86400]
    nuevo = {n: viejo[n] for n in nums if n in viejo}
    if faltan and BK:
        for i in range(0, len(faltan), 50):
            try: nuevo.update(brickset([n + "-1" for n in faltan[i:i + 50]]))
            except Exception as e: print("Brickset:", e)
    for n in faltan:
        if (nuevo.get(n) or {}).get("_t", 0) < AHORA - 60 and RB:
            try: nuevo[n] = rebrickable(n); time.sleep(1.1)
            except Exception as e: print("Rebrickable", n, e)
    anadir_catalogo(nuevo)
    json.dump(nuevo, open(DESTINO, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"Sets: {len(nuevo)} de {len(nums)} con ficha ({sum(1 for v in nuevo.values() if v.get('fuente') == 'brickset')} de Brickset, {sum(1 for v in nuevo.values() if (v.get('pvp') or {}).get('DE'))} con precio oficial en euros)")

main()
