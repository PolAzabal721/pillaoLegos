// Pillao Bloques: lee datos/productos.json y pinta la rejilla de sets, los filtros y el panel de ofertas.
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var D = null, PAGINA = 24, mostrar = PAGINA;
  var f = { q: "", tema: "Todos", stock: false, orden: "precio" };

  var eur = function (n) { return n.toLocaleString("es-ES", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " €"; };
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var norm = function (s) { return String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); };

  var TEMAS = [["Star Wars", /star wars/i], ["Marvel", /marvel|spider-?man|super heroes|vengadores|avengers/i], ["Technic", /technic/i],
    ["Pokémon", /pok[eé]mon/i], ["Animal Crossing", /animal crossing/i], ["Super Mario", /super mario/i], ["Ninjago", /ninjago/i],
    ["Disney", /disney/i], ["Fórmula 1", /f[oó]rmula 1|\bf1\b|mclaren|mercedes-amg/i], ["Harry Potter", /harry potter|hogwarts/i],
    ["One Piece", /one piece/i], ["Icons", /icons|e\.t\.|gremlins/i], ["City", /\bcity\b/i], ["Friends", /friends/i]];
  var ICONOS = {
    "Todos": '<rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/>',
    "Star Wars": '<path d="M12 2.5c2.6 2.2 3.8 5.3 3.8 8.8v5.2H8.2v-5.2c0-3.5 1.2-6.6 3.8-8.8Z"/><circle cx="12" cy="9.5" r="1.6"/><path d="M8.2 13.5 5 16.5v2.5l3.2-1.2M15.8 13.5l3.2 3V19l-3.2-1.2M10 16.5l.6 3.2h2.8l.6-3.2"/><path d="M11 21.5h2"/>',
    "Animal Crossing": '<path d="M19.5 4.5C11 4.5 5.5 9 5.5 15.5c0 1.6.4 3 1.1 4C14 19.5 19.5 14 19.5 4.5Z"/><path d="M4.5 21c3-5 6.5-8.5 11-11.5"/>',
    "Fórmula 1": '<path d="M5 21V4"/><path d="M5 4.5h14v9H5"/><path d="M5 9h14M9.7 4.5v9M14.3 4.5v9"/><path d="M5 4.5h4.7V9H5zM14.3 4.5H19V9h-4.7zM9.7 9h4.6v4.5H9.7z" fill="currentColor" stroke="none"/>',
    "Pokémon": '<path d="M13.5 2.5 5 13.5h6l-1.5 8 8.5-11h-6l1.5-8Z"/>',
    "Icons": '<path d="m12 3 2.7 5.6 6.1.8-4.5 4.2 1.1 6.1L12 16.8l-5.4 2.9 1.1-6.1-4.5-4.2 6.1-.8L12 3Z"/>',
    "Marvel": '<path d="M12 2.8 4.5 5.6v6c0 4.6 3.1 8.3 7.5 9.6 4.4-1.3 7.5-5 7.5-9.6v-6L12 2.8Z"/><path d="M12 7.5v9M8 11h8"/>',
    "Disney": '<path d="M3.5 21V11l2-2 2 2v3M20.5 21V11l-2-2-2 2v3M7.5 21v-7h9v7"/><path d="M9.5 14V8l2.5-4.5L14.5 8v6"/><path d="M10.5 21v-3a1.5 1.5 0 0 1 3 0v3M2.5 21h19"/>',
    "Ninjago": '<path d="M12 2.5 14 10l7.5 2L14 14l-2 7.5L10 14l-7.5-2L10 10l2-7.5Z"/><circle cx="12" cy="12" r="1.6"/>',
    "One Piece": '<circle cx="12" cy="5" r="2"/><path d="M12 7v14M8 10.5h8"/><path d="M4.5 14c0 4 3.4 7 7.5 7s7.5-3 7.5-7M3 15.5 4.5 14 6 15.5M18 15.5l1.5-1.5 1.5 1.5"/>',
    "Super Mario": '<path d="M3.5 12.5C3.5 7.3 7.3 3.5 12 3.5s8.5 3.8 8.5 9c0 .6-.4 1-1 1h-15c-.6 0-1-.4-1-1Z"/><path d="M8 13.5v4.5a3 3 0 0 0 3 3h2a3 3 0 0 0 3-3v-4.5"/><path d="M10.2 16.5v1M13.8 16.5v1"/>',
    "Technic": '<path d="M10.3 2.8h3.4l.5 2.6 1.8.8 2.2-1.5 2.4 2.4-1.5 2.2.8 1.8 2.6.5v3.4l-2.6.5-.8 1.8 1.5 2.2-2.4 2.4-2.2-1.5-1.8.8-.5 2.6h-3.4l-.5-2.6-1.8-.8-2.2 1.5-2.4-2.4 1.5-2.2-.8-1.8-2.6-.5v-3.4l2.6-.5.8-1.8-1.5-2.2 2.4-2.4 2.2 1.5 1.8-.8.5-2.6Z"/><circle cx="12" cy="12" r="3.2"/>',
    "Harry Potter": '<path d="m4 20 11-11M13.5 7.5l3 3"/><path d="M18 2.5v3M16.5 4h3M20.5 8.5v2M19.5 9.5h2M10 3.5v2M9 4.5h2"/>',
    "City": '<path d="M3 21h18M5 21V9l5-3v15M10 21V3.5h9V21"/><path d="M13 7h3M13 10.5h3M13 14h3M7.5 12v1M7.5 16v1"/>',
    "Friends": '<path d="M12 20.5s-8-4.6-8-10.5a4.3 4.3 0 0 1 8-2.3 4.3 4.3 0 0 1 8 2.3c0 5.9-8 10.5-8 10.5Z"/>',
    "Otros": '<rect x="2.5" y="10" width="19" height="10" rx="2"/><rect x="5.5" y="6" width="5" height="4" rx="1"/><rect x="13.5" y="6" width="5" height="4" rx="1"/>'
  };
  function icono(t) { return '<svg class="chip__ico" viewBox="0 0 24 24" aria-hidden="true">' + (ICONOS[t] || ICONOS.Otros) + "</svg>"; }
  function tema(p) { for (var i = 0; i < TEMAS.length; i++) if (TEMAS[i][1].test(p.nombre)) return TEMAS[i][0]; return "Otros"; }

  // Quita el prefijo del tema del nombre: «Star Wars Interceptor…» → «Interceptor…»
  function nombreLimpio(p) {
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
  function ahorro(p) {
    var s = p.ofertas.filter(function (o) { return o.stock; }).map(function (o) { return o.total; });
    return s.length > 1 ? Math.max.apply(0, s) - Math.min.apply(0, s) : 0;
  }

  function pasa(p) {
    if (f.q && norm(p.nombre + " " + (p.set || "") + " " + tema(p)).indexOf(norm(f.q)) < 0) return false;
    if (f.tema !== "Todos" && tema(p) !== f.tema) return false;
    if (f.stock && !p.ofertas.some(function (o) { return o.stock; })) return false;
    return true;
  }
  var ORDEN = {
    precio: function (a, b) { return mejor(a).total - mejor(b).total; },
    ahorro: function (a, b) { return ahorro(b) - ahorro(a) || mejor(a).total - mejor(b).total; },
    tiendas: function (a, b) { return tiendas(b).length - tiendas(a).length || mejor(a).total - mejor(b).total; },
    nombre: function (a, b) { return nombreLimpio(a).localeCompare(nombreLimpio(b), "es"); }
  };

  function slug(t, n) { t = String(t).normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, ""); return n ? t.slice(0, n).replace(/-+$/, "") : t; }
  function fichaUrl(p) { return "set/" + slug(p.id + "-" + nombreLimpio(p).replace(p.id, ""), 70) + "/"; }
  function ofertasHtml(p) {
    var ofs = p.ofertas.slice().sort(function (a, b) { return (b.stock - a.stock) || a.total - b.total; });
    return '<a class="set__ficha" href="' + fichaUrl(p) + '">Ver ficha, gráfico de precios y aviso<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 6 6 6-6 6"/></svg></a>' + '<ol class="ofertas">' + ofs.map(function (o, k) {
      var top = k === 0 && o.stock;
      return '<li class="of' + (top ? " of--top" : "") + (o.stock ? "" : " of--agot") + '">' +
        '<div class="of__t"><b translate="no">' + esc(tiendaN(o.tienda)) + "</b>" + (top ? '<span class="etq">Más barato</span>' : "") +
        (o.tienda === "ebay" ? '<span class="etq etq--gris">Particular o tienda</span>' : "") +
        "<small>" + (o.stock ? "En stock" : "Agotado") + " · " + (o.envio ? eur(o.precio) + " + " + eur(o.envio) + " de envío" : "Envío incluido") + "</small>" +
        (o.titulo ? '<small class="of__titulo">' + esc(o.titulo) + "</small>" : "") + "</div>" +
        '<strong class="of__p">' + eur(o.total) + "</strong>" +
        '<a class="boton' + (top ? "" : " boton--sec") + '" href="' + esc(o.url) + '" target="_blank" rel="nofollow sponsored noopener">Ir a la tienda<span class="sr"> ' + esc(tiendaN(o.tienda)) + "</span></a></li>";
    }).join("") + "</ol>";
  }

  function tarjeta(p, i) {
    var b = mejor(p), ah = ahorro(p), nt = tiendas(p).length, id = "o" + D.productos.indexOf(p);
    return '<li class="set"><div class="set__fila"><button class="set__btn" type="button" aria-expanded="false" aria-controls="' + id + '">' +
      '<span class="set__foto">' + (p.img ? '<img src="' + esc(p.img) + '" alt="" loading="' + (i < 6 ? "eager" : "lazy") + '" decoding="async" width="120" height="120" referrerpolicy="no-referrer">' : "") + "</span>" +
      '<span class="set__info"><span class="set__meta"><span>' + esc(tema(p)) + "</span>" + (p.set ? '<span class="num" translate="no">' + esc(p.set) + "</span>" : "") + "</span>" +
      '<span class="set__nombre">' + esc(nombreLimpio(p)) + "</span>" +
      '<span class="set__tiendas">' + (nt === 1 ? "En " + esc(tiendaN(b.tienda)) : "<b>" + nt + "</b> tiendas") + (ah >= 1 ? ' · <span class="ahorro">ahorras ' + eur(ah) + "</span>" : "") + "</span></span>" +
      '<span class="set__precio"><small>desde</small>' + eur(b.total) + (b.stock ? "" : "<em>agotado</em>") + "</span>" +
      '<svg class="set__flecha" viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></button>' + (window.pillaoCampana ? window.pillaoCampana(D.productos.indexOf(p), p, true) : "") + '</div>' +
      '<div class="set__ofertas" id="' + id + '" hidden></div></li>';
  }

  function pintar() {
    var lista = D.productos.filter(pasa).sort(ORDEN[f.orden]);
    $("cuenta").textContent = lista.length === 1 ? "1 set" : lista.length.toLocaleString("es-ES") + " sets";
    $("aplicar").textContent = "Ver " + $("cuenta").textContent;
    var n = (f.tema !== "Todos") + f.stock; $("nf").textContent = n ? " · " + n : "";
    $("lista").innerHTML = lista.length ? lista.slice(0, mostrar).map(tarjeta).join("") :
      '<li class="vacio"><p>No hay ningún set con esa búsqueda.</p><button type="button" class="boton" id="limpiar">Ver todos los sets</button></li>';
    $("mas").hidden = lista.length <= mostrar;
    var l = $("limpiar");
    if (l) l.onclick = function () { f.q = ""; f.tema = "Todos"; f.stock = false; $("q").value = ""; $("f-stock").checked = false; montarTemas(); pintar(); };
  }

  function montarTemas() {
    var cont = {}; D.productos.forEach(function (p) { var t = tema(p); cont[t] = (cont[t] || 0) + 1; });
    var orden = Object.keys(cont).sort(function (a, b) { return (a === "Otros") - (b === "Otros") || cont[b] - cont[a] || a.localeCompare(b, "es"); });
    $("temas").innerHTML = ["Todos"].concat(orden).map(function (t) {
      return '<button type="button" class="chip" aria-pressed="' + (f.tema === t) + '" data-t="' + esc(t) + '">' + icono(t) + '<span class="chip__n">' + esc(t) + "</span>" +
        ' <span>' + (t === "Todos" ? D.productos.length : cont[t]) + "</span></button>";
    }).join("");
  }

  $("lista").addEventListener("click", function (e) {
    var b = e.target.closest(".set__btn"); if (!b) return;
    var c = $(b.getAttribute("aria-controls")), abre = b.getAttribute("aria-expanded") !== "true";
    if (abre && !c.innerHTML) c.innerHTML = ofertasHtml(D.productos[+c.id.slice(1)]);
    b.setAttribute("aria-expanded", abre); c.hidden = !abre; b.closest(".set").classList.toggle("abierto", abre);
  });
  function filtros(abre) { document.body.classList.toggle("f-abiertos", abre); $("velo").hidden = !abre; $("ver-f").setAttribute("aria-expanded", abre); }
  $("ver-f").onclick = function () { filtros(true); };
  $("cerrar-f").onclick = $("velo").onclick = $("aplicar").onclick = function () { filtros(false); };
  $("orden").addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return;
    this.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-checked", x === b); });
    f.orden = b.dataset.v; pintar();
  });
  $("temas").addEventListener("click", function (e) {
    var b = e.target.closest(".chip"); if (!b) return;
    f.tema = b.dataset.t; mostrar = PAGINA;
    this.querySelectorAll(".chip").forEach(function (x) { x.setAttribute("aria-pressed", x === b); });
    pintar();
  });
  $("f-stock").addEventListener("change", function (e) { f.stock = e.target.checked; mostrar = PAGINA; pintar(); });
  $("mas").addEventListener("click", function () { mostrar += PAGINA; pintar(); });
  var t; $("q").addEventListener("input", function (e) { clearTimeout(t); t = setTimeout(function () { f.q = e.target.value.trim(); mostrar = PAGINA; pintar(); }, 120); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "/" && document.activeElement.tagName !== "INPUT" && !document.body.classList.contains("f-abiertos")) { e.preventDefault(); $("q").focus(); }
  });
  document.querySelector(".tema").addEventListener("click", function () {
    var r = document.documentElement, osc = r.dataset.theme ? r.dataset.theme === "dark" : matchMedia("(prefers-color-scheme:dark)").matches;
    r.dataset.theme = osc ? "light" : "dark"; try { if (window.pillaoPrefs && window.pillaoPrefs()) localStorage.setItem("tema", r.dataset.theme); } catch (e) {}
  });

  window.PILLAO = { producto: function (i) { return D && D.productos[i]; }, mejor: mejor, titulo: function (p) { return (p.set ? p.set + " · " : "") + nombreLimpio(p); } };
  fetch("datos/productos.json").then(function (r) { return r.json(); }).then(function (d) {
    D = d;
    var nt = Object.keys(d.tiendas).filter(function (k) { return d.productos.some(function (p) { return tiendas(p).indexOf(k) >= 0; }); }).length;
    $("resumen").innerHTML = "<b>" + d.productos.length + " sets</b> en <b>" + nt + " tiendas</b>, con envío incluido · " +
      new Date(d.actualizado).toLocaleDateString("es-ES", { day: "numeric", month: "long" });
    montarTemas(); pintar();
  }).catch(function () { $("lista").innerHTML = '<li class="vacio"><p>No se han podido cargar los precios. Recarga la página en un momento.</p></li>'; });
})();
