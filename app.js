// Comparador: lee datos/productos.json y pinta las fichas con sus ofertas, filtros y buscador.
// La configuración de cada web (pillaoLegos / pillaoCartas) va en window.CONFIG, en index.html.
(function () {
  var C = window.CONFIG, D = null, $ = function (id) { return document.getElementById(id); };
  var PAGINA = 20, mostrar = PAGINA;
  var f = { q: "", grupos: {}, tiendas: {}, idioma: "todos", stock: false };
  var eur = function (n) { return n.toLocaleString("es-ES", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " €"; };
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var norm = function (s) { return String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); };

  function grupoDe(p) { return C.grupo(p); }
  function mejor(p) { var o = p.ofertas.filter(function (x) { return x.stock; }); return (o.length ? o : p.ofertas)[0]; }
  function tiendaN(id) { return (D.tiendas[id] || {}).nombre || id; }

  function pasa(p) {
    if (f.q && norm(p.nombre + " " + (p.set || "") + " " + grupoDe(p)).indexOf(norm(f.q)) < 0) return false;
    var gs = Object.keys(f.grupos).filter(function (k) { return f.grupos[k]; });
    if (gs.length && gs.indexOf(grupoDe(p)) < 0) return false;
    var ts = Object.keys(f.tiendas).filter(function (k) { return f.tiendas[k]; });
    if (ts.length && !p.ofertas.some(function (o) { return ts.indexOf(o.tienda) >= 0; })) return false;
    if (f.idioma !== "todos" && p.idioma !== f.idioma) return false;
    if (f.stock && !p.ofertas.some(function (o) { return o.stock; })) return false;
    return true;
  }

  function opciones(id, valores, estado, etiqueta) {
    var cont = {}; D.productos.forEach(function (p) { valores(p).forEach(function (v) { cont[v] = (cont[v] || 0) + 1; }); });
    $(id).innerHTML = Object.keys(cont).sort(function (a, b) { return cont[b] - cont[a] || a.localeCompare(b); }).map(function (v) {
      return '<label class="op"><input type="checkbox" value="' + esc(v) + '"' + (estado[v] ? " checked" : "") + "> " + esc(etiqueta ? etiqueta(v) : v) + " <span>" + cont[v].toLocaleString("es-ES") + "</span></label>";
    }).join("");
    $(id).onchange = function (e) { estado[e.target.value] = e.target.checked; mostrar = PAGINA; pintar(); };
  }

  function ficha(p, i) {
    var b = mejor(p), filas = p.ofertas.slice(0, 4);
    var datos = C.datos(p).map(function (d) { return "<li>" + d + "</li>"; }).join("");
    var sellos = (C.sellos ? C.sellos(p) : []).join("");
    var tabla = filas.map(function (o, k) {
      var tope = k === 0 && o.stock;
      var envio = o.tienda === "ebay" ? (o.envio ? "Envío " + eur(o.envio) : "Envío gratis") : (D.tiendas[o.tienda] || {}).entrega || "";
      var nota = (o.stock ? '<span class="estado estado--ok">En stock</span>' : '<span class="estado">Agotado</span>') + (envio ? " · " + esc(envio) : "") +
        (o.titulo ? '<span class="titulo-eb">' + esc(o.titulo) + "</span>" : "");
      var extra = C.extra ? C.extra(p, o) : "";
      return '<tr class="' + (tope ? "top1" : "") + (o.stock ? "" : " agot") + '"><td class="tienda" translate="no">' + esc(tiendaN(o.tienda)) + '</td><td class="nota">' + nota + "</td>" +
        '<td class="nota extra">' + extra + '</td><td class="num">' + eur(o.total) + "</td>" +
        '<td><a class="ir" href="' + esc(o.url) + '" target="_blank" rel="nofollow sponsored noopener">Ver oferta</a></td></tr>';
    }).join("");
    var mas = p.ofertas.length > 4 ? '<p class="mas-of">y ' + (p.ofertas.length - 4) + " ofertas más</p>" : "";
    var img = '<span>' + esc(C.foto ? C.foto(p) : (p.set || "")) + "</span>" + (p.img ? '<img src="' + esc(p.img) + '" alt="" loading="' + (i < 2 ? "eager" : "lazy") + '" width="168" height="168" referrerpolicy="no-referrer" onerror="this.remove()">' : "");
    return '<article class="ficha" aria-labelledby="f' + i + '"><div class="ficha__top"><div class="foto">' + img + "</div><div>" +
      '<h3 id="f' + i + '">' + esc(C.titulo(p)) + '</h3><ul class="datos">' + datos + "</ul>" + sellos + "</div>" +
      '<div class="mejor"><small>Mejor precio' + (b.stock ? "" : " (agotado)") + "</small><strong>" + eur(b.total) + '</strong><span class="baja">' + esc(tiendaN(b.tienda)) + (C.porUnidad ? C.porUnidad(p, b) : "") + "</span></div></div>" +
      '<table class="ofertas"><caption class="sr">Ofertas de ' + esc(C.titulo(p)) + '</caption><thead><tr><th scope="col">Tienda</th><th scope="col">Stock y envío</th><th scope="col">' + esc(C.colExtra || "") +
      '</th><th scope="col" style="text-align:right">Total</th><th scope="col"><span class="sr">Ir</span></th></tr></thead><tbody>' + tabla + "</tbody></table>" + mas + "</article>";
  }

  function pintar() {
    var lista = D.productos.filter(pasa);
    $("cuenta").textContent = lista.length.toLocaleString("es-ES") + " " + (lista.length === 1 ? C.unidad[0] : C.unidad[1]);
    $("lista").innerHTML = lista.length ? lista.slice(0, mostrar).map(ficha).join("") :
      '<div class="vacio"><p>No hay nada con esos filtros.</p><button type="button" class="ir" id="limpiar">Quitar filtros</button></div>';
    $("mas").hidden = lista.length <= mostrar;
    var l = $("limpiar"); if (l) l.onclick = function () { f = { q: "", grupos: {}, tiendas: {}, idioma: "todos", stock: false }; $("q").value = ""; montarFiltros(); pintar(); };
  }

  function montarFiltros() {
    opciones("f-grupo", function (p) { return [grupoDe(p)]; }, f.grupos);
    opciones("f-tienda", function (p) { return p.ofertas.map(function (o) { return o.tienda; }).filter(function (v, i, a) { return a.indexOf(v) === i; }); }, f.tiendas, tiendaN);
    if ($("f-stock")) { $("f-stock").checked = f.stock; $("f-stock").onchange = function (e) { f.stock = e.target.checked; mostrar = PAGINA; pintar(); }; }
  }

  fetch("datos/productos.json").then(function (r) { return r.json(); }).then(function (d) {
    D = d;
    var nt = Object.keys(d.tiendas).filter(function (t) { return d.productos.some(function (p) { return p.ofertas.some(function (o) { return o.tienda === t; }); }); }).length;
    $("resumen").textContent = d.productos.length.toLocaleString("es-ES") + " " + C.unidad[1] + " en " + nt + " tiendas. Actualizado el " +
      new Date(d.actualizado).toLocaleDateString("es-ES", { day: "numeric", month: "long" }) + ". Ordenamos por precio final con envío.";
    montarFiltros(); pintar();
  }).catch(function () { $("lista").innerHTML = '<div class="vacio"><p>No se han podido cargar los precios. Recarga la página en un momento.</p></div>'; });

  var t; $("q").addEventListener("input", function (e) { clearTimeout(t); t = setTimeout(function () { f.q = e.target.value.trim(); mostrar = PAGINA; pintar(); }, 150); });
  $("mas").addEventListener("click", function () { mostrar += PAGINA; pintar(); });
  document.querySelectorAll(".seg").forEach(function (g) {
    g.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return;
      g.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", x === b); }); f.idioma = b.dataset.v; mostrar = PAGINA; pintar(); });
  });
  document.querySelector(".tema").addEventListener("click", function () {
    var r = document.documentElement, osc = r.dataset.theme ? r.dataset.theme === "dark" : matchMedia("(prefers-color-scheme:dark)").matches;
    r.dataset.theme = osc ? "light" : "dark"; try { localStorage.setItem("tema", r.dataset.theme); } catch (e) {}
  });
  try { var tm = localStorage.getItem("tema"); if (tm) document.documentElement.dataset.theme = tm; } catch (e) {}
  // En el móvil los filtros se abren en un panel
  var bf = $("ver-filtros"); if (bf) bf.addEventListener("click", function () { var a = document.body.classList.toggle("filtros-abiertos"); bf.setAttribute("aria-expanded", a); });
})();
