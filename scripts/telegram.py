"""Chollos en el canal de Telegram (Pillao Bloques y Pillao Cartas; el mismo script en los dos repos).

Uso:  TELEGRAM_BOT_TOKEN=… TELEGRAM_CANAL=@canal python3 scripts/telegram.py [--comprobar] [--tanda N]
  --comprobar   solo mira que el bot puede publicar en el canal (no publica nada)
  --tanda N     publica hasta N chollos (los mejores que no se hayan publicado en 15 días)
Qué es un chollo:
  · Bloques: un set al menos un 20 % por debajo del precio oficial de LEGO, o en su precio más bajo desde que lo seguimos
    con al menos un 10 % menos que su precio normal.
  · Cartas: un producto en su precio más bajo desde que lo seguimos con al menos un 10 % menos que su precio normal.
  Solo ofertas de tiendas (no eBay), en stock. Un producto ya publicado no vuelve a salir en 15 días.
"""
import datetime, json, os, re, sys, unicodedata, urllib.parse, urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN = (os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip()
CANAL = (os.environ.get("TELEGRAM_CANAL") or "").strip()
DOMINIO = open(os.path.join(RAIZ, "CNAME")).read().strip()
CARTAS = "cartas" in DOMINIO
DIAS = 15
HOY = datetime.date.today()


def api(metodo, datos):
    req = urllib.request.Request(f"https://api.telegram.org/bot{TOKEN}/{metodo}", data=json.dumps(datos).encode(), headers={"Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=30))
    except urllib.error.HTTPError as e:
        return json.loads(e.read() or b"{}")


def comprobar():
    yo = api("getMe", {})
    if not yo.get("ok"): sys.exit(f"El token del bot no vale: {yo.get('description')}")
    canal = api("getChat", {"chat_id": CANAL})
    if not canal.get("ok"): sys.exit(f"El bot @{yo['result']['username']} no ve el canal {CANAL}: {canal.get('description')}")
    m = api("getChatMember", {"chat_id": CANAL, "user_id": yo["result"]["id"]}).get("result", {})
    ok = m.get("status") in ("administrator", "creator") and m.get("can_post_messages", m.get("status") == "creator")
    print(f"Bot @{yo['result']['username']} · canal «{canal['result'].get('title')}» ({CANAL}) · {m.get('status')} · " + ("puede publicar ✔" if ok else "NO puede publicar: hazlo administrador con permiso para publicar"))
    sys.exit(0 if ok else 1)


def slug(t, n=80):
    t = unicodedata.normalize("NFD", str(t)); t = re.sub(r"[\u0300-\u036f]", "", t).lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:n].strip("-")


def eur(x): return f"{x:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")


def candidatos():
    d = json.load(open(os.path.join(RAIZ, "datos", "productos.json"), encoding="utf-8"))
    hist = json.load(open(os.path.join(RAIZ, "datos", "historial.json"), encoding="utf-8")).get("p", {})
    sets = {} if CARTAS else json.load(open(os.path.join(RAIZ, "datos", "sets.json"), encoding="utf-8"))
    tiendas = d.get("tiendas", {})
    mapa = open(os.path.join(RAIZ, "sitemap.xml"), encoding="utf-8").read()
    rutas = re.findall(r"<loc>https?://[^/]+(/[^<]*)</loc>", mapa)
    out = []
    for p in d["productos"]:
        ofs = [o for o in p["ofertas"] if o.get("stock") and o["tienda"] != "ebay"]
        if not ofs or not p.get("img"): continue
        b = min(ofs, key=lambda o: o["total"])
        h = [x for x in hist.get(str(p["id"]), []) if x[0] < HOY.isoformat()]
        normal = max([x[2] for x in h[-30:] if len(x) > 2] or [0])         # precio medio de las tiendas los últimos días
        minimo = min([x[1] for x in h] or [9e9])
        pvp = None
        if not CARTAS:
            fs = sets.get(str(p.get("set") or p["id"])) or {}
            pvp = (fs.get("pvp") or {}).get("DE") or (fs.get("pvp") or {}).get("ES")
        dto = 1 - b["total"] / pvp if pvp else 0
        es_minimo = b["total"] < minimo - .01 and normal and b["total"] <= normal * .9
        # Cartas: además, lo que mejor sale por sobre (cajas, ETB, blísters…) aunque no sea mínimo
        por_sobre = b["total"] / p["sobres"] if CARTAS and (p.get("sobres") or 0) > 1 else None
        if not (dto >= .2 or es_minimo or por_sobre): continue
        if b["tienda"] == "lego" and not es_minimo: continue                 # el precio oficial de LEGO no es un chollo
        ruta = f"/producto/{slug(p['id'])}/" if CARTAS else next((r for r in rutas if r.startswith(f"/set/{p['id']}-")), "/")
        out.append({"id": str(p["id"]), "p": p, "b": b, "pvp": pvp, "dto": dto, "min": es_minimo, "ruta": ruta,
                    "tienda": tiendas.get(b["tienda"], {}).get("nombre", b["tienda"]), "sobre": por_sobre,
                    "nota": max(dto, .15 if es_minimo else 0, (1 - por_sobre / 6) if por_sobre else 0)})
    return sorted(out, key=lambda x: -x["nota"])


def mensaje(c):
    p, b = c["p"], c["b"]
    nombre = (f'LEGO {p["set"]} · ' if not CARTAS and p.get("set") else "") + (f'{p["tipo"]} {p["coleccion"]} · {p["juego"]} ({p["idioma"]})' if CARTAS and p.get("coleccion") else p["nombre"])
    lineas = [f"{'🧱' if not CARTAS else '🃏'} <b>{html(nombre)}</b>", "",
              f"💶 <b>{eur(b['total'])}</b>" + (" con envío" if b.get("envio") else "") + f" en {html(c['tienda'])}"]
    if c["pvp"] and c["dto"] >= .05: lineas.append(f"🔻 −{round(c['dto'] * 100)} % sobre el precio oficial ({eur(c['pvp'])})")
    if c["min"]: lineas.append("📉 Precio más bajo desde que lo seguimos")
    if c.get("sobre"): lineas.append(f"🎴 Sale a {eur(c['sobre'])} cada sobre ({c['p']['sobres']} sobres)")
    lineas += ["", f"Compara todas las tiendas 👉 https://{DOMINIO}{c['ruta']}"]
    return "\n".join(lineas)


def html(s): return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def tanda(n):
    ruta = os.path.join(RAIZ, "datos", "telegram.json")
    try: estado = json.load(open(ruta))
    except (OSError, ValueError): estado = {"publicados": {}}
    hace = (HOY - datetime.timedelta(days=DIAS)).isoformat()
    hechos = 0
    for c in candidatos():
        if hechos >= n: break
        if estado["publicados"].get(c["id"], "") >= hace: continue
        r = api("sendPhoto", {"chat_id": CANAL, "photo": c["p"]["img"], "caption": mensaje(c), "parse_mode": "HTML",
                              "reply_markup": {"inline_keyboard": [[{"text": f"Ver oferta en {c['tienda']}", "url": c["b"]["url"]}]]}})
        if not r.get("ok"):
            print("No se ha podido publicar", c["id"], r.get("description")); continue
        estado["publicados"][c["id"]] = HOY.isoformat(); hechos += 1
        print("Publicado:", c["id"], c["p"]["nombre"], eur(c["b"]["total"]))
    estado["publicados"] = {k: v for k, v in estado["publicados"].items() if v >= hace}
    json.dump(estado, open(ruta, "w"), indent=1)
    print(f"Telegram: {hechos} chollos publicados")


if __name__ == "__main__":
    if not TOKEN or not CANAL: print("Telegram: faltan TELEGRAM_BOT_TOKEN o TELEGRAM_CANAL; no hago nada."); sys.exit(0)
    if "--comprobar" in sys.argv: comprobar()
    tanda(int(sys.argv[sys.argv.index("--tanda") + 1]) if "--tanda" in sys.argv else 2)
