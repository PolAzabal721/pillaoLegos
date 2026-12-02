# Capturas de /de/ y /fr/ (lo ejecuta el flujo del prototipo, con la web servida en localhost:8000)
import json, sys
from playwright.sync_api import sync_playwright
PAGS = json.load(open("prototipo/paginas.json"))
with sync_playwright() as p:
    b = p.chromium.launch()
    for nom, w, h in (("escritorio", 1280, 800), ("movil", 390, 844)):
        for i, (n, ruta, menu) in enumerate(PAGS, 1):
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            pg.add_init_script("sessionStorage.setItem('pillao-gta','1');try{localStorage.setItem('pillao-consentimiento',JSON.stringify({pref:false,t:Date.now()}))}catch(e){}")
            pg.goto("http://localhost:8000" + ruta); pg.wait_for_timeout(3500)
            pg.add_style_tag(content="[class*=cookies]{display:none!important}")
            if menu:
                pg.click("#reg-btn"); pg.wait_for_timeout(500)
                if menu == "paises": pg.click("#sel-pais .ri-cab"); pg.wait_for_timeout(400)
            pg.screenshot(path=f"cap-{i:02d}-{n}-{nom}.png")
            pg.close()
