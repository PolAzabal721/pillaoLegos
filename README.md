# Pillao Bloques

Comparador de precios de sets de construcción en tiendas de España. Hermano de Pillao (pillaojuegos.com), en su propio repositorio.

## Qué hay

- `index.html`, `app.js`, `web.css`, `sistema.css`, `fonts/`: la web (estática).
- `scripts/actualizar.py`: baja los precios y escribe `datos/productos.json`.
- `.github/workflows/actualizar.yml`: lo ejecuta cada 6 horas.

## Fuentes de precios (sin pedir permiso a nadie)

| Tienda | Cómo | Afiliado |
|---|---|---|
| Todo Consolas | Feed de Awin | Sí (aprobado) |
| MediaMarkt | Feed de Tradedoubler | Sí (aprobado) |
| eBay España | API Browse | Pendiente de eBay Partner Network |

## Para que se actualice solo

Añadir en **Settings → Secrets and variables → Actions** los mismos secretos que ya tiene Pillao:
`AWIN_TODOCONSOLAS_FEED`, `TRADEDOUBLER_TOKEN`, `EBAY_CLIENT_ID`, `EBAY_CLIENT_SECRET`.

Sin publicar todavía: falta elegir dominio.
