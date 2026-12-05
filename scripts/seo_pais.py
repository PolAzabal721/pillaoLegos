"""Páginas para Google de Alemania (/de/) y Francia (/fr/), escritas directamente en alemán y francés:
temas o juegos, baratos, ofertas (Bloques), chollos y «Explorar». Mismas direcciones que en España para que hreflang las una."""
import json, os, re

TEMA_BONITO = {"DUPLO": "Duplo", "Marvel Super Heroes": "Marvel", "DC Comics Super Heroes": "DC", "Dreamzzz": "DREAMZzz", "Miscellaneous": None, "Education": None, "Powered Up": None}

T = {
 "de": dict(
  pais="Deutschland", envio="inklusive Versand nach Deutschland", plural={"sets": "Sets", "productos": "Produkte"}, cosa_b="LEGO-Sets", cosa_c="Sammelkarten",
  tema_h1="{n}: Preise und Angebote", tema_tit="{n} günstig: {k} {pl} im Vergleich · {sitio}",
  tema_desc="Vergleiche {k} {pl} von {n} in {t} Shops, die nach Deutschland liefern. Ab {d} inklusive Versand.",
  tema_intro="Wir vergleichen <b>{k} {pl}</b> von {n} in {t} Shops. Das günstigste kostet heute <b>{d}</b>, das teuerste {h}.",
  lista="{k} {pl}, vom günstigsten zum teuersten", fuente="Preise inklusive Versand, geprüft am {f}.",
  bar_h1="{cuerpo} unter {x} €", bar_tit="Günstige {cosa} unter {x} € · {sitio}", bar_desc="{k} {pl} unter {x} € inklusive Versand nach Deutschland.",
  bar_intro="Alles, was heute {x} € oder weniger kostet, Versand inklusive. Ideal zum Verschenken oder für den Einstieg.",
  of_h1="LEGO-Angebote: die am stärksten reduzierten Sets", of_tit="LEGO-Angebote heute: {k} reduzierte Sets · {sitio}",
  of_desc="Die {k} LEGO-Sets mit dem größten Rabatt auf den offiziellen Preis, in Shops mit Versand nach Deutschland.",
  of_intro="Sets, die heute mindestens 15 % unter dem offiziellen LEGO-Preis liegen, sortiert nach Rabatt.",
  ex_h1="{pl} entdecken", ex_tit="{pl} nach {por} entdecken · {sitio}", ex_desc="Alle {porpl} und Suchen von {sitio}.", por_b="Thema", por_c="Spiel", porpl_b="Themen", porpl_c="Spiele",
  ex_temas_b="Themen", ex_temas_c="Spiele", ex_busq="Beliebte Suchen",
  ch_h1="🔥 {que} des Tages", ch_que_b="LEGO-Schnäppchen", ch_que_c="Sammelkarten-Schnäppchen", ch_tit="{que} heute: Angebote nach Preis und Shop · {sitio}",
  ch_desc="Die besten Angebote von heute in Shops mit Versand nach Deutschland, nach Preis und nach Shop. Mehrmals täglich aktualisiert.",
  ch_intro="Die besten Angebote von heute, nach Preis und nach Shop. Sie aktualisieren sich mehrmals täglich von selbst.",
  ch_n="{k} Schnäppchen", ch_desde="ab {d}", ch_hoy=" · {k} Schnäppchen heute, ab {d}", ch_ver="Schnäppchen ansehen →", ch_tienda="Schnäppchen bei {t}", ch_tienda_sub="Wo dieser Shop am günstigsten ist",
  bar_sub="Die günstigsten von heute", of_sub="Mindestens 15 % unter dem offiziellen Preis", desde="ab {d}", migas="Brotkrumen"),
 "fr": dict(
  pais="France", envio="livraison en France comprise", plural={"sets": "sets", "productos": "produits"}, cosa_b="sets LEGO", cosa_c="cartes à collectionner",
  tema_h1="{n} : prix et offres", tema_tit="{n} pas cher : {k} {pl} comparés · {sitio}",
  tema_desc="Comparez {k} {pl} {n} dans {t} boutiques qui livrent en France. À partir de {d}, livraison comprise.",
  tema_intro="Nous comparons <b>{k} {pl}</b> {n} dans {t} boutiques. Le moins cher coûte aujourd'hui <b>{d}</b> et le plus cher {h}.",
  lista="{k} {pl}, du moins cher au plus cher", fuente="Prix livraison comprise, vérifiés le {f}.",
  bar_h1="{cuerpo} à moins de {x} €", bar_tit="{cosa} pas chers à moins de {x} € · {sitio}", bar_desc="{k} {pl} à moins de {x} €, livraison en France comprise.",
  bar_intro="Tout ce qui coûte {x} € ou moins aujourd'hui, livraison comprise. Idéal pour offrir ou commencer une collection.",
  of_h1="Promos LEGO : les sets les plus réduits", of_tit="Promos LEGO du jour : {k} sets en promo · {sitio}",
  of_desc="Les {k} sets LEGO les plus réduits par rapport au prix officiel, dans les boutiques qui livrent en France.",
  of_intro="Des sets au moins 15 % sous le prix officiel LEGO aujourd'hui, triés par réduction.",
  ex_h1="Explorer les {pl}", ex_tit="Explorer les {pl} par {por} · {sitio}", ex_desc="Tous les {porpl} et recherches de {sitio}.", por_b="thème", por_c="jeu", porpl_b="thèmes", porpl_c="jeux",
  ex_temas_b="Thèmes", ex_temas_c="Jeux", ex_busq="Recherches populaires",
  ch_h1="🔥 {que} du jour", ch_que_b="Bons plans LEGO", ch_que_c="Bons plans cartes", ch_tit="{que} du jour : offres par prix et par boutique · {sitio}",
  ch_desc="Les meilleures offres du jour dans les boutiques qui livrent en France, par prix et par boutique. Mises à jour plusieurs fois par jour.",
  ch_intro="Les meilleures offres du jour, par prix et par boutique. Elles se mettent à jour toutes seules plusieurs fois par jour.",
  ch_n="{k} bons plans", ch_desde="dès {d}", ch_hoy=" · {k} bons plans aujourd'hui, dès {d}", ch_ver="Voir les bons plans →", ch_tienda="Bons plans chez {t}", ch_tienda_sub="Là où cette boutique est la moins chère",
  bar_sub="Les moins chers du jour", of_sub="Au moins 15 % sous le prix officiel", desde="à partir de {d}", migas="Fil d'Ariane"),
 "nl": dict(
  pais="Nederland", envio="inclusief verzending naar Nederland", plural={"sets": "sets", "productos": "producten"}, cosa_b="LEGO-sets", cosa_c="verzamelkaarten",
  tema_h1="{n}: prijzen en aanbiedingen", tema_tit="{n} goedkoop: {k} {pl} vergeleken · {sitio}",
  tema_desc="Vergelijk {k} {pl} van {n} in {t} winkels die naar Nederland verzenden. Vanaf {d} inclusief verzending.",
  tema_intro="We vergelijken <b>{k} {pl}</b> van {n} in {t} winkels. De goedkoopste kost vandaag <b>{d}</b>, de duurste {h}.",
  lista="{k} {pl}, van goedkoop naar duur", fuente="Prijzen inclusief verzending, gecontroleerd op {f}.",
  bar_h1="{cuerpo} onder {x} €", bar_tit="Goedkope {cosa} onder {x} € · {sitio}", bar_desc="{k} {pl} onder {x} € inclusief verzending naar Nederland.",
  bar_intro="Alles wat vandaag {x} € of minder kost, inclusief verzending. Ideaal als cadeau of om te beginnen.",
  of_h1="LEGO-aanbiedingen: de sterkst afgeprijsde sets", of_tit="LEGO-aanbiedingen vandaag: {k} afgeprijsde sets · {sitio}",
  of_desc="De {k} LEGO-sets met de grootste korting op de officiële prijs, in winkels die naar Nederland verzenden.",
  of_intro="Sets die vandaag minstens 15 % onder de officiële LEGO-prijs zitten, gesorteerd op korting.",
  ex_h1="{pl} ontdekken", ex_tit="{pl} ontdekken per {por} · {sitio}", ex_desc="Alle {porpl} en zoekopdrachten van {sitio}.", por_b="thema", por_c="spel", porpl_b="thema's", porpl_c="spellen",
  ex_temas_b="Thema's", ex_temas_c="Spellen", ex_busq="Populaire zoekopdrachten",
  ch_h1="🔥 {que} van vandaag", ch_que_b="LEGO-koopjes", ch_que_c="Koopjes in verzamelkaarten", ch_tit="{que} vandaag: aanbiedingen per prijs en winkel · {sitio}",
  ch_desc="De beste aanbiedingen van vandaag in winkels die naar Nederland verzenden, per prijs en per winkel. Meerdere keren per dag bijgewerkt.",
  ch_intro="De beste aanbiedingen van vandaag, per prijs en per winkel. Ze worden meerdere keren per dag vanzelf bijgewerkt.",
  ch_n="{k} koopjes", ch_desde="vanaf {d}", ch_hoy=" · {k} koopjes vandaag, vanaf {d}", ch_ver="Koopjes bekijken →", ch_tienda="Koopjes bij {t}", ch_tienda_sub="Waar deze winkel het goedkoopst is",
  bar_sub="De goedkoopste van vandaag", of_sub="Minstens 15 % onder de officiële prijs", desde="vanaf {d}", migas="Kruimelpad"),
}
CUERPO = {"de": {"sets": "LEGO-Sets", "productos": "Sammelkarten"}, "fr": {"sets": "Sets LEGO", "productos": "Cartes à collectionner"}, "nl": {"sets": "LEGO-sets", "productos": "Verzamelkaarten"}}
LOGOS_T = {"lego": "lego.com", "ebay": "ebay.com", "juguetilandia": "juguetilandia.com", "tcgacademy": "tcgacademy.es", "pokemillon": "pokemillon.com", "cardzone": "cardzone.es"}


