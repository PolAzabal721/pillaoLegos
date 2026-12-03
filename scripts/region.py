"""Selector «Región e idioma» (igual que el de Pillao Juegos) en la portada: España, Alemania y Francia.
Se mete entre <!--reg--> y <!--/reg--> para poder rehacerlo en cada generación."""
import re
FLAGS = {"eu": "<svg class=\"flag-eu\" viewBox=\"0 0 30 20\" width=\"22\" height=\"15\" aria-hidden=\"true\" focusable=\"false\"><rect width=\"30\" height=\"20\" rx=\"2\" fill=\"#003399\"/><polygon points=\"15.00,2.45 15.32,3.36 16.28,3.38 15.52,3.97 15.79,4.89 15.00,4.35 14.21,4.89 14.48,3.97 13.72,3.38 14.68,3.36\" fill=\"#FFCC00\"/><polygon points=\"18.10,3.28 18.42,4.19 19.38,4.21 18.62,4.80 18.89,5.72 18.10,5.18 17.31,5.72 17.58,4.80 16.82,4.21 17.78,4.19\" fill=\"#FFCC00\"/><polygon points=\"20.37,5.55 20.69,6.46 21.65,6.48 20.89,7.07 21.16,7.99 20.37,7.45 19.58,7.99 19.85,7.07 19.09,6.48 20.05,6.46\" fill=\"#FFCC00\"/><polygon points=\"21.20,8.65 21.52,9.56 22.48,9.58 21.72,10.17 21.99,11.09 21.20,10.55 20.41,11.09 20.68,10.17 19.92,9.58 20.88,9.56\" fill=\"#FFCC00\"/><polygon points=\"20.37,11.75 20.69,12.66 21.65,12.68 20.89,13.27 21.16,14.19 20.37,13.65 19.58,14.19 19.85,13.27 19.09,12.68 20.05,12.66\" fill=\"#FFCC00\"/><polygon points=\"18.10,14.02 18.42,14.92 19.38,14.95 18.62,15.54 18.89,16.46 18.10,15.92 17.31,16.46 17.58,15.54 16.82,14.95 17.78,14.92\" fill=\"#FFCC00\"/><polygon points=\"15.00,14.85 15.32,15.76 16.28,15.78 15.52,16.37 15.79,17.29 15.00,16.75 14.21,17.29 14.48,16.37 13.72,15.78 14.68,15.76\" fill=\"#FFCC00\"/><polygon points=\"11.90,14.02 12.22,14.92 13.18,14.95 12.42,15.54 12.69,16.46 11.90,15.92 11.11,16.46 11.38,15.54 10.62,14.95 11.58,14.92\" fill=\"#FFCC00\"/><polygon points=\"9.63,11.75 9.95,12.66 10.91,12.68 10.15,13.27 10.42,14.19 9.63,13.65 8.84,14.19 9.11,13.27 8.35,12.68 9.31,12.66\" fill=\"#FFCC00\"/><polygon points=\"8.80,8.65 9.12,9.56 10.08,9.58 9.32,10.17 9.59,11.09 8.80,10.55 8.01,11.09 8.28,10.17 7.52,9.58 8.48,9.56\" fill=\"#FFCC00\"/><polygon points=\"9.63,5.55 9.95,6.46 10.91,6.48 10.15,7.07 10.42,7.99 9.63,7.45 8.84,7.99 9.11,7.07 8.35,6.48 9.31,6.46\" fill=\"#FFCC00\"/><polygon points=\"11.90,3.28 12.22,4.19 13.18,4.21 12.42,4.80 12.69,5.72 11.90,5.18 11.11,5.72 11.38,4.80 10.62,4.21 11.58,4.19\" fill=\"#FFCC00\"/></svg>", "es": "<svg viewBox=\"0 0 30 20\" width=\"28\" height=\"19\" aria-hidden=\"true\"><rect width=\"30\" height=\"20\" fill=\"#aa151b\"/><rect y=\"5\" width=\"30\" height=\"10\" fill=\"#f1bf00\"/></svg>", "de": "<svg viewBox=\"0 0 30 20\" width=\"28\" height=\"19\" aria-hidden=\"true\"><rect width=\"30\" height=\"6.67\" fill=\"#000\"/><rect y=\"6.67\" width=\"30\" height=\"6.67\" fill=\"#dd0000\"/><rect y=\"13.33\" width=\"30\" height=\"6.67\" fill=\"#ffce00\"/></svg>", "fr": "<svg viewBox=\"0 0 30 20\" width=\"28\" height=\"19\" aria-hidden=\"true\"><rect width=\"10\" height=\"20\" fill=\"#002654\"/><rect x=\"10\" width=\"10\" height=\"20\" fill=\"#fff\"/><rect x=\"20\" width=\"10\" height=\"20\" fill=\"#ce1126\"/></svg>"}
FLAG_NL = '<svg viewBox="0 0 30 20" width="28" height="19" aria-hidden="true"><rect width="30" height="20" fill="#21468b"/><rect width="30" height="13.33" fill="#fff"/><rect width="30" height="6.67" fill="#ae1c28"/></svg>'
CSS = """.reg { position: relative; flex-shrink: 0; }
.reg-btn { display: inline-flex; align-items: center; gap: 6px; height: 40px; padding: 0 12px 0 10px; border-radius: 999px; border: 1px solid var(--linea); background: var(--carta); color: var(--tinta); font: inherit; font-weight: 700; font-size: 14px; cursor: pointer; }
.reg-btn:hover { border-color: ACENTO; } .reg-btn:focus-visible { outline: 2px solid var(--foco); outline-offset: 2px; }
.reg-flag { font-size: 18px; line-height: 1; display: inline-flex; align-items: center; }
.flag-eu { display: block; border-radius: 2px; }
.reg-flag svg { stroke: none; stroke-width: 0; }   /* las webs ponen trazo a todos los svg: a las banderas no (igual que en Pillao Juegos) */
.reg-menu button .flag-eu { width: 28px; height: 19px; }
.reg-menu { position: absolute; z-index: 60; top: calc(100% + 8px); right: 0; width: 360px; padding: 8px; border-radius: 16px; background: var(--carta); border: 1px solid var(--linea); box-shadow: 0 18px 50px rgba(0,0,0,.35); max-height: calc(100dvh - 90px); overflow: auto; overscroll-behavior: contain; }
.reg-cab { margin: 6px 8px 4px; font-size: 17px; font-weight: 800; color: var(--tinta); }
.reg-tit { margin: 12px 8px 6px; font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; color: var(--tinta-3); }
.ri-sel { border: 1px solid var(--linea); border-radius: 12px; overflow: hidden; margin: 0 4px; }
.ri-sel.abierto { border-color: var(--tinta); }
.reg-menu button { display: grid; grid-template-columns: auto 1fr auto; gap: 12px; align-items: center; width: 100%; padding: 10px; border: 0; border-radius: 12px; background: transparent; color: var(--tinta); font: inherit; text-align: left; cursor: pointer; }
.reg-menu button:hover { background: var(--papel-2, var(--papel)); }
.reg-menu .ri-cab { background: var(--papel-2, var(--papel)); border-radius: 0; align-items: center; }
.reg-menu .ri-cab .ri-fl { color: var(--tinta-3); font-size: 12px; align-self: center; margin-top: -6px; transition: transform .2s cubic-bezier(.23,1,.32,1); }
.ri-sel.abierto .ri-cab .ri-fl { transform: rotate(180deg); }
.ri-lista button[aria-checked="true"] { display: none !important; }
.ri-lista { border-top: 1px solid var(--linea); max-height: 236px; overflow-y: auto; overscroll-behavior: contain; }
.ri-lista button { border-radius: 0 !important; border-bottom: 1px solid var(--linea) !important; } .ri-lista button:last-child { border-bottom: 0 !important; }
.ri-band svg { display: block; width: 28px; height: 19px; border-radius: 3px; box-shadow: 0 0 0 1px rgba(0,0,0,.12); }
.reg-cod { width: 28px; text-align: center; font-weight: 800; font-size: 13px; color: var(--tinta-3); }
.reg-menu b { display: block; font-size: 15px; } .reg-menu small { display: block; color: var(--tinta-3); font-size: 12.5px; margin-top: 2px; }
.reg-menu i { font-style: normal; color: ACENTO; font-weight: 800; visibility: hidden; }
.reg-auto { margin: 8px 8px 2px; padding: 9px 10px; border-radius: 10px; background: var(--papel-2, var(--papel)); color: var(--tinta-3); font-size: 12.5px; }
.reg-menu button:focus-visible { outline: 2px solid var(--foco); outline-offset: -2px; }
.apar { display: grid; grid-template-columns: repeat(3, 1fr); gap: 2px; padding: 3px; border-radius: 10px; background: var(--papel-2, var(--papel)); border: 1px solid var(--linea); margin: 0 4px 4px; }
.reg-menu .apar button { display: flex; width: auto; min-height: 0; text-align: center; align-items: center; justify-content: center; gap: 6px; padding: 6px 4px; border: 0; border-radius: 8px; background: transparent; color: var(--tinta-3); font: inherit; font-size: 13px; font-weight: 600; cursor: pointer; }
.apar svg { width: 14px; height: 14px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.reg-menu .apar button[aria-checked="true"] { background: ACENTO; color: #1b1b1b; }
.reg-menu .apar button:focus-visible { outline: 2px solid var(--foco); outline-offset: 2px; }
@media (min-width: 701px) { .reg-menu .solo-movil, .reg-menu #apar { display: none; } }
@media (max-width: 700px) { .reg-menu .solo-web { display: none; } .cab .tema { display: none; } }
/* La cabecera lleva desenfoque (backdrop-filter) y eso hace que la hoja de abajo se mueva con la cabecera al bajar: se quita mientras el menú está abierto */
@media (max-width: 700px) { .cab:has(.reg-menu:not([hidden])) { backdrop-filter: none; -webkit-backdrop-filter: none; } }
@media (max-width: 700px) {
  .reg-btn { width: 40px; padding: 0; justify-content: center; } .reg-btn .reg-txt, .reg-btn > svg { display: none; }
  .reg-menu { position: fixed; top: auto; bottom: 0; left: 0; right: 0; width: auto; border-radius: 20px 20px 0 0; padding: 12px 12px calc(16px + env(safe-area-inset-bottom, 0px)); }
}
@media (prefers-reduced-motion: reduce) { .reg-menu .ri-cab .ri-fl { transition: none; } }
"""
JS = """<script>
(function () {
  var btn = document.getElementById('reg-btn'), menu = document.getElementById('reg-menu');
  btn.addEventListener('click', function (e) { e.stopPropagation(); menu.hidden = !menu.hidden; btn.setAttribute('aria-expanded', !menu.hidden); });
  document.addEventListener('click', function (e) { if (!e.target.closest('#reg')) { menu.hidden = true; btn.setAttribute('aria-expanded', 'false'); } });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !menu.hidden) { menu.hidden = true; btn.setAttribute('aria-expanded', 'false'); btn.focus(); } });
  var PA = document.body.getAttribute('data-pais') || 'es', LG = { es: 'es-ES', de: 'de', fr: 'fr', nl: 'nl' }[PA];
  [].forEach.call(menu.querySelectorAll('[data-pais]'), function (b) { b.setAttribute('aria-checked', b.getAttribute('data-pais') === PA); });
  [].forEach.call(menu.querySelectorAll('[data-lang]'), function (b) { b.setAttribute('aria-checked', b.getAttribute('data-lang') === LG); });
  if (PA !== 'es') { var yo = menu.querySelector('.ri-lista [data-pais="' + PA + '"]'); if (yo) { btn.querySelector('.reg-flag').innerHTML = yo.querySelector('.reg-flag').innerHTML; btn.querySelector('.reg-txt').textContent = yo.querySelector('b').textContent; } }   // como en Pillao Juegos: el botón enseña el país
  function ir(p) { if (p !== PA) location.href = p === 'es' ? '/' : '/' + p + '/'; }
  [].forEach.call(menu.querySelectorAll('.ri-lista [data-pais]'), function (b) { b.addEventListener('click', function () { ir(b.getAttribute('data-pais')); }); });
  [].forEach.call(menu.querySelectorAll('.ri-lista [data-lang]'), function (b) { b.addEventListener('click', function () { ir({ 'es-ES': 'es', de: 'de', fr: 'fr', nl: 'nl' }[b.getAttribute('data-lang')]); }); });
  (function () {
    var raiz = document.documentElement, mq = window.matchMedia ? matchMedia('(prefers-color-scheme: light)') : null;
    function guardado() { try { return localStorage.getItem('tema'); } catch (e) { return null; } }
    function pintar() { var g = guardado(), t = g === 'auto' ? 'auto' : (raiz.dataset.theme || 'dark');
      [].forEach.call(document.querySelectorAll('#apar [data-tema]'), function (b) { b.setAttribute('aria-checked', String(b.getAttribute('data-tema') === t)); }); }
    function poner(t) {
      raiz.dataset.theme = t === 'auto' ? (mq && mq.matches ? 'light' : 'dark') : t;
      try { if (window.pillaoPrefs && window.pillaoPrefs()) localStorage.setItem('tema', t); else localStorage.removeItem('tema'); } catch (e) {}
      pintar(); }
    document.addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('#apar [data-tema]'); if (b) { e.stopPropagation(); poner(b.getAttribute('data-tema')); } else if (e.target.closest && e.target.closest('.cab .tema')) setTimeout(pintar, 0); }, true);
    if (mq && mq.addEventListener) mq.addEventListener('change', function () { if (guardado() === 'auto') poner('auto'); });
    pintar();
  })();
  [].forEach.call(menu.querySelectorAll('.ri-sel'), function (g) {
    var cab = g.querySelector('.ri-cab'), lista = g.querySelector('.ri-lista');
    var el = lista.querySelector('[aria-checked="true"]');
    cab.innerHTML = el.innerHTML.replace(/<i aria-hidden="true">✓<\\/i>/, '') + '<span class="ri-fl" aria-hidden="true">▾</span>';
    if (lista.querySelectorAll('button').length < 2) { cab.querySelector('.ri-fl').remove(); cab.style.cursor = 'default'; return; }
    cab.addEventListener('click', function (e) { e.stopPropagation(); var abrir = lista.hidden;
      [].forEach.call(menu.querySelectorAll('.ri-sel'), function (o) { o.classList.remove('abierto'); o.querySelector('.ri-lista').hidden = true; o.querySelector('.ri-cab').setAttribute('aria-expanded', 'false'); });
      lista.hidden = !abrir; g.classList.toggle('abierto', abrir); cab.setAttribute('aria-expanded', abrir); });
  });
})();
</script>
"""


