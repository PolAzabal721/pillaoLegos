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
    json.dump(nuevo, open(DESTINO, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"Sets: {len(nuevo)} de {len(nums)} con ficha ({sum(1 for v in nuevo.values() if v.get('fuente') == 'brickset')} de Brickset, {sum(1 for v in nuevo.values() if (v.get('pvp') or {}).get('DE'))} con precio oficial en euros)")

main()