def generar(c, o, pais, prods, tiendas, FS, cartas, cabecera, pie, mejor, esc, eur, HOY, slug=None):
    if slug is None:
        import unicodedata
        def slug(t, n=80):
            t = unicodedata.normalize("NFD", str(t)); t = re.sub(r"[̀-ͯ]", "", t).lower()
            return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:n].strip("-")
    L = T[pais]; pre = f"/{pais}"; urls = []
    pl = L["plural"][c["plural"]]; sitio = c["nombre"]
    fecha = f"{HOY.day}.{HOY.month}.{HOY.year}" if pais == "de" else f"{HOY.day}-{HOY.month}-{HOY.year}" if pais == "nl" else f"{HOY.day}/{HOY.month}/{HOY.year}"

    def escribir(ruta, titulo, desc, cuerpo, ld):
        os.makedirs(o + ruta.strip("/"), exist_ok=True)
        tag = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(",", ":")) + "</script>\n"
        open(o + ruta.strip("/") + "/index.html", "w", encoding="utf-8").write(cabecera(c, titulo, desc, pre + ruta, tag) + cuerpo + pie(c, tiendas) + "</body></html>\n")
        urls.append(pre + ruta)

    def tarjetas(lista, extra=lambda p: ""):
        return '<ul class="rel">' + "".join(
            f'<li><a href="{p["_url"]}"><img src="{esc(p["img"])}" alt="{esc(p["_titulo"])}" loading="lazy" referrerpolicy="no-referrer"><span><b>{esc(p["_titulo"])}</b>'
            f'<small>{L["desde"].format(d=eur(mejor(p)["total"]))}{extra(p)}</small></span></a></li>' for p in lista) + "</ul>"

    def pagina(ruta, h1, titulo, desc, intro, lista, extra=lambda p: ""):
        if not lista: return False
        ld = {"@context": "https://schema.org", "@type": "ItemList", "name": h1, "numberOfItems": len(lista),
              "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f'https://{c["dominio"]}{p["_url"]}', "name": p["_titulo"]} for i, p in enumerate(lista[:60])]}
        cuerpo = (f'<main class="ficha"><section class="tienda-cab"><h1>{esc(h1)}</h1>{intro}<p class="fuente">{L["fuente"].format(f=fecha)}</p></section>'
                  f'<section class="panel"><h2>{L["lista"].format(k=len(lista), pl=pl)}</h2>{tarjetas(lista, extra)}</section></main>\n')
        escribir(ruta, titulo, desc, cuerpo, ld); return True

    con_stock = [p for p in prods if any(o_["stock"] for o_ in p["ofertas"])]
    por_precio = lambda l: sorted(l, key=lambda p: mejor(p)["total"])
    nt = lambda l: len({o_["tienda"] for p in l for o_ in p["ofertas"]})

    # ---------- Temas (Bloques) o juegos (Cartas): misma dirección que en España
    grupos = {}
    for p in prods:
        if cartas: t = p["juego"]
        else:
            fs = FS.get(str(p.get("set") or "")) or {}
            t = fs.get("tema") or p.get("tema") or p["_tema"]; t = TEMA_BONITO.get(t, t)
        if t and t != "Otros": grupos.setdefault(t, []).append(p)
    temas = []
    for t, lista in sorted(grupos.items(), key=lambda x: -len(x[1])):
        if len(lista) < 2: continue
        lista = por_precio(lista); b = lista[0]; caro = lista[-1]
        ruta = f'/{"juego" if cartas else "tema"}/{slug(t)}/'
        n = t if cartas else f"LEGO {t}"
        if pagina(ruta, L["tema_h1"].format(n=n), L["tema_tit"].format(n=n, k=len(lista), pl=pl, sitio=sitio),
                  L["tema_desc"].format(k=len(lista), pl=pl, n=n, t=nt(lista), d=eur(mejor(b)["total"])),
                  "<p>" + L["tema_intro"].format(k=len(lista), pl=pl, n=esc(n), t=nt(lista), d=eur(mejor(b)["total"]), h=eur(mejor(caro)["total"])) + "</p>", lista):
            temas.append((t, pre + ruta, len(lista)))

    # ---------- Búsquedas: baratos y (Bloques) ofertas sobre el precio oficial
    busq = {}
    tope = 10 if cartas else 20
    l = [p for p in por_precio(con_stock) if mejor(p)["total"] <= tope]
    cosa = L["cosa_c"] if cartas else L["cosa_b"]
    h1 = L["bar_h1"].format(cuerpo=CUERPO[pais][c["plural"]], x=tope)
    if len(l) >= 3 and pagina("/baratos/", h1, L["bar_tit"].format(cosa=cosa[:1].upper() + cosa[1:], x=tope, sitio=sitio), L["bar_desc"].format(k=len(l), pl=pl, x=tope),
                              "<p>" + L["bar_intro"].format(x=tope) + "</p>", l):
        busq["/baratos/"] = (h1, l, L["bar_sub"], "#b45309", "#7c2d12", "💶")
    if not cartas:
        pvp = lambda p: ((FS.get(str(p.get("set") or "")) or {}).get("pvp") or {}).get("DE")
        desc_ = [(p, 1 - mejor(p)["total"] / pvp(p)) for p in con_stock if pvp(p) and mejor(p)["tienda"] != "lego"]
        l = [p for p, x in sorted(desc_, key=lambda x: -x[1]) if x >= .15]
        if len(l) >= 3 and pagina("/ofertas/", L["of_h1"], L["of_tit"].format(k=len(l), sitio=sitio), L["of_desc"].format(k=len(l)), "<p>" + L["of_intro"] + "</p>", l,
                                  extra=lambda p: f' · −{round((1 - mejor(p)["total"] / pvp(p)) * 100)} %'):
            busq["/ofertas/"] = (L["of_h1"], l, L["of_sub"], "#c2410c", "#7c2d12", "🏷️")

    # ---------- Explorar
    por = L["por_c"] if cartas else L["por_b"]; porpl = L["porpl_c"] if cartas else L["porpl_b"]
    ex = ('<section class="panel"><h2>' + (L["ex_temas_c"] if cartas else L["ex_temas_b"]) + '</h2><ul class="rel">' +
          "".join(f'<li><a href="{r}"><span><b>{esc(t)}</b><small>{n} {pl}</small></span></a></li>' for t, r, n in temas) + "</ul></section>")
    if busq:
        ex += '<section class="panel"><h2>' + L["ex_busq"] + '</h2><ul class="rel">' + "".join(f'<li><a href="{pre}{r}"><span><b>{esc(v[0])}</b></span></a></li>' for r, v in busq.items()) + "</ul></section>"
    escribir("/explorar/", L["ex_tit"].format(pl=pl[:1].upper() + pl[1:] if pais == "de" else pl, por=por, sitio=sitio), L["ex_desc"].format(porpl=porpl, sitio=sitio),
             f'<main class="ficha"><section class="tienda-cab"><h1>{L["ex_h1"].format(pl=pl)}</h1></section>{ex}</main>\n',
             {"@context": "https://schema.org", "@type": "CollectionPage", "name": L["ex_h1"].format(pl=pl)})

    # ---------- Chollos de hoy: una tarjeta por búsqueda y por tienda (mismo diseño que en España)
    def cov(l): return [p for p in l if p.get("img")][:3]
    def tarjeta_b(href, tit, sub, c1, c2, ico, l):
        des = eur(min(mejor(p)["total"] for p in l))
        return (f'<a class="banner" href="{href}" style="--c1:{c1};--c2:{c2}"><span class="b-logo">{ico}</span><span class="b-txt"><b>{esc(tit)}</b>'
                f'<small>{esc(sub)}<span class="b-cnt">{L["ch_hoy"].format(k=len(l), d=des)}</span></small><span class="b-num">{L["ch_n"].format(k=len(l))}<small>{L["ch_desde"].format(d=des)}</small></span>'
                f'<span class="b-ir">{L["ch_ver"]}</span></span><span class="b-covs">' + "".join(f'<img src="{esc(p["img"])}" alt="{esc(p["_titulo"])}" loading="lazy" referrerpolicy="no-referrer">' for p in cov(l)) + "</span></a>")
    ban = [tarjeta_b(pre + r, v[0], v[2], v[3], v[4], f'<span class="b-emo">{v[5]}</span>', v[1]) for r, v in busq.items()]
    for t, inf in tiendas.items():
        l = por_precio([p for p in con_stock if mejor(p)["tienda"] == t])
        if len(l) < 3: continue
        nom = inf.get("nombre", t)
        ico = f'<img src="/logos/{LOGOS_T[t]}.png" alt="{esc(nom)}">' if t in LOGOS_T else f'<span class="b-emo">{esc(nom[:1])}</span>'
        ban.append(tarjeta_b(f"{pre}/tienda/{t}/", L["ch_tienda"].format(t=nom), L["ch_tienda_sub"], "#1f2937", "#374151" if t in LOGOS_T else "#111827", ico, l))
    if ban:
        que = L["ch_que_c"] if cartas else L["ch_que_b"]
        escribir("/chollos/", L["ch_tit"].format(que=que, sitio=sitio), L["ch_desc"],
                 f'<main class="ficha"><section class="tienda-cab"><h1>{L["ch_h1"].format(que=que)}</h1><p>{L["ch_intro"]}</p></section><div class="banners">{"".join(ban)}</div></main>\n',
                 {"@context": "https://schema.org", "@type": "CollectionPage", "name": que})
    return urls