def _op(attr, val, flag, nom, sub, band=True):
    return (f'<button type="button" role="radio" {attr}="{val}" aria-checked="false"><span class="reg-flag{" ri-band" if band else ""}">{flag}</span>'
            f'<span><b>{nom}</b>{f"<small>{sub}</small>" if sub else ""}</span><i aria-hidden="true">✓</i></button>')


def _lang(val, cod, nom):
    return f'<button type="button" role="radio" data-lang="{val}" aria-checked="false"><span class="reg-cod">{cod}</span><span><b translate="no">{nom}</b></span><i aria-hidden="true">✓</i></button>'


def _grupo(gid, label, items):
    return f'<div class="ri-sel" id="{gid}"><button type="button" class="ri-cab" aria-expanded="false" aria-label="{label}"></button><div class="ri-lista" role="radiogroup" hidden>{items}</div></div>'


def menu():
    eu = FLAGS["eu"]
    return ('<div class="reg" id="reg"><button type="button" class="reg-btn" id="reg-btn" aria-haspopup="true" aria-expanded="false" aria-label="Región e idioma">'
            f'<span class="reg-flag">{eu}</span><span class="reg-txt">Europa</span><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></button>'
            '<div class="reg-menu" id="reg-menu" role="menu" hidden><p class="reg-cab"><span class="solo-movil">Región, idioma y apariencia</span><span class="solo-web">Región e idioma</span></p>'
            '<p class="reg-tit">Región</p>' + _grupo("sel-reg", "Elegir región", _op("data-reg", "eu", eu, "Europa", "Precios en euros · con el envío incluido", False).replace('aria-checked="false"', 'aria-checked="true"'))
            + '<p class="reg-tit">País</p>' + _grupo("sel-pais", "Elegir país",
                _op("data-pais", "es", FLAGS["es"], "España", "Tiendas que envían a España")
                + _op("data-pais", "de", FLAGS["de"], "Alemania", "Tiendas que envían a Alemania")
                + _op("data-pais", "fr", FLAGS["fr"], "Francia", "Tiendas que envían a Francia")
                + _op("data-pais", "nl", FLAG_NL, "Países Bajos", "Tiendas que envían a Países Bajos"))
            + '<p class="reg-tit">Idioma</p>' + _grupo("sel-lang", "Elegir idioma", _lang("es-ES", "ES", "Español") + _lang("de", "DE", "Deutsch") + _lang("fr", "FR", "Français") + _lang("nl", "NL", "Nederlands"))
            + '<p class="reg-tit solo-movil">Apariencia</p><div class="apar" id="apar" role="radiogroup" aria-label="Apariencia">'
            '<button type="button" role="radio" data-tema="light" aria-checked="false"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>Claro</button>'
            '<button type="button" role="radio" data-tema="dark" aria-checked="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"/></svg>Oscuro</button>'
            '<button type="button" role="radio" data-tema="auto" aria-checked="false"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="2" width="14" height="20" rx="3"/><path d="M12 18h.01"/></svg>Auto</button></div>'
            + '</div></div>\n    ')


def poner(ruta, acento):
    h = open(ruta, encoding="utf-8").read()
    h = re.sub(r"<!--reg-->.*?<!--/reg-->\n?", "", h, flags=re.S)
    anc = '<button class="tema" type="button"'
    if h.count(anc) != 1: print("Selector de región: no encuentro dónde ponerlo en", ruta); return
    h = h.replace(anc, "<!--reg-->" + menu() + "<!--/reg-->" + anc, 1)
    h = h.replace("</head>", "<!--reg--><style>" + CSS.replace("ACENTO", acento) + "</style><!--/reg-->\n</head>", 1)
    h = h.replace("</body>", "<!--reg-->" + JS + "<!--/reg-->\n</body>", 1)
    h = h.replace('var t=localStorage.getItem("tema");if(t)', 'var t=localStorage.getItem("tema");if(t==="auto")t=matchMedia("(prefers-color-scheme: light)").matches?"light":"dark";if(t)', 1)
    open(ruta, "w", encoding="utf-8").write(h)
