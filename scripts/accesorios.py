"""Kits de luces y hojas de pegatinas para sets de LEGO (Toypro), en datos/accesorios.json.

Su robots.txt permite leer las fichas y sus condiciones no lo prohíben. Se va despacio, una ficha por segundo.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiendas_web import leer_tienda

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, "datos", "accesorios.json")
LUZ = re.compile(r"light-?kit|iluminaci|lichtset|lighting-kit|kit-de-luces", re.I)
PEG = re.compile(r"pegatina|sticker", re.I)


def tipo(u):
    return "luces" if LUZ.search(u) else "pegatinas" if PEG.search(u) else None


def numero_set(nombre):
    m = re.findall(r"(?:set|lego®?|for)\s*(?:el set\s*)?(\d{4,6})(?:-\d)?\b", nombre, re.I)
    return m[-1] if m else None


filas = leer_tienda("toypro", ["https://www.toypro.com/sitemap-products.xml"], lambda u: "/es/product/" in u and bool(tipo(u)), maximo=4000)
items = []
for f in filas:
    s = numero_set(f["nombre"])
    if not s or f["stock"] != "1": continue
    try: precio = round(float(str(f["precio"]).replace(",", ".")), 2)
    except ValueError: continue
    if not precio or precio <= 0: continue  # Toypro a veces da 0,00 € en fichas sin precio
    items.append({"tipo": tipo(f["url"]), "set": s, "nombre": re.sub(r"\s*LEGO®\s*\d{6,8},\s*", " ", f["nombre"]).strip(), "precio": precio,
                  "url": f["url"], "img": f["img"], "tienda": "toypro"})
print("Toypro:", {t: sum(1 for x in items if x["tipo"] == t) for t in ("luces", "pegatinas")}, "con stock y número de set")
try: antes = len(json.load(open(SALIDA))["items"])
except Exception: antes = 0
if len(items) < antes // 2:
    sys.exit(f"Solo salen {len(items)} accesorios (antes {antes}): dejo los de la última vez.")
json.dump({"items": items}, open(SALIDA, "w"), ensure_ascii=False, indent=1)
