#!/usr/bin/env python3
"""Copias pequeñas de las fotos de producto, servidas desde la propia web.

Las fotos de las tiendas pesan a veces 800 KB; en un móvil con mala cobertura eso se nota.
Aquí cada foto se baja una vez, se pasa a WebP de 420 px como mucho (~20-40 KB) y se guarda en
img/m/<huella>.webp. datos/productos.json (y datos/sets.json en Bloques) pasa a apuntar a la copia (con la dirección completa de
la web, para que valga también en Google y al compartir); la original queda en "img_orig".
Si una foto no se puede bajar, se deja la original. Las copias que ya no usa nadie se borran.

Uso: python3 scripts/miniaturas.py
"""
import concurrent.futures as cf, hashlib, io, json, os, sys, urllib.request
from PIL import Image

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DATOS = os.path.join(RAIZ, "datos", "productos.json")
CARPETA = os.path.join(RAIZ, "img", "m")
LADO, CALIDAD = 420, 72
DOMINIO = open(os.path.join(RAIZ, "CNAME")).read().strip()
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"

def huella(url): return hashlib.sha1(url.encode()).hexdigest()[:16]

def hacer(url):
    nombre = huella(url) + ".webp"; ruta = os.path.join(CARPETA, nombre)
    if os.path.exists(ruta): return url, nombre, "ya"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "image/avif,image/webp,image/*,*/*", "Referer": ""})
        datos = urllib.request.urlopen(req, timeout=20).read()
        im = Image.open(io.BytesIO(datos))
        im = im.convert("RGBA") if im.mode in ("P", "LA", "RGBA") else im.convert("RGB")
        im.thumbnail((LADO, LADO), Image.LANCZOS)
        if im.mode == "RGBA" and im.getextrema()[3][0] == 255: im = im.convert("RGB")   # sin transparencia real: más ligera
        im.save(ruta, "WEBP", quality=CALIDAD, method=6)
        return url, nombre, "nueva"
    except Exception as e:
        return url, None, f"falla: {e}"[:80]

def main():
    os.makedirs(CARPETA, exist_ok=True)
    d = json.load(open(DATOS))
    SETS = os.path.join(RAIZ, "datos", "sets.json")   # Bloques: fotos de cada set (Brickset), las que se ven primero
    ds = json.load(open(SETS, encoding="utf-8")) if os.path.exists(SETS) else None
    prods = d["productos"] + ([v for v in ds.values() if isinstance(v, dict)] if isinstance(ds, dict) else [])
    for p in prods:   # la original de verdad, aunque una ejecución anterior ya la cambiara
        if p.get("img_orig"): p["img"] = p["img_orig"]
    propia = f"https://{DOMINIO}/img/m/"
    urls = sorted({p["img"] for p in prods if (p.get("img") or "").startswith("http") and not p["img"].startswith(propia)})
    with cf.ThreadPoolExecutor(16) as ex: res = list(ex.map(hacer, urls))
    mapa = {u: n for u, n, _ in res if n}
    cuenta = {"ya": 0, "nueva": 0, "falla": 0}
    for _, _, e in res: cuenta["falla" if e.startswith("falla") else e] += 1
    for p in prods:
        if (p.get("img") or "").startswith(propia): continue   # ya era una copia nuestra (de una ejecución anterior)
        n = mapa.get(p.get("img"))
        if n: p["img_orig"] = p["img"]; p["img"] = f"https://{DOMINIO}/img/m/{n}"
        else: p.pop("img_orig", None)
    usadas = set(mapa.values()) | {p["img"].rsplit("/", 1)[1] for p in prods if (p.get("img") or "").startswith(propia)}; borradas = 0
    for f in os.listdir(CARPETA):
        if f.endswith(".webp") and f not in usadas: os.remove(os.path.join(CARPETA, f)); borradas += 1
    json.dump(d, open(DATOS, "w"), ensure_ascii=False, indent=1)
    if ds is not None: json.dump(ds, open(SETS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    peso = sum(os.path.getsize(os.path.join(CARPETA, f)) for f in usadas if os.path.exists(os.path.join(CARPETA, f)))
    print(f"Miniaturas: {len(urls)} fotos · {cuenta['nueva']} nuevas · {cuenta['ya']} ya hechas · {cuenta['falla']} sin bajar (se queda la original) · "
          f"{borradas} borradas · {peso // 1024} KB en total")
    for u, n, e in res:
        if not n: print("  ", e, u[:100])

if __name__ == "__main__":
    main()
