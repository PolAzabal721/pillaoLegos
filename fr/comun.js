/* Pillao: cookies (consentimiento) y avisos de precio por email. Es el mismo archivo en Pillao Bloques y Pillao Cartas;
   cada web le dice quién es con <body data-sitio="bloques|cartas" data-nombre="Pillao Bloques">. */
(function () {
  "use strict";
  var B = document.body, SITIO = B.dataset.sitio || "", NOMBRE = B.dataset.nombre || "Pillao";
  var BUSCADOR = "https://pillao-buscador.pillao-bb5842.workers.dev";
  var CLAVE_CONS = "pillao-consentimiento", DOCE_MESES = 365 * 86400000;
  var EMAIL_RE = /^[^\s@<>"',;]{1,64}@[^\s@<>"',;]{1,190}\.[a-z]{2,}$/i;
  function $(id) { return document.getElementById(id); }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function eur(n) { return n.toLocaleString("fr-FR", { style: "currency", currency: "EUR" }); }

  // Altura real de la cabecera (la barra de filtros del móvil se pega debajo)
  (function () {
    var cab = document.querySelector(".cab"); if (!cab) return;
    var med = function () { document.documentElement.style.setProperty("--cabh", cab.offsetHeight + "px"); };
    med(); addEventListener("resize", med); if (window.ResizeObserver) new ResizeObserver(med).observe(cab);
  })();

  // ---------- Consentimiento ----------
  // Necesarias: solo guardan la elección. Preferencias (opcional): tema claro/oscuro, tus avisos de precio y tu email.
  var consent = (function () {
    try { var c = JSON.parse(localStorage.getItem(CLAVE_CONS) || "null"); if (c && Date.now() - Date.parse(c.fecha) < DOCE_MESES) return c; } catch (e) {}
    return null;
  })();
  function prefsOk() { return !!(consent && consent.preferencias); }
  window.pillaoPrefs = prefsOk;

  function guardarConsent(pref) {
    consent = { preferencias: !!pref, fecha: new Date().toISOString() };
    try {
      localStorage.setItem(CLAVE_CONS, JSON.stringify(consent));
      if (!pref) { ["tema", "pillao-avisos", "pillao-email"].forEach(function (k) { localStorage.removeItem(k); }); }
      else { guardarAvisos(); var t = document.documentElement.dataset.theme; if (t) localStorage.setItem("tema", t); }
    } catch (e) {}
    cerrarCookies();
  }

  var banner = document.createElement("div");
  banner.className = "cookies"; banner.id = "cookies"; banner.hidden = true;
  banner.setAttribute("role", "dialog"); banner.setAttribute("aria-labelledby", "cookies-tit");
  banner.innerHTML =
    '<div class="cookies-in"><div class="cookies-txt"><strong id="cookies-tit">Votre confidentialité</strong>' +
    "<p>" + esc(NOMBRE) + ' n’utilise aucun cookie publicitaire ni d’analyse. Nous vous demandons seulement de pouvoir mémoriser <b>votre thème (clair ou sombre)</b> dans ce navigateur. <a href="/legal.html#cookies">En savoir plus</a></p></div>' +
    '<div class="cookies-conf" id="cookies-conf" hidden>' +
    '<label class="cookies-op"><span>Nécessaires<small>Elles ne mémorisent que votre choix sur les cookies. Toujours actives.</small></span><input type="checkbox" checked disabled></label>' +
    '<label class="cookies-op"><span>Préférences<small>Elles mémorisent votre thème.</small></span><input type="checkbox" id="c-pref"></label></div>' +
    '<div class="cookies-btns"><button type="button" class="boton boton--sec" id="c-no">Tout refuser</button>' +
    '<button type="button" class="boton boton--sec" id="c-config">Configurar</button>' +
    '<button type="button" class="boton boton--sec" id="c-guardar" hidden>Enregistrer mon choix</button>' +
    '<button type="button" class="boton" id="c-si">Tout accepter</button></div></div>';
  B.appendChild(banner);
  var lugarFoco = null;
  function abrirCookies(configurar) {
    lugarFoco = document.activeElement;
    banner.hidden = false;
    $("c-pref").checked = prefsOk();
    $("cookies-conf").hidden = !configurar; $("c-guardar").hidden = !configurar; $("c-config").hidden = !!configurar;
    $(configurar ? "c-pref" : "c-si").focus({ preventScroll: true });
  }
  function cerrarCookies() {
    banner.hidden = true;
    if (location.hash === "#cookies-config") history.replaceState(null, "", location.pathname + location.search);
    if (lugarFoco && lugarFoco.focus && document.contains(lugarFoco)) lugarFoco.focus({ preventScroll: true });
    lugarFoco = null;
  }
  $("c-si").onclick = function () { guardarConsent(true); };
  $("c-no").onclick = function () { guardarConsent(false); };
  $("c-config").onclick = function () { abrirCookies(true); };
  $("c-guardar").onclick = function () { guardarConsent($("c-pref").checked); };
  document.addEventListener("click", function (e) {
    if (e.target.closest("[data-cookies]")) { e.preventDefault(); abrirCookies(true); }
  });
  if (!consent) { banner.hidden = false; }
  if (location.hash === "#cookies-config") abrirCookies(true);

  // ---------- Avisos de precio por email ----------
  var ICONO = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>';
  function slug(id) {
    return String(id).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 80);
  }
  // Avisos creados en este navegador: { slug: [{ id, precio, email, c }] }
  var avisos = (function () {
    if (!prefsOk()) return {};
    try { var a = JSON.parse(localStorage.getItem("pillao-avisos") || "{}"); return a && typeof a === "object" ? a : {}; } catch (e) { return {}; }
  })();
  var emailGuardado = (function () { if (!prefsOk()) return ""; try { return localStorage.getItem("pillao-email") || ""; } catch (e) { return ""; } })();
  function guardarAvisos() {
    if (!prefsOk()) return;
    try { localStorage.setItem("pillao-avisos", JSON.stringify(avisos)); if (emailGuardado) localStorage.setItem("pillao-email", emailGuardado); } catch (e) {}
  }
  function de(p) { return avisos[slug(p.id)] || []; }

  // La web llama a esto al pintar cada producto: mini = solo el icono, a la derecha del nombre; si no, con texto (ficha del producto)
  window.pillaoCampana = function (i, p, mini) {
    var n = de(p).length, mas = n ? '<path d="M15.5 4.5l2 2 4-4" stroke-width="2.2"/>' : '<path d="M19 2v6M16 5h6" stroke-width="2.2"/>';
    var tit = n ? "Tus avisos de precio (" + n + ") y gráfico" : "Gráfico de precios y aviso por email";
    if (mini) return '<button type="button" class="campana campana--mini' + (n ? " con" : "") + '" data-aviso="' + i + '" aria-haspopup="dialog" aria-label="' + tit + '" title="' + tit + '">' +
      ICONO + mas + "</svg>" + (n > 1 ? '<span class="n">' + n + "</span>" : "") + "</button>";
    return '<button type="button" class="campana' + (n ? " con" : "") + '" data-aviso="' + i + '" aria-haspopup="dialog">' + ICONO + mas + "</svg><span>" + (n ? "Tus avisos (" + n + ")" : "Avísame cuando baje de precio") + "</span></button>";
  };
  var rehacer = function (b, p) { var i = +b.dataset.aviso, mini = b.classList.contains("campana--mini"); b.outerHTML = window.pillaoCampana(i, p, mini); return document.querySelector('[data-aviso="' + i + '"]'); };

  // ---------- Historial de precios (un punto al día: [fecha, más barato, medio, más caro]) ----------
  var historial = null;
  window.pillaoHistorial = function (p) {
    historial = historial || fetch("/datos/historial-fr.json", { cache: "no-cache" }).then(function (r) { return r.ok ? r.json() : { p: {} }; }).catch(function () { return { p: {} }; });
    return historial.then(function (h) { return { puntos: (h.p || {})[slug(p.id)] || [], ejemplo: !!h.ejemplo }; });
  };
  var PERIODOS = [["1m", "1 mes", 31], ["3m", "3 meses", 92], ["todo", "Todo", 0]];
  var SERIES = [["barato", "Le moins cher", 1, "var(--verde)", ""], ["medio", "Prix moyen", 2, "var(--acento)", "6 5"], ["caro", "Le plus cher", 3, "var(--tinta-3)", "2 4"]];
  var MESES = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."];
  function fechaCorta(d) { var x = d.split("-"); return +x[2] + " " + MESES[+x[1] - 1]; }
  window.pillaoGrafico = function (el, datos, periodo) {
    var pts = datos.puntos || [];
    if (pts.length < 2) { el.innerHTML = '<p class="gr-vacio">Pas encore d’historique pour ce produit. Nous l’enregistrons chaque jour : revenez bientôt.</p>'; return; }
    periodo = periodo || "3m";
    var dias = PERIODOS.filter(function (x) { return x[0] === periodo; })[0][2];
    var vis = dias ? pts.slice(-dias) : pts; if (vis.length < 2) vis = pts;
    var una = vis.every(function (q) { return Math.abs(q[3] - q[1]) < 0.005; }); // una sola tienda: una sola línea
    var ser = una ? [["unico", "Precio", 1, "var(--acento)", ""]] : SERIES;
    var vals = []; vis.forEach(function (q) { ser.forEach(function (x) { vals.push(q[x[2]]); }); });
    var mn = Math.min.apply(null, vals), mx = Math.max.apply(null, vals), pad = (mx - mn) * .12 || mx * .06 || 1;
    var lo = Math.max(0, mn - pad), hi = mx + pad, W = 640, H = 230, L = 46, R = 12, T = 12, Bt = 28;
    var X = function (i) { return L + (W - L - R) * i / (vis.length - 1); }, Y = function (v) { return T + (H - T - Bt) * (1 - (v - lo) / (hi - lo)); };
    var rejilla = [0, 1, 2, 3].map(function (k) { var v = lo + (hi - lo) * k / 3, y = Y(v); return '<line x1="' + L + '" x2="' + (W - R) + '" y1="' + y + '" y2="' + y + '" class="gr-lin"/><text x="' + (L - 8) + '" y="' + (y + 4) + '" text-anchor="end" class="gr-t">' + Math.round(v).toLocaleString("fr-FR") + " €</text>"; }).join("");
    var lineas = ser.map(function (x) {
      return '<path d="' + vis.map(function (q, i) { return (i ? "L" : "M") + X(i).toFixed(1) + " " + Y(q[x[2]]).toFixed(1); }).join("") + '" fill="none" style="stroke:' + x[3] + '" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"' + (x[4] ? ' stroke-dasharray="' + x[4] + '"' : "") + "/>";
    }).join("");
    var ejes = '<text x="' + L + '" y="' + (H - 8) + '" class="gr-t">' + fechaCorta(vis[0][0]) + '</text><text x="' + (W - R) + '" y="' + (H - 8) + '" text-anchor="end" class="gr-t">' + fechaCorta(vis[vis.length - 1][0]) + "</text>";
    el.innerHTML = '<div class="gr"><div class="gr-cab" role="group" aria-label="Periodo">' + PERIODOS.map(function (x) { return '<button type="button" data-per="' + x[0] + '" aria-pressed="' + (x[0] === periodo) + '">' + x[1] + "</button>"; }).join("") + "</div>" +
      '<p class="gr-lect" aria-live="polite"></p><svg viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Graphique de l’historique des prix">' + rejilla + lineas + ejes + '<line class="gr-cur" x1="0" x2="0" y1="' + T + '" y2="' + (H - Bt) + '" hidden/></svg>' +
      '<ul class="gr-leyenda">' + ser.map(function (x) { return '<li><svg width="26" height="8" aria-hidden="true"><line x1="0" x2="26" y1="4" y2="4" style="stroke:' + x[3] + '" stroke-width="2.4"' + (x[4] ? ' stroke-dasharray="' + x[4] + '"' : "") + "/></svg>" + x[1] + "</li>"; }).join("") + "</ul>" +
      (datos.ejemplo ? '<p class="gr-ej">Datos de ejemplo para el prototipo: el historial real empieza a guardarse cuando se publique.</p>' : "") + "</div>";
    var svg = el.querySelector("svg"), lect = el.querySelector(".gr-lect"), cur = el.querySelector(".gr-cur");
    var lee = function (i) {
      var q = vis[i]; cur.setAttribute("x1", X(i)); cur.setAttribute("x2", X(i)); cur.removeAttribute("hidden");
      lect.innerHTML = "<b>" + fechaCorta(q[0]) + "</b> · " + ser.map(function (x) { return x[1] + " <b>" + eur(q[x[2]]) + "</b>"; }).join(" · ");
    };
    lee(vis.length - 1);
    svg.addEventListener("pointermove", function (e) {
      var r = svg.getBoundingClientRect(), px = (e.clientX - r.left) / r.width * W;
      lee(Math.max(0, Math.min(vis.length - 1, Math.round((px - L) / (W - L - R) * (vis.length - 1)))));
    });
    el.querySelector(".gr-cab").addEventListener("click", function (e) { var b = e.target.closest("[data-per]"); if (b) window.pillaoGrafico(el, datos, b.dataset.per); });
  };

  var modal = null, ultimo = null, estado = { p: null, btn: null, msg: "", ok: true, enviando: false, estados: {} };
  function crearModal() {
    modal = document.createElement("div");
    modal.className = "av"; modal.hidden = true;
    modal.innerHTML = '<div class="av-velo" data-cerrar></div><div class="av-in" role="dialog" aria-modal="true" aria-labelledby="av-tit" id="av-in"></div>';
    B.appendChild(modal);
    modal.addEventListener("click", function (e) {
      if (e.target.closest("[data-cerrar]")) return cerrarAviso();
      var d = e.target.closest("[data-borrar]"); if (d) return borrar(d.dataset.borrar);
      if (e.target.closest("[data-otro]")) { estado.msg = ""; pintarAviso(true); }
    });
    modal.addEventListener("submit", enviar);
    modal.addEventListener("click", function (e) { var b = e.target.closest("[data-per]"); if (b) estado.periodo = b.dataset.per; });
    document.addEventListener("keydown", function (e) {
      if (modal.hidden) return;
      if (e.key === "Escape") { e.preventDefault(); cerrarAviso(); }
      if (e.key === "Tab") { // el foco se queda dentro de la ventana
        var f = [].slice.call(modal.querySelectorAll("button, input, a[href]")).filter(function (x) { return !x.disabled && x.offsetParent !== null; });
        if (!f.length) return;
        var a = f[0], z = f[f.length - 1];
        if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); }
        else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
      }
    });
  }
  function mejorPrecio(p) { var b = window.PILLAO.mejor(p); return b && b.stock ? b.total : null; }

  function abrirAviso(p, btn) {
    if (!modal) crearModal();
    ultimo = document.activeElement;
    estado = { p: p, btn: btn, msg: "", ok: true, enviando: false, estados: {}, hist: null, periodo: "3m" };
    window.pillaoHistorial(p).then(function (h) { if (estado.p !== p) return; estado.hist = h; var g = $("av-graf"); if (g) window.pillaoGrafico(g, h, estado.periodo); });
    modal.hidden = false; B.classList.add("av-abierto");
    pintarAviso(!de(p).length);
    refrescarEstados();
  }
  function cerrarAviso() {
    modal.hidden = true; B.classList.remove("av-abierto");
    if (ultimo && document.contains(ultimo)) ultimo.focus({ preventScroll: true });
  }
  function refrescarEstados() {
    var p = estado.p, ids = de(p).map(function (a) { return a.id; });
    if (!ids.length) return;
    fetch(BUSCADOR + "/avisos/estado?ids=" + encodeURIComponent(ids.join(",")))
      .then(function (r) { return r.ok ? r.json() : {}; }).then(function (e) { if (estado.p !== p) return; estado.estados = e; pintarAviso(false, true); }).catch(function () {});
  }
  var ETIQ = { activo: "Activo", pendiente: "Falta confirmar en tu email", enviado: "Avisado: ya bajó", "no existe": "Caducado" };

  function pintarAviso(form, mantenerFoco) {
    var p = estado.p, ahora = mejorPrecio(p), lista = de(p), titulo = window.PILLAO.titulo(p), bor = estado.borrador || {};
    var sugerido = ahora ? Math.max(0.5, Math.floor(ahora * 0.9 * 100) / 100) : "";
    var h = '<button type="button" class="av-x" data-cerrar aria-label="Fermer">' + '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button>' +
      '<h2 id="av-tit">Aviso de precio</h2><p class="av-prod">' + esc(titulo) + "</p>" +
      '<p class="av-ahora">' + (ahora ? "Ahora, desde <b>" + eur(ahora) + "</b>" : "Ahora mismo no hay stock en ninguna tienda") + '</p><div id="av-graf" class="av-graf"></div>';
    if (lista.length) {
      h += '<ul class="av-lista">' + lista.map(function (a) {
        var s = estado.estados[a.id];
        return '<li><span><b>Por debajo de ' + eur(a.precio) + "</b><small>" + esc(a.email) + (s ? " · " + ETIQ[s] : "") + "</small></span>" +
          '<button type="button" class="av-del" data-borrar="' + esc(a.id) + '" aria-label="Borrar aviso de ' + eur(a.precio) + '">Borrar</button></li>';
      }).join("") + "</ul>";
    }
    if (estado.msg) h += '<p class="av-msg ' + (estado.ok ? "ok" : "mal") + '" role="status">' + esc(estado.msg) + "</p>";
    if (form || (!lista.length)) {
      h +=
        '<form class="av-form" novalidate><label>Avísame cuando baje de<span class="av-precio"><input id="av-precio" type="number" inputmode="decimal" min="0.5" max="1000" step="0.01" value="' + esc(bor.precio != null ? bor.precio : sugerido) + '" required><i>€</i></span></label>' +
        '<label>Tu email<input id="av-email" type="email" autocomplete="email" inputmode="email" placeholder="tu@email.com" value="' + esc(bor.email != null ? bor.email : emailGuardado) + '" required></label>' +
        '<label class="av-ch"><input id="av-ok" type="checkbox" required' + (bor.ok ? " checked" : "") + '><span>Acepto que Pillao use mi email solo para este aviso. <a href="legal.html#privacidad" target="_blank" rel="noopener">Privacidad</a></span></label>' +
        '<button class="boton" type="submit"' + (estado.enviando ? " disabled" : "") + ">" + (estado.enviando ? "Creando…" : "Crear aviso") + "</button>" +
        '<p class="av-nota">Te escribimos una sola vez, cuando baje. Puedes borrarlo cuando quieras.</p></form>';
    } else if (lista.length < 5) {
      h += '<button type="button" class="boton boton--sec av-otro" data-otro>Crear otro aviso</button>';
    }
    $("av-in").innerHTML = h;
    if (estado.hist) window.pillaoGrafico($("av-graf"), estado.hist, estado.periodo);
    if (!mantenerFoco) { var f = $("av-precio") || $("av-in").querySelector(".av-x"); if (f) f.focus({ preventScroll: true }); }
  }

  function enviar(e) {
    e.preventDefault();
    if (estado.enviando) return;
    var p = estado.p, precio = Math.round(parseFloat($("av-precio").value.replace(",", ".")) * 100) / 100, email = $("av-email").value.trim().toLowerCase();
    estado.borrador = { precio: $("av-precio").value, email: $("av-email").value.trim(), ok: $("av-ok").checked };
    var falla = function (m) { estado.msg = m; estado.ok = false; pintarAviso(true); var c = $("av-precio"); if (c) c.focus(); };
    if (!(precio >= 0.5 && precio <= 1000)) return falla("Pon un precio entre 0,50 € y 1.000 €.");
    if (!EMAIL_RE.test(email)) return falla("Ese email no parece válido.");
    if (!$("av-ok").checked) return falla("Marca la casilla para poder escribirte.");
    var ahora = mejorPrecio(p);
    if (ahora && precio >= ahora) return falla("Ese precio ya se cumple: ahora está a " + eur(ahora) + ". Pon uno más bajo.");
    estado.enviando = true; estado.msg = ""; pintarAviso(true, true);
    fetch(BUSCADOR + "/avisos", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ web: SITIO, juego: slug(p.id), titulo: window.PILLAO.titulo(p), precio: precio, email: email }) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (d) { return { ok: r.ok, d: d }; }); })
      .then(function (r) {
        estado.enviando = false;
        if (!r.ok || !r.d.id) { estado.ok = false; estado.msg = r.d.error || "No hemos podido crear el aviso. Prueba otra vez en un rato."; pintarAviso(true); return; }
        var k = slug(p.id); (avisos[k] = avisos[k] || []).push({ id: r.d.id, precio: precio, email: email, c: new Date().toISOString().slice(0, 10) });
        emailGuardado = email; guardarAvisos();
        estado.ok = true; estado.borrador = null;
        estado.msg = r.d.estado === "pendiente" ? "Aviso creado. Te hemos mandado un email para confirmarlo: míralo también en spam." : "Aviso activo. Te escribiremos cuando baje de " + eur(precio) + ".";
        if (estado.btn) estado.btn = rehacer(estado.btn, p);
        pintarAviso(false); refrescarEstados();
      })
      .catch(function () { estado.enviando = false; estado.ok = false; estado.msg = "No hay conexión con el servicio de avisos. Prueba otra vez en un rato."; pintarAviso(true); });
  }

  function borrar(id) {
    var p = estado.p, k = slug(p.id);
    fetch(BUSCADOR + "/avisos?id=" + encodeURIComponent(id), { method: "DELETE" }).catch(function () {}).then(function () {
      avisos[k] = (avisos[k] || []).filter(function (a) { return a.id !== id; }); if (!avisos[k].length) delete avisos[k];
      guardarAvisos();
      if (estado.btn) estado.btn = rehacer(estado.btn, p);
      estado.msg = "Aviso borrado."; estado.ok = true; pintarAviso(!de(p).length);
    });
  }

  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-aviso]"); if (!b || !window.PILLAO) return;
    var p = window.PILLAO.producto(+b.dataset.aviso); if (p) abrirAviso(p, b);
  });

  // ---------- «Tiendas que comparamos» (ventana del pie): buscador, filtro de cupones y copiar código ----------
  var tiCu = "todas";
  function filtrarTiendas() {
    var caja = $("av-in"); if (!caja) return;
    var q = (($("ti-q") || {}).value || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").trim(), n = 0;
    [].forEach.call(caja.querySelectorAll(".ti"), function (a) {
      var ok = (!q || a.dataset.n.normalize("NFD").replace(/[\u0300-\u036f]/g, "").indexOf(q) >= 0) && (tiCu === "todas" || (tiCu === "con") === (a.dataset.cu === "1"));
      a.hidden = !ok; if (ok) n++;
    });
    var v = caja.querySelector(".ti-vacio"); if (v) { v.hidden = !!n; v.textContent = q ? "Aucune boutique ne s’appelle « " + $("ti-q").value + " »" + (tiCu !== "todas" ? " avec ce filtre." : ".") : "Aucune boutique avec ce filtre."; }
    [].forEach.call(caja.querySelectorAll("[data-ticu]"), function (b) { b.setAttribute("aria-pressed", b.dataset.ticu === tiCu); });
  }
  document.addEventListener("input", function (e) { if (e.target.id === "ti-q") filtrarTiendas(); });
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-ticu]"); if (b) { tiCu = b.dataset.ticu; filtrarTiendas(); return; }
    var c = e.target.closest(".ti-copiar"); if (!c) return;
    e.preventDefault(); try { navigator.clipboard.writeText(c.dataset.cod); } catch (x) {}
    c.textContent = "Copié !"; setTimeout(function () { c.textContent = "Copier"; }, 1600);
  });
  // ---------- «Tiendas que comparamos» (ventana del pie) ----------
  document.addEventListener("click", function (e) {
    var b = e.target.closest("#pie-tiendas"), lista = $("pie-tiendas-lista"); if (!b || !lista) return;
    if (!modal) crearModal();
    ultimo = b; estado = { p: null };
    $("av-in").innerHTML = '<button type="button" class="av-x" data-cerrar aria-label="Fermer"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button><h2 id="av-tit">Boutiques comparées</h2><p class="av-ahora">Ce qu’est chacune, ses points forts, ses points faibles et ses codes promo.</p>' +
      '<div class="ti-barra"><div class="ti-filtro" role="group" aria-label="Filtrer par codes promo"><button type="button" data-ticu="todas" aria-pressed="true">Toutes</button><button type="button" data-ticu="con" aria-pressed="false">🎟️ Avec codes promo</button><button type="button" data-ticu="sin" aria-pressed="false">Sans code promo</button></div>' +
      '<label class="ti-busca"><span class="sr">Chercher une boutique</span><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-3.5-3.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><input type="search" id="ti-q" placeholder="Chercher une boutique…" autocomplete="off" spellcheck="false"></label></div>' +
      lista.innerHTML + '<p class="ti-vacio" hidden></p>';
    tiCu = "todas"; filtrarTiendas();
    modal.hidden = false; B.classList.add("av-abierto");
    var x = $("av-in").querySelector(".av-x"); if (x) x.focus({ preventScroll: true });
  });
})();

// Contador propio de visitas y clics (el mismo de Pillao Juegos): sin cookies, sin robots, una visita por pestaña
(function () {
  var API = "https://pillao-buscador.pillao-bb5842.workers.dev", WEB = "b";
  var contar = function (r) { try { new Image().src = API + r + "&s=" + WEB; } catch (e) {} };
  if (navigator.webdriver || /bot|crawl|spider|headless|lighthouse|inspectiontool|preview/i.test(navigator.userAgent || "")) return;
  setTimeout(function () {
    try { if (sessionStorage.getItem("pillao-visita")) return; sessionStorage.setItem("pillao-visita", "1"); } catch (e) {}
    var de = ""; try { de = document.referrer ? new URL(document.referrer).hostname : ""; } catch (e) {}
    if (de === location.hostname) de = "";
    contar("/v?p=" + encodeURIComponent(location.pathname.slice(0, 60)) + (de ? "&r=" + encodeURIComponent(de) : ""));
  }, 1500);
  document.addEventListener("click", function (e) {
    var a = e.target.closest ? e.target.closest("a[data-t]") : null;
    if (a) contar("/c?t=" + encodeURIComponent(a.dataset.t) + "&j=" + encodeURIComponent(a.dataset.j || ""));
  }, true);
})();
