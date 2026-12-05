var _TT = {"Caja de sobres": "Display", "Sobre": "Booster", "Sobre en cartón": "Booster (karton)", "Baraja": "Deck", "Colección": "Collectie", "Blíster": "Blister", "Lata": "Tin", "Bundle": "Bundle", "Elite Trainer Box": "Elite Trainer Box"}; function _t(s) { return _TT[s] || s; }
// Pillao Bloques: lee datos/productos.json (precios) y datos/sets.json (ficha de Brickset) y pinta la portada,
// los temas en forma de piezas, la rejilla de sets y las ofertas de cada uno al pulsarlo.
// Marcas para generar.py (no tocar): set__fila · set__ficha · closest(".set")
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var D = null, FS = {}, PAGINA = 24, mostrar = PAGINA;
  function sinAgotados(d) { // Las ofertas agotadas no se enseñan; un producto sin ninguna con stock no sale
    if (d && d.productos) d.productos = d.productos.map(function (p) { var o = (p.ofertas || []).filter(function (x) { return x.stock !== false; }); return o.length ? Object.assign({}, p, { ofertas: o }) : null; }).filter(Boolean);
    return d;
  }
  var f = { q: "", sec: "todos", fuera: {}, orden: "ahorro", vista: "sets", acc: "" };
  var ACC = [];
  var HOY = new Date(); HOY.setHours(0, 0, 0, 0);

  var eur = function (n) { return n.toLocaleString("es-ES", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " €"; };
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var norm = function (s) { return String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); };
  var mil = function (n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, "."); };
  function precio(n, cls) { var t = n.toFixed(2).split("."); return '<span class="pr' + (cls ? " " + cls : "") + '"><b>' + Number(t[0]).toLocaleString("es-ES") + "</b><i>," + t[1] + " €</i></span>"; }

  var TEMAS = [["Star Wars", /star wars/i], ["Marvel", /marvel|spider-?man|super heroes|vengadores|avengers/i], ["Technic", /technic/i],
    ["Pokémon", /pok[eé]mon/i], ["Animal Crossing", /animal crossing/i], ["Super Mario", /super mario/i], ["Ninjago", /ninjago/i],
    ["Disney", /disney/i], ["Formule 1", /f[oó]rmula 1|\bf1\b|mclaren|mercedes-amg/i], ["Harry Potter", /harry potter|hogwarts/i],
    ["One Piece", /one piece/i], ["Icons", /icons|e\.t\.|gremlins/i], ["City", /\bcity\b/i], ["Friends", /friends/i]];
  // Colores de los temas: unos fijos para los conocidos y, para el resto, se generan solos en OKLCH
  // eligiendo siempre el que más se aleja de todos los ya usados (nunca gris, nunca dos iguales).
  var FIJOS = { "Star Wars": "#3a5bdc", "Marvel": "#e3262d", "Pokémon": "#f5c400", "Animal Crossing": "#1fae63", "Fórmula 1": "#f2641a", "Icons": "#7c58e6" };
  var COLOR = {}, CLARO = {};
  function oklch2rgb(L, C, h) {
    var a = C * Math.cos(h * Math.PI / 180), b = C * Math.sin(h * Math.PI / 180);
    var l = Math.pow(L + .3963377774 * a + .2158037573 * b, 3), m = Math.pow(L - .1055613458 * a - .0638541728 * b, 3), s = Math.pow(L - .0894841775 * a - 1.291485548 * b, 3);
    var rgb = [4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.707614701 * s];
    var ok = rgb.every(function (v) { return v >= -.002 && v <= 1.002; });
    rgb = rgb.map(function (v) { v = Math.min(1, Math.max(0, v)); return Math.round(255 * (v <= .0031308 ? 12.92 * v : 1.055 * Math.pow(v, 1 / 2.4) - .055)); });
    return ok ? rgb : null;
  }
  function hex2lab(h) {
    var c = [1, 3, 5].map(function (i) { var v = parseInt(h.substr(i, 2), 16) / 255; return v <= .04045 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); });
    var l = Math.cbrt(.4122214708 * c[0] + .5363325363 * c[1] + .0514459929 * c[2]), m = Math.cbrt(.2119034982 * c[0] + .6806995451 * c[1] + .1073969566 * c[2]), s = Math.cbrt(.0883024619 * c[0] + .2817188376 * c[1] + .6299787005 * c[2]);
    return [.2104542553 * l + .793617785 * m - .0040720468 * s, 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .808675766 * s];
  }
  var hex = function (r) { return "#" + r.map(function (v) { return ("0" + v.toString(16)).slice(-2); }).join(""); };
  var dist = function (a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); };
  var CANDIDATOS = (function () {   // colores vivos (sin grises): varias luces y croma alto, cada 6 grados de tono
    var out = [];
    [.5, .58, .66, .74, .82].forEach(function (L) { [.2, .16, .13].forEach(function (C) {
      for (var h = 0; h < 360; h += 6) { var r = oklch2rgb(L, C, h); if (r) { var x = hex(r); out.push([x, hex2lab(x)]); } }
    }); });
    return out;
  })();
  function asignarColores(temas) {
    var usados = [];
    temas.forEach(function (t) { if (FIJOS[t]) { COLOR[t] = FIJOS[t]; usados.push(hex2lab(FIJOS[t])); } });
    temas.slice().sort(function (a, b) { return a.localeCompare(b, "es"); }).forEach(function (t) {
      if (COLOR[t]) return;
      var mejorC = null, mejorD = -1;
      CANDIDATOS.forEach(function (c) { var d = usados.length ? Math.min.apply(0, usados.map(function (u) { return dist(u, c[1]); })) : 1; if (d > mejorD) { mejorD = d; mejorC = c; } });
      COLOR[t] = mejorC[0]; usados.push(mejorC[1]);
    });
    Object.keys(COLOR).forEach(function (t) { CLARO[t] = hex2lab(COLOR[t])[0] > .72; });
  }
  function color(t) { return COLOR[t] || "#3a5bdc"; }
  var TEMA_BS = { "DUPLO": "Duplo", "Marvel Super Heroes": "Marvel", "DC Comics Super Heroes": "DC", "Disney": "Disney", "Speed Champions": "Speed Champions", "Harry Potter": "Harry Potter" };
  function tema(p) {
    for (var i = 0; i < TEMAS.length; i++) if (TEMAS[i][1].test(p.nombre)) return TEMAS[i][0];
    var t = p.tema || (FS[p.set] || {}).tema;   // los sets del catálogo traen el tema de Brickset
    return t ? (TEMA_BS[t] || t) : "Otros";
  }

  // Quita el prefijo del tema del nombre: «Star Wars Interceptor…» → «Interceptor…»
  function nombreLimpio(p) {
    if (p.n) return p.n;
    var n = p.nombre.replace(/^(Editions\s+)?/i, "").replace(/\b\d{5}\b\s*/g, "").replace(/\bTM\b\s*/g, "");
    var t = tema(p);
    n = n.replace(new RegExp("^(" + t + "|Super Heroes Marvel|Super Heroes|Pokemon|Formula 1)[:\\s]+", "i"), "");
    n = n.charAt(0).toUpperCase() + n.slice(1);
    return n.trim() || p.nombre;
  }
  function tiendaN(id) { return (D.tiendas[id] || {}).nombre || id; }
  function conStock(p) { var s = p.ofertas.filter(function (o) { return o.stock; }); return s.length ? s : p.ofertas; }
  function mejor(p) { return conStock(p).slice().sort(function (a, b) { return a.total - b.total; })[0]; }
  function tiendas(p) { return p.ofertas.map(function (o) { return o.tienda; }).filter(function (v, i, a) { return a.indexOf(v) === i; }); }
  function info(p) { return (p.set && FS[p.set]) || {}; }
  function pvp(p) { var v = info(p).pvp; return v ? (v.DE || v.ES || null) : null; }
  function pct(p) { var o = pvp(p), b = mejor(p); return o && b.total < o ? Math.round((1 - b.total / o) * 100) : 0; }
  function piezas(p) { return info(p).piezas || null; }
  function porPieza(p) { var n = piezas(p); return n ? mejor(p).total / n : null; }
  function dias(p) { var r = info(p).retirada; return r ? Math.round((new Date(r + "T00:00:00") - HOY) / 864e5) : null; }
  function foto(p) { return info(p).img || p.img; }
  function seRetira(p) { var n = dias(p); return n !== null && n >= 0 && n <= 400; }

  function pasa(p) {
    if (f.q && norm(p.nombre + " " + (p.set || "") + " " + tema(p)).indexOf(norm(f.q)) < 0) return false;
    if (f.fuera[tema(p)]) return false;
    if (f.sec === "rebajados" && pct(p) < 20) return false;
    if (f.sec === "retiran" && !seRetira(p)) return false;
    return true;
  }
  var ORDEN = {
    ahorro: function (a, b) { return pct(b) - pct(a) || mejor(a).total - mejor(b).total; },
    precio: function (a, b) { return mejor(a).total - mejor(b).total; },
    pieza: function (a, b) { var x = porPieza(a), y = porPieza(b); return (x == null) - (y == null) || (x - y) || mejor(a).total - mejor(b).total; }
  };

  function slug(t, n) { t = String(t).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, ""); return n ? t.slice(0, n).replace(/-+$/, "") : t; }
  function fichaUrl(p) { if (p.u) return p.u; return "set/" + slug(p.id + "-" + nombreLimpio(p).replace(p.id, ""), 70) + "/"; }

  function tarjeta(p, i) {
    var b = mejor(p), k = D.productos.indexOf(p), t = tema(p), d = pct(p), o = pvp(p), n = piezas(p), ed = info(p).edad, pp = porPieza(p);
    var meta = [n ? mil(n) + " onderdelen" : "", ed ? ed + "+" : ""].filter(Boolean).join(" · ");
    return '<li class="set" data-k="' + k + '"><div class="t" style="--c:' + color(t) + '">' +
      '<button type="button" class="t__abre" aria-expanded="false" aria-label="Aanbiedingen bekijken: ' + esc(nombreLimpio(p)) + '"></button>' +
      '<div class="t__img"><img src="' + esc(foto(p)) + '" alt="' + esc("LEGO " + nombreLimpio(p)) + '" loading="' + (i < 8 ? "eager" : "lazy") + '" decoding="async" referrerpolicy="no-referrer">' +
      (d >= 3 ? '<span class="dto">−' + d + " %</span>" : "") + (b.stock ? "" : '<span class="agot">Uitverkocht</span>') + "</div>" +
      '<div class="t__c"><p class="t__m"><span class="tema-n">' + esc(t) + "</span>" + (p.set ? '<span class="num" translate="no">' + esc(p.set) + "</span>" : "") + "</p>" +
      '<h3><span class="t__nom">' + esc(nombreLimpio(p)) + '</span></h3>' +
      '<p class="t__d">' + (meta || (tiendas(p).length === 1 ? "Bij " + esc(tiendaN(b.tienda)) : tiendas(p).length + " winkels")) + "</p>" +
      '<div class="t__p">' + precio(b.total) + (o && d >= 3 ? "<s>" + eur(o) + "</s>" : "") + "</div>" +
      (pp ? '<span class="pp">' + (pp * 100).toLocaleString("nl-NL", { maximumFractionDigits: 1 }) + " ct/onderdeel</span>" : "") + "</div></div>" +
      (window.pillaoCampana ? window.pillaoCampana(k, p, true) : "") + "</li>";
  }

  // ---------- Ofertas desplegadas bajo la fila del set pulsado ----------
  var X = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>';
  // Cupones de la tienda (Miravia…) que valen para esta oferta: el que más ahorra primero; solo si la oferta llega al mínimo de compra
  function cuponesHtml(o) {
    var hoy = new Date().toISOString().slice(0, 10);
    var cs = (D.cupones || []).filter(function (c) { return c.tienda === o.tienda && (!c.hasta || c.hasta >= hoy); })
      .sort(function (a, b) { return (b.euros || 0) - (a.euros || 0); });
    if (!cs.length) return "";
    var vale = cs.filter(function (c) { return o.precio >= (c.minimo || 0); })[0];
    return '<details class="cupones"><summary><b>🎟️ ' + cs.length + (cs.length === 1 ? " kortingscode" : " kortingscodes") + " van " + esc(tiendaN(o.tienda)) + "</b>" +
      (vale && vale.euros ? '<span class="cupones__con">Con <code>' + esc(vale.codigo) + "</code>: <b>" + eur(Math.max(0, o.total - vale.euros)) + "</b></span>" : "") +
      '<span class="cupones__fl" aria-hidden="true">▾</span></summary><ul>' + cs.map(function (c) {
        var ok = o.precio >= (c.minimo || 0);
        return '<li' + (ok ? "" : ' class="no"') + '><code>' + esc(c.codigo) + "</code>" + (c.euros ? '<span class="cupones__dto">−' + eur(c.euros) + "</span>" : "") +
          '<button type="button" class="cupones__copiar" data-cod="' + esc(c.codigo) + '">Kopiëren</button>' +
          '<span class="cupones__que">' + esc(c.txt) + "</span>" +
          '<span class="cupones__cond">' + (c.hasta ? "Tot " + new Date(c.hasta + "T12:00:00").toLocaleDateString("nl-NL", { day: "numeric", month: "long" }) : "Zonder einddatum") +
          (ok ? "" : " · deze set mist nog " + eur((c.minimo || 0) - o.precio) + " om hem te gebruiken") + "</span></li>";
      }).join("") + "</ul></details>";
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest(".cupones__copiar"); if (!b) return;
    e.preventDefault(); e.stopPropagation();
    try { navigator.clipboard.writeText(b.dataset.cod); } catch (x) {}
    b.textContent = "Gekopieerd!"; setTimeout(function () { b.textContent = "Kopiëren"; }, 1600);
  });
  function ofertasHtml(p) {
    var ofs = p.ofertas.slice().sort(function (a, b) { return (b.stock - a.stock) || a.total - b.total; });
    return ofs.map(function (o, n) {
      var top = n === 0 && o.stock;
      return '<li class="of' + (top ? " of--top" : "") + (o.stock ? "" : " of--agot") + '"><div class="of__t"><b translate="no">' + esc(tiendaN(o.tienda)) + "</b>" +
        (top ? '<span class="etq">Goedkoopst</span>' : "") + (o.tienda === "ebay" ? '<span class="etq etq--gris">Particulier of winkel</span>' : "") +
        "<small>" + (o.stock ? "Op voorraad" : "Uitverkocht") + " · " + (o.envio ? eur(o.precio) + " + " + eur(o.envio) + " verzending" : "Verzending inbegrepen") + "</small>" +
        (o.titulo ? '<small class="of__titulo">' + esc(o.titulo) + "</small>" : "") + "</div>" +
        '<strong class="of__p">' + eur(o.total) + "</strong>" +
        '<a class="boton' + (top ? "" : " boton--sec") + '" href="' + esc(o.url) + '" data-t="' + esc(o.tienda) + '" data-j="' + esc(String(p.id)) + '" target="_blank" rel="nofollow sponsored noopener">Naar de winkel<span class="sr"> ' + esc(tiendaN(o.tienda)) + "</span></a>" + cuponesHtml(o) + "</li>";
    }).join("");
  }
  function cerrarDesp() {
    var d = $("desp"); if (d) d.remove();
    document.querySelectorAll("#lista .set.abierta").forEach(function (s) { s.classList.remove("abierta"); s.querySelector(".t__abre").setAttribute("aria-expanded", "false"); });
  }
  function abrirDesp(li) {
    var ya = li.classList.contains("abierta"); cerrarDesp(); if (ya) return;
    var p = D.productos[+li.dataset.k], nt = tiendas(p).length, t = tema(p), fila = li, top = li.offsetTop;
    while (fila.nextElementSibling && fila.nextElementSibling.classList.contains("set") && fila.nextElementSibling.offsetTop === top) fila = fila.nextElementSibling;
    var d = document.createElement("li"); d.className = "desp"; d.id = "desp";
    d.innerHTML = '<div class="desp__cab"><a class="desp__foto" href="' + fichaUrl(p) + '" tabindex="-1" aria-hidden="true"><img src="' + esc(foto(p)) + '" alt="' + esc("LEGO " + nombreLimpio(p)) + '" referrerpolicy="no-referrer"></a><div><p class="t__m" style="--cl:' + color(t) + '"><span class="tema-n">' + esc(t) + "</span>" + (p.set ? '<span class="num">' + esc(p.set) + "</span>" : "") + "</p>" +
      "<h3><a class=\"desp__nom\" href=\"" + fichaUrl(p) + "\">" + esc(nombreLimpio(p)) + '</a></h3><p class="desp__n">' + p.ofertas.length + (p.ofertas.length > 1 ? " aanbiedingen" : " aanbieding") + " van " + nt + (nt > 1 ? " winkels" : " winkel") + ", inclusief verzending</p></div>" +
      '<a class="desp__ficha" href="' + fichaUrl(p) + '">Details en prijsgeschiedenis<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 6 6 6-6 6"/></svg></a>' +
      '<button type="button" class="desp__x" aria-label="Sluiten">' + X + "</button></div>" + '<ol class="ofertas">' + ofertasHtml(p) + "</ol>";
    fila.after(d);
    li.classList.add("abierta"); li.querySelector(".t__abre").setAttribute("aria-expanded", "true");
    var r = d.getBoundingClientRect(); if (r.bottom > innerHeight) window.scrollBy({ top: Math.min(r.bottom - innerHeight + 16, li.getBoundingClientRect().top - 80), behavior: "smooth" });
  }
  $("lista").addEventListener("click", function (e) {
    if (e.target.closest(".desp__x")) { var li = document.querySelector("#lista .set.abierta"); cerrarDesp(); if (li) li.querySelector(".t__abre").focus(); return; }
    var b = e.target.closest(".t__abre"); if (b) abrirDesp(b.closest(".set"));
  });
  var anchoAntes = innerWidth;
  window.addEventListener("resize", function () { if (innerWidth !== anchoAntes) { anchoAntes = innerWidth; cerrarDesp(); } });

  var TIT = { todos: "Alle sets", rebajados: "Afgeprijsd", retiran: "Gaan binnenkort uit productie" };
  function pintar() {
    if (f.vista === "acc") {
      var la = ACC.filter(accPasa).sort(function (a, b) { return (!setDe(a)) - (!setDe(b)) || (a.tipo !== "luces") - (b.tipo !== "luces") || a.precio - b.precio; });
      document.body.classList.toggle("buscando", !!f.q);
      $("titulo-lista").textContent = f.q ? "Verlichting en stickers voor ‘" + f.q + "’" : "Verlichting en stickers";
      $("cuenta").textContent = la.length === 1 ? "1 product" : la.length.toLocaleString("nl-NL") + " producten";
      $("lista").innerHTML = la.length ? la.slice(0, mostrar).map(accTarjeta).join("") : '<li class="vacio"><p>Geen ' + (f.acc === "luces" ? "verlichtingssets" : f.acc === "pegatinas" ? "stickers" : "verlichting of stickers") + (f.q ? " voor ‘" + esc(f.q) + "’" : "") + ".</p>" + (f.acc ? '<button type="button" class="boton" id="acc-todo">Verlichting en stickers bekijken</button>' : "") + "</li>";
      var at = $("acc-todo"); if (at) at.onclick = function () { radio($("acc-tipo"), $("acc-tipo").querySelector("button")); f.acc = ""; pintar(); };
      $("mas").textContent = "Meer tonen"; $("mas").hidden = la.length <= mostrar;
      return;
    }
    $("mas").textContent = "Meer sets tonen";
    var lista = D.productos.filter(pasa).sort(ORDEN[f.orden]);
    document.body.classList.toggle("buscando", !!f.q);
    $("titulo-lista").textContent = f.q ? "Resultaten voor ‘" + f.q + "’" : TIT[f.sec];
    $("cuenta").textContent = lista.length === 1 ? "1 set" : lista.length.toLocaleString("nl-NL") + " sets";
    $("lista").innerHTML = lista.length ? lista.slice(0, mostrar).map(tarjeta).join("") :
      '<li class="vacio"><p>Geen set past bij deze filters.</p><button type="button" class="boton" id="limpiar">Alle sets tonen</button></li>';
    $("mas").hidden = lista.length <= mostrar;
    var l = $("limpiar");
    if (l) l.onclick = function () { f.q = ""; $("q").value = ""; f.sec = "todos"; todasDentro(); marcarSec(); mostrar = PAGINA; pintar(); };
  }

  // ---------- Portada ----------
  function portada() {
    var temas = {}; D.productos.forEach(function (p) { temas[tema(p)] = 1; });
    var maxPct = Math.max.apply(0, D.productos.map(pct));
    var mini = function (c) { return '<svg class="mini" viewBox="0 0 34 26" aria-hidden="true"><polygon points="12,8 25.9,16 19,20 5.1,12" fill="' + c + '" style="filter:brightness(1.18)"/><polygon points="5.1,12 19,20 19,24 5.1,16" fill="' + c + '"/><polygon points="19,20 25.9,16 25.9,20 19,24" fill="' + c + '" style="filter:brightness(.78)"/></svg>'; };
    $("cifras").innerHTML = '<div class="cifra">' + mini("#0b5cd5") + "<b>" + D.productos.length + "</b><small>sets vergeleken</small></div>" +
      (maxPct ? '<div class="cifra">' + mini("#ffcf00") + "<b>−" + maxPct + " %</b><small>grootste korting</small></div>" : "") +
      '<div class="cifra">' + mini("#00a650") + "<b>" + Object.keys(temas).length + "</b><small>thema's</small></div>";
    var est = D.productos.filter(function (p) { return pct(p) > 0 && mejor(p).stock; }).sort(function (a, b) { return pct(b) - pct(a); })[0];
    if (est) {
      $("globo").href = fichaUrl(est); $("globo").hidden = false;
      $("globo").innerHTML = '<img src="' + esc(foto(est)) + '" alt="' + esc("LEGO " + nombreLimpio(est)) + '" referrerpolicy="no-referrer"><div><span class="eti">Koopje van de dag</span><span class="nom">' + esc(nombreLimpio(est)) + "</span>" +
        precio(mejor(est).total) + "<s>Officieel " + eur(pvp(est)) + "</s></div>";
    }
    var reb = D.productos.filter(function (p) { return pct(p) >= 20 && mejor(p).stock; }).sort(function (a, b) { return pct(b) - pct(a); });
    $("n-todos").textContent = D.productos.length;
    $("n-rebajados").textContent = D.productos.filter(function (p) { return pct(p) >= 20; }).length;
    $("n-retiran").textContent = D.productos.filter(seRetira).length;
    if (reb.length) {
      $("chs").innerHTML = reb.slice(0, 4).map(function (p) {
        return '<a class="ch" href="' + fichaUrl(p) + '"><img src="' + esc(foto(p)) + '" alt="' + esc("LEGO " + nombreLimpio(p)) + '" loading="lazy" referrerpolicy="no-referrer"><div><span class="ch__dto">−' + pct(p) + " %</span><h3>" +
          esc(nombreLimpio(p)) + "</h3><p>" + precio(mejor(p).total, "pr--s") + " <s>" + eur(pvp(p)) + "</s></p></div></a>";
      }).join("");
      $("franja").hidden = false;
    }
  }
  function marcarSec() { document.querySelectorAll("#secciones .sc").forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.s === f.sec); }); }
  $("secciones").addEventListener("click", function (e) {
    var b = e.target.closest(".sc"); if (!b) return;
    f.sec = b.dataset.s; mostrar = PAGINA; marcarSec(); cerrarDesp(); pintar();
    $("productos").scrollIntoView({ behavior: "smooth", block: "start" });
  });

  // ---------- Temas: desplegable de piezas encajadas («muro») ----------
  var ORDEN_T = [];
  function piezaHtml(t, n) { return '<button type="button" class="pz" data-t="' + esc(t) + '" style="--c:' + color(t) + ";--tx:" + (CLARO[t] ? "#12151f" : "#fff") + '" aria-pressed="true"><span>' + esc(t) + "</span><em>" + n + "</em></button>"; }
  function montarTemas() {
    var cont = {}; D.productos.forEach(function (p) { var t = tema(p); cont[t] = (cont[t] || 0) + 1; });
    ORDEN_T = Object.keys(cont).sort(function (a, b) { return (a === "Otros") - (b === "Otros") || cont[b] - cont[a] || a.localeCompare(b, "es"); });
    $("muro").innerHTML = ORDEN_T.map(function (t) { return piezaHtml(t, cont[t]); }).join("");
    etiquetaTemas();
  }
  function etiquetaTemas() {
    var dentro = $("muro").children.length, tot = ORDEN_T.length;
    $("tbtn-t").textContent = dentro === tot ? "Alle thema's" : dentro === 0 ? "Geen thema" : dentro === 1 ? $("muro").children[0].dataset.t : dentro + " van " + tot + " thema's";
    $("vacio").hidden = $("fuera").children.length > 0;
    f.fuera = {}; [].forEach.call($("fuera").children, function (b) { f.fuera[b.dataset.t] = 1; });
  }
  function quitar(b) {
    if (b.classList.contains("anim")) return;
    b.classList.add("anim", "sale"); b.setAttribute("aria-pressed", "false");
    b.addEventListener("animationend", function fin() {
      b.removeEventListener("animationend", fin);
      b.classList.remove("sale", "anim"); b.classList.add("quitada", "cae");
      $("fuera").appendChild(b); etiquetaTemas(); mostrar = PAGINA; cerrarDesp(); pintar();
      b.addEventListener("animationend", function f2() { b.removeEventListener("animationend", f2); b.classList.remove("cae"); });
    });
  }
  function poner(b) {
    if (b.classList.contains("anim")) return;
    b.classList.add("anim", "sube"); b.setAttribute("aria-pressed", "true");
    b.addEventListener("animationend", function fin() {
      b.removeEventListener("animationend", fin);
      b.classList.remove("sube", "anim", "quitada"); b.classList.add("encaja");
      var i = ORDEN_T.indexOf(b.dataset.t), sig = null;
      [].some.call($("muro").children, function (o) { if (ORDEN_T.indexOf(o.dataset.t) > i) { sig = o; return true; } });
      $("muro").insertBefore(b, sig); etiquetaTemas(); mostrar = PAGINA; cerrarDesp(); pintar();
      b.addEventListener("animationend", function f2() { b.removeEventListener("animationend", f2); b.classList.remove("encaja"); });
    });
  }
  function todasDentro() { [].slice.call($("fuera").children).forEach(function (b) { b.classList.remove("quitada"); b.setAttribute("aria-pressed", "true"); $("muro").appendChild(b); }); montarTemas(); }
  $("tbtn").addEventListener("click", function () { var a = $("tpanel").hidden; $("tpanel").hidden = !a; this.setAttribute("aria-expanded", a); });
  $("tpanel").addEventListener("click", function (e) {
    var b = e.target.closest(".pz"); if (b) { (b.parentNode === $("muro") ? quitar : poner)(b); return; }
    if (e.target.closest("#todas")) [].slice.call($("fuera").children).forEach(poner);
  });

  // ---------- Orden, stock, búsqueda, tema ----------
  $("orden").addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return;
    this.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-checked", x === b); });
    f.orden = b.dataset.v; mostrar = PAGINA; cerrarDesp(); pintar();
  });
  // ---------- Qué ver: sets o luces y pegatinas (de Toypro) ----------
  function radio(cont, b) { cont.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-checked", x === b); }); }
  $("vista").addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b || b.getAttribute("aria-checked") === "true") return;
    radio(this, b); f.vista = b.dataset.v; mostrar = PAGINA; cerrarDesp();
    var acc = f.vista === "acc";
    $("tbtn").hidden = acc; $("tpanel").hidden = true; $("tbtn").setAttribute("aria-expanded", "false"); $("orden").hidden = acc; $("acc-tipo").hidden = !acc;
    pintar();
  });
  $("acc-tipo").addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; radio(this, b); f.acc = b.dataset.v; mostrar = PAGINA; pintar(); });
  var PORSET = null;
  function setDe(x) { if (!PORSET) { PORSET = {}; D.productos.forEach(function (p) { if (p.set && !PORSET[p.set]) PORSET[p.set] = p; }); } return PORSET[x.set] || null; }
  function accPasa(x) {
    if (f.acc && x.tipo !== f.acc) return false;
    if (f.q) { var p = setDe(x); if (norm(x.set + " " + (p ? nombreLimpio(p) + " " + tema(p) : "")).indexOf(norm(f.q)) < 0) return false; }
    return true;
  }
  function accTarjeta(x, i) {
    var p = setDe(x), t = p ? tema(p) : null, luz = x.tipo === "luces";
    return '<li class="set acc"><div class="t" style="--c:' + (t ? color(t) : "var(--ama)") + '">' +
      '<a class="t__ir" href="' + esc(x.url) + '" target="_blank" rel="nofollow noopener sponsored" aria-label="' + esc((luz ? "Verlichtingsset" : "Stickers") + " voor set " + x.set + " bij Toypro") + '"></a>' +
      '<div class="t__img"><img src="' + esc(x.img) + '" alt="' + esc((luz ? "Kit de luces" : "Pegatinas") + " para LEGO " + x.set) + '" loading="' + (i < 8 ? "eager" : "lazy") + '" decoding="async" referrerpolicy="no-referrer"' + (p ? ' data-otra="' + esc(foto(p)) + '"' : "") + ' onerror="if(this.dataset.otra){this.src=this.dataset.otra;this.removeAttribute(\'data-otra\')}else{this.style.visibility=\'hidden\'}"></div>' +
      '<div class="t__c"><p class="t__m"><span class="tipo-n">' + (luz ? "Verlichtingsset" : "Stickers") + '</span><span class="num" translate="no">' + esc(x.set) + "</span></p>" +
      "<h3>" + esc(p ? nombreLimpio(p) : "Set " + x.set) + "</h3>" +
      '<p class="t__d">' + (p ? '<a href="' + fichaUrl(p) + '">Set vergelijken</a>' : "Set " + esc(x.set)) + "</p>" +
      '<div class="t__p">' + precio(x.precio) + '</div><span class="envio">Bij Toypro · excl. verzending</span></div></div></li>';
  }
  $("mas").addEventListener("click", function () { mostrar += PAGINA; pintar(); });
  var tq; $("q").addEventListener("input", function (e) {
    clearTimeout(tq); tq = setTimeout(function () { var antes = !!f.q; f.q = e.target.value.trim(); mostrar = PAGINA; pintar(); if (f.q && !antes) window.scrollTo(0, 0); }, 120);
  });
  $("q").addEventListener("keydown", function (e) { if (e.key === "Enter") this.blur(); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "/" && document.activeElement.tagName !== "INPUT") { e.preventDefault(); $("q").focus(); }
  });
  document.querySelector(".tema").addEventListener("click", function () {
    var r = document.documentElement; r.dataset.theme = r.dataset.theme === "light" ? "dark" : "light";
    try { if (window.pillaoPrefs && window.pillaoPrefs()) localStorage.setItem("tema", r.dataset.theme); } catch (e) {}
  });

  window.PILLAO = { producto: function (i) { return D && D.productos[i]; }, mejor: mejor, titulo: function (p) { return (p.set ? p.set + " · " : "") + nombreLimpio(p); } };
  Promise.all([
    fetch("/datos/productos" + (document.body.dataset.pais ? "-" + document.body.dataset.pais : "") + ".json").then(function (r) { return r.json(); }),
    fetch("/datos/sets.json").then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; }),
    fetch("/datos/accesorios.json").then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; })
  ]).then(function (res) {
    D = sinAgotados(res[0]); FS = res[1] || {}; ACC = ((res[2] && res[2].items) || []).filter(function (x) { return x.precio > 0; });
    if (!ACC.length) $("vista").hidden = true;
    var ts = {}; D.productos.forEach(function (p) { ts[tema(p)] = 1; }); asignarColores(Object.keys(ts));
    portada(); montarTemas(); pintar();
  }).catch(function () { $("lista").innerHTML = '<li class="vacio"><p>De prijzen konden niet worden geladen. Laad de pagina zo opnieuw.</p></li>'; });
})();
