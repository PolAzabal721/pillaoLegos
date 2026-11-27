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
  function eur(n) { return n.toLocaleString("es-ES", { style: "currency", currency: "EUR" }); }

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
    '<div class="cookies-in"><div class="cookies-txt"><strong id="cookies-tit">Tu privacidad</strong>' +
    "<p>" + esc(NOMBRE) + ' no usa cookies de publicidad ni de analítica. Solo te pedimos permiso para recordar <b>tu tema (claro u oscuro) y tus avisos de precio</b> en este navegador. <a href="legal.html#cookies">Más información</a></p></div>' +
    '<div class="cookies-conf" id="cookies-conf" hidden>' +
    '<label class="cookies-op"><span>Necesarias<small>Solo guardan tu elección sobre cookies. Siempre activas.</small></span><input type="checkbox" checked disabled></label>' +
    '<label class="cookies-op"><span>Preferencias<small>Recuerdan tu tema y tus avisos de precio.</small></span><input type="checkbox" id="c-pref"></label></div>' +
    '<div class="cookies-btns"><button type="button" class="boton boton--sec" id="c-no">Rechazar todo</button>' +
    '<button type="button" class="boton boton--sec" id="c-config">Configurar</button>' +
    '<button type="button" class="boton boton--sec" id="c-guardar" hidden>Guardar elección</button>' +
    '<button type="button" class="boton" id="c-si">Aceptar todo</button></div></div>';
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

  // La web llama a esto al pintar la ficha de cada producto
  window.pillaoCampana = function (i, p) {
    var n = de(p).length;
    return '<div class="av-fila"><button type="button" class="campana' + (n ? " con" : "") + '" data-aviso="' + i + '" aria-haspopup="dialog">' +
      ICONO + (n ? '<path d="M15.5 4.5l2 2 4-4" stroke-width="2.2"/>' : '<path d="M19 2v6M16 5h6" stroke-width="2.2"/>') + "</svg>" +
      "<span>" + (n ? "Tus avisos (" + n + ")" : "Avísame cuando baje de precio") + "</span></button></div>";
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
    estado = { p: p, btn: btn, msg: "", ok: true, enviando: false, estados: {} };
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
    var h = '<button type="button" class="av-x" data-cerrar aria-label="Cerrar">' + '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button>' +
      '<h2 id="av-tit">Aviso de precio</h2><p class="av-prod">' + esc(titulo) + "</p>" +
      '<p class="av-ahora">' + (ahora ? "Ahora, desde <b>" + eur(ahora) + "</b>" : "Ahora mismo no hay stock en ninguna tienda") + "</p>";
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
        if (estado.btn) estado.btn.outerHTML = window.pillaoCampana(+estado.btn.dataset.aviso, p);
        estado.btn = document.querySelector('[data-aviso="' + estado.btn.dataset.aviso + '"]');
        pintarAviso(false); refrescarEstados();
      })
      .catch(function () { estado.enviando = false; estado.ok = false; estado.msg = "No hay conexión con el servicio de avisos. Prueba otra vez en un rato."; pintarAviso(true); });
  }

  function borrar(id) {
    var p = estado.p, k = slug(p.id);
    fetch(BUSCADOR + "/avisos?id=" + encodeURIComponent(id), { method: "DELETE" }).catch(function () {}).then(function () {
      avisos[k] = (avisos[k] || []).filter(function (a) { return a.id !== id; }); if (!avisos[k].length) delete avisos[k];
      guardarAvisos();
      if (estado.btn) { var i = estado.btn.dataset.aviso; estado.btn.outerHTML = window.pillaoCampana(+i, p); estado.btn = document.querySelector('[data-aviso="' + i + '"]'); }
      estado.msg = "Aviso borrado."; estado.ok = true; pintarAviso(!de(p).length);
    });
  }

  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-aviso]"); if (!b || !window.PILLAO) return;
    var p = window.PILLAO.producto(+b.dataset.aviso); if (p) abrirAviso(p, b);
  });
})();
